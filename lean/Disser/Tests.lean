import Disser

/-!
# Регрессионные тесты формализации на Lean 4

Проверяет конкретные свидетели и исполняемые вычисления (`#guard`, `example`)
для ключевых модулей: `DSLReliability`, `Loyalty`, `GenerateAndGuard`,
`EvaluationAndTrace`.
Запуск: `lake env lean Disser/Tests.lean`
-/

namespace Disser.Tests

open Disser.Chapter1
open Disser.Chapter3.DSLReliability
open Disser.Chapter3.LLMAlgorithms
open Disser.Chapter3.Loyalty
open Disser.Chapter3.GenerateAndGuard
open Disser.Chapter4.EvaluationAndTrace

/-! ## DSLReliability: 7 механизмов и 4 границы -/

private def sampleKernel : SemanticKernel Nat Nat Nat where
  valid := fun a => a ≤ 100
  interp := fun a x => min x a.val
  kernelInv := fun x y => y ≤ x ∧ y ≤ 100
  kernel_sound := by
    intro a x
    constructor
    · exact Nat.min_le_left x a.val
    · exact Nat.le_trans (Nat.min_le_right x a.val) a.property

private def sampleCheck (a : Nat) : Bool := decide (a ≤ 100)

private theorem sampleCheck_iff (a : Nat) :
    sampleCheck a = true ↔ sampleKernel.valid a := by
  simp [sampleCheck, sampleKernel]

-- Механизм 1: принятие допустимого и отклонение недопустимого кандидата
#guard (acceptWithKernel sampleKernel sampleCheck sampleCheck_iff
          (fun p => some p) 50).map Subtype.val = some 50
#guard (acceptWithKernel sampleKernel sampleCheck sampleCheck_iff
          (fun p => some p) 150).isNone = true
#guard (acceptWithKernel sampleKernel sampleCheck sampleCheck_iff
          (fun _ => none) 50).isNone = true

example :
    ∀ x : Nat,
      let acc : {a : Nat // sampleKernel.valid a} := ⟨50, by dsimp [sampleKernel]; omega⟩
      sampleKernel.kernelInv x (sampleKernel.interp acc x) := by
  intro x
  exact mechanism1_kernel_invariant_for_any_llm
    sampleKernel sampleCheck sampleCheck_iff
    (fun p => some p) 50 ⟨50, by dsimp [sampleKernel]; omega⟩ rfl x

-- Механизм 2: совпадение и расхождение краевых соглашений
#guard evalAtThreshold ⟨false, true⟩ 10000 100 200 10000 = 100
#guard evalAtThreshold ⟨true, true⟩ 10000 100 200 10000 = 200

example :
    evalAtThreshold ⟨true, true⟩ 10000 100 200 10000 =
    evalAtThreshold ⟨true, true⟩ 10000 100 200 10000 ∧
    ∃ alt : DomainConventions,
      evalAtThreshold alt 10000 100 200 10000 ≠
      evalAtThreshold ⟨false, true⟩ 10000 100 200 10000 :=
  mechanism2_dsl_eliminates_convention_drift
    ⟨true, true⟩ ⟨true, true⟩ rfl 10000 100 200 10000

-- Механизм 3: невыразимость недопустимых состояний
private def sampleCompiler : SafeCompiler Nat Nat where
  valid := fun a => a ≤ 100
  Bad := fun t => t > 100
  compile := fun a => a.val
  no_bad := fun a => Nat.not_lt.mpr a.property

example : ¬ sampleCompiler.Bad (sampleCompiler.compile ⟨42, by dsimp [sampleCompiler]; omega⟩) :=
  mechanism3_illegal_states_unrepresentable sampleCompiler ⟨42, by dsimp [sampleCompiler]; omega⟩

-- Механизм 4: ограниченное декодирование + независимый валидатор
example :
    sampleKernel.valid 80 ∧
    (∀ x : Nat, sampleKernel.kernelInv x (sampleKernel.interp ⟨80, by dsimp [sampleKernel]; omega⟩ x)) :=
  mechanism4_constrained_plus_validator
    sampleKernel (fun ts => ts.head?) sampleCheck sampleCheck_iff
    [80] 80 rfl rfl

-- Механизм 5: монотонное завершение цикла ремонта
private def sampleDiag (a : Nat) : List Unit := List.replicate a ()
private def sampleRepair (a : Nat) : Nat := a - 1

#guard repairLoop sampleDiag sampleRepair 3 3 = 0
#guard repairLoop sampleDiag sampleRepair 5 2 = 0
#guard repairLoop sampleDiag sampleRepair 2 0 = 0

example : repairLoop sampleDiag sampleRepair 4 4 = 0 := by
  have h := mechanism5_monotone_repair_termination
    (valid := fun a => a = 0)
    (diag := sampleDiag)
    (repair := sampleRepair)
    (hExact := by
      intro a
      simp [sampleDiag])
    (hDec := by
      intro a hemp
      have hpos : 0 < a := by
        cases a with
        | zero => simp [sampleDiag] at hemp
        | succ k => omega
      simp [sampleDiag, sampleRepair]
      omega)
    4 4 (by simp [sampleDiag])
  exact h

-- Механизм 6: эскалация неоднозначности в Outcome.ask
private def ambCtx : GenContext Unit Nat Unit where
  maxAttempts := 2
  timeBudget := 10
  launchPre := fun _ => true
  inspect := fun _ _ => .ambiguous "Порог s=T?" "Amb_B"
  propose := fun _ _ _ => ⟨0, false⟩
  validate := fun _ _ _ => .pass ()
  expiredAt := fun _ => false

example : generate () ambCtx = .ask "Порог s=T?" "Amb_B" :=
  (mechanism6_ambiguity_escalates_not_guesses () ambCtx "Порог s=T?" "Amb_B" rfl rfl rfl).1

-- Механизм 7: биективное перекодирование конкретного синтаксиса
private def boolPairDSL : DSLSpec where
  AS := Bool × Bool
  CS := Bool × Bool
  Target := Bool
  parse := some
  ogr := fun _ => True
  sem := fun p => p.val.1 && p.val.2

private def swapEquiv : ConcreteSyntaxEquiv boolPairDSL (Bool × Bool) where
  encode := fun p => (p.2, p.1)
  decode := fun p => (p.2, p.1)
  left_inv := fun _ => rfl
  right_inv := fun _ => rfl

example :
    (recodeDSL boolPairDSL (Bool × Bool) swapEquiv).parse (swapEquiv.encode (true, false)) =
      some (true, false) :=
  (mechanism7_compact_syntax_preserves_reliability
    boolPairDSL (Bool × Bool) swapEquiv (true, false) (true, false) rfl trivial).1

-- Границы применимости 1–4
example :
    let spec : Nat → Nat := fun s => if s > 10000 then (s * 200) / 10000 else (s * 100) / 10000
    let buggy : Nat → Nat := fun s => if s ≥ 10000 then (s * 200) / 10000 else (s * 100) / 10000
    (List.replicate 5 buggy).all (fun f => f 10000 != spec 10000) = true :=
  boundary1_kernel_bug_amplification 5 (by decide)
example :
    ∃ (valid extraReq : Nat → Prop) (cand : Nat), valid cand ∧ ¬ extraReq cand :=
  boundary2_unformalized_rule_unprotected

example : ∀ T q0 q1 Q,
    evalAtThreshold ⟨true, false⟩ T q0 q1 Q =
    evalAtThreshold ⟨true, false⟩ T q0 q1 Q :=
  boundary3_complete_text_parity ⟨true, false⟩ ⟨true, false⟩ rfl

example :
    acceptWithKernel sampleKernel sampleCheck sampleCheck_iff
      (fun _ => (none : Option Nat)) () = none :=
  boundary4_rare_syntax_parse_failure
    sampleKernel sampleCheck sampleCheck_iff (fun (_ : List Nat) => none) (fun _ => []) () rfl

/-! ## Loyalty: граничные значения и парсер -/

#guard evalRule (baseParams) 9999 = 99
#guard evalRule (baseParams) 10000 = 100
#guard evalRule (baseParams) 10001 = 200
#guard evalRule (updatedParams) 12000 = 120
#guard evalRule (updatedParams) 12001 = 240
#guard fIncl 10000 100 200 10000 10000 = 200
#guard fStrict 10000 100 200 10000 10000 = 100
#guard pyLoyaltyValid 10000 100 200 10000 = true
#guard pyBonus 10000 100 200 10000 10000 = 100
#guard pyBonus 10000 100 200 10000 10500 = 210
#guard (parseLoyaltyRule "начислять если сумма > 10000 ставка 200 иначе 100;") =
  some ⟨.gt, 10000, 200, 100⟩
#guard (parseLoyaltyRule "начислять если сумма > 10000 ставка 200 иначе 100").isNone = true

/-! ## EvaluationAndTrace: прогоны и суммы -/

#guard series1Runs = 144
#guard series2Runs = 120
#guard totalRuns = 264
#guard s1TaskPython.sum = 45
#guard s1TaskSpec.sum = 46
#guard s1TaskDSL.sum = 44
#guard s2TaskNone.sum = 9
#guard s2TaskGlossary.sum = 31
#guard s2TaskDSL.sum = 39

/-! ## LLMAlgorithms: алгоритмы работы и обучения LLM -/

-- BPE кодирование/декодирование
private def ruleAB : MergeRule := ⟨1, 2, 10⟩
#guard bpeApplyOnce ruleAB [1, 2, 3, 1, 2] = [10, 3, 10]
#guard bpeExpandOnce ruleAB [10, 3, 10] = [1, 2, 3, 1, 2]
#guard bpeDecode [ruleAB] (bpeEncode [ruleAB] [1, 2, 3, 1, 2]) = [1, 2, 3, 1, 2]

-- Causal attention и KV-кэш
#guard causalWeights 1 [5, 7, 9, 11] = [5, 7, 0, 0]
#guard weightedSumScalar (causalWeights 1 [5, 7, 9, 11]) [2, 3, 100, -50] =
       weightedSumScalar (causalWeights 1 [5, 7, 9, 11]) [2, 3, 0, 0]
#guard attentionScores [1, 2] (appendKV ⟨[[3, 4]], [[5]]⟩ [1, -1] [6]).keys = [11, -1]

-- Softmax weights, Greedy, Top-k, Constrained Decoding, Autoregressive Generation
#guard scoreToWeight (-2) (-2) = 1
#guard scoreToWeight (-2) 1 = 8
#guard argmaxIdx [3, 1, 9, 4, 9] = some 2
#guard argmaxIdx [] = none
#guard (topKFilter 2 [(0, 10), (1, 30), (2, 20)]).map Prod.fst = [1, 2]
#guard constrainedArgmax (fun i => i != 2) [3, 1, 9, 4] = some 3
#guard autoregressiveGenerate (fun s => if s.length < 4 then some 7 else some 0) 0 5 [1] =
       [1, 7, 7, 7, 0]

-- Next-Token Prediction, Gradient Accumulation, Backprop, Gradient Descent
#guard ntpPairs [10, 20, 30] = [([10], 20), ([10, 20], 30)]
#guard sumGrads ([1, -2] ++ [3, 4]) = sumGrads [1, -2] + sumGrads [3, 4]
#guard backpropGradW1 2 3 4 20 = 96
#guard sqLoss (2 + 1) 3 4 20 - sqLoss 2 3 4 20 =
       1 * backpropGradW1 2 3 4 20 + (1 * 3 * 4) * (1 * 3 * 4)
#guard gdStepHalf 10 2 = 6
#guard quadLoss 10 (gdStepHalf 10 2) ≤ quadLoss 10 2

-- SFT, LoRA, DPO, GRPO, RLVR bridge
#guard sftMaskedLoss 2 [99, 88, 3, 4] = sftMaskedLoss 2 [0, 0, 3, 4]
#guard matAdd [[1, 2], [3, 4]] (matMul (zeroMat 2 2) [[5, 6], [7, 8]] 2) = [[1, 2], [3, 4]]
#guard dpoMargin 2 5 1 2 1 = 6
#guard grpoScaledAdvantages [1, 2, 6] = [-6, -3, 9]
#guard (grpoScaledAdvantages [1, 2, 6]).foldl (· + ·) 0 = 0
#guard dslVerifiableReward sampleCheck 50 = 1
#guard dslVerifiableReward sampleCheck 150 = 0

example :
    (dslVerifiableReward sampleCheck 50 = 1 ↔ sampleKernel.valid 50) :=
  (rlvr_dsl_reward_sound sampleKernel sampleCheck sampleCheck_iff 50).1

/-! ## Главы 1 и 2: исполнимые проверки ARS, иерархии правил, ЛПП, влияния и неоднозначности -/

section Chapter1And2

open Disser.Chapter2
open Disser.Chapter2.FOL
open Disser.Chapter2.TraceAndImpact
open Disser.Chapter2.AmbiguityAndPropagation

-- Глава 1: ARS и строго аддитивное объединение правил
private def arsFull : ARSInput where
  iae := 100
  csu := 100
  ve := 100
  r := 100
  ua := 100
  h_iae := by decide
  h_csu := by decide
  h_ve := by decide
  h_r := by decide
  h_ua := by decide

private def arsGap : ARSInput where
  iae := 25
  csu := 52
  ve := 0
  r := 0
  ua := 0
  h_iae := by decide
  h_csu := by decide
  h_ve := by decide
  h_r := by decide
  h_ua := by decide

#guard arsWeightSum = 100
#guard arsScaled arsFull = 10000
#guard arsScaled arsGap = 2060
#guard arsBand 0 = some 1
#guard arsBand 2000 = some 1
#guard arsBand 2060 = some 2
#guard arsBand 8500 = some 5
#guard arsBand 10001 = none
#guard RuleLevel.project.rank > RuleLevel.org.rank

private def baseRules : List Disser.Chapter1.Rule := [⟨1, 10⟩, ⟨2, 20⟩]
private def narrowerRules : List Disser.Chapter1.Rule := [⟨2, 99⟩, ⟨3, 30⟩]

#guard conflicts ⟨2, 20⟩ ⟨2, 99⟩ = true
#guard conflicts ⟨3, 30⟩ ⟨2, 20⟩ = false
#guard mergeRulesStrict baseRules narrowerRules = [⟨3, 30⟩, ⟨1, 10⟩, ⟨2, 20⟩]

example : ⟨1, 10⟩ ∈ mergeRulesStrict baseRules narrowerRules :=
  mergeRulesStrict_preserves_base baseRules narrowerRules ⟨1, 10⟩ (by decide)

-- Глава 2 (`Model`): операторы преобразования и откат жизненного цикла
#guard opDP .entity = .createEntityScenario
#guard opDP .policy = .createPolicyScenario
#guard rollbackTarget .ambiguousTerm = .domainAnalysis
#guard rollbackTarget .wrongCodegen = .validation

-- Глава 2 (`FOL`): кванторная глубина и точный журнал нарушений
#guard qr dependsCoverageFormula = 2
#guard qr prop3cPremiseFormula = 2
#guard qr prop3cConclusionFormula = 4
#guard (allTuples 3 2).length = 9
#guard eval overlappingLevelsModel (fun _ => 0) (.and (.unary .C 0) (.unary .N 0)) = true
#guard (violationLog overlappingLevelsModel (fun _ => 0) 1 (.unary .C 0) (.unary .P 0)).length = 1

-- Глава 2 (`TraceAndImpact`): монотонное распространение и стабилизация за `n - 1` шагов
private def chainD (x y : Fin 3) : Bool :=
  (x == 0 && y == 1) || (x == 1 && y == 2)

private def startDelta (x : Fin 3) : Bool := x == 0

#guard cardB (iterOp chainD startDelta 0) = 1
#guard cardB (iterOp chainD startDelta 1) = 2
#guard cardB (iterOp chainD startDelta 2) = 3
#guard iterOp chainD startDelta 3 (0) = iterOp chainD startDelta 2 (0)
#guard iterOp chainD startDelta 3 (2) = iterOp chainD startDelta 2 (2)

-- Глава 2 (`AmbiguityAndPropagation`): переборная разрешимость непустоты и `Amb_B`
private def boundaryMask : Fin 2 → Bool := fun x => x == 0
private def checkEqZero : (Fin 2 → Fin 2) → Bool := fun f => f 0 == 0
private def checkAlwaysTrue : (Fin 2 → Fin 2) → Bool := fun _ => true

#guard (allTables 2 2).length = 4
#guard decideNonEmpty (by decide : 0 < 2) checkEqZero [] = true
#guard decideAmb (by decide : 0 < 2) boundaryMask checkEqZero [] = false
#guard decideAmb (by decide : 0 < 2) boundaryMask checkAlwaysTrue [] = true

end Chapter1And2

end Disser.Tests
