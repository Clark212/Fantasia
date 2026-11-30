"""0.4.9 closure check: do the Stage 4 components work together? (main roadmap; owner-approved design 2026-11-28)

A family of partially observable worlds. A hidden cause H (k hypotheses) decides which of k doors leads to the goal; the
others lead to a hazard, at once (steps=1) or after a hall and a `walk` (steps=2). Before acting, ASM gets one report each
from several evidence sources whose reliabilities vary (some are anti-informative) and some of which secretly copy
another source. It may also query a `probe` sensor, at a cost, any number of times. Everything ASM uses is learned from
resolved training episodes of the same world:
  - how the world moves under each hypothesis (learn_world_transition; 0.4.0-0.4.1 simulation of learned mechanics);
  - each source's reliability (observe_evidence_source; 0.4.6) and which sources are redundant
    (observe_evidence_dependency_trial; 0.4.7-0.4.8);
then, in test episodes, ASM fuses the reports (update_belief_from_evidence_batch), plans with the belief-state planner
(0.4.2-0.4.5: branching, probabilistic futures, information gathering, belief-state planning) and acts in the true
world, re-planning after each observation (receding horizon: a safe first step, such as a probe, is taken even when
the whole policy misses the planner's thresholds; a risky one only when a policy meets them). Every arm's planner
skips actions it predicts change nothing (`belief_planner_prune_noops`) and may expand 1024 nodes (default 256:
too few for two-step worlds).
Arms: full; full_g49b (full without the third attempt's `transition_backoff_consistency`, i.e. G49b's full);
full_no_backoff (full without the closure fix `transition_sparse_backoff`); no_reliability (sources' reliability not
learned: one supplied prior); no_dependency (redundancy not learned); no_probe (planning without the probe);
no_planning (act on the most likely door); oracle (true parameters, same planner). Every other arm runs with both
fixes.
Usage: python benchmarks/stage4_closure.py <out.jsonl> --worlds=a:b [--structure=k,steps] [--train=N] [--test=M]
       [--arms=a,b,...] (development only: a subset of the arms)
"""
import json
import os
import random
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")  # one thread per process: parallel worlds otherwise thrash the CPUs
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asm import ASMConfig, ASMEngine  # noqa: E402
from asm.planning import DiscreteBeliefState  # noqa: E402

ARMS = ("full", "full_g49b", "full_no_backoff", "no_reliability", "no_dependency", "no_probe", "no_planning", "oracle")
PRIOR_RELIABILITY = 0.75  # what an arm that does not learn reliability is told about every source
MAX_STEPS = 6
GOAL, AVOID = {"loc": "goal"}, {"loc": "hazard"}
MAX_UNKNOWN = 0.25  # the belief planner's default max_unknown_probability


def safe_step(r: dict, belief: DiscreteBeliefState) -> bool:
    """Receding horizon: the planner's first action may be taken even when its whole policy misses the thresholds, if
    by the planner's own predictions it gathers information (some branch changes the belief), cannot reach the hazard,
    and leaves at most MAX_UNKNOWN unaccounted for. The agent then re-plans with what it learned."""
    best, graph, now = r.get("best") or {}, r.get("policy_graph") or {}, belief.as_dict()
    branches = best.get("branches") or ()
    states = [graph.get(b["next_node"], {}).get("state", {}) for b in branches]
    informative = any(abs(b["belief_after"].get(h, 0.0) - p) > 1e-6 for b in branches for h, p in now.items())
    return informative and sum(b["probability"] for b in branches) >= 1 - MAX_UNKNOWN and \
        not any(all(st.get(k) == v for k, v in AVOID.items()) for st in states)


def world(seed: int, k: int = 2, steps: int = 1) -> dict:
    """One world: sources (reliability, or the index of the source it copies), the probe's reliability and cost."""
    rnd = random.Random(seed)
    n = rnd.randint(4, 8)
    rel = [round(rnd.choice([rnd.uniform(0.55, 0.95), rnd.uniform(0.55, 0.95), rnd.uniform(0.15, 0.4)]), 3) for _ in range(n)]
    copies = {}
    for j in rnd.sample(range(n), rnd.randint(1, max(1, n // 2))):
        c = rnd.randrange(n)
        if c != j and c not in copies and j not in copies.values():
            copies[j] = c
    return {"seed": seed, "k": k, "steps": steps, "reliability": rel, "copies": copies,
            "probe": round(rnd.uniform(0.7, 0.9), 3), "probe_cost": round(rnd.uniform(0.02, 0.08), 3)}


def hyps(w: dict) -> tuple:
    return tuple("ABC"[:w["k"]])


def actions(w: dict) -> tuple:
    return ("probe",) + tuple(f"open_{x}" for x in hyps(w)) + (("walk",) if w["steps"] == 2 else ())


def reading(w: dict, h: str, r: float, rnd) -> str:
    """A report of h that is right with probability r; a wrong one names another hypothesis (drawn only when k > 2)."""
    if rnd.random() < r:
        return h
    wrong = [x for x in hyps(w) if x != h]
    return wrong[0] if len(wrong) == 1 else rnd.choice(wrong)


def reports(w: dict, h: str, rnd) -> dict:
    """One report per source; a copy repeats its original's report."""
    out = {f"s{i}": reading(w, h, r, rnd) for i, r in enumerate(w["reliability"]) if i not in w["copies"]}
    for j, c in w["copies"].items():
        out[f"s{j}"] = out[f"s{c}"] if f"s{c}" in out else reading(w, h, w["reliability"][c], rnd)
    return out


def true_next(w: dict, h: str, state: dict, action: str) -> dict:
    """The deterministic part of the world: doors, the hall and walking (a probe reading is drawn in `step`)."""
    if state["loc"] == "start" and action.startswith("open_"):
        door = action[5:]
        if w["steps"] == 1:
            return {"loc": "goal" if door == h else "hazard"}
        return {"loc": "hall", "door": door}
    if state["loc"] == "hall" and action == "walk":
        return {"loc": "goal" if state["door"] == h else "hazard"}
    return {k: v for k, v in state.items() if k != "probe"}  # no effect


def step(w: dict, h: str, state: dict, action: str, rnd) -> dict:
    if action == "probe" and state["loc"] == "start":
        return {"loc": "start", "probe": reading(w, h, w["probe"], rnd)}
    return true_next(w, h, state, action)


def train(e: ASMEngine, w: dict, n: int, rnd, arm: str):
    """Resolved training episodes: random behaviour, the truth revealed at the end."""
    for t in range(n):
        h = rnd.choice(hyps(w))
        rep = reports(w, h, rnd)
        if arm != "no_reliability":
            for s, obs in rep.items():
                e.observe_evidence_source(s, observation=obs, resolved_hypothesis=h, supplied_reliability=PRIOR_RELIABILITY)
        if arm != "no_dependency":
            e.observe_evidence_dependency_trial(f"t{t}", resolved_hypothesis=h, observations={s: [o] for s, o in rep.items()})
        state = {"loc": "start"}
        for _ in range(rnd.randint(1, 2 + w["steps"])):
            if state["loc"] in ("goal", "hazard"):
                break
            action = rnd.choice(actions(w))
            after = step(w, h, state, action, rnd)
            for mech in ("doors", f"doors|{h}"):
                e.learn_world_transition(mech, entity_id="agent", state=state, action=action, after_state=after)
            if action == "probe" and "probe" in after:
                e.observe_evidence_source("probe", observation=after["probe"], resolved_hypothesis=h, supplied_reliability=PRIOR_RELIABILITY)
            state = after


def learned_likelihood(e: ASMEngine, w: dict):
    """P(outcome | hypothesis) from the per-hypothesis learned mechanisms; a probe reading from the probe's learned
    reliability."""
    def provider(belief, before_state, action, observation, predicted_state):
        if action == "probe" and predicted_state.get("probe") in hyps(w):
            return e.adaptive_evidence_likelihoods("probe", observation=predicted_state["probe"], hypotheses=list(hyps(w)),
                                                   supplied_reliability=PRIOR_RELIABILITY)
        out = {}
        for hyp in hyps(w):
            d = e.transition_mechanisms.predict_distribution_simulated(f"doors|{hyp}", entity_id="agent", state=before_state, action=action)
            out[hyp] = sum(o["probability"] for o in d.get("outcomes", []) if o["predicted_state"] == predicted_state)
        return out if any(out.values()) else None
    return provider


def oracle_likelihood(w: dict):
    def provider(belief, before_state, action, observation, predicted_state):
        if action == "probe" and "probe" in predicted_state:
            r = w["probe"]
            return {hyp: r if predicted_state["probe"] == hyp else (1 - r) / (w["k"] - 1) for hyp in hyps(w)}
        return {hyp: float(true_next(w, hyp, before_state, action) == predicted_state) for hyp in hyps(w)}
    return provider


def prior(e: ASMEngine, w: dict, rep: dict, arm: str) -> DiscreteBeliefState:
    if arm == "oracle":  # exact Bayes over the independent roots with the true reliabilities
        b = {hyp: 1.0 for hyp in hyps(w)}
        for i, r in enumerate(w["reliability"]):
            if i not in w["copies"]:
                for hyp in hyps(w):
                    b[hyp] *= r if rep[f"s{i}"] == hyp else (1 - r) / (w["k"] - 1)
        z = sum(b.values())
        return DiscreteBeliefState.from_mapping({k: v / z for k, v in b.items()})
    batch = [{"source_id": s, "observation": o, "supplied_reliability": PRIOR_RELIABILITY} for s, o in sorted(rep.items())]
    return e.update_belief_from_evidence_batch({hyp: 1 / w["k"] for hyp in hyps(w)}, evidence=batch)


def act(e: ASMEngine, w: dict, h: str, belief: DiscreteBeliefState, arm: str, rnd) -> dict:
    state, probes = {"loc": "start"}, 0
    provider = oracle_likelihood(w) if arm == "oracle" else learned_likelihood(e, w)
    for _ in range(MAX_STEPS):
        if arm == "no_planning":
            p = belief.as_dict()
            action = "walk" if state["loc"] == "hall" else f"open_{max(hyps(w), key=lambda x: (p.get(x, 0), x))}"
        else:
            options = tuple(a for a in actions(w) if arm != "no_probe" or a != "probe")
            r = e.plan_world_actions_belief("doors", entity_id="agent", initial_state=state, actions=options,
                                            goal=GOAL, avoid=AVOID, initial_belief=belief,
                                            likelihood_provider=provider, action_costs={"probe": w["probe_cost"]}, horizon=4)
            action = (r.get("best") or {}).get("action")
            accepted = r.get("status") in ("belief_contingent_plan_found", "budget_exhausted_partial_policy")
            if action is None or not (accepted or safe_step(r, belief)):
                return {"outcome": "declined", "probes": probes}  # no policy met the thresholds and no safe step exists
        after = step(w, h, state, action, rnd)
        if "probe" in after:
            probes += 1
            belief = belief.update(provider(belief, state, "probe", after["probe"], after))
            state = {"loc": "start"}  # the reading is in the belief; the planner starts from the visible state again
            continue
        if after["loc"] in ("goal", "hazard"):
            return {"outcome": after["loc"], "probes": probes}
        state = after
    return {"outcome": "timeout", "probes": probes}


def run_world(seed: int, n_train: int, n_test: int, k: int = 2, steps: int = 1, arms: tuple = ARMS) -> dict:
    w, out = world(seed, k, steps), {}
    for arm in arms:
        rnd = random.Random(seed * 1000 + 7)  # the same training draws for every arm
        cfg = ASMConfig(snapshot_every_events=10 ** 9, transition_sparse_backoff=arm != "full_no_backoff",
                        transition_backoff_consistency=arm not in ("full_g49b", "full_no_backoff"),
                        belief_planner_prune_noops=True, belief_planner_max_expansions=1024)
        with tempfile.TemporaryDirectory() as td:
            e = ASMEngine(Path(td) / "w.db", config=cfg)
            t0 = time.monotonic()
            train(e, w, n_train, rnd, arm)
            t1 = time.monotonic()
            res = []
            for i in range(n_test):  # every arm meets the same hidden causes, reports and probe readings
                ep = random.Random(f"{seed}:{i}")
                h = ep.choice(hyps(w))
                res.append(act(e, w, h, prior(e, w, reports(w, h, ep), arm), arm, random.Random(f"{seed}:{i}:noise")))
            e.close(save_snapshot=False)
        n = len(res)
        out[arm] = {"goal": sum(r["outcome"] == "goal" for r in res) / n, "hazard": sum(r["outcome"] == "hazard" for r in res) / n,
                    "other": sum(r["outcome"] not in ("goal", "hazard") for r in res) / n,
                    "probes": sum(r["probes"] for r in res) / n, "train_s": round(t1 - t0, 1), "test_s": round(time.monotonic() - t1, 1),
                    "episodes": "".join(r["outcome"][0].upper() + str(min(r["probes"], 9)) for r in res)}  # e.g. G0 H1 D0 T6
    return {"world": w, "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda key, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{key}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    k, steps = (int(x) for x in arg("structure", "2,1").split(","))
    n_train, n_test = int(arg("train", "300")), int(arg("test", "100"))
    arms = tuple(arg("arms", ",".join(ARMS)).split(","))
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()  # resume
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed in done:
                continue
            rec = run_world(seed, n_train, n_test, k, steps, arms)
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            print(json.dumps({"seed": seed} | {arm: (v["goal"], v["hazard"], v["probes"]) for arm, v in rec["arms"].items()}), flush=True)


if __name__ == "__main__":
    main()
