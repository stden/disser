namespace Disser.Chapter1

/-!
# Глава 1: Формальные конструкции

Покрываются формальные определения из:
- `typst/parts/section1/05-dsl-approach.typ` (L41–43): `ПОЯ = ⟨АС, КС, Сем, Огр⟩`
- `typst/parts/section1/10-ai-dlc.typ` (L67): строго аддитивная иерархия правил AI-DLC
- `typst/parts/section1/10-ai-dlc.typ` (L81–82): показатель риска автономности ARS
-/

/-- Формальная модель предметно-ориентированного языка `ПОЯ = ⟨АС, КС, Сем, Огр⟩`. -/
structure DSLSpec where
  AS : Type
  CS : Type
  Target : Type
  parse : CS → Option AS
  ogr : AS → Prop
  sem : {a : AS // ogr a} → Target

/-- Биективное перекодирование конкретного синтаксиса (модель `adsl_k_text.py`). -/
structure ConcreteSyntaxEquiv (d : DSLSpec) (CS' : Type) where
  encode : d.CS → CS'
  decode : CS' → d.CS
  left_inv : ∀ c, decode (encode c) = c
  right_inv : ∀ c', encode (decode c') = c'

/-- Перенос ПОЯ на новый конкретный синтаксис при сохранении АС, Огр и Сем. -/
def recodeDSL (d : DSLSpec) (CS' : Type) (e : ConcreteSyntaxEquiv d CS') : DSLSpec :=
  { AS := d.AS
    CS := CS'
    Target := d.Target
    parse := fun c' => d.parse (e.decode c')
    ogr := d.ogr
    sem := d.sem }

/-- Биективная перекодировка конкретного синтаксиса сохраняет АС, Огр и семантику. -/
theorem concrete_syntax_invariance
    (d : DSLSpec) (CS' : Type) (e : ConcreteSyntaxEquiv d CS') (c : d.CS) :
    (recodeDSL d CS' e).parse (e.encode c) = d.parse c ∧
    (recodeDSL d CS' e).ogr = d.ogr := by
  constructor
  · change d.parse (e.decode (e.encode c)) = d.parse c
    rw [e.left_inv c]
  · rfl

/-- Значение семантики также сохраняется при биективной перекодировке. -/
theorem concrete_syntax_sem_invariance
    (d : DSLSpec) (CS' : Type) (e : ConcreteSyntaxEquiv d CS')
    (c : d.CS) (a : d.AS)
    (hparse : d.parse c = some a)
    (hogr : d.ogr a) :
    ∃ (_hparse' : (recodeDSL d CS' e).parse (e.encode c) = some a),
      (recodeDSL d CS' e).sem ⟨a, hogr⟩ = d.sem ⟨a, hogr⟩ := by
  refine ⟨?_, rfl⟩
  change d.parse (e.decode (e.encode c)) = some a
  rw [e.left_inv c]
  exact hparse

/-- Контрпример: успешный грамматический разбор `parse c = some a` не влечёт
выполнения статических ограничений `ogr a`. -/
theorem grammar_does_not_imply_constraints :
    ∃ (d : DSLSpec) (c : d.CS) (a : d.AS), d.parse c = some a ∧ ¬ d.ogr a := by
  let d : DSLSpec :=
    { AS := Nat
      CS := Nat
      Target := Nat
      parse := fun x => some x
      ogr := fun x => x > 0
      sem := fun x => x.val }
  exact ⟨d, 0, 0, rfl, by decide⟩

/-!
## Показатель риска автономности (ARS)

Формула из `typst/parts/section1/10-ai-dlc.typ` (L81–82):
`ARS = 100 · (0.20·IAE + 0.30·CSU + 0.25·VE + 0.15·R + 0.10·UA)`,
где каждая компонента принадлежит `[0, 1]`.

Для точной безпогрешностей целочисленной арифметики масштабируем каждую компоненту
на 100 (`0..100`), тогда `arsScaled = 20*iae + 30*csu + 25*ve + 15*r + 10*ua`
представляет `ARS` в сотых долях (`ARS = arsScaled / 100`).
-/

structure ARSInput where
  iae : Nat
  csu : Nat
  ve  : Nat
  r   : Nat
  ua  : Nat
  h_iae : iae ≤ 100
  h_csu : csu ≤ 100
  h_ve  : ve  ≤ 100
  h_r   : r   ≤ 100
  h_ua  : ua  ≤ 100

def arsWeightSum : Nat := 20 + 30 + 25 + 15 + 10

theorem ars_weights_sum_to_100 : arsWeightSum = 100 := by decide

def arsScaled (x : ARSInput) : Nat :=
  20 * x.iae + 30 * x.csu + 25 * x.ve + 15 * x.r + 10 * x.ua

theorem ars_bounds (x : ARSInput) : 0 ≤ arsScaled x ∧ arsScaled x ≤ 10000 := by
  have h1 := x.h_iae
  have h2 := x.h_csu
  have h3 := x.h_ve
  have h4 := x.h_r
  have h5 := x.h_ua
  unfold arsScaled
  omega

theorem ars_monotone (x y : ARSInput)
    (h1 : x.iae ≤ y.iae) (h2 : x.csu ≤ y.csu) (h3 : x.ve ≤ y.ve)
    (h4 : x.r ≤ y.r) (h5 : x.ua ≤ y.ua) :
    arsScaled x ≤ arsScaled y := by
  unfold arsScaled
  omega

/-- Целочисленный диапазон «почти прямого» исполнения `0–20` (в сотых долях `≤ 2000`). -/
def inBand0to20 (s : Nat) : Prop := s ≤ 2000

/-- Следующий целочисленный диапазон `21–40` (в сотых долях `2100 ≤ s ≤ 4000`). -/
def inBand21to40 (s : Nat) : Prop := 2100 ≤ s ∧ s ≤ 4000

/-- Дефект спецификации: при `IAE = 0.25, CSU = 0.52, VE = R = UA = 0` значение
`ARS = 20.6` (`arsScaled = 2060`), которое попадает строго между целочисленными
диапазонами `0–20` и `21–40`, поскольку в тексте не заданы правило округления
или вещественные полуинтервалы. -/
theorem error_ars_band_gap :
    ∃ x : ARSInput,
      arsScaled x = 2060 ∧ ¬ inBand0to20 (arsScaled x) ∧ ¬ inBand21to40 (arsScaled x) := by
  let x : ARSInput :=
    { iae := 25, csu := 52, ve := 0, r := 0, ua := 0
      h_iae := by decide, h_csu := by decide, h_ve := by decide
      h_r := by decide, h_ua := by decide }
  refine ⟨x, ?_, ?_, ?_⟩
  · decide
  · unfold inBand0to20; decide
  · unfold inBand21to40; decide

/-- Исправленная классификация ARS по полуинтервалам без разрывов:
`[0, 20]`, `(20, 40]`, `(40, 60]`, `(60, 80]`, `(80, 100]` (в сотых долях). -/
def arsBand (s : Nat) : Option Nat :=
  if s ≤ 2000 then some 1
  else if s ≤ 4000 then some 2
  else if s ≤ 6000 then some 3
  else if s ≤ 8000 then some 4
  else if s ≤ 10000 then some 5
  else none

/-- Верификация исправления: каждый допустимый вход ARS попадает ровно в один диапазон
(`1..5`), включая прежнее пограничное значение `20.6` → диапазон `2`. -/
theorem arsBand_total_partition (x : ARSInput) :
    ∃ b : Nat, 1 ≤ b ∧ b ≤ 5 ∧ arsBand (arsScaled x) = some b := by
  have hb := (ars_bounds x).2
  unfold arsBand
  split
  · exact ⟨1, by omega, by omega, rfl⟩
  · split
    · exact ⟨2, by omega, by omega, rfl⟩
    · split
      · exact ⟨3, by omega, by omega, rfl⟩
      · split
        · exact ⟨4, by omega, by omega, rfl⟩
        · exact ⟨5, by omega, by omega, by simp⟩

theorem arsBand_2060_eq_2 : arsBand 2060 = some 2 := by decide

/-!
## Строго аддитивная иерархия правил AI-DLC

`typst/parts/section1/10-ai-dlc.typ` (L67):
цепочка «организация — команда — проект — фаза — стадия» имеет строго аддитивную
семантику: применимые правила объединяются, конфликтующее узкое правило отклоняется.
-/

inductive RuleLevel where
  | org
  | team
  | project
  | phase
  | stage
  deriving DecidableEq, Repr

def RuleLevel.rank : RuleLevel → Nat
  | .org     => 0
  | .team    => 1
  | .project => 2
  | .phase   => 3
  | .stage   => 4

def RuleLevel.narrower (a b : RuleLevel) : Prop := b.rank < a.rank

theorem ruleLevel_strict_chain :
    RuleLevel.org.rank < RuleLevel.team.rank ∧
    RuleLevel.team.rank < RuleLevel.project.rank ∧
    RuleLevel.project.rank < RuleLevel.phase.rank ∧
    RuleLevel.phase.rank < RuleLevel.stage.rank := by
  decide

/-- Правило задаётся ключом и требуемым значением. -/
structure Rule where
  key : Nat
  value : Nat
  deriving DecidableEq, Repr

/-- Две записи конфликтуют, если относятся к одному ключу с разными значениями. -/
def conflicts (r1 r2 : Rule) : Bool :=
  (r1.key == r2.key) && (r1.value != r2.value)

/-- Аддитивное добавление узкого правила: конфликтующее правило отклоняется. -/
def addRuleStrict (base : List Rule) (candidate : Rule) : List Rule :=
  if base.any (fun r => conflicts r candidate) then base else candidate :: base

/-- При строгом аддитивном объединении все ранее принятые правила сохраняются. -/
theorem additive_merge_preserves_base (base : List Rule) (cand : Rule) (r : Rule)
    (hr : r ∈ base) :
    r ∈ addRuleStrict base cand := by
  unfold addRuleStrict
  split
  · exact hr
  · exact List.mem_cons_of_mem cand hr

/-- Если кандидат конфликтует с правилом из базового уровня, он отклоняется. -/
theorem additive_merge_rejects_conflict (base : List Rule) (cand : Rule)
    (h : base.any (fun r => conflicts r cand) = true) :
    addRuleStrict base cand = base := by
  unfold addRuleStrict
  simp [h]

/-- Множественная свёртка узких правил сохраняет все правила родительских уровней. -/
def mergeRulesStrict (base : List Rule) (narrower : List Rule) : List Rule :=
  narrower.foldl addRuleStrict base

theorem mergeRulesStrict_preserves_base (base narrower : List Rule) (r : Rule)
    (hr : r ∈ base) :
    r ∈ mergeRulesStrict base narrower := by
  unfold mergeRulesStrict
  induction narrower generalizing base with
  | nil => exact hr
  | cons c cs ih =>
    exact ih (addRuleStrict base c) (additive_merge_preserves_base base c r hr)

end Disser.Chapter1
