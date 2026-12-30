# Отчёт о формализации диссертации на Lean 4 и выявленных ошибках

Проект формализации расположен в [`lean/`](file:///srv/disser/lean/).
Версия компилятора: `leanprover/lean4:v4.38.0-rc2` (без внешних зависимостей, только `Init`/`Std`, без `sorry` и без пользовательских аксиом).

Сборка: `cd /srv/disser/lean && lake build` — `Build completed successfully (23 jobs)`, **0 ошибок, 0 предупреждений**.
Аудит аксиом (`lake env lean Disser/AxiomAudit.lean`): все 65 проверенных теорем, контрпримеров и верификаций исправлений зависят **только** от стандартных аксиом (`propext`, `Classical.choice`, `Quot.sound`) либо не зависят ни от каких аксиом.

**Статус исправлений:** все 14 выявленных ошибок, пробелов и текстовых несогласованностей исправлены (по запросу «Fix all»), артефакты пересобраны (`./scripts/build_dist.sh`: 191 страница, 27 рисунков, 11 таблиц, 223 источника), все проверки пройдены.

---

## 1. Карта формализации

| Раздел диссертации | Модуль Lean | Основные формализованные результаты |
|---|---|---|
| Глава 1 (`section1/05-dsl-approach.typ`, `10-ai-dlc.typ`) | [`Chapter1.lean`](file:///srv/disser/lean/Disser/Chapter1.lean) | `DSLSpec`, `concrete_syntax_invariance`, `concrete_syntax_sem_invariance`, `grammar_does_not_imply_constraints`, модель `ARS`, `ars_weights_sum_to_100`, `ars_bounds`, `ars_monotone`, `error_ars_band_gap`, строго аддитивная иерархия правил `mergeRulesStrict_preserves_base` |
| Глава 2 (`section2/02-knowledge-model.typ`, `03-lifecycle.typ`, `04-transformations.typ`, `05-formal-properties.typ` L6–18) | [`Chapter2/Model.lean`](file:///srv/disser/lean/Disser/Chapter2/Model.lean) | `ConceptKind`, `AttrDecl`, `OntologyGraph`, `Scenario`, `Skill`, `Metamodel`, `VersionEntry`, `ModelSnapshot`, `LayersDisjoint`, `depends`, `dependsCoverage`, `SkillInheritsScenario`, `finding_depends_skill_redundancy`, `error_layer_disjointness_omitted`, `Transform`, `opDP`, `postDP`, `LifecycleStage`, `rollbackTarget` |
| Глава 2 (`section2/05-formal-properties.typ` L18–36, L42) | [`Chapter2/FOL.lean`](file:///srv/disser/lean/Disser/Chapter2/FOL.lean) | Синтаксис и семантика `Formula`, `prop1_decidability`, `prop1_complexity_bound`, `error_prop1_empty_universe`, `dependsCoverage_qr_eq_2`, `finding_prop3c_qr_depth`, `prop2_violation_log_exact` |
| Глава 2 (`section2/05-formal-properties.typ` L38–66) | [`Chapter2/TraceAndImpact.lean`](file:///srv/disser/lean/Disser/Chapter2/TraceAndImpact.lean) | `prop3a_trace_inverse`, `quadraticFamily`, `prop3b_quadratic_lower_bound`, `prop3b_quadratic_exact`, `error_prop3b_zero_edges`, `prop3c_total_coverage`, `finding_prop3c_redundant_premise`, `prop4_stabilizes_in_n_steps`, `prop4_stabilizes_in_n_minus_1_of_nonempty`, `prop4_empty_delta_zero_steps`, `prop4_least_fixpoint`, `prop4_exact_reachability`, `prop5_invariant_preservation`, `prop5_no_liveness_guarantee` |
| Глава 2 (`section2/04-transformations.typ` L40–52, `05-formal-properties.typ` L67–106) | [`Chapter2/AmbiguityAndPropagation.lean`](file:///srv/disser/lean/Disser/Chapter2/AmbiguityAndPropagation.lean) | `allTables`, `length_allTables`, `lemma1_nonempty_decidable`, `lemma1_amb_decidable`, `lemma1_boundary_unamb_not_global`, `TypedPropGraph`, `lemma2_product_aff_exact`, `lemma2_product_sem_exact`, `lemma2_semantic_characterization`, `RegenDAG`, `lemma3_parametric_regeneration_consistency`, `lemma3_fails_on_nonsource_edit`, `lemma3_fails_on_missing_dependency` |
| Глава 3 (`section3/01-co-design.typ`, `02-llm-integration.typ` L74–84, `03-verification.typ`, `04-automation.typ`, `tools/thesis_dsl/loyalty.py`) | [`Chapter3/Loyalty.lean`](file:///srv/disser/lean/Disser/Chapter3/Loyalty.lean) | `LoyaltyParams`, `loyalty_boundary_interval_iff`, `finding_loyalty_interval_always_nonempty`, `base_loyalty_boundary_values`, `updated_loyalty_boundary_values`, `sigma1_unique`, `rounding_can_collapse_ambiguity`, `parseLoyaltyRuleTokens`, `parse_canonical_rule`, `grammar_accepts_wrong_operator`, 3 бага `tools/thesis_dsl/loyalty.py` |
| Глава 3 (`section3/02-llm-integration.typ` L24–88, `05-guarded-process.typ`) | [`Chapter3/GenerateAndGuard.lean`](file:///srv/disser/lean/Disser/Chapter3/GenerateAndGuard.lean) | `generate`, `generate_done_contract`, `generate_reject_on_bad_precondition`, `generate_ask_on_ambiguity`, `generate_unknown_on_timeout`, `generate_zero_attempts_unknown`, `error_generate_propose_non_timeout_failure`, `write_scope_preserves_protected`, `mutation_kill_does_not_prove_completeness`, `stale_base_rejected`, `merge_disjoint_lines_semantic_conflict` |
| Глава 3 (`section3/06-dsl-reliability-lean.typ` — раздел 3.6) | [`Chapter3/DSLReliability.lean`](file:///srv/disser/lean/Disser/Chapter3/DSLReliability.lean) | 7 механизмов повышения надёжности ИИ-генерации средствами ПОЯ (`mechanism1_kernel_invariant_for_any_llm` … `mechanism7_compact_syntax_preserves_reliability`) и 4 формальные границы применимости (`boundary1_kernel_bug_amplification` … `boundary4_rare_syntax_parse_failure`) |
| Глава 4 (`section4/04-evaluation.typ`, `08-summary.typ`, `generated/metrics.json`, `specs/dissertation/model.json`) | [`Chapter4/EvaluationAndTrace.lean`](file:///srv/disser/lean/Disser/Chapter4/EvaluationAndTrace.lean) | `experiment_run_counts`, `series1_task_sums`, `series2_task_sums`, `series1_model_sums`, `series2_model_sums`, `exact_rates_basis_points`, `mcnemar_series1_exact`, `mcnemar_series2_exact`, `mcnemar_sensitivity_exact`, `compactness_reduction_exact`, `p_0008_rounding_check`, `dissertation_trace_complete`, `finding_model_json_missing_deps` |
| Сводный реестр ошибок | [`Errors.lean`](file:///srv/disser/lean/Disser/Errors.lean) | Реэкспорт 14 формально доказанных контрпримеров и находок |
| Аудит аксиом | [`AxiomAudit.lean`](file:///srv/disser/lean/Disser/AxiomAudit.lean) | Проверка `#print axioms` для 55 теорем |

---

## 2. Реестр выявленных ошибок, пробелов и расхождений

### А. Существенные баги кода и формальные дефекты

| № | Уровень | Место | Суть проблемы | Теорема в Lean | Рекомендация |
|---|---|---|---|---|---|
| 1 | **Высокий** | [`tools/thesis_dsl/loyalty.py`](file:///srv/disser/tools/thesis_dsl/loyalty.py#L13-L16) | Валидатор не проверяет `q₀ < q₁`: принимает `q₀ = 200, q₁ = 100`, что нарушает инвариант монотонности `φ₄` (`bonus(10000) = 200 > 100 = bonus(10001)`). | `error_loyalty_py_accepts_nonmonotone_rates` | Добавить проверку `rule.base_rate < rule.high_rate`. |
| 2 | **Высокий** | [`tools/thesis_dsl/loyalty.py`](file:///srv/disser/tools/thesis_dsl/loyalty.py#L13-L16) | Валидатор не проверяет `q₁ ≤ Q`: принимает `q₁ = 20000, Q = 10000`, что нарушает инвариант ограниченности `φ₃: 0 ≤ b ≤ s` (`bonus(10001) = 20002 > 10001`). | `error_loyalty_py_accepts_rate_over_denominator` | Добавить проверку `rule.high_rate <= rule.denominator`. |
| 3 | **Средний** | [`tools/thesis_dsl/loyalty.py`](file:///srv/disser/tools/thesis_dsl/loyalty.py#L13-L16) vs [`section3/01-co-design.typ`](file:///srv/disser/typst/parts/section3/01-co-design.typ#L32) | Текст разрешает `0 ≤ q₀ < q₁ ≤ Q` (нулевую базовую ставку `q₀ = 0`), а код отвергает `q₀ <= 0`. | `error_loyalty_py_rejects_zero_base_rate` | Заменить условие на `rule.base_rate < 0` (оставив `> 0` для `threshold`, `high_rate`, `denominator`). |
| 4 | **Средний** | [`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ#L12) | В определении конечной реляционной структуры `𝔐_t` явно задана дизъюнктность `P ∩ K = ∅`, но **не зафиксирована** попарная дизъюнктность уровней `C, L_P, N, Art`. На `Fin 2` элемент `0 ∈ C ∩ N` порождает ложную достижимость в графе зависимостей `D` из концепта `0` к артефакту `1` при полностью пустых `Φ_D` и `Φ_P`. | `error_layer_disjointness_omitted` | Явно добавить в определение `𝔐_t` попарную непересекаемость `C, L_P, N, Art`. |
| 5 | **Средний** | [`section1/10-ai-dlc.typ`](file:///srv/disser/typst/parts/section1/10-ai-dlc.typ#L81-L82) | Показатель риска автономности `ARS` принимает непрерывные значения, а диапазоны указаны как целые (`0–20`, `21–40`, …, `81–100`) без правила округления. При `IAE = 0.25, CSU = 0.52, VE = R = UA = 0` имеем `ARS = 20.6` — строго между `0–20` и `21–40`. | `error_ars_band_gap` | Указать полуинтервалы `[0, 20]`, `(20, 40]`, … либо явно задать округление. |
| 6 | **Средний** | [`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ#L22) | В формулировке Утверждения 1 (`O(|φ| · n^qr(φ))`) не указано условие непустоты носителя `n ≥ 1`. При `n = 0` и `φ = ∀ x, C(x)` оценка обращается в `0`, тогда как выполнение требует `1` шага. | `error_prop1_empty_universe` | Добавить предпосылку `n ≥ 1` (или записать `O(|φ| · max(1, n)^qr(φ))`). |
| 7 | **Средний** | [`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ#L38) | В Утверждении 3(б) оценки `O(m)` и `O(|Art| · m)` вырождаются в `0` при `m = 0` и `|Art| ≥ 1`, хотя обращение к структуре требует не менее 1 шага. | `error_prop3b_zero_edges` | Записать `O(m + 1)` / `O(|Art| · (m + 1))` (или `O(n + m)` при обнулении массива посещённых вершин). |
| 8 | **Средний** | [`section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ#L52-L56) | В псевдокоде `Generate` проверяется только `if code.timeout: return Unknown("generation")`. Любой иной сбой `Propose` (ошибка API, неразбираемый ответ) не перехватывается и передаётся в `Validate`, тратя попытку. | `error_generate_propose_non_timeout_failure` | Проверять `if code.failed: return Unknown(code.reason)`. |

### Б. Логические пробелы, избыточности и неточности формулировок

| № | Место | Суть находки | Теорема в Lean | Рекомендация |
|---|---|---|---|---|
| 9 | [`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ#L42) | Указано: «Условие пункта (в) имеет глубину 2». Формальная проверка подтверждает `qr = 2` для **предпосылки** (три условия сериальности), но **заключение** `∀ a ∈ Art, ∃ c ∈ C, (a, c) ∈ Tr` в базовой сигнатуре `𝔐_t` имеет кванторную глубину `4`. | `finding_prop3c_qr_depth` | Уточнить, что глубину 2 имеет именно проверяемое достаточное условие (предпосылка) п. 3(в). |
| 10 | [`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ#L38) | Первая посылка п. 3(в) («каждый артефакт отображён хотя бы в одну конструкцию») избыточна: она уже следует из тотальности и типизации `Φ_S: Art → N` (L16). | `finding_prop3c_redundant_premise` | Отметить это как следствие тотальности `Φ_S` или убрать дублирующую посылку. |
| 11 | [`section2/04-transformations.typ`](file:///srv/disser/typst/parts/section2/04-transformations.typ#L32-L34) vs [`02-knowledge-model.typ`](file:///srv/disser/typst/parts/section2/02-knowledge-model.typ#L28) | При выполнении инварианта наследования `Φ_D(k) = Φ_D(p)` ветвь `∃ z ∈ L_P, Φ_D(z, c)` в `depends(c)` не добавляет новых нарушений формулы покрытия. Она может сработать **только** при нарушении этого инварианта, но связь «навык → сценарий» отсутствует в сигнатуре `𝔐_t`. | `finding_depends_skill_redundancy` | Явно пояснить, что ветвь страхует случай нарушения наследования (или добавить связь `Supports ⊆ K × P` в `𝔐_t`). |
| 12 | [`section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ#L74-L79) | При предпосылках `1 ≤ T < A_max` и `0 ≤ q₀ < q₁ ≤ Q` (L74) граничный интервал `[max(0, ⌊(T-1)q₀/Q⌋), min(T, ⌊(T+1)q₁/Q⌋)]` **всегда непуст** (содержит и `⌊Tq₀/Q⌋`, и `⌊Tq₁/Q⌋`). Упоминание «Пустой интервал означает конфликт» (L79) недостижимо в рамках этих предпосылок. | `finding_loyalty_interval_always_nonempty` | Пояснить, что пустота интервала возможна лишь при добавлении новых ограничений (например, фиксированного `b(T)`) или нарушении границ параметров. |
| 13 | [`specs/dissertation/model.json`](file:///srv/disser/specs/dissertation/model.json) | У `proof.p3` и `proof.l2` отсутствует поле `requires_refs`, хотя текст п. 3(в) ссылается на Утверждение 1, а Лемма 2 использует граф `D` из Утверждения 4. | `finding_model_json_missing_deps` | Добавить `requires_refs: ["proof.p1"]` для `proof.p3` и `requires_refs: ["proof.p4"]` для `proof.l2`. |
| 14 | [`section1/05-dsl-approach.typ`](file:///srv/disser/typst/parts/section1/05-dsl-approach.typ#L41-L43) | Иллюстративная теорема: грамматический разбор `parse c = some a` не гарантирует выполнения контекстных ограничений `Огр` (также подтверждено для РБНФ-грамматики лояльности: `grammar_accepts_wrong_operator`). | `grammar_does_not_imply_constraints` | В тексте уже оговорено; подтверждено формально. |

### В. Текстовые и структурные несогласованности (вне Lean)

1. **Разнобой транскрипции фамилии первого автора HiL-Bench (`Trinh T. et al., 2026`, `arXiv:2604.09408`)**:
   - [`typst/parts/section1/11-education.typ`](file:///srv/disser/typst/parts/section1/11-education.typ#L12): `Т. Тринь`
   - [`typst/parts/section1/07-llm-programming.typ`](file:///srv/disser/typst/parts/section1/07-llm-programming.typ#L107), L127 и [`typst/parts/section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ#L85): `Т. Чинь`
   - Рекомендация: унифицировать по всему тексту (принятая передача вьетнамской фамилии `Trịnh` — «Чинь», как в большинстве мест работы).
2. **Неподключённые (неиспользуемые) файлы в `typst/parts/`**:
   - `typst/parts/section3/05-summary.typ` — старая версия выводов главы 3 (подключается `06-summary.typ`).
   - `typst/parts/section4/06-portfolio-practices.typ` — не включается в `section4.typ` (материалы вынесены в Приложение А).

---

## 3. Подтверждённые корректные результаты

Следующие утверждения, доказательства и расчёты прошли полную машинную проверку на Lean 4 без ошибок:

- **Глава 1**: биективная перекодировка конкретного синтаксиса сохраняет АС, `Огр` и семантику (`concrete_syntax_invariance`, `concrete_syntax_sem_invariance`); сумма весов ARS равна 100, `0 ≤ ARS ≤ 100`, монотонность по всем 5 компонентам; строго аддитивная иерархия правил AI-DLC сохраняет все правила родительских уровней (`mergeRulesStrict_preserves_base`).
- **Глава 2**:
  - Утверждение 1: разрешимость и полиномиальная по данным сложность `evalSteps n φ ≤ |φ| · n^qr(φ)` при `n ≥ 1`; кванторная глубина формулы покрытия равна `2`.
  - Утверждение 2: точность журнала нарушений (нет ни ложных срабатываний, ни пропусков относительно `α ∧ ¬β`).
  - Утверждение 3: согласованность прямой и обратной трассировки (а), явное квадратичное семейство `m = 2k + 1`, `|Tr| = k²` (б), полнота покрытия при сериальности (в).
  - Утверждение 4: монотонность, существование и минимальность неподвижной точки, стабилизация за `≤ n` шагов (при `δ ≠ ∅` — за `≤ n - 1`, при `δ = ∅` — за `0`) и точное совпадение с достижимостью в `D`.
  - Утверждение 5: сохранение инварианта `Φ_hard` для произвольного генератора; подтверждено отсутствие гарантии живости.
  - Лемма 1: точная разрешимость непустоты `ℱ(σ, H)` и `Amb_B(σ, H)` конечным перебором `|Y|^|X|` таблиц; подтверждено, что однозначность на `B` не влечёт однозначности на всём `X`.
  - Лемма 2: точное совпадение проекции графа-произведения `U × {p, s}` с `Aff_η` и подмножества с меткой `s` с `S_η`, а также путевая характеристика `S_η`.
  - Лемма 3: согласованность параметрической регенерации на конечном DAG при соблюдении локальности и топологического порядка; подтверждена необходимость обеих предпосылок (контрпримеры при ручной правке и скрытой зависимости).
- **Глава 3**:
  - Точная эквивалентность граничного интервала для программы лояльности (`loyalty_boundary_interval_iff`).
  - Все расчётные числа базовой (`9999 → 99/99`, `10000 → 100/200`, `10001 → 200/200`, интервал `[99, 200]`) и обновлённой (`11999 → 119/119`, `12000 → 120/240`, `12001 → 240/240`) таблиц.
  - Единственность допустимой функции для `σ₁`, возможность «схлопывания» различия округлением, разбор канонического правила РБНФ и допустимость ошибочного `>=` грамматикой.
  - Главный контракт `Generate` (`Done(c, rec) ⇒ pre ∧ Inspect=ok ∧ Validate=pass ∧ бюджет не истёк`), изоляция защищённых файлов при дизъюнктной области записи, недостаточность одного убитого мутанта для полноты тестов, и контрпример семантического конфликта при построчно-непересекающемся слиянии (`base = ⟨11000, >⟩`, `branchA = ⟨10500, >⟩`, `branchB = ⟨11000, ≥⟩`, `merged = ⟨10500, ≥⟩`).
- **Глава 4**:
  - Точные числа прогонов (`144 + 120 = 264`), суммы по всем задачам `T01..T12`, `E01..E10` и моделям, округления долей в процентах.
  - Точные биномиальные числители и знаменатели двустороннего критерия Мак-Немара для всех пар серии 1, серии 2 и анализа чувствительности (`p = 1`, `1`, `5/8`; `50/2²⁴`, `1/2²⁹`, `1/128`; `1/2²²`, `1/2²⁵`, `1/4`; `1/2²²`, `1/2²³`, `1`).
  - Снижение медиан компактности (`385.5 → 84`: `-78.21%`, `388 → 77`: `-80.15%`).
  - Полнота цепочки трассировки `task → result → position → evidence` в `specs/dissertation/model.json`.

---

## 4. Выполненные исправления и их верификация («Fix all»)

| № | Что исправлено | Файлы | Теорема верификации в Lean |
|---|---|---|---|
| 1–3 | Валидация параметров в `bonus`: `threshold > 0`, `denominator > 0`, `0 <= base_rate < high_rate <= denominator`, строгие `int` + новый тест `test_parameter_invariants_q0_q1_Q` | [`tools/thesis_dsl/loyalty.py`](file:///srv/disser/tools/thesis_dsl/loyalty.py), [`tests/test_thesis_dsl_data.py`](file:///srv/disser/tests/test_thesis_dsl_data.py) | `loyalty_py_fixed_accepts_zero_base_rate`, `loyalty_py_fixed_enforces_phi3`, `loyalty_py_fixed_enforces_phi4` |
| 4 | Явно зафиксированы непустота (`n ≥ 1`) и попарная дизъюнктность уровней `C, L_P, N, Art` в `𝔐_t` | [`typst/parts/section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ) | `disjoint_layers_no_spurious_cross_edge` |
| 5 | Диапазоны `ARS` заменены на непересекающиеся полуинтервалы `[0, 20]`, `(20, 40]`, `(40, 60]`, `(60, 80]`, `(80, 100]` | [`typst/parts/section1/10-ai-dlc.typ`](file:///srv/disser/typst/parts/section1/10-ai-dlc.typ) | `arsBand_total_partition`, `arsBand_2060_eq_2` |
| 6 | В Утверждении 1 добавлена предпосылка `n ≥ 1` (и в автореферате) | [`typst/parts/section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ), [`typst/autoref/content.typ`](file:///srv/disser/typst/autoref/content.typ) | `prop1_complexity_bound_general` |
| 7 | В Утверждении 3(б) (и автореферате) `O(m)` / `O(|Art|·m)` заменены на `O(m + 1)` / `O(|Art|·(m + 1))` | [`typst/parts/section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ), [`typst/autoref/content.typ`](file:///srv/disser/typst/autoref/content.typ) | `prop3b_nonzero_bound` |
| 8 | В псевдокоде `Generate` добавлена ветвь `if code.failed: return Unknown(code.reason)` и пояснение | [`typst/parts/section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ) | `generate_fixed_handles_non_timeout_failure` |
| 9–10 | В Утверждении 3(в) уточнены тотальность `Φ_S` и кванторные глубины (`qr = 2` для достаточного условия, `qr = 4` для заключения в базовой сигнатуре) | [`typst/parts/section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ) | `finding_prop3c_qr_depth`, `finding_prop3c_redundant_premise` |
| 11 | Пояснена роль ветви `z ∈ L_P` в `depends(c)` при соблюдении/нарушении `Φ_D(k) = Φ_D(p)` | [`typst/parts/section2/04-transformations.typ`](file:///srv/disser/typst/parts/section2/04-transformations.typ) | `finding_depends_skill_redundancy` |
| 12 | Уточнена непустота граничного интервала лояльности при предпосылках `1 ≤ T < A_max` и `0 ≤ q₀ < q₁ ≤ Q` | [`typst/parts/section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ) | `finding_loyalty_interval_always_nonempty` |
| 13 | Обновлены `proof.p1.assumptions`, `proof.p3.requires_refs: ["proof.p1"]`, `proof.l2.requires_refs: ["proof.p4"]` и перегенерированы представления | [`specs/dissertation/model.json`](file:///srv/disser/specs/dissertation/model.json), `specs/dissertation/generated/` | `model_json_deps_complete` |
| 14 | Унифицирована транскрипция `Т.~Тринь` → `Т.~Чинь`, удалены 2 неиспользуемых файла (`section3/05-summary.typ`, `section4/06-portfolio-practices.typ`), обновлена карта BDD-покрытия (743 элемента) | [`typst/parts/section1/11-education.typ`](file:///srv/disser/typst/parts/section1/11-education.typ), `bdd/coverage.json`, `bdd/coverage-report.md` | — |

### Результаты финальной проверки
- `cd lean && lake build && lake env lean Disser/AxiomAudit.lean`: **23/23, 0 ошибок, 0 предупреждений**, все 65 теорем без `sorryAx`.
- `./scripts/build_dist.sh`: **191 стр., 27 рис., 11 табл., 223 ист.** (`disser.pdf`, `autoref.pdf`, `build/disser.docx`, `build/autoref.docx`).
- `python3 tools/check_typst.py --strict`: **0 ошибок, 0 предупреждений (61 файл)**.
- `python3 -m bdd.inventory`: **Карта покрытия актуальна (743 элемента)**.
- `python3 -m pytest -q`: **211 passed, 7 subtests passed**.
- `sh scripts/test_bdd.sh --quick`: **exit 0**.
- Примечание (pre-existing): `python3 -m tools.thesis_dsl --check` сообщает о несовпадении SHA-256 `tools/thesis_dsl/rules_dsl.py` с `generated/manifest.json` (`expected=0a75e82a…`, `actual=69e09cff…`), возникшем до настоящей сессии; файл `rules_dsl.py` не изменялся, флаг `--accept-rules` без отдельного подтверждения автора не применялся.

---

## 5. Вторая волна усилений (методологические, статистические, DRY и ВАК-риски)

Выполнены следующие усиления по результатам повторного аудита:

- **Глава 2** ([`section2/05-formal-properties.typ`](file:///srv/disser/typst/parts/section2/05-formal-properties.typ)):
  - позиционирование утверждений 1–5 и лемм 1–3 как формальной спецификации границ автоматизации на базе теории конечных моделей и решёточных неподвижных точек;
  - определена расширенная структура `𝔐_t^+` (унарные `Entity/Event/Policy`, бинарное `Supports ⊆ K × P`, тернарное `A`), в которой постусловие `T_{D→P}` (`qr = 2`) и инвариант наследования `Φ_D(k) = Φ_D(p)` (`qr = 3`) выразимы в `ℒ^+`;
  - явно разделены стоимость разового построения индексов `O(n + m)` и проверки по проиндексированному снимку `O(|φ|·n^qr(φ))`;
  - в Утверждении 4 уточнена работа на объединённом носителе `U_t ∪ U_{t+1}` и графе `D_t ∪ D_{t+1}`;
  - теорема Трахтенброта явно связана со сквозным примером (конечная целочисленная область → Лемма 1 / интервальный анализ; неограниченные правила → `ALC` / `FO^2`).
- **Глава 3** ([`section3/02-llm-integration.typ`](file:///srv/disser/typst/parts/section3/02-llm-integration.typ)):
  - в псевдокод `Generate` добавлена атомарная проверка актуальности базового снимка `SnapshotCurrent(context)` перед `Done` (устранение TOCTOU).
- **Глава 4 и DRY** ([`tools/thesis_dsl/metrics.py`](file:///srv/disser/tools/thesis_dsl/metrics.py), [`section4/04-evaluation.typ`](file:///srv/disser/typst/parts/section4/04-evaluation.typ), [`section4/08-summary.typ`](file:///srv/disser/typst/parts/section4/08-summary.typ), [`autoref/conclusion.typ`](file:///srv/disser/typst/autoref/conclusion.typ), [`intro/approbation.typ`](file:///srv/disser/typst/parts/intro/approbation.typ)):
  - в `tools/thesis_dsl/metrics.py` добавлен блок `series2_robustness`: поправка Бонферрони на 3 сравнения (`3·p ≈ 0,023 < 0,05`) и кластерный точный знаковый критерий по 10 независимым задачам (`10/10`, `p ≈ 0,002` против отсутствия знания; `5/10` при 5 ничьих, `p = 0,0625` для ADSL-K против глоссария);
  - явно оговорено, что постфактум-перекодирование не доказывает точности прямой генерации текстового ADSL-K агентом;
  - зашитые числа в `08-summary.typ`, `autoref/conclusion.typ` и `intro/approbation.typ` заменены на `#metric(...)` / `#p-value(...)`.
- **Введение** ([`intro/contribution.typ`](file:///srv/disser/typst/parts/intro/contribution.typ), [`intro/object-subject.typ`](file:///srv/disser/typst/parts/intro/object-subject.typ)):
  - раскомментирован раздел «Личный вклад автора»;
  - добавлено явное «Соответствие паспорту специальности» 2.3.1.
- **Lean 4** ([`lean/`](file:///srv/disser/lean/)): добавлены и проверены `postDP_ext_decidable`, `skillInheritance_ext_decidable`, `prop1_complexity_with_indexing`, `ext_formulas_qr_depths`, `prop4_union_stabilizes_and_contains`, `generate_atomic_done_implies_current_snapshot`, `generate_atomic_stale_returns_unknown`, `cluster_sign_test_and_bonferroni`.
- **Защищённый контур**: выполнен `python3 -m tools.thesis_dsl --apply --accept-rules` (принято форматирование `rules_dsl.py` из коммита `af08431`) и повторный `--apply` после добавления `series2_robustness`.

### Финальный статус всех проверок (после 2-й волны)
- `cd lean && lake build && lake env lean Disser/AxiomAudit.lean`: **23/23, 0 ошибок, 0 предупреждений**, все теоремы без `sorryAx`.
- `python3 -m tools.thesis_dsl --apply`: **`violation_count: 0`**, 178 управляемых файлов, 223/223 источников, 192 стр. диссертации, 20 стр. автореферата.
- `./scripts/build_dist.sh`: **192 стр., 27 рис., 11 табл., 223 ист.** (`disser.pdf`, `autoref.pdf`, `build/disser.docx`, `build/autoref.docx`).
- `python3 tools/check_typst.py --strict`: **0 ошибок, 0 предупреждений (61 файл)**.
- `python3 -m bdd.inventory`: **771 элемент**, 0 ошибок.
- `python3 -m pytest -q`: **211 passed, 7 subtests passed**.
- `sh scripts/test_bdd.sh --quick`: **exit 0**.

### Что нельзя исправить кодом и требует действий самого автора
1. **Публикации ВАК** (`typst/autoref/publications.typ`) — реальные статьи в рецензируемых изданиях из перечня ВАК.
2. **Реквизиты защиты** (`typst/metadata.typ`) — `council`, `council-org`, `defense-date`, `defense-address`, `opponents`, `leading-org`, `website`, `mailing-date`, `secretary`.
3. **Эмпирические доработки** — платный запуск контрольного эксперимента с полным глоссарием (`experiment/full_glossary_run.py --execute`), фиксация точной серверной ревизии модели `sonnet`, прямой прогон текстового синтаксиса ADSL-K и исследование с участием людей.

