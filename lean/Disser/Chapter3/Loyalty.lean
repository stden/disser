import Disser.Chapter2.Model

namespace Disser.Chapter3.Loyalty

/-!
# Глава 3: Сквозной пример программы лояльности

Покрываются:
- `typst/parts/section3/01-co-design.typ` (L26–87)
- `typst/parts/section3/02-llm-integration.typ` (L74–84)
- `typst/parts/section3/03-verification.typ` (L9–18)
- `typst/parts/section3/04-automation.typ` (L13–20)
- `tools/thesis_dsl/loyalty.py` (L5–23)
-/

open Disser.Chapter2

/-- Концепты онтологии программы лояльности: `C = {c, a, e, π}` (`01-co-design.typ` L30). -/
inductive LoyaltyConcept where
  | client   -- c (Entity)
  | account  -- a (Entity)
  | purchase -- e (Event)
  | policy   -- π (Policy)
  deriving DecidableEq, Repr

def conceptKind : LoyaltyConcept → ConceptKind
  | .client   => .entity
  | .account  => .entity
  | .purchase => .event
  | .policy   => .policy

/-- Отношения онтологии `R = {(e,c), (c,a), (e,π), (π,a)}`. -/
def loyaltyRel : LoyaltyConcept → LoyaltyConcept → Bool
  | .purchase, .client  => true
  | .client,   .account => true
  | .purchase, .policy  => true
  | .policy,   .account => true
  | _,         _        => false

/-- Оператор сравнения в конструкции `Rule(T, o, q₁, q₀)`. -/
inductive CmpOp where
  | gt  -- строгое `>`
  | ge  -- нестрогое `>=`
  deriving DecidableEq, Repr

/-- Параметры политики лояльности (`01-co-design.typ` L32). -/
structure LoyaltyParams where
  aMax : Nat
  T    : Nat
  q0   : Nat
  q1   : Nat
  Q    : Nat
  op   : CmpOp
  hT_pos  : 1 ≤ T
  hT_lt   : T < aMax
  hQ_pos  : 0 < Q
  hq_ord  : q0 < q1
  hq1_leQ : q1 ≤ Q

/-- Базовая политика из `generated/loyalty-values.json`. -/
def baseParams (aMax : Nat := 12001) (h : 12001 ≤ aMax := by omega) : LoyaltyParams where
  aMax := aMax
  T    := 10000
  q0   := 100
  q1   := 200
  Q    := 10000
  op   := .gt
  hT_pos  := by omega
  hT_lt   := by omega
  hQ_pos  := by omega
  hq_ord  := by omega
  hq1_leQ := by omega

/-- Обновлённая политика после параметрического изменения порога `T: 10000 → 12000`. -/
def updatedParams (aMax : Nat := 12001) (h : 12001 ≤ aMax := by omega) : LoyaltyParams where
  aMax := aMax
  T    := 12000
  q0   := 100
  q1   := 200
  Q    := 10000
  op   := .gt
  hT_pos  := by omega
  hT_lt   := by omega
  hQ_pos  := by omega
  hq_ord  := by omega
  hq1_leQ := by omega

/-- Функция начисления для заданного оператора сравнения (`f_strict` при `.gt`, `f_incl` при `.ge`). -/
def evalRule (p : LoyaltyParams) (s : Nat) : Nat :=
  let cond := match p.op with
    | .gt => decide (s > p.T)
    | .ge => decide (s ≥ p.T)
  if cond then (s * p.q1) / p.Q else (s * p.q0) / p.Q

def fStrict (T q0 q1 Q s : Nat) : Nat :=
  if s > T then (s * q1) / Q else (s * q0) / Q

def fIncl (T q0 q1 Q s : Nat) : Nat :=
  if s ≥ T then (s * q1) / Q else (s * q0) / Q

/-- Инварианты `H = {φ₁, φ₂, φ₃, φ₄}` для тотальной функции `f : Nat → Nat` на `S = {0, ..., A_max}`. -/
def satisfiesH (aMax : Nat) (f : Nat → Nat) : Prop :=
  (∀ s, s ≤ aMax → f s ≤ aMax) ∧
  (∀ s, s ≤ aMax → f s ≤ s) ∧
  (∀ s₁ s₂, s₁ ≤ s₂ → s₂ ≤ aMax → f s₁ ≤ f s₂)

/-- Частичная спецификация `σ₀` (`01-co-design.typ` L63):
определяет ветвь при `s < T` и при `s > T`, оставляя `s = T` открытым. -/
def satisfiesSigma0 (p : LoyaltyParams) (f : Nat → Nat) : Prop :=
  (∀ s, s < p.T → f s = (s * p.q0) / p.Q) ∧
  (∀ s, p.T < s → s ≤ p.aMax → f s = (s * p.q1) / p.Q)

/-- Полная спецификация `σ₁` (`01-co-design.typ` L67–68): строго `>` для повышенной ставки. -/
def satisfiesSigma1 (p : LoyaltyParams) (f : Nat → Nat) : Prop :=
  ∀ s, s ≤ p.aMax → f s = fStrict p.T p.q0 p.q1 p.Q s

/-- Нижняя граница граничного интервала (`02-llm-integration.typ` L76). -/
def intervalLo (p : LoyaltyParams) : Nat :=
  ((p.T - 1) * p.q0) / p.Q

/-- Верхняя граница граничного интервала (`02-llm-integration.typ` L77). -/
def intervalHi (p : LoyaltyParams) : Nat :=
  min p.T (((p.T + 1) * p.q1) / p.Q)

private theorem div_le_self_of_mul_le (s q Q : Nat) (hQ : 0 < Q) (hq : q ≤ Q) :
    (s * q) / Q ≤ s := by
  have hmul : s * q ≤ s * Q := Nat.mul_le_mul_left s hq
  calc (s * q) / Q
      ≤ (s * Q) / Q := Nat.div_le_div_right hmul
    _ = s := Nat.mul_div_cancel s hQ

private theorem div_mono_mul (a b q₁ q₂ Q : Nat) (ha : a ≤ b) (hq : q₁ ≤ q₂) :
    (a * q₁) / Q ≤ (b * q₂) / Q := by
  exact Nat.div_le_div_right (Nat.mul_le_mul ha hq)

/-- Точная характеризация граничного интервала (`02-llm-integration.typ` L76–79):
при `1 ≤ T < A_max` и `0 ≤ q₀ < q₁ ≤ Q` функция `f` удовлетворяет `σ₀` и `H`
тогда и только тогда, когда она согласована с `σ₀` вне `T` и `f T ∈ [intervalLo, intervalHi]`. -/
theorem loyalty_boundary_interval_iff (p : LoyaltyParams) (f : Nat → Nat) :
    (satisfiesSigma0 p f ∧ satisfiesH p.aMax f) ↔
      (satisfiesSigma0 p f ∧ intervalLo p ≤ f p.T ∧ f p.T ≤ intervalHi p) := by
  constructor
  · rintro ⟨hσ0, _, hBound, hMono⟩
    refine ⟨hσ0, ?_, ?_⟩
    · have hTm1_lt : p.T - 1 < p.T := by have := p.hT_pos; omega
      have hTm1_le : p.T - 1 ≤ p.T := by omega
      have hT_le : p.T ≤ p.aMax := Nat.le_of_lt p.hT_lt
      have hf_low : f (p.T - 1) = intervalLo p := hσ0.1 (p.T - 1) hTm1_lt
      rw [← hf_low]
      exact hMono (p.T - 1) p.T hTm1_le hT_le
    · have hT_le : p.T ≤ p.aMax := Nat.le_of_lt p.hT_lt
      have hTp1_le : p.T + 1 ≤ p.aMax := p.hT_lt
      have hTp1_gt : p.T < p.T + 1 := by omega
      have hle_T : f p.T ≤ p.T := hBound p.T hT_le
      have hf_hi : f (p.T + 1) = ((p.T + 1) * p.q1) / p.Q := hσ0.2 (p.T + 1) hTp1_gt hTp1_le
      have hle_hi : f p.T ≤ ((p.T + 1) * p.q1) / p.Q := by
        rw [← hf_hi]
        exact hMono p.T (p.T + 1) (by omega) hTp1_le
      unfold intervalHi
      omega
  · rintro ⟨hσ0, hLo, hHi⟩
    have hq0_leQ : p.q0 ≤ p.Q := by have := p.hq_ord; have := p.hq1_leQ; omega
    have hq0_le_q1 : p.q0 ≤ p.q1 := Nat.le_of_lt p.hq_ord
    have hHi_T : f p.T ≤ p.T := Nat.le_trans hHi (Nat.min_le_left _ _)
    have hHi_up : f p.T ≤ ((p.T + 1) * p.q1) / p.Q := Nat.le_trans hHi (Nat.min_le_right _ _)
    have hBound : ∀ s, s ≤ p.aMax → f s ≤ s := by
      intro s hs
      by_cases hlt : s < p.T
      · rw [hσ0.1 s hlt]; exact div_le_self_of_mul_le s p.q0 p.Q p.hQ_pos hq0_leQ
      · by_cases heq : s = p.T
        · subst heq; exact hHi_T
        · have hgt : p.T < s := by omega
          rw [hσ0.2 s hgt hs]; exact div_le_self_of_mul_le s p.q1 p.Q p.hQ_pos p.hq1_leQ
    have hRange : ∀ s, s ≤ p.aMax → f s ≤ p.aMax := fun s hs =>
      Nat.le_trans (hBound s hs) hs
    have hMono : ∀ s₁ s₂, s₁ ≤ s₂ → s₂ ≤ p.aMax → f s₁ ≤ f s₂ := by
      intro s₁ s₂ h12 h2
      by_cases hs1 : s₁ < p.T
      · rw [hσ0.1 s₁ hs1]
        by_cases hs2 : s₂ < p.T
        · rw [hσ0.1 s₂ hs2]
          exact div_mono_mul s₁ s₂ p.q0 p.q0 p.Q h12 (Nat.le_refl _)
        · by_cases heq2 : s₂ = p.T
          · subst heq2
            have hstep : (s₁ * p.q0) / p.Q ≤ intervalLo p :=
              div_mono_mul s₁ (p.T - 1) p.q0 p.q0 p.Q (by omega) (Nat.le_refl _)
            exact Nat.le_trans hstep hLo
          · rw [hσ0.2 s₂ (by omega) h2]
            exact div_mono_mul s₁ s₂ p.q0 p.q1 p.Q h12 hq0_le_q1
      · by_cases heq1 : s₁ = p.T
        · subst heq1
          by_cases heq2 : s₂ = p.T
          · subst heq2; exact Nat.le_refl _
          · rw [hσ0.2 s₂ (by omega) h2]
            have hstep : ((p.T + 1) * p.q1) / p.Q ≤ (s₂ * p.q1) / p.Q :=
              div_mono_mul (p.T + 1) s₂ p.q1 p.q1 p.Q (by omega) (Nat.le_refl _)
            exact Nat.le_trans hHi_up hstep
        · rw [hσ0.2 s₁ (by omega) (by omega), hσ0.2 s₂ (by omega) h2]
          exact div_mono_mul s₁ s₂ p.q1 p.q1 p.Q h12 (Nat.le_refl _)
    exact ⟨hσ0, hRange, hBound, hMono⟩

/-- Находка `finding_loyalty_interval_always_nonempty` (`02-llm-integration.typ` L74, L79):
при предпосылках `1 ≤ T < A_max` и `0 ≤ q₀ < q₁ ≤ Q` из L74 интервал
`[intervalLo, intervalHi]` ВСЕГДА непуст — в нём всегда лежат и `(T * q₀) / Q`,
и `(T * q₁) / Q`. Следовательно, ветвь «Пустой интервал означает конфликт» (L79)
недостижима без дополнительных ограничений сверх `σ₀` и `H`. -/
theorem finding_loyalty_interval_always_nonempty (p : LoyaltyParams) :
    intervalLo p ≤ (p.T * p.q0) / p.Q ∧ (p.T * p.q0) / p.Q ≤ intervalHi p ∧
    intervalLo p ≤ (p.T * p.q1) / p.Q ∧ (p.T * p.q1) / p.Q ≤ intervalHi p ∧
    intervalLo p ≤ intervalHi p := by
  have hq0_leQ : p.q0 ≤ p.Q := by have := p.hq_ord; have := p.hq1_leQ; omega
  have hq0_le_q1 : p.q0 ≤ p.q1 := Nat.le_of_lt p.hq_ord
  have h1 : intervalLo p ≤ (p.T * p.q0) / p.Q :=
    div_mono_mul (p.T - 1) p.T p.q0 p.q0 p.Q (by omega) (Nat.le_refl _)
  have h2_T : (p.T * p.q0) / p.Q ≤ p.T := div_le_self_of_mul_le p.T p.q0 p.Q p.hQ_pos hq0_leQ
  have h2_hi : (p.T * p.q0) / p.Q ≤ ((p.T + 1) * p.q1) / p.Q :=
    div_mono_mul p.T (p.T + 1) p.q0 p.q1 p.Q (by omega) hq0_le_q1
  have h2 : (p.T * p.q0) / p.Q ≤ intervalHi p := Nat.le_min.mpr ⟨h2_T, h2_hi⟩
  have h3 : intervalLo p ≤ (p.T * p.q1) / p.Q :=
    div_mono_mul (p.T - 1) p.T p.q0 p.q1 p.Q (by omega) hq0_le_q1
  have h4_T : (p.T * p.q1) / p.Q ≤ p.T := div_le_self_of_mul_le p.T p.q1 p.Q p.hQ_pos p.hq1_leQ
  have h4_hi : (p.T * p.q1) / p.Q ≤ ((p.T + 1) * p.q1) / p.Q :=
    div_mono_mul p.T (p.T + 1) p.q1 p.q1 p.Q (by omega) (Nat.le_refl _)
  have h4 : (p.T * p.q1) / p.Q ≤ intervalHi p := Nat.le_min.mpr ⟨h4_T, h4_hi⟩
  exact ⟨h1, h2, h3, h4, Nat.le_trans h1 h2⟩

/-- Точные расчётные значения базовой таблицы (`generated/loyalty.typ`):
`(9999 → 99/99), (10000 → 100/200), (10001 → 200/200)` и интервал `[99, 200]` (102 значения). -/
theorem base_loyalty_boundary_values :
    fStrict 10000 100 200 10000 9999  = 99  ∧
    fIncl   10000 100 200 10000 9999  = 99  ∧
    fStrict 10000 100 200 10000 10000 = 100 ∧
    fIncl   10000 100 200 10000 10000 = 200 ∧
    fStrict 10000 100 200 10000 10001 = 200 ∧
    fIncl   10000 100 200 10000 10001 = 200 ∧
    intervalLo (baseParams 12001 (by omega)) = 99 ∧
    intervalHi (baseParams 12001 (by omega)) = 200 := by
  decide

/-- Точные расчётные значения обновлённой таблицы (`generated/loyalty-updated.typ`):
`(11999 → 119/119), (12000 → 120/240), (12001 → 240/240)`. -/
theorem updated_loyalty_boundary_values :
    fStrict 12000 100 200 10000 11999 = 119 ∧
    fIncl   12000 100 200 10000 11999 = 119 ∧
    fStrict 12000 100 200 10000 12000 = 120 ∧
    fIncl   12000 100 200 10000 12000 = 240 ∧
    fStrict 12000 100 200 10000 12001 = 240 ∧
    fIncl   12000 100 200 10000 12001 = 240 := by
  decide

/-- Единственность допустимого решения для полной спецификации `σ₁` (`01-co-design.typ` L70). -/
theorem sigma1_unique (p : LoyaltyParams) (f g : Nat → Nat)
    (hf : satisfiesSigma1 p f) (hg : satisfiesSigma1 p g) :
    ∀ s, s ≤ p.aMax → f s = g s := by
  intro s hs
  rw [hf s hs, hg s hs]

/-- Подтверждение `01-co-design.typ` L63: из `q₀ < q₁` и `T > 0` после округления вниз
различие `fStrict(T) ≠ fIncl(T)` не следует. -/
theorem rounding_can_collapse_ambiguity :
    let T := 1; let q0 := 100; let q1 := 200; let Q := 10000
    T > 0 ∧ q0 < q1 ∧ q1 ≤ Q ∧
    fStrict T q0 q1 Q T = fIncl T q0 q1 Q T := by
  decide

/-!
## РБНФ-грамматика (`01-co-design.typ` L74–81)
-/

structure ParsedRule where
  op : CmpOp
  T  : Nat
  q1 : Nat
  q0 : Nat
  deriving DecidableEq, Repr

def parseDigits (s : String) : Option Nat :=
  let cs := s.toList
  if cs.isEmpty then none
  else if cs.all (fun c => '0' ≤ c && c ≤ '9') then
    some (cs.foldl (fun acc c => acc * 10 + (c.toNat - '0'.toNat)) 0)
  else none

/-- Разбор правила строго по РБНФ `01-co-design.typ` L74–81. -/
def parseLoyaltyRuleTokens (toks : List String) (endsSemi : Bool) : Option ParsedRule :=
  if !endsSemi then none
  else
    match toks with
    | ["начислять", "если", "сумма", opStr, tStr, "ставка", q1Str, "иначе", q0Str] =>
      let op? := match opStr with
        | ">"  => some CmpOp.gt
        | ">=" => some CmpOp.ge
        | _    => none
      match op?, parseDigits tStr, parseDigits q1Str, parseDigits q0Str with
      | some op, some T, some q1, some q0 => some ⟨op, T, q1, q0⟩
      | _, _, _, _ => none
    | _ => none

def parseLoyaltyRule (input : String) : Option ParsedRule :=
  let trimmed := input.trimAscii.toString
  if !trimmed.endsWith ";" then none
  else
    let body := (trimmed.dropEnd 1).toString
    let toks := (body.splitOn " ").filter (fun t => !t.isEmpty)
    parseLoyaltyRuleTokens toks true

/-- Канонический пример из `01-co-design.typ` L85 разбирается корректно. -/
theorem parse_canonical_rule :
    parseLoyaltyRuleTokens ["начислять", "если", "сумма", ">", "10000", "ставка", "200", "иначе", "100"] true =
      some ⟨.gt, 10000, 200, 100⟩ := by
  decide

/-- Грамматика допускает нестрогий оператор `>=`, нарушающий `σ₁` (`01-co-design.typ` L87). -/
theorem grammar_accepts_wrong_operator :
    parseLoyaltyRuleTokens ["начислять", "если", "сумма", ">=", "10000", "ставка", "200", "иначе", "100"] true =
      some ⟨.ge, 10000, 200, 100⟩ ∧
    fIncl 10000 100 200 10000 10000 ≠ fStrict 10000 100 200 10000 10000 := by
  decide

/-!
## Дефекты реализации `tools/thesis_dsl/loyalty.py` (L9–18) относительно спецификации главы 3

В `tools/thesis_dsl/loyalty.py`:
```python
if any(type(value) is not int or value <= 0 for value in (
    rule.threshold, rule.base_rate, rule.high_rate, rule.denominator
)):
    raise ValueError(...)
rate = rule.high_rate if amount > rule.threshold else rule.base_rate
return amount * rate // rule.denominator
```
-/

/-- Точная модель валидации параметров в `tools/thesis_dsl/loyalty.py` L13–16. -/
def pyLoyaltyValid (T q0 q1 Q : Nat) : Bool :=
  (T > 0) && (q0 > 0) && (q1 > 0) && (Q > 0)

/-- Точная модель вычисления `bonus` в `tools/thesis_dsl/loyalty.py` L17–18. -/
def pyBonus (T q0 q1 Q amount : Nat) : Nat :=
  let rate := if amount > T then q1 else q0
  (amount * rate) / Q

/-- Баг 1 (`tools/thesis_dsl/loyalty.py` L13–16):
текст (`01-co-design.typ` L32) явно разрешает `0 ≤ q₀ < q₁ ≤ Q` (в частности, `q₀ = 0`),
а `loyalty.py` отвергает `q₀ = 0`. -/
theorem error_loyalty_py_rejects_zero_base_rate :
    let T := 10000; let q0 := 0; let q1 := 200; let Q := 10000
    (1 ≤ T ∧ 0 ≤ q0 ∧ q0 < q1 ∧ q1 ≤ Q) ∧
    pyLoyaltyValid T q0 q1 Q = false := by
  decide

/-- Баг 2 (`tools/thesis_dsl/loyalty.py` L13–16):
`loyalty.py` не проверяет `q₀ < q₁` (и даже `q₀ ≤ q₁`), поэтому принимает немонотонные ставки
`q₀ = 200, q₁ = 100`, нарушающие инвариант монотонности `φ₄` (`01-co-design.typ` L46–48). -/
theorem error_loyalty_py_accepts_nonmonotone_rates :
    let T := 10000; let q0 := 200; let q1 := 100; let Q := 10000
    pyLoyaltyValid T q0 q1 Q = true ∧
    pyBonus T q0 q1 Q 10000 = 200 ∧
    pyBonus T q0 q1 Q 10001 = 100 ∧
    pyBonus T q0 q1 Q 10000 > pyBonus T q0 q1 Q 10001 := by
  decide

/-- Баг 3 (`tools/thesis_dsl/loyalty.py` L13–16):
`loyalty.py` не проверяет `q₁ ≤ Q`, поэтому принимает `q₁ = 20000, Q = 10000`,
нарушая инвариант ограниченности `φ₃: 0 ≤ b ≤ s` (`01-co-design.typ` L43). -/
theorem error_loyalty_py_accepts_rate_over_denominator :
    let T := 10000; let q0 := 100; let q1 := 20000; let Q := 10000
    pyLoyaltyValid T q0 q1 Q = true ∧
    pyBonus T q0 q1 Q 10001 = 20002 ∧
    pyBonus T q0 q1 Q 10001 > 10001 := by
  decide

/-- Исправленная валидация параметров в `tools/thesis_dsl/loyalty.py`:
`T > 0`, `Q > 0`, `0 ≤ q₀ < q₁ ≤ Q` (для `Nat` условие `0 ≤ q₀` автоматически истинно). -/
def pyLoyaltyValidFixed (T q0 q1 Q : Nat) : Bool :=
  (T > 0) && (Q > 0) && (q0 < q1) && (q1 ≤ Q)

/-- Исправленная валидация принимает допустимую текстом ставку `q₀ = 0`. -/
theorem loyalty_py_fixed_accepts_zero_base_rate :
    pyLoyaltyValidFixed 10000 0 200 10000 = true := by
  decide

/-- Исправленная валидация гарантирует инвариант ограниченности `φ₃: bonus(s) ≤ s`. -/
theorem loyalty_py_fixed_enforces_phi3 (T q0 q1 Q s : Nat)
    (hv : pyLoyaltyValidFixed T q0 q1 Q = true) :
    pyBonus T q0 q1 Q s ≤ s := by
  simp only [pyLoyaltyValidFixed, Bool.and_eq_true, decide_eq_true_eq] at hv
  rcases hv with ⟨⟨⟨_, hQ⟩, hord⟩, hq1Q⟩
  unfold pyBonus
  by_cases hgt : s > T
  · simp only [hgt, ↓reduceIte]
    exact div_le_self_of_mul_le s q1 Q hQ hq1Q
  · simp only [hgt, ↓reduceIte]
    exact div_le_self_of_mul_le s q0 Q hQ (by omega)

/-- Исправленная валидация гарантирует инвариант монотонности `φ₄`. -/
theorem loyalty_py_fixed_enforces_phi4 (T q0 q1 Q s₁ s₂ : Nat)
    (hv : pyLoyaltyValidFixed T q0 q1 Q = true) (h12 : s₁ ≤ s₂) :
    pyBonus T q0 q1 Q s₁ ≤ pyBonus T q0 q1 Q s₂ := by
  simp only [pyLoyaltyValidFixed, Bool.and_eq_true, decide_eq_true_eq] at hv
  rcases hv with ⟨⟨⟨_, _⟩, hord⟩, _⟩
  unfold pyBonus
  by_cases h1 : s₁ > T <;> by_cases h2 : s₂ > T
  · simp only [h1, h2, ↓reduceIte]; exact div_mono_mul s₁ s₂ q1 q1 Q h12 (Nat.le_refl _)
  · omega
  · simp only [h1, h2, ↓reduceIte]; exact div_mono_mul s₁ s₂ q0 q1 Q h12 (Nat.le_of_lt hord)
  · simp only [h1, h2, ↓reduceIte]; exact div_mono_mul s₁ s₂ q0 q0 Q h12 (Nat.le_refl _)

end Disser.Chapter3.Loyalty
