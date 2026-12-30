namespace Disser.Chapter3.GenerateAndGuard

/-!
# Глава 3: Алгоритм `Generate` и защита проверяющего контура

Покрываются:
- `typst/parts/section3/02-llm-integration.typ` (L24–88)
- `typst/parts/section3/05-guarded-process.typ` (L1–23)
-/

/-!
## Алгоритм `Generate(spec, context)` с 4 исходами
-/

inductive InspectKind where
  | ok
  | unknown (reason : String)
  | conflict (reason : String)
  | missing (question evidence : String)
  | ambiguous (question witness : String)
  deriving DecidableEq, Repr

inductive ValidateKind (Record : Type) where
  | pass (record : Record)
  | unknown (reason : String)
  | semanticGap (question evidence : String)
  | fail (reason evidence : String)
  deriving DecidableEq, Repr

inductive Outcome (Code Record : Type) where
  | done (code : Code) (record : Record)
  | ask (question evidence : String)
  | reject (reason : String)
  | unknown (reason : String)
  deriving DecidableEq, Repr

structure Proposal (Code : Type) where
  code    : Code
  timeout : Bool
  deriving DecidableEq, Repr

structure FrozenAttempt (Code : Type) where
  code     : Code
  reason   : String
  evidence : String
  deriving DecidableEq, Repr

structure GenContext (Spec Code Record : Type) where
  maxAttempts : Nat
  timeBudget  : Nat
  launchPre   : Spec → Bool
  inspect     : Spec → Nat → InspectKind
  propose     : Spec → List (FrozenAttempt Code) → Nat → Proposal Code
  validate    : Code → Spec → Nat → ValidateKind Record
  /-- Монотонный счётчик времени после вызова операции (0 = бюджет не истёк). -/
  expiredAt   : Nat → Bool

/-- Внутренний цикл `for attempt in 1..context.N` (`02-llm-integration.typ` L49–65). -/
def generateLoop {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (remaining step : Nat) (history : List (FrozenAttempt Code)) : Outcome Code Record :=
  match remaining with
  | 0 => .unknown "attempt budget"
  | k + 1 =>
    if ctx.expiredAt (step * 3) then .unknown "budget"
    else
      let prop := ctx.propose spec history step
      if ctx.expiredAt (step * 3 + 1) then .unknown "budget"
      else if prop.timeout then .unknown "generation"
      else
        match ctx.validate prop.code spec step with
        | res =>
          if ctx.expiredAt (step * 3 + 2) then .unknown "budget"
          else
            match res with
            | .unknown reason => .unknown reason
            | .semanticGap q ev => .ask q ev
            | .pass rec => .done prop.code rec
            | .fail reason ev =>
              let history' := history ++ [⟨prop.code, reason, ev⟩]
              generateLoop spec ctx k (step + 1) history'

/-- Алгоритм `Generate(spec, context)` (`02-llm-integration.typ` L36–65). -/
def generate {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record) : Outcome Code Record :=
  if !ctx.launchPre spec then .reject "launch precondition"
  else
    let state := ctx.inspect spec 0
    if ctx.expiredAt 0 then .unknown "budget"
    else
      match state with
      | .unknown r     => .unknown r
      | .conflict r    => .reject r
      | .missing q ev  => .ask q ev
      | .ambiguous q w => .ask q w
      | .ok            => generateLoop spec ctx ctx.maxAttempts 1 []

private theorem generateLoop_done_implies_validate_pass {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (remaining step : Nat) (history : List (FrozenAttempt Code))
    (c : Code) (rec : Record)
    (h : generateLoop spec ctx remaining step history = .done c rec) :
    ∃ s, ctx.validate c spec s = .pass rec ∧ ctx.expiredAt (s * 3 + 2) = false := by
  induction remaining generalizing step history with
  | zero =>
    simp [generateLoop] at h
  | succ k ih =>
    unfold generateLoop at h
    cases h1 : ctx.expiredAt (step * 3) with
    | true => simp [h1] at h
    | false =>
      simp only [h1, Bool.false_eq_true, ↓reduceIte] at h
      cases h2 : ctx.expiredAt (step * 3 + 1) with
      | true => simp [h2] at h
      | false =>
        simp only [h2, Bool.false_eq_true, ↓reduceIte] at h
        cases hto : (ctx.propose spec history step).timeout with
        | true => simp [hto] at h
        | false =>
          simp only [hto, Bool.false_eq_true, ↓reduceIte] at h
          cases h3 : ctx.expiredAt (step * 3 + 2) with
          | true => simp [h3] at h
          | false =>
            simp only [h3, Bool.false_eq_true, ↓reduceIte] at h
            cases hv : ctx.validate (ctx.propose spec history step).code spec step with
            | unknown r => simp [hv] at h
            | semanticGap q ev => simp [hv] at h
            | pass r =>
              simp [hv] at h
              rcases h with ⟨hc, hr⟩
              subst hc; subst hr
              exact ⟨step, hv, h3⟩
            | fail r ev =>
              simp [hv] at h
              exact ih (step + 1) (history ++ [⟨(ctx.propose spec history step).code, r, ev⟩]) h

/-- Главный контракт `Generate` (`02-llm-integration.typ` L30–31, `04-transformations.typ` L65–66):
исход `Done(c, rec)` гарантирует выполнение предусловия запуска, прохождение `Inspect`,
независимую успешную проверку `Validate(c, spec) = pass rec` и неистёкший бюджет времени. -/
theorem generate_done_contract {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (c : Code) (rec : Record)
    (h : generate spec ctx = .done c rec) :
    ctx.launchPre spec = true ∧
    ctx.inspect spec 0 = .ok ∧
    ctx.expiredAt 0 = false ∧
    ∃ s, ctx.validate c spec s = .pass rec ∧ ctx.expiredAt (s * 3 + 2) = false := by
  unfold generate at h
  cases hpre : ctx.launchPre spec with
  | false => simp [hpre] at h
  | true =>
    simp [hpre] at h
    cases hexp : ctx.expiredAt 0 with
    | true => simp [hexp] at h
    | false =>
      simp [hexp] at h
      cases hins : ctx.inspect spec 0 with
      | unknown r => simp [hins] at h
      | conflict r => simp [hins] at h
      | missing q ev => simp [hins] at h
      | ambiguous q w => simp [hins] at h
      | ok =>
        simp [hins] at h
        refine ⟨rfl, rfl, rfl, ?_⟩
        exact generateLoop_done_implies_validate_pass spec ctx ctx.maxAttempts 1 [] c rec h

/-- При нарушении предусловия запуска возвращается `Reject("launch precondition")`. -/
theorem generate_reject_on_bad_precondition {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (hpre : ctx.launchPre spec = false) :
    generate spec ctx = .reject "launch precondition" := by
  simp [generate, hpre]

/-- При обнаружении неоднозначности в `Inspect` возвращается `Ask(q, w)`. -/
theorem generate_ask_on_ambiguity {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record) (q w : String)
    (hpre : ctx.launchPre spec = true)
    (hexp : ctx.expiredAt 0 = false)
    (hins : ctx.inspect spec 0 = .ambiguous q w) :
    generate spec ctx = .ask q w := by
  simp [generate, hpre, hexp, hins]

/-- При истечении бюджета на этапе `Inspect` возвращается `Unknown("budget")`. -/
theorem generate_unknown_on_timeout {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (hpre : ctx.launchPre spec = true)
    (hexp : ctx.expiredAt 0 = true) :
    generate spec ctx = .unknown "budget" := by
  simp [generate, hpre, hexp]

/-- При `N = 0` цикл сразу завершается `Unknown("attempt budget")`. -/
theorem generate_zero_attempts_unknown {Spec Code Record : Type}
    (spec : Spec) (ctx : GenContext Spec Code Record)
    (hpre : ctx.launchPre spec = true)
    (hexp : ctx.expiredAt 0 = false)
    (hins : ctx.inspect spec 0 = .ok)
    (hN : ctx.maxAttempts = 0) :
    generate spec ctx = .unknown "attempt budget" := by
  simp [generate, hpre, hexp, hins, hN, generateLoop]

/-- Пробел псевдокода `Generate` (`02-llm-integration.typ` L52–56):
в псевдокоде проверяется только `code.timeout`; при ином сбое `Propose`
(например, ошибка API или неразбираемый формат ответа), флаг `timeout = false`,
поэтому алгоритм не возвращает `Unknown`, а передаёт пустой/ошибочный кандидат
в `Validate`, напрасно расходуя попытку из бюджета `N`. -/
inductive ProposeStatus where
  | ok (code : Nat)
  | timeout
  | apiError
  deriving DecidableEq, Repr

/-- Модель проверки L55 (`if code.timeout: return Unknown("generation")`). -/
def pseudoCodeHandlesProposeFailure (st : ProposeStatus) : Bool :=
  match st with
  | .timeout  => true
  | .ok _     => false
  | .apiError => false

theorem error_generate_propose_non_timeout_failure :
    pseudoCodeHandlesProposeFailure .apiError = false := by
  decide

/-- Исправленная проверка сбоев `Propose` (`if code.timeout ...; if code.failed ...`). -/
def pseudoCodeHandlesProposeFailureFixed (st : ProposeStatus) : Bool :=
  match st with
  | .timeout  => true
  | .apiError => true
  | .ok _     => false

theorem generate_fixed_handles_non_timeout_failure (st : ProposeStatus)
    (hfail : st ≠ .ok 0 ∧ ∀ c, st ≠ .ok c) :
    pseudoCodeHandlesProposeFailureFixed st = true := by
  cases st with
  | timeout  => rfl
  | apiError => rfl
  | ok c     => exact absurd rfl (hfail.2 c)

/-- Атомарная проверка актуальности базового снимка перед принятием (устранение TOCTOU). -/
def finalizeWithSnapshotCheck {Code Record : Type}
    (snapshotCurrent : Bool) (out : Outcome Code Record) : Outcome Code Record :=
  match out with
  | .done c r => if snapshotCurrent then .done c r else .unknown "stale snapshot"
  | other     => other

theorem generate_atomic_done_implies_current_snapshot {Code Record : Type}
    (snapshotCurrent : Bool) (out : Outcome Code Record) (c : Code) (r : Record)
    (h : finalizeWithSnapshotCheck snapshotCurrent out = .done c r) :
    snapshotCurrent = true ∧ out = .done c r := by
  cases out with
  | done c' r' =>
    cases hs : snapshotCurrent with
    | false => simp [finalizeWithSnapshotCheck, hs] at h
    | true =>
      simp [finalizeWithSnapshotCheck, hs] at h
      rcases h with ⟨rfl, rfl⟩
      exact ⟨rfl, rfl⟩
  | ask q e => simp [finalizeWithSnapshotCheck] at h
  | reject reason => simp [finalizeWithSnapshotCheck] at h
  | unknown reason => simp [finalizeWithSnapshotCheck] at h

theorem generate_atomic_stale_returns_unknown {Code Record : Type}
    (c : Code) (r : Record) :
    finalizeWithSnapshotCheck false (.done c r) = .unknown "stale snapshot" := by
  rfl

/-!
## Защита проверяющего контура (`05-guarded-process.typ`)
-/

/-- Состояние репозитория как отображение идентификатора файла в его содержимое. -/
abbrev RepoState := Nat → Nat

/-- Ограниченная область записи: доверенный исполнитель отклоняет любые правки вне `writeScope`. -/
def applyScopedWrite (writeScope : Nat → Bool) (cur proposed : RepoState) : RepoState :=
  fun path => if writeScope path then proposed path else cur path

/-- Теорема изоляции: если `writeScope` и `protectedScope` не пересекаются,
все защищённые файлы (спецификации, оракул, валидаторы) остаются неизменными. -/
theorem write_scope_preserves_protected (writeScope protectedScope : Nat → Bool)
    (hdisj : ∀ p, !(writeScope p && protectedScope p) = true)
    (cur proposed : RepoState) (p : Nat) (hp : protectedScope p = true) :
    applyScopedWrite writeScope cur proposed p = cur p := by
  unfold applyScopedWrite
  have hw : writeScope p = false := by
    have := hdisj p
    simp [hp] at this
    exact this
  simp [hw]

/-- Мутационная проверка: обнаружение одного выбранного мутанта доказывает различимость
с этим мутантом, но НЕ доказывает полноты набора тестов (контрпример). -/
theorem mutation_kill_does_not_prove_completeness :
    ∃ (spec impl mutant : Nat → Nat) (tests : List Nat),
      (∀ x ∈ tests, impl x = spec x) ∧
      (∃ x ∈ tests, mutant x ≠ spec x) ∧
      (∃ x : Nat, impl x ≠ spec x) := by
  -- spec(x) = x, impl(x) = if x = 2 then 99 else x, mutant(x) = x + 1, tests = [0, 1]
  refine ⟨fun x => x,
          fun x => if x = 2 then 99 else x,
          fun x => x + 1,
          [0, 1],
          ?_, ?_, ?_⟩
  · intro x hx
    simp at hx
    rcases hx with rfl | rfl <;> decide
  · exact ⟨0, by simp, by decide⟩
  · exact ⟨2, by decide⟩

/-- Трёхстороннее слияние: запрет перезаписи при устаревшей базе (`base ≠ current`). -/
inductive MergeResult (α : Type) where
  | accepted (merged : α)
  | staleBase
  | conflict
  deriving DecidableEq, Repr

/-- Двухстрочная спецификация правила лояльности (`line1` — порог, `line2` — оператор). -/
structure TwoLineSpec where
  threshold : Nat
  opGt      : Bool  -- true = `>`, false = `>=`
  deriving DecidableEq, Repr

/-- Проверка, что правило срабатывает по-старому на эталонном тесте `s = 10000` (бонус 100, т.е. НЕ повышенная ставка). -/
def passesBoundaryTest10000 (s : TwoLineSpec) : Bool :=
  !((10000 > s.threshold && s.opGt) || (10000 ≥ s.threshold && !s.opGt))

/-- Трёхстороннее слияние непересекающихся построчных правок. -/
def mergeTwoLine (base branchA branchB : TwoLineSpec) : MergeResult TwoLineSpec :=
  let t := if branchA.threshold ≠ base.threshold then branchA.threshold else branchB.threshold
  let o := if branchA.opGt ≠ base.opGt then branchA.opGt else branchB.opGt
  if branchA.threshold ≠ base.threshold && branchB.threshold ≠ base.threshold &&
     branchA.threshold ≠ branchB.threshold then .conflict
  else if branchA.opGt ≠ base.opGt && branchB.opGt ≠ base.opGt &&
          branchA.opGt ≠ branchB.opGt then .conflict
  else .accepted ⟨t, o⟩

/-- Запрет перезаписи при устаревшей базе (`05-guarded-process.typ` L19). -/
def guardedCommit {α : Type} [DecidableEq α] (readBase current proposed : α) : MergeResult α :=
  if readBase ≠ current then .staleBase else .accepted proposed

theorem stale_base_rejected {α : Type} [DecidableEq α] (readBase current proposed : α)
    (h : readBase ≠ current) :
    guardedCommit readBase current proposed = .staleBase := by
  simp [guardedCommit, h]

/-- Подтверждение `05-guarded-process.typ` L19, L21:
две непересекающиеся построчные правки (`branchA` меняет только порог `11000 → 10500`,
`branchB` меняет только оператор `> → >=`), каждая из которых вместе с базой проходит
граничный тест на `s = 10500` (результат `false` — базовая ставка), при слиянии
дают `⟨10500, false⟩`, нарушающий этот тест (`true` — повышенная ставка)! -/
def passesHighRateTest10500 (s : TwoLineSpec) : Bool :=
  (s.opGt && decide (10500 > s.threshold)) || (!s.opGt && decide (10500 ≥ s.threshold))

theorem merge_disjoint_lines_semantic_conflict :
    let base    : TwoLineSpec := ⟨11000, true⟩
    let branchA : TwoLineSpec := ⟨10500, true⟩
    let branchB : TwoLineSpec := ⟨11000, false⟩
    let merged  : TwoLineSpec := ⟨10500, false⟩
    mergeTwoLine base branchA branchB = .accepted merged ∧
    passesHighRateTest10500 base = false ∧
    passesHighRateTest10500 branchA = false ∧
    passesHighRateTest10500 branchB = false ∧
    passesHighRateTest10500 merged = true := by
  decide

end Disser.Chapter3.GenerateAndGuard
