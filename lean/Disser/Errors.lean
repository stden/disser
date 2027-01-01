import Disser.Chapter1
import Disser.Chapter2.Model
import Disser.Chapter2.FOL
import Disser.Chapter2.TraceAndImpact
import Disser.Chapter2.AmbiguityAndPropagation
import Disser.Chapter3.Loyalty
import Disser.Chapter3.GenerateAndGuard
import Disser.Chapter4.EvaluationAndTrace

namespace Disser.Errors

/-!
# Сводный реестр формально доказанных ошибок, пробелов и находок

Каждый пункт ссылается на конкретное место в диссертации или коде проекта
и реэкспортирует доказанный контрпример / теорему без `sorry` и без пользовательских аксиом.
-/

-- 1. [Гл. 1, section1/10-ai-dlc.typ L81–82] Пробел между целочисленными диапазонами ARS (20.6 между 0–20 и 21–40).
export Disser.Chapter1 (error_ars_band_gap)

-- 2. [Гл. 1, section1/05-dsl-approach.typ L41–43] Синтаксический разбор не гарантирует ограничений `Огр`.
export Disser.Chapter1 (grammar_does_not_imply_constraints)

-- 3. [Гл. 2, section2/05-formal-properties.typ L12] Отсутствует попарная дизъюнктность уровней C, L_P, N, Art.
export Disser.Chapter2 (error_layer_disjointness_omitted)

-- 4. [Гл. 2, section2/04-transformations.typ L32–34 и 02-knowledge-model.typ L28]
--    Ветвь `∃ z ∈ L_P, PhiD z c` избыточна при выполнении `PhiD(k) = PhiD(p)`.
export Disser.Chapter2 (finding_depends_skill_redundancy)

-- 5. [Гл. 2, section2/05-formal-properties.typ L22] Пропущено условие непустоты носителя `n ≥ 1` в Утверждении 1.
export Disser.Chapter2.FOL (error_prop1_empty_universe)

-- 6. [Гл. 2, section2/05-formal-properties.typ L42] Условие п. 3(в) имеет глубину 2, но заключение в `𝔐_t` — глубину 4.
export Disser.Chapter2.FOL (finding_prop3c_qr_depth)

-- 7. [Гл. 2, section2/05-formal-properties.typ L38] `O(m)` / `O(|Art|·m)` вырождается в 0 при `m = 0`.
export Disser.Chapter2.TraceAndImpact (error_prop3b_zero_edges)

-- 8. [Гл. 2, section2/05-formal-properties.typ L38] Первая посылка п. 3(в) избыточна (следует из тотальности `PhiS`).
export Disser.Chapter2.TraceAndImpact (finding_prop3c_redundant_premise)

-- 9. [Гл. 3, section3/02-llm-integration.typ L74, L79] Интервал лояльности всегда непуст при предпосылках L74.
export Disser.Chapter3.Loyalty (finding_loyalty_interval_always_nonempty)

-- 10. [Код, tools/thesis_dsl/loyalty.py L13–16] Отвергает допустимую текстом ставку `q₀ = 0`.
export Disser.Chapter3.Loyalty (error_loyalty_py_rejects_zero_base_rate)

-- 11. [Код, tools/thesis_dsl/loyalty.py L13–16] Принимает `q₀ > q₁` (нарушение инварианта монотонности `φ₄`).
export Disser.Chapter3.Loyalty (error_loyalty_py_accepts_nonmonotone_rates)

-- 12. [Код, tools/thesis_dsl/loyalty.py L13–16] Принимает `q₁ > Q` (нарушение инварианта ограниченности `φ₃`).
export Disser.Chapter3.Loyalty (error_loyalty_py_accepts_rate_over_denominator)

-- 13. [Гл. 3, section3/02-llm-integration.typ L52–56] В псевдокоде `Generate` не обработан сбой `Propose`, отличный от тайм-аута.
export Disser.Chapter3.GenerateAndGuard (error_generate_propose_non_timeout_failure)

-- 14. [Гл. 4 / спецификация, specs/dissertation/model.json] Пропущены `requires_refs` для `proof.p3` и `proof.l2`.
export Disser.Chapter4.EvaluationAndTrace (finding_model_json_missing_deps)

end Disser.Errors
