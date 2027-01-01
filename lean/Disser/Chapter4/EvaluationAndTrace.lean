namespace Disser.Chapter4.EvaluationAndTrace

/-!
# Глава 4: Вычислительный эксперимент, статистика и граф трассировки диссертации

Покрываются:
- `typst/parts/section4/04-evaluation.typ`
- `typst/parts/section4/08-summary.typ`
- `generated/metrics.json`
- `specs/dissertation/model.json`
-/

/-!
## Точный счёт прогонов и агрегатов
-/

def series1Runs : Nat := 12 * 3 * 2 * 2
def series2Runs : Nat := 10 * 3 * 2 * 2
def totalRuns : Nat := series1Runs + series2Runs

theorem experiment_run_counts :
    series1Runs = 144 ∧ series2Runs = 120 ∧ totalRuns = 264 := by
  decide

/-- Показатели по задачам серии 1 (`T01..T12`, формат `pass` из 4 прогонов). -/
def s1TaskPython : List Nat := [4, 4, 4, 4, 4, 4, 2, 3, 4, 4, 4, 4]
def s1TaskSpec   : List Nat := [4, 4, 4, 4, 4, 4, 2, 4, 4, 4, 4, 4]
def s1TaskDSL    : List Nat := [4, 4, 4, 4, 4, 4, 3, 2, 4, 4, 3, 4]

/-- Показатели по задачам серии 2 (`E01..E10`, формат `pass` из 4 прогонов). -/
def s2TaskNone     : List Nat := [3, 0, 1, 0, 0, 0, 2, 3, 0, 0]
def s2TaskGlossary : List Nat := [4, 4, 2, 4, 2, 2, 4, 4, 2, 3]
def s2TaskDSL      : List Nat := [4, 4, 4, 4, 4, 3, 4, 4, 4, 4]

theorem series1_task_sums :
    s1TaskPython.sum = 45 ∧ s1TaskSpec.sum = 46 ∧ s1TaskDSL.sum = 44 ∧
    s1TaskPython.length * 4 = 48 ∧ s1TaskSpec.length * 4 = 48 ∧ s1TaskDSL.length * 4 = 48 := by
  decide

theorem series2_task_sums :
    s2TaskNone.sum = 9 ∧ s2TaskGlossary.sum = 31 ∧ s2TaskDSL.sum = 39 ∧
    s2TaskNone.length * 4 = 40 ∧ s2TaskGlossary.length * 4 = 40 ∧ s2TaskDSL.length * 4 = 40 := by
  decide

theorem series1_model_sums :
    23 + 22 = 45 ∧ 24 + 22 = 46 ∧ 21 + 23 = 44 := by
  decide

theorem series2_model_sums :
    2 + 7 = 9 ∧ 18 + 13 = 31 ∧ 19 + 20 = 39 := by
  decide

/-- Округление до целых процентов для `section4/08-summary.typ` L4:
- серия 1: `45/48 = 93.75% → 94%`, `46/48 = 95.83% → 96%`, `44/48 = 91.67% → 92%`
- серия 2: `9/40 = 22.5% → 23%`, `31/40 = 77.5% → 78%`, `39/40 = 97.5% → 98%`
- чувствительность (1 неоднозначность): `13/40 = 32.5% → 33%`, `36/40 = 90%`, `39/40 = 97.5% → 98%`
- чувствительность (2 неоднозначности): `15/40 = 37.5% → 38%`, `38/40 = 95%`, `39/40 = 97.5% → 98%` -/
theorem exact_rates_basis_points :
    45 * 10000 / 48 = 9375 ∧ 46 * 10000 / 48 = 9583 ∧ 44 * 10000 / 48 = 9166 ∧
    9 * 10000 / 40 = 2250  ∧ 31 * 10000 / 40 = 7750 ∧ 39 * 10000 / 40 = 9750 ∧
    13 * 10000 / 40 = 3250 ∧ 36 * 10000 / 40 = 9000 ∧
    15 * 10000 / 40 = 3750 ∧ 38 * 10000 / 40 = 9500 := by
  decide

/-!
## Точный двусторонний критерий Мак-Немара

Для числа расходящихся пар `(b, c)` с `n = b + c`, `k = min b c`:
`p = min(1, 2 · ∑_{i=0}^{k} C(n, i) / 2^n)`.
Проверяем точное равенство числителей и знаменателей со всеми `p_mcnemar` из `generated/metrics.json`.
-/

def fact : Nat → Nat
  | 0     => 1
  | n + 1 => (n + 1) * fact n

def choose : Nat → Nat → Nat
  | _, 0         => 1
  | 0, _ + 1     => 0
  | n + 1, k + 1 => choose n k + choose n (k + 1)

def binomTailSum (n : Nat) : Nat → Nat
  | 0     => choose n 0
  | k + 1 => binomTailSum n k + choose n (k + 1)

/-- Точный числитель `p_mcnemar` при знаменателе `2^(b + c)`. -/
def mcnemarExactNum (b c : Nat) : Nat :=
  let n := b + c
  let k := min b c
  min (2 ^ n) (2 * binomTailSum n k)

/-- Проверка всех парных p-value серии 1 (`metrics.json`):
- `B_spec vs A_python` (`1, 0`): `p = 1.0`
- `C_dsl vs A_python` (`1, 2`): `p = 1.0`
- `C_dsl vs B_spec` (`1, 3`): `p = 0.625 = 5/8 = 10/16` -/
theorem mcnemar_series1_exact :
    mcnemarExactNum 1 0 = 2 ^ 1 ∧
    mcnemarExactNum 1 2 = 2 ^ 3 ∧
    mcnemarExactNum 1 3 = 10 ∧
    10 * 1000 = 625 * (2 ^ 4) := by
  decide

/-- Проверка всех парных p-value серии 2 (`metrics.json`):
- `K_B_glossary vs K_A_none` (`23, 1`): `2 * (1 + 24) / 2^24 = 50 / 16777216 = 2.9802322387695312e-6`
- `K_C_dsl vs K_A_none` (`30, 0`): `2 * 1 / 2^30 = 1 / 2^29 = 1.862645149230957e-9`
- `K_C_dsl vs K_B_glossary` (`8, 0`): `2 * 1 / 2^8 = 1 / 128 = 0.0078125` -/
theorem mcnemar_series2_exact :
    mcnemarExactNum 23 1 = 50 ∧
    2 ^ 24 = 16777216 ∧
    mcnemarExactNum 30 0 = 2 ∧
    mcnemarExactNum 8 0 = 2 ∧
    2 ^ 8 = 256 ∧
    2 * 10000000 = 78125 * 256 := by
  decide

/-- Проверка всех парных p-value анализа чувствительности (1 и 2 неоднозначности). -/
theorem mcnemar_sensitivity_exact :
    -- 1 неоднозначность: (23, 0), (26, 0), (3, 0)
    mcnemarExactNum 23 0 = 2 ∧
    mcnemarExactNum 26 0 = 2 ∧
    mcnemarExactNum 3 0 = 2 ∧
    2 ^ 3 = 8 ∧
    -- 2 неоднозначности: (23, 0), (24, 0), (1, 0)
    mcnemarExactNum 24 0 = 2 ∧
    mcnemarExactNum 1 0 = 2 ^ 1 := by
  decide

/-- Проверка чисел компактности (`section4/08-summary.typ` L6, `metrics.json`):
- `K_C_dsl`: медиана `385.5 → 84`, снижение `(385.5 - 84) / 385.5 = 78.21%`
- эталоны: медиана `388 → 77`, снижение `(388 - 77) / 388 = 80.15%` -/
theorem compactness_reduction_exact :
    (771 - 168) * 10000 / 771 = 7821 ∧
    (388 - 77) * 10000 / 388 = 8015 := by
  decide

/-- Проверка округления доверительного p-value `p = 0,008` в `section4/08-summary.typ` L4:
точное значение `1/128 = 0.0078125`, при округлении до 3 знаков `0.008`. -/
theorem p_0008_rounding_check :
    75 * 128 ≤ 10000 ∧ 10000 ≤ 85 * 128 := by
  decide

/-!
## Граф трассировки диссертации (`specs/dissertation/model.json`)
-/

inductive DisserNode where
  | problem
  | goal
  | task1 | task2 | task3 | task4 | task5
  | resModel | resMethod | resSynthesis | resPlatform
  | pos1 | pos2 | pos3 | pos4
  | objM | objSkill | objGen | objGuard
  | proofP1 | proofP2 | proofP3 | proofP4 | proofP5
  | proofL1 | proofL2 | proofL3
  | studyS1 | studyS2 | studySens | studyComp | studyPilot
  | studyFullGlossary | studyProjects | studyPeople
  deriving DecidableEq, Repr

def allTasks : List DisserNode := [.task1, .task2, .task3, .task4, .task5]
def allResults : List DisserNode := [.resModel, .resMethod, .resSynthesis, .resPlatform]
def allPositions : List DisserNode := [.pos1, .pos2, .pos3, .pos4]

def taskToResult : DisserNode → List DisserNode
  | .task1 => [.resModel]
  | .task2 => [.resModel]
  | .task3 => [.resMethod]
  | .task4 => [.resSynthesis]
  | .task5 => [.resPlatform]
  | _      => []

def resultToPosition : DisserNode → List DisserNode
  | .resModel     => [.pos1]
  | .resMethod    => [.pos2]
  | .resSynthesis => [.pos3]
  | .resPlatform  => [.pos4]
  | _             => []

def positionEvidence : DisserNode → List DisserNode
  | .pos1 => [.proofP1, .proofP2, .proofP3, .proofP4, .proofP5, .proofL1, .proofL2, .proofL3]
  | .pos2 => [.studyPilot]
  | .pos3 => [.proofP5, .studyPilot]
  | .pos4 => [.studyS1, .studyS2, .studySens, .studyComp, .studyPilot]
  | _     => []

/-- Рёбра `requires_refs`, фактически указанные в `specs/dissertation/model.json`. -/
def modelJsonRequires : DisserNode → List DisserNode
  | .proofP2  => [.proofP1]
  | .proofP5  => [.proofP1, .proofP2]
  | .objGen   => [.objSkill, .proofL1, .proofP5]
  | .objGuard => [.proofP5]
  | _         => []

/-- Полнота трассировки: каждая задача связана с результатом, каждый результат — с положением,
каждое положение имеет хотя бы одно основание. -/
theorem dissertation_trace_complete :
    (allTasks.all fun t => !(taskToResult t).isEmpty) = true ∧
    (allResults.all fun r => !(resultToPosition r).isEmpty) = true ∧
    (allPositions.all fun p => !(positionEvidence p).isEmpty) = true := by
  decide

/-- Находка `finding_model_json_missing_deps` (историческое состояние `specs/dissertation/model.json`
до исправления): у `proof.p3` и `proof.l2` отсутствовало поле `requires_refs`. -/
theorem finding_model_json_missing_deps :
    modelJsonRequires .proofP3 = [] ∧ modelJsonRequires .proofL2 = [] := by
  decide

/-- Актуальные зависимости `requires_refs` в исправленном `specs/dissertation/model.json`. -/
def modelJsonRequiresFixed : DisserNode → List DisserNode
  | .proofP2  => [.proofP1]
  | .proofP3  => [.proofP1]
  | .proofP5  => [.proofP1, .proofP2]
  | .proofL2  => [.proofP4]
  | .objGen   => [.objSkill, .proofL1, .proofP5]
  | .objGuard => [.proofP5]
  | _         => []

/-- Верификация исправления `specs/dissertation/model.json`. -/
theorem model_json_deps_complete :
    DisserNode.proofP1 ∈ modelJsonRequiresFixed .proofP3 ∧
    DisserNode.proofP4 ∈ modelJsonRequiresFixed .proofL2 := by
  decide

/-!
## Кластерный знаковый критерий по 10 задачам серии 2 и поправка Бонферрони/Холма
-/

/-- Подсчёт побед и поражений по парам списков результатов задач. -/
def signCounts (xs ys : List Nat) : Nat × Nat :=
  match xs, ys with
  | x :: xr, y :: yr =>
    let (w, l) := signCounts xr yr
    if x > y then (w + 1, l)
    else if y > x then (w, l + 1)
    else (w, l)
  | _, _ => (0, 0)

/-- Точная проверка кластерного знакового критерия на уровне 10 независимых задач серии 2:
- `ADSL-K` vs `none`: 10 побед, 0 поражений → `p = 2 / 2^10 = 1/512 ≈ 0.00195`
- `glossary` vs `none`: 10 побед, 0 поражений → `p = 2 / 2^10 = 1/512 ≈ 0.00195`
- `ADSL-K` vs `glossary`: 5 побед, 0 поражений, 5 ничьих → `p = 2 / 2^5 = 1/16 = 0.0625`
и консервативной поправки Бонферрони на 3 сравнения серии 2 (`3 * 2 / 256 < 5 / 100`). -/
theorem cluster_sign_test_and_bonferroni :
    signCounts s2TaskDSL s2TaskNone = (10, 0) ∧
    signCounts s2TaskGlossary s2TaskNone = (10, 0) ∧
    signCounts s2TaskDSL s2TaskGlossary = (5, 0) ∧
    mcnemarExactNum 10 0 = 2 ∧ 2 ^ 10 = 1024 ∧
    mcnemarExactNum 5 0 = 2 ∧ 2 ^ 5 = 32 ∧
    3 * mcnemarExactNum 8 0 * 100 < 5 * (2 ^ 8) := by
  decide

end Disser.Chapter4.EvaluationAndTrace
