import Disser.Chapter1
import Disser.Chapter3.GenerateAndGuard
import Disser.Chapter3.Loyalty

namespace Disser.Chapter3.DSLReliability

/-!
# Глава 3 (раздел 3.6): Как ПОЯ повышает надёжность ИИ-генерации кода

Формализованы 7 механизмов повышения надёжности генерации кода с помощью
предметно-ориентированного языка (`ПОЯ = ⟨АС, КС, Сем, Огр⟩`) и 4 формальные
границы применимости. Модуль самодостаточен: без `sorry` и пользовательских аксиом.
-/

open Disser.Chapter1
open Disser.Chapter3.GenerateAndGuard

/-!
## Механизм 1: перенос критичной логики из вероятностного генератора в проверенное ядро
-/

/-- Семантическое ядро ПОЯ: статический предикат ограничений `valid` (`Огр`),
детерминированный интерпретатор `interp` (`Сем`) и предметный инвариант `kernelInv`. -/
structure SemanticKernel (AST In Out : Type) where
  valid     : AST → Prop
  interp    : {a : AST // valid a} → In → Out
  kernelInv : In → Out → Prop
  kernel_sound : ∀ (a : {a : AST // valid a}) (x : In), kernelInv x (interp a x)

/-- Универсальная защищённая функция приёмки с разрешимым валидатором ограничений `Огр`. -/
def acceptWithKernel {Prompt AST In Out : Type}
    (K : SemanticKernel AST In Out)
    (checkOgr : AST → Bool)
    (hCheck : ∀ a, checkOgr a = true ↔ K.valid a)
    (gen : Prompt → Option AST)
    (p : Prompt) : Option {a : AST // K.valid a} :=
  match gen p with
  | none   => none
  | some a =>
    match h : checkOgr a with
    | true  => some ⟨a, (hCheck a).mp h⟩
    | false => none

/-- Теорема 1 (перенос гарантии в ядро): для ЛЮБОГО генератора `gen`,
если кандидат прошёл разрешимый валидатор `checkOgr`, то результат интерпретации
удовлетворяет инварианту `kernelInv` на всех входах `x`. -/
theorem mechanism1_kernel_invariant_for_any_llm {Prompt AST In Out : Type}
    (K : SemanticKernel AST In Out)
    (checkOgr : AST → Bool)
    (hCheck : ∀ a, checkOgr a = true ↔ K.valid a)
    (gen : Prompt → Option AST)
    (p : Prompt) (a : {a : AST // K.valid a})
    (_hacc : acceptWithKernel K checkOgr hCheck gen p = some a) :
    ∀ x : In, K.kernelInv x (K.interp a x) := by
  intro x
  exact K.kernel_sound a x

/-!
## Механизм 2: явная фиксация краевых соглашений в конструкциях ПОЯ
-/

/-- Конкретные краевые соглашения предметной области (по образцу программы лояльности). -/
structure DomainConventions where
  /-- Включать ли равенство `s = T` в повышенную ставку (`true` = `>=`, `false` = `>`). -/
  inclusiveThreshold : Bool
  /-- Сохранять ли строку при неопределённом значении `0 → 0`. -/
  keepZeroZero       : Bool
  deriving DecidableEq, Repr

/-- Поведение на границе `s = T` для заданного соглашения. -/
def evalAtThreshold (conv : DomainConventions) (T q0 q1 Q : Nat) : Nat :=
  if conv.inclusiveThreshold then (T * q1) / Q else (T * q0) / Q

/-- Теорема 2: при совпадении соглашений ПОЯ с эталоном эксперта расхождение
на граничном входе равно нулю; при отсутствии соглашения альтернативная трактовка
даёт наблюдаемое расхождение (свидетель `Amb_B`). -/
theorem mechanism2_dsl_eliminates_convention_drift
    (expert dsl : DomainConventions) (hEq : dsl = expert)
    (T q0 q1 Q : Nat) :
    evalAtThreshold dsl T q0 q1 Q = evalAtThreshold expert T q0 q1 Q ∧
    ∃ (alt : DomainConventions),
      evalAtThreshold alt 10000 100 200 10000 ≠
      evalAtThreshold ⟨false, true⟩ 10000 100 200 10000 := by
  refine ⟨by rw [hEq], ⟨true, true⟩, by decide⟩

/-!
## Механизм 3: сужение пространства поиска и невыразимость недопустимых состояний
-/

/-- Компилятор из допустимого подтипа `АС` с `Огр` в целевую платформу,
исключающий множество недопустимых состояний `Bad`. -/
structure SafeCompiler (AST Target : Type) where
  valid   : AST → Prop
  Bad     : Target → Prop
  compile : {a : AST // valid a} → Target
  no_bad  : ∀ a, ¬ Bad (compile a)

/-- Теорема 3: ни одна принятая программа ПОЯ не компилируется в недопустимое состояние `Bad`. -/
theorem mechanism3_illegal_states_unrepresentable {AST Target : Type}
    (C : SafeCompiler AST Target) (a : {a : AST // C.valid a}) :
    ¬ C.Bad (C.compile a) :=
  C.no_bad a

/-!
## Механизм 4: сочетание ограниченного декодирования и независимого валидатора `Огр`
-/

/-- Теорема 4: ограниченное декодирование обеспечивает синтаксический разбор `parse t = some a`,
но само по себе не гарантирует `valid a`. В сочетании с разрешимым валидатором `checkOgr`
всякий принятый кандидат удовлетворяет как `valid a`, так и инварианту ядра `kernelInv`. -/
theorem mechanism4_constrained_plus_validator {Token AST In Out : Type}
    (K : SemanticKernel AST In Out)
    (parse : List Token → Option AST)
    (checkOgr : AST → Bool)
    (hCheck : ∀ a, checkOgr a = true ↔ K.valid a)
    (t : List Token) (a : AST)
    (_hparse : parse t = some a)
    (hval : checkOgr a = true) :
    K.valid a ∧ (∀ x : In, K.kernelInv x (K.interp ⟨a, (hCheck a).mp hval⟩ x)) := by
  have hv : K.valid a := (hCheck a).mp hval
  exact ⟨hv, fun x => K.kernel_sound ⟨a, hv⟩ x⟩

/-!
## Механизм 5: точная структурированная обратная связь и завершение цикла исправления
-/

/-- Если диагностика `diag` возвращает пустой список ровно на корректных кандидатах,
а каждый шаг исправления `repair` строго уменьшает число нарушений на некорректном
кандидате, цикл исправления завершается не более чем за `(diag a₀).length` шагов. -/
def repairLoop {AST Viol : Type}
    (diag : AST → List Viol)
    (repair : AST → AST) : Nat → AST → AST
  | 0,     a => a
  | k + 1, a => if (diag a).isEmpty then a else repairLoop diag repair k (repair a)

theorem mechanism5_monotone_repair_termination {AST Viol : Type}
    (valid : AST → Prop)
    (diag : AST → List Viol)
    (repair : AST → AST)
    (hExact : ∀ a, (diag a).isEmpty = true ↔ valid a)
    (hDec : ∀ a, (diag a).isEmpty = false → (diag (repair a)).length < (diag a).length)
    (fuel : Nat) (a : AST) (hFuel : (diag a).length ≤ fuel) :
    valid (repairLoop diag repair fuel a) := by
  induction fuel generalizing a with
  | zero =>
    have hlen : (diag a).length = 0 := by omega
    have hemp : (diag a).isEmpty = true := by
      cases hd : diag a with
      | nil => rfl
      | cons _ _ => simp [hd] at hlen
    exact (hExact a).mp hemp
  | succ k ih =>
    unfold repairLoop
    cases hemp : (diag a).isEmpty with
    | true =>
      simp only [↓reduceIte]
      exact (hExact a).mp hemp
    | false =>
      simp only [Bool.false_eq_true, ↓reduceIte]
      have hlt := hDec a hemp
      exact ih (repair a) (by omega)

/-!
## Механизм 6: отделение пробела в требованиях от ошибки реализации (`Amb_B` → `Ask`)
-/

/-- Теорема 6: при обнаружении граничной неоднозначности на этапе `Inspect`
алгоритм `Generate` возвращает адресный вопрос `Outcome.ask`, а не молчаливое принятие `Outcome.done`. -/
theorem mechanism6_ambiguity_escalates_not_guesses {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record) (q w : String)
    (hpre : ctx.launchPre spec = true)
    (hexp : ctx.expiredAt 0 = false)
    (hins : ctx.inspect spec 0 = .ambiguous q w) :
    generate spec ctx = .ask q w ∧ ∀ c r, generate spec ctx ≠ .done c r := by
  have hAsk := generate_ask_on_ambiguity spec ctx q w hpre hexp hins
  refine ⟨hAsk, ?_⟩
  intro c r hDone
  rw [hAsk] at hDone
  cases hDone

/-!
## Механизм 7: компактный конкретный синтаксис сохраняет гарантии надёжности
-/

/-- Теорема 7: биективное перекодирование конкретного синтаксиса (как перевод JSON ADSL-K
в текстовую форму) сохраняет абстрактный синтаксис, ограничения `Огр` и семантику `Сем`
при строгом уменьшении медианного числа лексем (`84 < 385` для решений агента,
`77 < 388` для эталонов). -/
theorem mechanism7_compact_syntax_preserves_reliability
    (d : DSLSpec) (CS' : Type) (e : ConcreteSyntaxEquiv d CS')
    (c : d.CS) (a : d.AS)
    (hparse : d.parse c = some a) (hogr : d.ogr a) :
    (recodeDSL d CS' e).parse (e.encode c) = some a ∧
    (recodeDSL d CS' e).sem ⟨a, hogr⟩ = d.sem ⟨a, hogr⟩ ∧
    (84 : Nat) < 385 ∧ (77 : Nat) < 388 := by
  refine ⟨?_, rfl, by decide, by decide⟩
  change d.parse (e.decode (e.encode c)) = some a
  rw [e.left_inv c]
  exact hparse

/-!
## Формальные границы применимости (4 теоремы-контрпримеры)
-/

/-- Граница 1: ошибка в самом интерпретаторе (ядре ПОЯ) тиражируется на каждую
программу, вызывающую дефектную конструкцию. -/
theorem boundary1_kernel_bug_amplification :
    let spec : Nat → Nat := fun s => if s > 10000 then (s * 200) / 10000 else (s * 100) / 10000
    let buggyInterp : Nat → Nat := fun s => if s ≥ 10000 then (s * 200) / 10000 else (s * 100) / 10000
    ∀ (programCount : Nat),
      programCount > 0 →
      (List.replicate programCount buggyInterp).all (fun f => f 10000 != spec 10000) = true := by
  intro spec buggyInterp n _
  induction n with
  | zero => rfl
  | succ k _ =>
    simp [List.replicate_succ]
    exact ⟨by decide, Or.inr (by decide)⟩

/-- Граница 2: проверка `Огр` защищает только формализованные требования.
Если предметное требование `extraReq` не следует из `valid`, существует допустимый
по `Огр` кандидат, нарушающий `extraReq`. -/
theorem boundary2_unformalized_rule_unprotected :
    ∃ (valid extraReq : Nat → Prop) (cand : Nat),
      valid cand ∧ ¬ extraReq cand := by
  -- Например, `valid` проверяет только числовой тип/неотрицательность, а `extraReq` — порог политики `x ≤ 100`.
  exact ⟨fun x => x ≥ 0, fun x => x ≤ 100, 200, by decide, by decide⟩

/-- Граница 3: если полный текстовый глоссарий фиксирует те же краевые соглашения,
что и ПОЯ, обе формы порождают одинаковую целевую семантику на всех входах. -/
theorem boundary3_complete_text_parity
    (glossaryConv dslConv : DomainConventions) (hSame : glossaryConv = dslConv) :
    ∀ T q0 q1 Q, evalAtThreshold glossaryConv T q0 q1 Q = evalAtThreshold dslConv T q0 q1 Q := by
  intro T q0 q1 Q
  rw [hSame]

/-- Граница 4 (эффект редкого языка): если генератор выдаёт синтаксически недопустимую
строку незнакомого ПОЯ (`parse t = none`), приёмка не происходит (безопасность сохраняется,
но живость генерации без примеров или ограниченного декодирования не гарантируется). -/
theorem boundary4_rare_syntax_parse_failure {Prompt Token AST In Out : Type}
    (K : SemanticKernel AST In Out)
    (checkOgr : AST → Bool)
    (hCheck : ∀ a, checkOgr a = true ↔ K.valid a)
    (parse : List Token → Option AST)
    (llmTokens : Prompt → List Token)
    (p : Prompt)
    (hFail : parse (llmTokens p) = none) :
    acceptWithKernel K checkOgr hCheck (fun q => parse (llmTokens q)) p = none := by
  simp [acceptWithKernel, hFail]

end Disser.Chapter3.DSLReliability
