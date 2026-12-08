"""Run a script with LocalRecurrentTransitionMechanism options forced, e.g. the native benchmark of the neural
transition guess (2026-12-08): python tools/with_transition_options.py neural_vote=0 benchmark_v030a2.py [args]
Values: integers, floats, or 0/1 for booleans. Forced even when a caller passes them explicitly."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asm import transition_mechanism as T  # noqa: E402

forced = {k: (float(v) if "." in v else int(v)) for k, v in (kv.split("=", 1) for kv in sys.argv[1].split(",") if kv)}
_init = T.LocalRecurrentTransitionMechanism.__init__


def _patched(self, *args, **kwargs):
    _init(self, *args, **{**kwargs, **forced})


T.LocalRecurrentTransitionMechanism.__init__ = _patched
sys.argv = sys.argv[2:]
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name="__main__")
