import Disser

/-!
# Аудит аксиом всех основных теорем и контрпримеров

Запуск: `lake env lean Disser/AxiomAudit.lean`
Ожидаемый результат: только стандартные аксиомы (`propext`, `Classical.choice`, `Quot.sound`)
либо отсутствие аксиом. `sorryAx` и пользовательские аксиомы запрещены.
-/

-- Глава 1
#print axioms Disser.Chapter1.concrete_syntax_invariance
#print axioms Disser.Chapter1.concrete_syntax_sem_invariance
#print axioms Disser.Chapter1.grammar_does_not_imply_constraints
#print axioms Disser.Chapter1.ars_bounds
#print axioms Disser.Chapter1.ars_monotone
#print axioms Disser.Chapter1.error_ars_band_gap
#print axioms Disser.Chapter1.mergeRulesStrict_preserves_base

-- Глава 2
#print axioms Disser.Chapter2.finding_depends_skill_redundancy
#print axioms Disser.Chapter2.error_layer_disjointness_omitted
#print axioms Disser.Chapter2.FOL.prop1_decidability
#print axioms Disser.Chapter2.FOL.prop1_complexity_bound
#print axioms Disser.Chapter2.FOL.error_prop1_empty_universe
#print axioms Disser.Chapter2.FOL.dependsCoverage_qr_eq_2
#print axioms Disser.Chapter2.FOL.finding_prop3c_qr_depth
#print axioms Disser.Chapter2.FOL.prop2_violation_log_exact
#print axioms Disser.Chapter2.TraceAndImpact.prop3a_trace_inverse
#print axioms Disser.Chapter2.TraceAndImpact.prop3b_quadratic_lower_bound
#print axioms Disser.Chapter2.TraceAndImpact.error_prop3b_zero_edges
#print axioms Disser.Chapter2.TraceAndImpact.prop3c_total_coverage
#print axioms Disser.Chapter2.TraceAndImpact.finding_prop3c_redundant_premise
#print axioms Disser.Chapter2.TraceAndImpact.prop4_stabilizes_in_n_steps
#print axioms Disser.Chapter2.TraceAndImpact.prop4_least_fixpoint
#print axioms Disser.Chapter2.TraceAndImpact.prop4_exact_reachability
#print axioms Disser.Chapter2.TraceAndImpact.prop5_invariant_preservation
#print axioms Disser.Chapter2.TraceAndImpact.prop5_no_liveness_guarantee
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma1_nonempty_decidable
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma1_amb_decidable
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma1_boundary_unamb_not_global
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma2_product_aff_exact
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma2_product_sem_exact
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma2_semantic_characterization
#print axioms Disser.Chapter2.AmbiguityAndPropagation.lemma3_parametric_regeneration_consistency

-- Глава 3
#print axioms Disser.Chapter3.Loyalty.loyalty_boundary_interval_iff
#print axioms Disser.Chapter3.Loyalty.finding_loyalty_interval_always_nonempty
#print axioms Disser.Chapter3.Loyalty.base_loyalty_boundary_values
#print axioms Disser.Chapter3.Loyalty.updated_loyalty_boundary_values
#print axioms Disser.Chapter3.Loyalty.sigma1_unique
#print axioms Disser.Chapter3.Loyalty.rounding_can_collapse_ambiguity
#print axioms Disser.Chapter3.Loyalty.parse_canonical_rule
#print axioms Disser.Chapter3.Loyalty.grammar_accepts_wrong_operator
#print axioms Disser.Chapter3.Loyalty.error_loyalty_py_rejects_zero_base_rate
#print axioms Disser.Chapter3.Loyalty.error_loyalty_py_accepts_nonmonotone_rates
#print axioms Disser.Chapter3.Loyalty.error_loyalty_py_accepts_rate_over_denominator
#print axioms Disser.Chapter3.GenerateAndGuard.generate_done_contract
#print axioms Disser.Chapter3.GenerateAndGuard.error_generate_propose_non_timeout_failure
#print axioms Disser.Chapter3.GenerateAndGuard.write_scope_preserves_protected
#print axioms Disser.Chapter3.GenerateAndGuard.mutation_kill_does_not_prove_completeness
#print axioms Disser.Chapter3.GenerateAndGuard.merge_disjoint_lines_semantic_conflict

-- Глава 4
#print axioms Disser.Chapter4.EvaluationAndTrace.experiment_run_counts
#print axioms Disser.Chapter4.EvaluationAndTrace.series1_task_sums
#print axioms Disser.Chapter4.EvaluationAndTrace.series2_task_sums
#print axioms Disser.Chapter4.EvaluationAndTrace.mcnemar_series1_exact
#print axioms Disser.Chapter4.EvaluationAndTrace.mcnemar_series2_exact
#print axioms Disser.Chapter4.EvaluationAndTrace.mcnemar_sensitivity_exact
#print axioms Disser.Chapter4.EvaluationAndTrace.compactness_reduction_exact
#print axioms Disser.Chapter4.EvaluationAndTrace.dissertation_trace_complete
#print axioms Disser.Chapter4.EvaluationAndTrace.finding_model_json_missing_deps
#print axioms Disser.Chapter4.EvaluationAndTrace.model_json_deps_complete

-- Верификация исправлений
#print axioms Disser.Chapter1.arsBand_total_partition
#print axioms Disser.Chapter1.arsBand_2060_eq_2
#print axioms Disser.Chapter2.disjoint_layers_no_spurious_cross_edge
#print axioms Disser.Chapter2.FOL.prop1_complexity_bound_general
#print axioms Disser.Chapter2.TraceAndImpact.prop3b_nonzero_bound
#print axioms Disser.Chapter3.Loyalty.loyalty_py_fixed_accepts_zero_base_rate
#print axioms Disser.Chapter3.Loyalty.loyalty_py_fixed_enforces_phi3
#print axioms Disser.Chapter3.Loyalty.loyalty_py_fixed_enforces_phi4
#print axioms Disser.Chapter3.GenerateAndGuard.generate_fixed_handles_non_timeout_failure
#print axioms Disser.Chapter3.GenerateAndGuard.generate_atomic_done_implies_current_snapshot
#print axioms Disser.Chapter3.GenerateAndGuard.generate_atomic_stale_returns_unknown
#print axioms Disser.Chapter2.postDP_ext_decidable
#print axioms Disser.Chapter2.skillInheritance_ext_decidable
#print axioms Disser.Chapter2.FOL.prop1_complexity_with_indexing
#print axioms Disser.Chapter2.FOL.ext_formulas_qr_depths
#print axioms Disser.Chapter2.TraceAndImpact.prop4_union_stabilizes_and_contains
#print axioms Disser.Chapter4.EvaluationAndTrace.cluster_sign_test_and_bonferroni

-- Раздел 3.6: механизмы повышения надёжности ИИ-генерации с помощью ПОЯ
#print axioms Disser.Chapter3.DSLReliability.mechanism1_kernel_invariant_for_any_llm
#print axioms Disser.Chapter3.DSLReliability.mechanism2_dsl_eliminates_convention_drift
#print axioms Disser.Chapter3.DSLReliability.mechanism3_illegal_states_unrepresentable
#print axioms Disser.Chapter3.DSLReliability.mechanism4_constrained_plus_validator
#print axioms Disser.Chapter3.DSLReliability.mechanism5_monotone_repair_termination
#print axioms Disser.Chapter3.DSLReliability.mechanism6_ambiguity_escalates_not_guesses
#print axioms Disser.Chapter3.DSLReliability.mechanism7_compact_syntax_preserves_reliability
#print axioms Disser.Chapter3.DSLReliability.boundary1_kernel_bug_amplification
#print axioms Disser.Chapter3.DSLReliability.boundary2_unformalized_rule_unprotected
#print axioms Disser.Chapter3.DSLReliability.boundary3_complete_text_parity
#print axioms Disser.Chapter3.DSLReliability.boundary4_rare_syntax_parse_failure

-- Алгоритмы обучения и работы LLM
#print axioms Disser.Chapter3.LLMAlgorithms.bpeApplyOnce_length_le
#print axioms Disser.Chapter3.LLMAlgorithms.bpeEncode_length_le
#print axioms Disser.Chapter3.LLMAlgorithms.bpe_roundtrip_fresh
#print axioms Disser.Chapter3.LLMAlgorithms.causal_attention_no_future_leak
#print axioms Disser.Chapter3.LLMAlgorithms.kvCache_exact_equivalence
#print axioms Disser.Chapter3.LLMAlgorithms.scoreToWeight_pos
#print axioms Disser.Chapter3.LLMAlgorithms.scoreToWeight_mono
#print axioms Disser.Chapter3.LLMAlgorithms.argmaxIdx_maximizes
#print axioms Disser.Chapter3.LLMAlgorithms.topKFilter_length_le
#print axioms Disser.Chapter3.LLMAlgorithms.constrainedArgmax_sound
#print axioms Disser.Chapter3.LLMAlgorithms.autoregressiveGenerate_length_bound
#print axioms Disser.Chapter3.LLMAlgorithms.ntpPairs_length
#print axioms Disser.Chapter3.LLMAlgorithms.grad_accumulation_equiv
#print axioms Disser.Chapter3.LLMAlgorithms.backprop_chain_rule_exact
#print axioms Disser.Chapter3.LLMAlgorithms.gdStepHalf_monotone
#print axioms Disser.Chapter3.LLMAlgorithms.sft_prompt_loss_invariant
#print axioms Disser.Chapter3.LLMAlgorithms.lora_zero_init_preserves_base
#print axioms Disser.Chapter3.LLMAlgorithms.lora_param_compression
#print axioms Disser.Chapter3.LLMAlgorithms.dpoMargin_monotone_chosen
#print axioms Disser.Chapter3.LLMAlgorithms.dpoMargin_antitone_rejected
#print axioms Disser.Chapter3.LLMAlgorithms.grpo_advantages_zero_sum
#print axioms Disser.Chapter3.LLMAlgorithms.rlvr_dsl_reward_sound
