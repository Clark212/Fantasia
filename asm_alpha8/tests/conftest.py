"""PyTorch is optional for ASM (the owner, 2026-12-08). Without it, the historical tests of the neural components
(recurrent transition mechanisms, the reader, the social probe) are skipped, not failed. The list is every test that
fails with torch blocked and passes with it (found by running the historical suite both ways)."""
import importlib.util

import pytest

try:
    TORCH = importlib.util.find_spec("torch") is not None
except ImportError:
    TORCH = False
NEEDS_TORCH = {
    "test_v020a2.py::TestASM020Alpha2::test_default_recurrent_reader_loads_frozen_weights",
    "test_v020a2.py::TestASM020Alpha2::test_high_confidence_neural_intent_updates_self_model",
    "test_v020a2.py::TestASM020Alpha2::test_neural_embedding_enters_seismic_graph",
    "test_v020a2.py::TestASM020Alpha2::test_uncertain_neural_read_defers_to_native_without_double_write",
    "test_v020a3.py::TestASM020Alpha3::test_social_greeting_is_transient_and_not_graph_persistent",
    "test_v020a3.py::TestASM020Alpha3::test_social_probe_and_semantic_index_report_health",
    "test_v020a5.py::TestLearnedWriter::test_ablation_changes_observable_reply",
    "test_v020a5.py::TestLearnedWriter::test_database_restart_preserves_facts",
    "test_v020a5.py::TestLearnedWriter::test_learned_writer_is_the_normal_chat_path",
    "test_v020a5.py::TestLearnedWriter::test_new_fact_can_be_learned_with_frozen_writer",
    "test_v020a5.py::TestLearnedWriter::test_opaque_content_is_copied_once",
    "test_v020a5.py::TestLearnedWriter::test_style_condition_changes_learned_tokens",
    "test_v030a11.py::Alpha11MechanismAbstractionTests::test_diverse_contradictions_demote_rule",
    "test_v030a11.py::Alpha11MechanismAbstractionTests::test_random_contradictions_do_not_promote_rule",
    "test_v030a11.py::Alpha11MechanismAbstractionTests::test_rare_exception_overrides_but_does_not_destroy_rule",
    "test_v030a11.py::Alpha11MechanismAbstractionTests::test_serialization_preserves_rules_and_exceptions",
    "test_v030a11.py::Alpha11MechanismAbstractionTests::test_visible_nuisance_features_can_be_abstracted",
    "test_v030a12.py::Alpha12RobustAbstractionTests::test_drop_only_ablation_cannot_reach_five_nuisance_rule",
    "test_v030a12.py::Alpha12RobustAbstractionTests::test_random_outcomes_do_not_promote_sparse_rule",
    "test_v030a12.py::Alpha12RobustAbstractionTests::test_serialization_preserves_sparse_projection_settings_and_rule",
    "test_v030a12.py::Alpha12RobustAbstractionTests::test_sparse_candidate_work_is_bounded",
    "test_v030a12.py::Alpha12RobustAbstractionTests::test_sparse_projection_reaches_rule_hidden_by_many_nuisance_features",
    "test_v030a2.py::EngineTransitionIntegrationTests::test_engine_exposes_learning_and_prediction_api",
    "test_v030a2.py::EngineTransitionIntegrationTests::test_status_reports_transition_bank",
    "test_v030a2.py::TransitionMechanismTests::test_exception_learning_does_not_erase_general_rule",
    "test_v030a2.py::TransitionMechanismTests::test_learned_mechanism_survives_reload",
    "test_v030a2.py::TransitionMechanismTests::test_shared_weights_transfer_to_unseen_entity",
    "test_v030a2.py::TransitionMechanismTests::test_surprise_raises_uncertainty_then_adaptation_reduces_it",
    "test_v030a3.py::Alpha3MechanismTests::test_balanced_replay_keeps_older_structures",
    "test_v030a3.py::Alpha3MechanismTests::test_context_trace_persists_and_resets",
    "test_v030a3.py::Alpha3MechanismTests::test_shared_mechanism_multidomain_retention_and_history",
    "test_v030a4.py::Alpha4SchedulerTests::test_applicability_survives_reload",
    "test_v030a4.py::Alpha4SchedulerTests::test_learned_applicability_selects_matching_mechanism",
    "test_v030a4.py::Alpha4SchedulerTests::test_low_relevance_falls_back_dense",
    "test_v030a4.py::Alpha4SchedulerTests::test_seismic_reduces_calls_vs_dense",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_ambiguous_input_widens_instead_of_faking_confidence",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_confident_competition_selects_top1",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_empirical_confidence_calibration_activates_after_feedback",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_ood_still_falls_back_dense",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_prediction_error_teaches_negative_applicability",
    "test_v030a5.py::Alpha5CompetitiveRoutingTests::test_routing_evidence_and_calibration_persist",
    "test_v030a6.py::Alpha6ContinualRetentionTests::test_alpha5_blob_without_anchors_backfills_from_replay",
    "test_v030a6.py::Alpha6ContinualRetentionTests::test_retention_anchors_are_bounded",
    "test_v030a6.py::Alpha6ContinualRetentionTests::test_retention_anchors_created_per_visible_outcome",
    "test_v030a6.py::Alpha6ContinualRetentionTests::test_retention_anchors_persist_restart",
    "test_v030a8.py::Alpha8ConsolidationTests::test_ambiguous_visible_mapping_is_excluded",
    "test_v030a8.py::Alpha8ConsolidationTests::test_bank_wires_consolidation_config",
    "test_v030a8.py::Alpha8ConsolidationTests::test_consolidation_survives_serialization",
    "test_v030a8.py::Alpha8ConsolidationTests::test_fixed_memory_does_not_grow_with_mappings",
    "test_v030a8.py::Alpha8ConsolidationTests::test_stable_mapping_is_retrieved_from_consolidation",
    "test_v040a2.py::PlanningAlpha2Tests::test_simulated_context_advances_without_mutating_real_context",
    "test_v040a2.py::PlanningAlpha2Tests::test_simulated_prediction_does_not_touch_diagnostic_counters",
    "test_v040a3.py::PlanningAlpha3Tests::test_distribution_persists",
    "test_v040a3.py::PlanningAlpha3Tests::test_distribution_prediction_is_read_only",
    "test_v040a3.py::PlanningAlpha3Tests::test_empirical_distribution_exposes_80_20_and_unknown",
    "test_v040a3.py::PlanningAlpha3Tests::test_uncalibrated_neural_fallback_keeps_unknown_mass",
}


def pytest_collection_modifyitems(config, items):
    if TORCH:
        return
    skip = pytest.mark.skip(reason="needs PyTorch (optional): a neural component")
    for item in items:
        if item.nodeid.split("tests/", 1)[-1] in NEEDS_TORCH:
            item.add_marker(skip)
