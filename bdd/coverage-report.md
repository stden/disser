# Карта BDD-покрытия диссертации

Каждая запись связывает исходное выражение или контракт со сценариями.
Конечные примеры не заменяют математическое доказательство; документальный контракт не воспроизводит внешнее исследование.

Состав: algorithm: 3, contract: 38, dynamic_contract: 11, graphic_contract: 27, graphic_math: 33, math: 656, source: 85

| Источник | Вид | Выражение | Сценарии | Проверка |
|---|---|---|---|---|
| generated/citations.typ:1 | source | generated/citations.typ | @document_source_contracts, @document_sources | source_contract |
| generated/education-values.json:1 | source | generated/education-values.json | @document_source_contracts, @document_sources | source_contract |
| generated/education.typ:1 | source | generated/education.typ | @document_source_contracts, @document_sources | source_contract |
| generated/loyalty-parameters.typ:1 | source | generated/loyalty-parameters.typ | @document_source_contracts, @document_sources | source_contract |
| generated/loyalty-updated.typ:1 | source | generated/loyalty-updated.typ | @document_source_contracts, @document_sources | source_contract |
| generated/loyalty-values.json:1 | source | generated/loyalty-values.json | @document_source_contracts, @document_sources | source_contract |
| generated/loyalty.typ:1 | source | generated/loyalty.typ | @document_source_contracts, @document_sources | source_contract |
| generated/metric-values.json:1 | source | generated/metric-values.json | @document_source_contracts, @document_sources | source_contract |
| generated/metrics.json:1 | source | generated/metrics.json | @document_source_contracts, @document_sources | source_contract |
| generated/metrics.typ:1 | source | generated/metrics.typ | @document_source_contracts, @document_sources | source_contract |
| generated/metrics.typ:14 | math | times 10^#exponent | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| generated/metrics.typ:14 | dynamic_contract | times 10^#exponent | @document_dynamic_contracts, @empirical_mcnemar | saved_data |
| generated/passport/goal-tasks.typ:1 | source | generated/passport/goal-tasks.typ | @document_source_contracts, @document_sources | source_contract |
| generated/passport/novelty.typ:1 | source | generated/passport/novelty.typ | @document_source_contracts, @document_sources | source_contract |
| generated/passport/novelty.typ:4 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_version_snapshots | reference_model |
| generated/passport/novelty.typ:4 | math | Phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| generated/passport/novelty.typ:4 | math | Psi | @formal_version_snapshots | reference_model |
| generated/passport/positions.typ:1 | source | generated/passport/positions.typ | @document_source_contracts, @document_sources | source_contract |
| generated/passport/positions.typ:4 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_version_snapshots | reference_model |
| generated/taxonomy.typ:1 | source | generated/taxonomy.typ | @document_source_contracts, @document_sources | source_contract |
| tools/thesis_dsl/illustrations.py:1 | source | tools/thesis_dsl/illustrations.py | @document_source_contracts, @document_sources | source_contract |
| tools/thesis_dsl/illustrations_data.py:1 | source | tools/thesis_dsl/illustrations_data.py | @document_source_contracts, @document_sources | source_contract |
| typst/autoref/conclusion.typ:1 | source | typst/autoref/conclusion.typ | @document_source_contracts, @document_sources | source_contract |
| typst/autoref/conclusion.typ:10 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:1 | source | typst/autoref/content.typ | @document_source_contracts, @document_sources | source_contract |
| typst/autoref/content.typ:36 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_version_snapshots | reference_model |
| typst/autoref/content.typ:36 | math | L_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:36 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:36 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:36 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:36 | math | Phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:36 | math | Psi | @formal_version_snapshots | reference_model |
| typst/autoref/content.typ:42 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_version_snapshots | reference_model |
| typst/autoref/content.typ:45 | math | O(m + 1) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:45 | math | O(\|italic("Art")\| dot (m + 1)) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:45 | math | m | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:45 | math | italic("Art") | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:54 | math | D_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/autoref/content.typ:54 | math | O(\|U\| + \|D_eta\|) | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/autoref/content.typ:65 | math | "Generate"(italic("spec"),italic("context")) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:69 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:69 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:69 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:78 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:78 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/autoref/content.typ:80 | math | h = | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/autoref/cover.typ:1 | source | typst/autoref/cover.typ | @document_source_contracts, @document_sources | source_contract |
| typst/autoref/general.typ:1 | source | typst/autoref/general.typ | @document_source_contracts, @document_sources | source_contract |
| typst/autoref/publications.typ:1 | source | typst/autoref/publications.typ | @document_source_contracts, @document_sources | source_contract |
| typst/autoref.typ:1 | source | typst/autoref.typ | @document_source_contracts, @document_sources | source_contract |
| typst/disser.typ:1 | source | typst/disser.typ | @document_source_contracts, @document_sources | source_contract |
| typst/metadata.typ:1 | source | typst/metadata.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/abbreviations.typ:1 | source | typst/parts/abbreviations.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/appendix-a.typ:1 | source | typst/parts/appendix-a.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/bibliography.typ:1 | source | typst/parts/bibliography.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/conclusion.typ:1 | source | typst/parts/conclusion.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/conclusion.typ:10 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_version_snapshots | reference_model |
| typst/parts/conclusion.typ:12 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/approbation.typ:1 | source | typst/parts/intro/approbation.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/contribution.typ:1 | source | typst/parts/intro/contribution.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/contribution.typ:2 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/development.typ:1 | source | typst/parts/intro/development.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | source | typst/parts/intro/goal-tasks.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/methods.typ:1 | source | typst/parts/intro/methods.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/methods.typ:5 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/novelty.typ:1 | source | typst/parts/intro/novelty.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/object-subject.typ:1 | source | typst/parts/intro/object-subject.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/object-subject.typ:5 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/positions.typ:1 | source | typst/parts/intro/positions.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/problem.typ:1 | source | typst/parts/intro/problem.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/relevance.typ:1 | source | typst/parts/intro/relevance.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/reliability.typ:1 | source | typst/parts/intro/reliability.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/significance.typ:1 | source | typst/parts/intro/significance.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/intro/significance.typ:3 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/significance.typ:3 | math | Phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/intro/significance.typ:3 | math | Psi | @formal_version_snapshots | reference_model |
| typst/parts/introduction.typ:1 | source | typst/parts/introduction.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/01-conditions.typ:1 | source | typst/parts/section1/01-conditions.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/02-history-languages.typ:1 | source | typst/parts/section1/02-history-languages.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/03-improvement-approaches.typ:1 | source | typst/parts/section1/03-improvement-approaches.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/04-productivity.typ:1 | source | typst/parts/section1/04-productivity.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/05-dsl-approach.typ:1 | source | typst/parts/section1/05-dsl-approach.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/05-dsl-approach.typ:41 | math | "ПОЯ" = chevron.l "АС", "КС", "Сем", "Огр" chevron.r, | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/05-dsl-approach.typ:43 | math | "Сем": P_"ПОЯ" -> P_"цел" | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/05-dsl-approach.typ:49 | math | chevron.l | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/05-dsl-approach.typ:49 | math | chevron.r | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/06-abstraction-levels.typ:1 | source | typst/parts/section1/06-abstraction-levels.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/07-llm-programming.typ:1 | source | typst/parts/section1/07-llm-programming.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/07-llm-programming.typ:10 | math | k | @document_source_contracts | source_contract |
| typst/parts/section1/08-agents-skills.typ:1 | source | typst/parts/section1/08-agents-skills.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/09-spec-driven.typ:1 | source | typst/parts/section1/09-spec-driven.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/09-spec-driven.typ:22 | math | chevron.l | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/09-spec-driven.typ:22 | math | chevron.r | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/09-spec-driven.typ:22 | math | chevron.l | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/09-spec-driven.typ:22 | math | chevron.r | @document_dsl_definition, @empirical_parser_rejects | source_contract |
| typst/parts/section1/10-ai-dlc.typ:1 | source | typst/parts/section1/10-ai-dlc.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/10-ai-dlc.typ:81 | math | "ARS" = 100 dot (0","20 dot "IAE" + 0","30 dot "CSU" + 0","25 dot "VE" + 0","15 dot R + 0","10 dot "UA"), | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | R | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | [0, 20] | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | (20, 40] | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | (40, 60] | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | (60, 80] | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/10-ai-dlc.typ:82 | math | (80, 100] | @empirical_ars, @empirical_ars_domain | reference_model |
| typst/parts/section1/11-approaches-skills.typ:1 | source | typst/parts/section1/11-approaches-skills.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/11-education.typ:1 | source | typst/parts/section1/11-education.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/11-education.typ:12 | math | italic("Amb")_B(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section1/11-education.typ:18 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section1/12-language-oriented.typ:1 | source | typst/parts/section1/12-language-oriented.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/13-method-support.typ:1 | source | typst/parts/section1/13-method-support.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/13a-radical-paradigms.typ:1 | source | typst/parts/section1/13a-radical-paradigms.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/14-decomposition.typ:1 | source | typst/parts/section1/14-decomposition.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1/15-conclusion.typ:1 | source | typst/parts/section1/15-conclusion.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section1.typ:1 | source | typst/parts/section1.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/01-requirements.typ:1 | source | typst/parts/section2/01-requirements.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/02-knowledge-model.typ:1 | source | typst/parts/section2/02-knowledge-model.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/02-knowledge-model.typ:4 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r, | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:7 | math | L_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:7 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:7 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:7 | math | Phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:7 | math | Psi | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:11 | math | L_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:11 | math | G_D = (C, R, A) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:11 | math | C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:11 | math | R | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:11 | math | A | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:13 | math | A subset.eq italic("Name") times C times T_A | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:13 | math | T_A | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:15 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:15 | math | P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:15 | math | K | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:15 | math | L_P = P union K | @formal_model_partition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:15 | math | P inter K = emptyset | @formal_model_overlap | reference_model |
| typst/parts/section2/02-knowledge-model.typ:16 | math | P = {p_i = chevron.l italic("goal")_i, italic("context")_i, italic("actors")_i, italic("constraints")_i chevron.r}, | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:19 | math | Phi_D: L_P -> 2^C | @formal_model_relation_types | reference_model |
| typst/parts/section2/02-knowledge-model.typ:22 | math | k = chevron.l p, I_k, O_k, italic("pre")_k, A_k, italic("post")_k, italic("stop")_k chevron.r, | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | p in P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | I_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | O_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | italic("pre")_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | A_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | italic("post")_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | italic("stop")_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:26 | math | N_k | @formal_skill_postcondition, @formal_skill_types, @formal_skill_budget | reference_model |
| typst/parts/section2/02-knowledge-model.typ:28 | math | Phi_D(k) = Phi_D(p) | @formal_skill_concept_inheritance, @formal_skill_concept_scenario_required | reference_model |
| typst/parts/section2/02-knowledge-model.typ:28 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:28 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:28 | math | Phi_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:28 | math | Psi | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | italic("Meta") = chevron.l N, E, T chevron.r | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | E | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | T | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | italic("Rule")(T,o,q_1,q_0) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | o in {>, >=} | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:30 | math | N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Phi = (Phi_D, Phi_P, Phi_S) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Phi_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Phi_P: L_S -> 2^(L_P) | @formal_model_relation_types | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Phi_S: italic("Art") -> L_S | @formal_model_artifact_function | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | italic("Art") | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Phi_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Psi | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Psi_(italic("layer"))(t) | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/02-knowledge-model.typ:32 | math | Psi_(italic("trace"))(italic("elem")) | @formal_version_snapshots | reference_model |
| typst/parts/section2/02-knowledge-model.typ:38 | math | M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r | @formal_model_partition | reference_model |
| typst/parts/section2/03-lifecycle.typ:1 | source | typst/parts/section2/03-lifecycle.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/03-lifecycle.typ:3 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:7 | math | L_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:9 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:9 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:9 | math | Phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:13 | math | Psi | @formal_version_snapshots | reference_model |
| typst/parts/section2/03-lifecycle.typ:19 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:22 | math | L_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/03-lifecycle.typ:22 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/04-transformations.typ:1 | source | typst/parts/section2/04-transformations.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/04-transformations.typ:3 | math | cal(T) = {T_(D -> P), T_(P -> S), T_(S -> C)} | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:3 | math | chevron.l italic("pre"), italic("op"), italic("post") chevron.r | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:3 | math | italic("pre") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:3 | math | italic("op") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:3 | math | italic("post") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:9 | math | T_(D -> P) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:9 | math | T_(P -> S) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:9 | math | T_(S -> C) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:12 | math | T_(D -> P) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:12 | math | G_D | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:13 | math | italic("op")(c) = cases( "создать сценарий наблюдения за сущностью," quad & c in italic("Entity"), "создать сценарий управления согласно политике," quad & c in italic("Policy"), "дополнить существующий сценарий обработкой события," quad & c in italic("Event") ) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:20 | math | c | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:22 | math | T_(P -> S) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:22 | math | p_i in P | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:22 | math | Phi_P | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:22 | math | T | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:22 | math | italic("Meta") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:24 | math | T_(S -> C) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:24 | math | Phi_S | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:26 | math | phi in cal(L) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:27 | math | forall c in C: italic("depends")(c) => exists p in P: c in Phi_D (p), | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:30 | math | Phi_D (p) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:31 | math | italic("depends")(c) <=> (exists d in C: R(d,c) or R(c,d)) or (exists z in L_P: Phi_D(z,c)). | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:36 | math | P | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:36 | math | Phi_D(k) = Phi_D(p) | @formal_skill_concept_inheritance, @formal_skill_concept_scenario_required | reference_model |
| typst/parts/section2/04-transformations.typ:36 | math | z in L_P | @formal_derived_coverage, @formal_skill_concept_scenario_required | reference_model |
| typst/parts/section2/04-transformations.typ:36 | math | frak(M)_t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/04-transformations.typ:36 | math | T_(D -> P) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:38 | math | italic("Log") = {chevron.l italic("elem"), phi, italic("status"), italic("comment") chevron.r} | @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | X | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | Y | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | B subset.eq X | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | sigma | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | H | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:42 | math | f: X -> Y | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:43 | math | cal(F)(sigma,H) = { f in Y^X : f ⊨ sigma and f ⊨ and.big H }. | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:46 | math | B | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:46 | math | H | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:47 | math | italic("Amb")_B(sigma,H) <=> exists f,g in cal(F)(sigma,H): exists x in B: f(x) != g(x). | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | x | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | cal(F)(sigma,H) = emptyset | @formal_amb_incompatible | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | B | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | cal(F)(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | italic("Amb")_B(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | B | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:51 | math | sigma | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:56 | math | O_(italic("prelim")) = chevron.l C_(italic("prelim")), R_(italic("prelim")), A_(italic("prelim")) chevron.r, | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:63 | math | "Done"(c,e) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:63 | math | "Ask"(q,w) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:63 | math | "Reject"(r) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:63 | math | "Unknown"(r) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:64 | math | "Generate"(sigma,chi) = "Done"(c,e) => italic("pre")(sigma,chi) and italic("post")(c,sigma,chi), | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:68 | math | sigma | @formal_amb_witness, @formal_amb_incompatible, @methods_partial_ambiguity | reference_model |
| typst/parts/section2/04-transformations.typ:68 | math | chi | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:68 | math | c | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:68 | math | e | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:70 | math | italic("Tr")_R: C_(italic("DSL")) -> italic("Req") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:70 | math | C_(italic("DSL")) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:70 | math | italic("Req") | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:70 | math | italic("Log")_(italic("cons")) = {chevron.l italic("elem"), italic("issue"), italic("severity"), italic("suggestion") chevron.r} | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/04-transformations.typ:74 | math | T_(S -> C) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | source | typst/parts/section2/05-formal-properties.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/05-formal-properties.typ:4 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:4 | math | M | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:8 | math | t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:9 | math | frak(M)_t = chevron.l U; C, L_P, P, K, N, italic("Art"); R, E, Phi_D, Phi_P, Phi_S chevron.r, | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | U = C union L_P union N union italic("Art") | @formal_model_partition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | italic("Art") | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | R subset.eq C times C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | E subset.eq N times N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | Phi_D subset.eq L_P times C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | Phi_P subset.eq N times L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | Phi_S subset.eq italic("Art") times N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | Phi_D: L_P -> 2^C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | Phi_D = {(p, c) : c in Phi_D (p)} | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | n = \|U\| >= 1 | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | m | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:12 | math | frak(M)_t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | K | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | L_P | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | L_P = P union K | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | P inter K = emptyset | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | frak(M)_t^+ | @formal_model_partition, @formal_skill_concept_inheritance | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | italic("Entity") | @formal_transform_domain_process, @formal_model_partition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | italic("Event") | @formal_transform_event_target, @formal_model_partition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | italic("Policy") | @formal_transform_domain_process, @formal_model_partition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | italic("Supports") subset.eq K times P | @formal_skill_scenario_link, @formal_skill_concept_inheritance | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | A | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | cal(L)^+ | @formal_model_partition, @formal_skill_concept_inheritance | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | T_(D -> P) | @formal_transform_domain_process, @formal_transform_process_structure, @formal_transform_structure_code, @formal_fo_coverage_false, @formal_log_exact | reference_model |
| typst/parts/section2/05-formal-properties.typ:14 | math | forall k in K, p in P, c in C: italic("Supports")(k, p) => (Phi_D(k, c) <=> Phi_D(p, c)) | @formal_skill_concept_inheritance, @formal_skill_concept_scenario_required | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | Phi_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | N -> 2^(L_P) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | L_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | Phi_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | italic("Art") | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | italic("Art") -> N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | italic("depends") | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | R | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | Phi_D | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | A | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:16 | math | C | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:18 | math | cal(L) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:18 | math | "qr"(phi) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:18 | math | phi | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:18 | math | O(n + m) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:22 | math | phi in cal(L) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:22 | math | n >= 1 | @formal_model_partition, @formal_fo_quantifier_bound | reference_model |
| typst/parts/section2/05-formal-properties.typ:22 | math | frak(M)_t ⊨ phi | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:22 | math | O(\|phi\| dot n^("qr"(phi))) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:22 | math | O(n + m + \|phi\| dot n^("qr"(phi))) | @formal_model_partition, @formal_fo_quantifier_bound | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | phi | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | O(1) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | exists x space psi | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | forall x space psi | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | psi | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | n | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | x | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | q | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | n^q | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | O(\|phi\|) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:24 | math | square | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | forall c in C: italic("depends")(c) => exists p in P: c in Phi_D (p) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | R | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | Phi_D | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | Phi_D | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | P | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:26 | math | O(\|C\| + \|R\| + \|Phi_D\|) | @formal_fo_quantifier_bound, @formal_fo_forall_exists, @formal_fo_exists_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:30 | math | phi = forall overline(x) (alpha(overline(x)) => beta(overline(x))) | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:30 | math | overline(x) = (x_1,dots,x_k) | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:30 | math | overline(a) in U^k | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:30 | math | phi | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:30 | math | italic("Viol")(phi) = {overline(a) in U^k : frak(M)_t ⊨ alpha(overline(a)) and not beta(overline(a))} | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | overline(a) in U^k | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | alpha | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | beta | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | alpha(overline(a)) | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | beta(overline(a)) | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | italic("Viol")(phi) | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:32 | math | square | @formal_log_exact, @formal_log_false_antecedent | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | italic("Tr") = Phi_S compose Phi_P compose Phi_D subset.eq italic("Art") times C | @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | (a, c) in italic("Tr") <=> (c, a) in italic("Tr")^(-1) = Phi_D^(-1) compose Phi_P^(-1) compose Phi_S^(-1) | @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | O(m + 1) | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | italic("Tr") | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | O(\|italic("Art")\| dot (m + 1)) | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | L_P | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | N | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | Phi_S | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | a in italic("Art") | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | c in C | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:38 | math | (a, c) in italic("Tr") | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | (X compose Y)^(-1) = Y^(-1) compose X^(-1) | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | Phi_S | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | Phi_P | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | Phi_D | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | O(m + 1) | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | O(\|italic("Art")\| dot (m + 1)) | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | k | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | k | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | m = 2k + 1 | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | \|italic("Tr")\| = k^2 | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | a | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | s | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | (a, s) in Phi_S | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | p | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | (s, p) in Phi_P | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | c | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | (p, c) in Phi_D | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | (a, c) in italic("Tr") | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:40 | math | square | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:42 | math | c in C | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:42 | math | (a, c) in italic("Tr") | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:42 | math | frak(M)_t | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | D subset.eq U times U | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | R | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | E | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | Phi_D | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | Phi_P | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | Phi_S | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | delta subset.eq U | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | t + 1 | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | U = U_t union U_(t+1) | @formal_reach_empty, @formal_dependency_symmetry | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | D = D_t union D_(t+1) | @formal_reach_empty, @formal_dependency_symmetry | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | F(X) = delta union {y : exists x in X, (x, y) in D} | @formal_reach_cycle | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | (2^U, subset.eq) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | italic("Aff") = "lfp"(F) | @formal_reach_cycle | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | X_0 = delta | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | X_(k+1) = F(X_k) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | n | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | delta | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | D | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:46 | math | O(n + m) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | F | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | X subset.eq Y | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | F(X) subset.eq F(Y) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | 2^U | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | X_k | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | X_0 = delta subset.eq F(X_0) | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | U | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | n | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | X_k | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | delta | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | X_k | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | delta | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | k | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:48 | math | square | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:50 | math | D | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:52 | math | Phi_("hard") subset cal(L) | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:52 | math | frak(M)_t -> frak(M)_(t+1) | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:52 | math | frak(M)_(t+1) ⊨ and.big Phi_("hard") | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:52 | math | frak(M)_0 | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:52 | math | Phi_("hard") | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:54 | math | frak(M)_0 | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:54 | math | and.big Phi_("hard") | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:54 | math | square | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | X | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | Y | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | B subset.eq X | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | sigma | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | H | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | f: X -> Y | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | cal(F)(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:69 | math | italic("Amb")_B(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | \|Y\|^\|X\| | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | sigma | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | H | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | cal(F)(sigma,H) | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | B | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:71 | math | square | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:73 | math | frak(M)_t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | D | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | eta | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | D_eta subset.eq D | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | (u,v) | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | u | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | v | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:75 | math | eta | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:77 | math | eta | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:78 | math | D_eta = D_(eta,p) union D_(eta,s), quad D_(eta,p) inter D_(eta,s) = emptyset. | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:84 | math | delta_p | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:84 | math | delta_s | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:84 | math | delta = delta_p union delta_s | @formal_typed_semantic_root | reference_model |
| typst/parts/section2/05-formal-properties.typ:84 | math | delta_p inter delta_s = emptyset | @formal_typed_root_partition | reference_model |
| typst/parts/section2/05-formal-properties.typ:84 | math | italic("Reach")_D(X) | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:85 | math | italic("Aff")_eta = italic("Reach")_(D_eta)(delta), | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:88 | math | S_eta = italic("Reach")_(D_eta)(delta_s union { v : exists u in italic("Aff")_eta, (u,v) in D_(eta,s) }), quad P_eta = italic("Aff")_eta without S_eta. | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:93 | math | S_eta | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:93 | math | P_eta | @formal_amb_witness, @formal_amb_incompatible, @formal_amb_boundary_only | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | D_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | italic("Aff")_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | S_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | P_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | O(\|U\| + \|D_eta\|) | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | S_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | delta_s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:95 | math | delta_p | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | (u,l) | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | u in U | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | l in {p,s} | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | delta_p | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | p | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | delta_s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | (u,s) | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | delta_s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | italic("Aff")_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | s | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | S_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | S_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | P_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | 2\|U\| | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | 2\|D_eta\| | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:97 | math | square | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:99 | math | D_eta | @formal_typed_priority, @formal_typed_semantic_root, @formal_exhaustive_small_domains | reference_model |
| typst/parts/section2/05-formal-properties.typ:101 | math | v | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:101 | math | g_v | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:101 | math | g_v | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:103 | math | g_v | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:103 | math | square | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:109 | math | cal(A L C) | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:109 | math | S = {0,dots,A_("max")} | @methods_amount_domain | reference_model |
| typst/parts/section2/05-formal-properties.typ:109 | math | cal(A L C) | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:109 | math | italic("FO")^2 | @formal_fo_quantifier_bound | reference_model |
| typst/parts/section2/05-formal-properties.typ:113 | math | M | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:120 | math | M | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:121 | math | L_D | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:121 | math | L_P | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/05-formal-properties.typ:121 | math | L_S | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:123 | math | Psi_("trace") | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:126 | math | Psi_("layer")(t) | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:128 | math | M | @formal_regeneration_dag, @formal_regeneration_cycle, @formal_regeneration_totality | reference_model |
| typst/parts/section2/05-formal-properties.typ:131 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/06-summary.typ:1 | source | typst/parts/section2/06-summary.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2/06-summary.typ:2 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2/06-summary.typ:2 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section2.typ:1 | source | typst/parts/section2.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section2.typ:3 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/01-co-design.typ:1 | source | typst/parts/section3/01-co-design.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/01-co-design.typ:8 | math | L_D | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:10 | math | L_P | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:12 | math | L_S | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:12 | math | Phi_P | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:16 | math | Phi | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | G_D = (C,R,A) | @methods_loyalty_graph | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | C = {c,a,e,pi} | @methods_loyalty_graph | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | c | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | a | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | e | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | pi | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | R = {(e,c),(c,a),(e,pi),(pi,a)} | @methods_loyalty_graph | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | A | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | s | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | q_0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:31 | math | q_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:33 | math | S = {0,dots,A_("max")} | @methods_amount_domain | reference_model |
| typst/parts/section3/01-co-design.typ:33 | math | 1 <= T < A_("max") | @methods_grammar | reference_model |
| typst/parts/section3/01-co-design.typ:33 | math | Q = #base-rule.denominator | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:33 | math | 0 <= q_0 < q_1 <= Q | @methods_small_policies | reference_model |
| typst/parts/section3/01-co-design.typ:33 | math | X = Y = S | @methods_typed_relation | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | cal(L) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | italic("Acc")(s,b) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | F_i(s,b) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | b = floor(s q_i / Q) | @methods_small_policies | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | i in {0,1} | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:35 | math | H = {phi_1,phi_2,phi_3,phi_4} subset.eq cal(L) | @methods_invariants_full_domain | reference_model |
| typst/parts/section3/01-co-design.typ:36 | math | phi_1: forall s in S: exists b in S: italic("Acc")(s,b), | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:39 | math | phi_2: forall s,b,b' in S: (italic("Acc")(s,b) and italic("Acc")(s,b')) => b = b', | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:43 | math | phi_3: forall s,b in S: italic("Acc")(s,b) => 0 <= b <= s, | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:46 | math | phi_4: forall s_1,s_2,b_1,b_2 in S: (s_1 <= s_2 and italic("Acc")(s_1,b_1) and italic("Acc")(s_2,b_2)) => b_1 <= b_2. | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:53 | math | L_P | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:54 | math | p_a = chevron.l "начисление", "подтверждённая покупка", {"клиент", "исполнитель"}, H chevron.r, | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:58 | math | p_m = chevron.l "изменение политики", "принятая версия", {"эксперт", "программист"}, H_m chevron.r. | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:62 | math | p_a | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:62 | math | b | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:62 | math | Phi_D(p_a) = C | @methods_loyalty_graph | reference_model |
| typst/parts/section3/01-co-design.typ:62 | math | H_m | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | sigma_0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | s < T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | s > T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | f_(italic("strict")) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | floor(s q_1 / Q) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | s > T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | floor(s q_0 / Q) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | f_(italic("incl")) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | s >= T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | sigma_0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | H | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | T = #base-rule.threshold | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | q_0 = #base-rule.base_rate | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | q_1 = #base-rule.high_rate | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | s = T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | italic("Amb")_B(sigma_0,H) | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | B = {T-1,T,T+1} | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | q_0 < q_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:64 | math | T > 0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:66 | math | sigma_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:67 | math | forall s,b in S: italic("Acc")(s,b) <=> (s > T and F_1(s,b)) or (s <= T and F_0(s,b)). | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:71 | math | s | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:71 | math | b | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:71 | math | X | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:73 | math | L_S | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:73 | math | "Rule"(T,o,q_1,q_0) | @methods_grammar | reference_model |
| typst/parts/section3/01-co-design.typ:73 | math | o | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:84 | math | T,q_1,q_0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:88 | math | sigma_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:94 | math | L_D | @document_source_contracts, @formal_amb_boundary_only | source_contract |
| typst/parts/section3/01-co-design.typ:94 | math | L_P | @document_source_contracts, @formal_amb_boundary_only | source_contract |
| typst/parts/section3/01-co-design.typ:94 | math | L_S | @document_source_contracts, @formal_amb_boundary_only | source_contract |
| typst/parts/section3/01-co-design.typ:94 | math | italic("Amb")_B | @document_source_contracts, @formal_amb_boundary_only | source_contract |
| typst/parts/section3/01-co-design.typ:96 | math | Phi | @document_source_contracts, @formal_amb_boundary_only | source_contract |
| typst/parts/section3/01-co-design.typ:75 | algorithm | ```text правило = "начислять", "если", "сумма", знак, целое, "ставка", целое, "иначе", целое, ";" ; знак = ">" \| ">=" ; целое = цифра, { цифра } ; цифра = "0" \| "1" \| "2" \| "3" \| "4" \| "5" \| "6" \| "7" \| "8" \| "9" ; ``` | @methods_grammar, @methods_sigma1 | reference_model |
| typst/parts/section3/01-co-design.typ:33 | dynamic_contract | Q = #base-rule.denominator | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/01-co-design.typ:64 | dynamic_contract | T = #base-rule.threshold | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/01-co-design.typ:64 | dynamic_contract | q_0 = #base-rule.base_rate | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/01-co-design.typ:64 | dynamic_contract | q_1 = #base-rule.high_rate | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/02-llm-integration.typ:1 | source | typst/parts/section3/02-llm-integration.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/02-llm-integration.typ:26 | math | "Generate"(italic("spec"),italic("context")) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:26 | math | sigma | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:26 | math | chi | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:26 | math | X,Y,B | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:26 | math | N | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:28 | math | "Done"(c,e) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:28 | math | "Ask"(q,w) | @methods_partial_ambiguity | reference_model |
| typst/parts/section3/02-llm-integration.typ:28 | math | "Reject"(r) | @methods_empty_interpretations | reference_model |
| typst/parts/section3/02-llm-integration.typ:28 | math | "Unknown"(r) | @methods_attempt_budget | reference_model |
| typst/parts/section3/02-llm-integration.typ:28 | math | "Done" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:29 | math | "Done"(c,e) => italic("pre")(sigma,chi) and italic("post")(c,sigma,chi), | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | N | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Validate" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Freeze" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Propose" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Propose" | @methods_done, @methods_generation_timeout | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Unknown" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Validate" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "SnapshotCurrent"(chi) | @methods_snapshot, @methods_done | reference_model |
| typst/parts/section3/02-llm-integration.typ:74 | math | "Validate" | @methods_done, @methods_invalid_launch | reference_model |
| typst/parts/section3/02-llm-integration.typ:76 | math | "Inspect" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:76 | math | cal(F)(sigma,H) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:76 | math | italic("Amb")_B(sigma,H) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:76 | math | italic("Amb")_X | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:76 | math | B | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | S = {0,dots,A_max} | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | A_max >= 12001 | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | \|S\|^\|S\| | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | sigma_0 | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | z = b(T) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | 1 <= T < A_max | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | 0 <= q_0 < q_1 <= Q | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:78 | math | H | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:79 | math | max(0, floor((T-1) q_0 / Q)) <= z <= min(T, floor((T+1) q_1 / Q)). | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | 1 <= T < A_max | @methods_boundary_interval, @methods_amount_domain | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | 0 <= q_0 < q_1 <= Q | @methods_boundary_interval, @methods_invariants | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | floor(T q_0 / Q) | @methods_boundary_interval, @methods_sigma1 | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | floor(T q_1 / Q) | @methods_boundary_interval, @methods_sigma1 | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | b(T) | @methods_boundary_interval, @methods_partial_ambiguity | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | italic("Amb")_({T}) | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:83 | math | "Unknown" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:85 | math | "Validate" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:85 | math | s in X | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:85 | math | sigma_1 | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:85 | math | sigma | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:85 | math | "Ask" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:87 | math | sigma_0 | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:87 | math | sigma_1 | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:91 | math | N | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:91 | math | "Done" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/02-llm-integration.typ:35 | algorithm | ```text Generate(spec, context): if not LaunchPrecondition(spec, context): return Reject("launch precondition") deadline := monotonic() + context.time_budget state := Inspect(spec, context, deadline) if budget_expired(deadline): return Unknown("budget") if state.kind == unknown: return Unknown(state.reason) if state.kind == conflict: return Reject(state.reason) if state.kind == missing: return Ask(state.question, state.evidence) if state.kind == ambiguous: return Ask(state.question, state.witness) history := () for attempt in 1..context.N: if budget_expired(deadline): return Unknown("budget") code := Propose(spec, context, history, deadline) if budget_expired(deadline): return Unknown("budget") if code.timeout: return Unknown("generation") if code.failed: return Unknown(code.reason) result := Validate(code, spec, context, deadline) if budget_expired(deadline): return Unknown("budget") if result.kind == unknown: return Unknown(result.reason) if result.kind == semantic_gap: return Ask(result.question, result.evidence) if result.kind == pass: if not SnapshotCurrent(context): return Unknown("stale snapshot") return Done(code, result.record) history := history + (Freeze(code, result.reason, result.evidence),) return Unknown("attempt budget") ``` | @methods_done, @methods_deadline, @methods_invalid_launch, @methods_generation_timeout, @methods_snapshot | reference_model |
| typst/parts/section3/03-verification.typ:1 | source | typst/parts/section3/03-verification.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/03-verification.typ:9 | math | sigma_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:9 | math | T = #base-rule.threshold | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:9 | math | q_0 = #base-rule.base_rate | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:9 | math | q_1 = #base-rule.high_rate | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:17 | math | s = T | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:17 | math | sigma_0 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:17 | math | sigma_1 | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:17 | math | >= | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/03-verification.typ:9 | dynamic_contract | T = #base-rule.threshold | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/03-verification.typ:9 | dynamic_contract | q_0 = #base-rule.base_rate | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/03-verification.typ:9 | dynamic_contract | q_1 = #base-rule.high_rate | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/04-automation.typ:1 | source | typst/parts/section3/04-automation.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/04-automation.typ:7 | math | Phi_S | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | T = #base-rule.threshold | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | T = #updated-rule.threshold | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | delta_p | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | D_eta | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | A_("max") >= #(updated-rule.threshold + 1) | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | > | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | >= | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | math | delta_s | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | p_m | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | k | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | I_k | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | eta | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | O_k | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | A_k | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | "Ask" | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:21 | math | "Unknown" | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/04-automation.typ:13 | dynamic_contract | T = #base-rule.threshold | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/04-automation.typ:13 | dynamic_contract | T = #updated-rule.threshold | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/04-automation.typ:13 | dynamic_contract | A_("max") >= #(updated-rule.threshold + 1) | @document_dynamic_contracts, @methods_boundary | existing_implementation |
| typst/parts/section3/05-guarded-process.typ:1 | source | typst/parts/section3/05-guarded-process.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/05-guarded-process.typ:19 | math | "Ask" | @methods_protected_checks, @formal_invariant_protected_checker | reference_model |
| typst/parts/section3/05-guarded-process.typ:21 | math | eta | @methods_protected_checks, @formal_invariant_protected_checker | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:1 | source | typst/parts/section3/06-dsl-reliability-lean.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3/06-dsl-reliability-lean.typ:8 | math | chevron.l "АС", "КС", "Сем", "Огр" chevron.r | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:8 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:8 | math | "Generate" | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:16 | math | 0 <= q_0 < q_1 <= Q | @methods_small_policies | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:16 | math | T >= 1 | @methods_invariants, @methods_amount_domain, @methods_boundary | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:16 | math | phi_4 | @methods_invariants, @methods_amount_domain, @methods_boundary | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:16 | math | phi_3 | @methods_invariants, @methods_amount_domain, @methods_boundary | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:18 | math | >= | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:18 | math | frak(M)_t ⊨ and.big Phi_("hard") | @formal_trace_composition, @formal_invariant_acceptance | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:22 | math | "Inspect" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:22 | math | "Generate" | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:22 | math | italic("Amb")_B(sigma, H) | @methods_partial_ambiguity, @formal_amb_witness | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:22 | math | "Ask"(q, w) | @methods_partial_ambiguity, @formal_amb_witness | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:22 | math | "Done" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:24 | math | italic("Tr") = Phi_S compose Phi_P compose Phi_D | @formal_trace_composition, @formal_invariant_acceptance | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:41 | math | italic("Amb")_B | @methods_partial_ambiguity, @formal_amb_witness | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:41 | math | "Ask" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:53 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:55 | math | > | @methods_regeneration, @methods_snapshot, @formal_typed_priority, @methods_small_policies | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:55 | math | >= | @methods_invariants_exhaustive, @methods_boundary, @methods_partial_ambiguity, @methods_sigma1 | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:59 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:59 | math | frak(M)_t^+ | @formal_model_partition, @formal_skill_concept_inheritance | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:59 | math | cal(L) | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:59 | math | "Generate" | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | frak(M)_t | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | n >= 1 | @formal_model_partition, @formal_fo_quantifier_bound | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | O(m) | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | m = 0 | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | "Propose" | @methods_done, @methods_deadline, @methods_empty_interpretations, @methods_missing_condition | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | "Generate" | @formal_model_partition, @formal_invariant_acceptance, @methods_grammar | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | 0 <= q_0 < q_1 <= Q | @methods_small_policies | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | phi_3 | @methods_invariants, @methods_amount_domain, @methods_boundary | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:92 | math | phi_4 | @methods_invariants, @methods_amount_domain, @methods_boundary | reference_model |
| typst/parts/section3/06-dsl-reliability-lean.typ:63 | algorithm | ```lean structure SemanticKernel (AST In Out : Type) where valid : AST -> Prop interp : {a : AST // valid a} -> In -> Out kernelInv : In -> Out -> Prop kernel_sound : forall (a : {a : AST // valid a}) (x : In), kernelInv x (interp a x) theorem mechanism1_kernel_invariant_for_any_llm {Prompt AST In Out : Type} (K : SemanticKernel AST In Out) (checkOgr : AST -> Bool) (hCheck : forall a, checkOgr a = true <-> K.valid a) (gen : Prompt -> Option AST) (p : Prompt) (a : {a : AST // K.valid a}) (_hacc : acceptWithKernel K checkOgr hCheck gen p = some a) : forall x : In, K.kernelInv x (K.interp a x) theorem mechanism5_monotone_repair_termination {AST Viol : Type} (valid : AST -> Prop) (diag : AST -> List Viol) (repair : AST -> AST) (hExact : forall a, (diag a).isEmpty = true <-> valid a) (hDec : forall a, (diag a).isEmpty = false -> (diag (repair a)).length < (diag a).length) (fuel : Nat) (a : AST) (hFuel : (diag a).length <= fuel) : valid (repairLoop diag repair fuel a) ``` | @methods_done, @methods_protected_checks, @formal_invariant_acceptance | reference_model |
| typst/parts/section3/06-summary.typ:1 | source | typst/parts/section3/06-summary.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3.typ:1 | source | typst/parts/section3.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section3.typ:3 | math | M | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section4/01-architecture.typ:1 | source | typst/parts/section4/01-architecture.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/02-components.typ:1 | source | typst/parts/section4/02-components.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/03-operational.typ:1 | source | typst/parts/section4/03-operational.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/04-evaluation.typ:1 | source | typst/parts/section4/04-evaluation.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/04-evaluation.typ:25 | math | p >= | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:63 | math | p = | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:63 | math | p = | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | p = | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | 3 dot p approx | @empirical_mcnemar, @empirical_historical_pairs | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | < 0","05 | @empirical_mcnemar, @empirical_historical_pairs | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | p = | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | p = | @empirical_historical_pairs, @empirical_sensitivity, @empirical_mcnemar | saved_data |
| typst/parts/section4/04-evaluation.typ:65 | math | 0","05 | @empirical_mcnemar, @empirical_historical_pairs | saved_data |
| typst/parts/section4/04-evaluation.typ:67 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section4/04-evaluation.typ:69 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section4/04-evaluation.typ:107 | math | u | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:109 | math | tilde(t)(u) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:109 | math | tilde(h)(u) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:110 | math | C_("pass")(u) = (sum_(i in u) c_i) / N_("pass")(u) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:110 | math | c_i | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:110 | math | i | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:110 | math | N_("pass")(u) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:111 | math | times | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:111 | math | R_("pass"^2)(u) = \|{(t, m) : "ok"_(t,m,1) and "ok"_(t,m,2)}\| / \|T times M\| | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:112 | math | R_("agree")(u) = \|{(t, m) : "ok"_(t,m,1) = "ok"_(t,m,2)}\| / \|T times M\| | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:123 | math | R_("pass"^2) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:123 | math | R_("agree") | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:172 | math | R_("pass"^2) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:174 | math | h = | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:174 | math | h = | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:174 | math | R_("pass@2") | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:174 | math | R_("pass"^2) | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:265 | math | T_("dev") = t_("accept") − t_("assign") | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:269 | math | I_("rev") | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:273 | math | D_("def") = N_("def") / V | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:273 | math | V | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:277 | math | S_("gen") = V_("gen") / V_("total") | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:281 | math | C_("drift") = N_("drift") / N_("check") | @empirical_future_metrics, @document_source_contracts | source_contract |
| typst/parts/section4/04-evaluation.typ:328 | math | p < alpha | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:332 | math | C_("pass") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:333 | math | C_("pass") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:342 | math | N | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:346 | math | R_("pass"^2) | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:347 | math | R_("pass"^2) | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/04-evaluation.typ:352 | math | T_("rev") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:353 | math | T_("rev") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:357 | math | D_("def") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:357 | math | I_("rev") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/04-evaluation.typ:357 | math | C_("drift") | @empirical_future_metrics, @empirical_document_limits | source_contract |
| typst/parts/section4/05-case-study.typ:1 | source | typst/parts/section4/05-case-study.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/05-case-study.typ:54 | math | M | @empirical_document_limits | source_contract |
| typst/parts/section4/05-case-study.typ:54 | math | L_D | @empirical_document_limits | source_contract |
| typst/parts/section4/05-case-study.typ:54 | math | L_P | @empirical_document_limits | source_contract |
| typst/parts/section4/05-case-study.typ:54 | math | L_S | @empirical_document_limits | source_contract |
| typst/parts/section4/07-adoption.typ:1 | source | typst/parts/section4/07-adoption.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/08-summary.typ:1 | source | typst/parts/section4/08-summary.typ | @document_source_contracts, @document_sources | source_contract |
| typst/parts/section4/08-summary.typ:5 | math | p = | @empirical_mcnemar, @empirical_historical_pairs | saved_data |
| typst/parts/section4/08-summary.typ:5 | math | p = | @formal_model_partition, @formal_model_relation_types, @formal_trace_composition | reference_model |
| typst/parts/section4/08-summary.typ:7 | math | times | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/08-summary.typ:7 | math | R_("pass@2") | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4/08-summary.typ:7 | math | h = | @empirical_historical_summary, @document_source_contracts | saved_data |
| typst/parts/section4.typ:1 | source | typst/parts/section4.typ | @document_source_contracts, @document_sources | source_contract |
| typst/stats.json:1 | source | typst/stats.json | @document_source_contracts, @document_sources | source_contract |
| typst/template.typ:1 | source | typst/template.typ | @document_source_contracts, @document_sources | source_contract |
| typst/titlepage.typ:1 | source | typst/titlepage.typ | @document_source_contracts, @document_sources | source_contract |
| tools/thesis_dsl/illustrations_data.py:248 | graphic_contract | abstraction-ladder: Соотношение намерения и способа вычисления | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:297 | graphic_contract | agent-architecture: Устройство кодового агента | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:362 | graphic_contract | agent-pr-acceptance: Принятие запросов на изменение | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:382 | graphic_contract | aidlc-phases: Фазы AI-DLC Workflows 2.0 | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:450 | graphic_contract | aidlc-stage-cycle: Цикл стадии AI-DLC и обучение | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:519 | graphic_contract | approaches-map: Форма передачи знания и автономия ИИ | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:553 | graphic_contract | approaches-timeline: Сближение языковых средств и искусственного интеллекта | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:587 | graphic_contract | bottleneck-shift: Смещение узкого места разработки | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:607 | graphic_contract | co-design: Совместное проектирование ПОЯ | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:607 | graphic_math | Проверка полноты L_D | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:607 | graphic_math | Трассировка Φ | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:675 | graphic_contract | doc-as-program: Документ как программа | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:745 | graphic_contract | dsl-lifecycle: Жизненный цикл ПОЯ | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:745 | graphic_math | Эксперт и ИИ-ассистент; L_D | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:802 | graphic_contract | dsl-quad: ПОЯ = ⟨АС, КС, Сем, Огр⟩ | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:861 | graphic_contract | exp-design: План вычислительного эксперимента | @document_figure_contracts, @empirical_historical_summary, @empirical_compactness | saved_data |
| tools/thesis_dsl/illustrations_data.py:926 | graphic_contract | exp-heatmap: Результаты по задачам | @document_figure_contracts, @empirical_historical_summary, @empirical_compactness | saved_data |
| tools/thesis_dsl/illustrations_data.py:927 | graphic_contract | exp-results: Корректность и объём артефактов | @document_figure_contracts, @empirical_historical_summary, @empirical_compactness | saved_data |
| tools/thesis_dsl/illustrations_data.py:982 | graphic_contract | guarded-transition: Предложение изменения и независимое принятие | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:982 | graphic_math | Принятое состояние M_t | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:982 | graphic_math | Выполнены Φ_hard | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:982 | graphic_math | K; Amb_B(σ,H); пробелы, конфликты | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:982 | graphic_math | Pη: контракты; Sη: эксперт | @document_figure_contracts, @methods_done, @methods_partial_ambiguity, @methods_protected_checks | source_contract |
| tools/thesis_dsl/illustrations_data.py:1056 | graphic_contract | llm-approaches: Языковые модели в программировании | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_contract | model-m: M = ⟨L_D, L_P, L_S, Φ, Ψ⟩ | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | L_D: предметная модель | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | L_P = P ∪ K | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | P ∩ K = ∅; сценарии и навыки с контрактами | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | L_S: конструкции ПОЯ | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Φ и Ψ | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Amb_B(σ,H) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Типизированное влияние η | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Affη = Reach_Dη(δ) Pη: локальные контракты Sη: валидация экспертом При смешанных путях — Sη | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Φ_D | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Φ_P | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1125 | graphic_math | Φ_S | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1134 | graphic_contract | platform-architecture: Ядро платформы и границы расширения | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1201 | graphic_contract | research-structure: Структура исследования | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1201 | graphic_math | Многоуровневая модель представления знаний и согласования артефактов $M = chevron.l L_D, L_P, L_S, Phi, Psi chevron.r$ с контрактами навыков агентов, критерием граничной неоднозначности и типизированным распространением изменений, обеспечивающая двунаправленную трассировку и проверку согласованности в пределах заданной формализации (глава~2). | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1204 | graphic_contract | results-evidence: Результаты и типы обоснования | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1237 | graphic_contract | sdd-levels: Формальность спецификации и способ контроля | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1300 | graphic_contract | spec-effect: Полнота спецификации и результат агента | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1329 | graphic_contract | swe-pro-contour: Контур оценки SWE-Bench Pro | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1392 | graphic_contract | swe-pro-v2: SWE-Bench Pro V2: полный набор и HARD | @document_figure_contracts | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_contract | transformations: Система преобразований и условия принятия | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | L_D | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | Онтология G_D | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | L_P = P ∪ K | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | L_S | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(D→P) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(P→S) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(S→C) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | Amb_B(σ,H) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | Pη и Sη | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(D→P) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(P→S) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1417 | graphic_math | T_(S→C) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1486 | graphic_contract | verification-levels: Уровни верификации и сквозная трассировка | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1486 | graphic_math | Ожидания эксперта; Amb_B(σ,H) | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| tools/thesis_dsl/illustrations_data.py:1486 | graphic_math | Pη: контракты; Sη: эксперт | @document_figure_contracts, @formal_model_relation_types, @formal_trace_composition, @formal_typed_priority | source_contract |
| typst/parts/intro/problem.typ:1 | contract | Разрыв между автоматическим созданием артефактов и согласованием их предметного смысла | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Согласование знаний и автоматизация преобразования предметных описаний в программные артефакты | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Выявить разрывы коммуникации и требования к поддержке | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Построить многоуровневую модель представления знаний | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Разработать методику проектирования и эволюции ПОЯ | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Создать методы синтеза и проверки решений | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/goal-tasks.typ:1 | contract | Разработать критерии оценки, провести эксперимент и пилот | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/novelty.typ:1 | contract | Модель M, неоднозначность и типизированное распространение изменений | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/novelty.typ:1 | contract | Методика совместного проектирования и эволюции ПОЯ | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/novelty.typ:1 | contract | Синтез и верификация с обращением к эксперту и защитой проверки | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/novelty.typ:1 | contract | Эталонная архитектура, пилотное ядро и методика оценки | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/positions.typ:1 | contract | Многоуровневая модель и проверка согласованности в пределах формализации | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/positions.typ:1 | contract | Методика совместного проектирования и эволюции ПОЯ | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/positions.typ:1 | contract | Синтез и верификация с формальными ограничениями и защитой проверки | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/intro/positions.typ:1 | contract | Архитектура с пилотным ядром и результаты вычислительного эксперимента | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/section2/02-knowledge-model.typ:1 | contract | M = ⟨L_D, L_P, L_S, Φ, Ψ⟩ | @formal_model_partition, @formal_model_relation_types | reference_model |
| typst/parts/section2/02-knowledge-model.typ:1 | contract | Навык k = ⟨p, I_k, O_k, pre_k, A_k, post_k, stop_k⟩ | @formal_skill_postcondition, @formal_skill_budget | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Утверждение 1: разрешимость и сложность проверки | @formal_fo_connectives, @formal_fo_coverage_false, @formal_fo_coverage_true, @formal_fo_empty_exists, @formal_fo_exists_forall, @formal_fo_forall_exists, @formal_fo_quantifier_bound, @formal_fo_reject_code, @formal_fo_vacuous_forall | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Утверждение 2: точность журнала нарушений | @formal_log_exact, @formal_log_false_antecedent, @formal_log_repaired | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Утверждение 3: трассируемость при композиции отображений | @formal_trace_composition, @formal_trace_missing_link | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Утверждение 4: завершаемость и точность анализа влияния | @formal_reach_cycle, @formal_reach_zero_path | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Утверждение 5: сохранение фиксированных инвариантов | @formal_invariant_acceptance, @formal_invariant_rejection, @formal_invariant_protected_checker | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Лемма 1: проверка граничной неоднозначности | @formal_amb_boundary_only, @formal_amb_boundary_subset, @formal_amb_empty_boundary, @formal_amb_full_specification, @formal_amb_incompatible, @formal_amb_nonempty_inputs, @formal_amb_nonempty_outputs, @formal_amb_witness | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Лемма 2: точность типизированного обхода | @formal_typed_edge_partition, @formal_typed_priority, @formal_typed_root_partition, @formal_typed_semantic_root, @formal_typed_unreachable_semantic | reference_model |
| typst/parts/section2/05-formal-properties.typ:1 | contract | Лемма 3: согласованность параметрической регенерации | @formal_regeneration_baseline, @formal_regeneration_cycle, @formal_regeneration_dag, @formal_regeneration_deterministic, @formal_regeneration_output_type, @formal_regeneration_sources_only, @formal_regeneration_totality | reference_model |
| typst/parts/section3/02-llm-integration.typ:1 | contract | Generate: четыре исхода и конечный бюджет | @methods_done, @methods_empty_interpretations, @methods_missing_condition, @methods_deadline | reference_model |
| typst/parts/section3/05-guarded-process.typ:1 | contract | Защищённый проверяющий контур | @methods_protected_checks, @methods_mutation, @methods_three_way_merge | reference_model |
| experiment/README.md:1 | contract | Историческая серия 1: полная постановка | @empirical_historical_summary, @empirical_series1_pairs | saved_data |
| experiment/README.md:1 | contract | Историческая серия 2: краткая постановка и доступное знание | @empirical_historical_summary, @empirical_historical_pairs | saved_data |
| experiment/sensitivity_k.py:1 | contract | Последующий анализ чувствительности двух краевых соглашений | @empirical_sensitivity | saved_data |
| experiment/derived/compactness.json:1 | contract | Последующее перекодирование сохранённых AST в текстовый ADSL-K | @empirical_compactness | saved_data |
| typst/parts/section4/05-case-study.typ:1 | contract | Пилот: аналитическое приложение и квалификационная работа | @document_evidence, @empirical_study_statuses | source_contract |
| experiment/FULL_GLOSSARY_PROTOCOL.md:1 | contract | Новый контроль с полным текстовым глоссарием | @empirical_full_glossary_staging, @empirical_full_glossary_protection | existing_implementation |
| experiment/README.md:1 | contract | Прямая генерация компактного текстового синтаксиса ADSL-K и ремонт по журналу нарушений (H7, H9) | @document_evidence, @empirical_study_statuses, @empirical_future_metrics | source_contract |
| experiment/README.md:1 | contract | Проверка эскалации граничной неоднозначности и межвендорной переносимости (H8, H10) | @document_evidence, @empirical_study_statuses, @empirical_future_metrics | source_contract |
| typst/parts/section4/04-evaluation.typ:1 | contract | Программа сравнения серии проектов | @document_evidence, @empirical_study_statuses | source_contract |
| typst/parts/section4/04-evaluation.typ:1 | contract | Исследование усилий рецензирования с участием людей | @document_evidence, @empirical_study_statuses | source_contract |
| typst/disser.typ:1 | contract | Источники и производные представления документа | @document_evidence, @empirical_study_statuses | source_contract |
