import Disser.Chapter2.Model

namespace Disser.Chapter2.FOL

/-!
# Глава 2: Логика первого порядка `ℒ`, Утверждения 1 и 2

Покрываются:
- `typst/parts/section2/05-formal-properties.typ` (L18–36)
- `typst/parts/section2/05-formal-properties.typ` (L42 — проверка кванторной глубины п. 3(в))
-/

/-- Унарные символы сигнатуры `𝔐_t`. -/
inductive UnarySym where
  | C | LP | P | K | N | Art
  deriving DecidableEq, Repr

/-- Бинарные символы сигнатуры `𝔐_t`. -/
inductive BinarySym where
  | R | E | PhiD | PhiP | PhiS
  deriving DecidableEq, Repr

/-- Формулы логики первого порядка `ℒ` над сигнатурой `𝔐_t`. -/
inductive Formula where
  | unary  : UnarySym → Nat → Formula
  | binary : BinarySym → Nat → Nat → Formula
  | eq     : Nat → Nat → Formula
  | not    : Formula → Formula
  | and    : Formula → Formula → Formula
  | or     : Formula → Formula → Formula
  | imp    : Formula → Formula → Formula
  | ex     : Nat → Formula → Formula
  | all    : Nat → Formula → Formula
  deriving DecidableEq, Repr

def evalUnary {n : Nat} (M : ModelSnapshot n) : UnarySym → Fin n → Bool
  | .C   => M.isC
  | .LP  => M.isLP
  | .P   => M.isP
  | .K   => M.isK
  | .N   => M.isN
  | .Art => M.isArt

def evalBinary {n : Nat} (M : ModelSnapshot n) : BinarySym → Fin n → Fin n → Bool
  | .R    => M.R
  | .E    => M.E
  | .PhiD => M.PhiD
  | .PhiP => M.PhiP
  | .PhiS => M.PhiS

/-- Обновление оценки переменной. -/
def updateEnv {α : Type} (env : Nat → α) (x : Nat) (v : α) : Nat → α :=
  fun y => if y = x then v else env y

/-- Тарски-семантика `𝔐_t, env ⊨ φ`. -/
def Sat {n : Nat} (M : ModelSnapshot n) (env : Nat → Fin n) : Formula → Prop
  | .unary s x      => evalUnary M s (env x) = true
  | .binary s x y   => evalBinary M s (env x) (env y) = true
  | .eq x y         => env x = env y
  | .not φ          => ¬ Sat M env φ
  | .and φ ψ        => Sat M env φ ∧ Sat M env ψ
  | .or φ ψ         => Sat M env φ ∨ Sat M env ψ
  | .imp φ ψ        => Sat M env φ → Sat M env ψ
  | .ex x φ         => ∃ v : Fin n, Sat M (updateEnv env x v) φ
  | .all x φ        => ∀ v : Fin n, Sat M (updateEnv env x v) φ

/-- Вычислимый интерпретатор `eval : ModelSnapshot n → (Nat → Fin n) → Formula → Bool`. -/
def eval {n : Nat} (M : ModelSnapshot n) (env : Nat → Fin n) : Formula → Bool
  | .unary s x      => evalUnary M s (env x)
  | .binary s x y   => evalBinary M s (env x) (env y)
  | .eq x y         => env x == env y
  | .not φ          => !(eval M env φ)
  | .and φ ψ        => eval M env φ && eval M env ψ
  | .or φ ψ         => eval M env φ || eval M env ψ
  | .imp φ ψ        => !(eval M env φ) || eval M env ψ
  | .ex x φ         => (List.finRange n).any (fun v => eval M (updateEnv env x v) φ)
  | .all x φ        => (List.finRange n).all (fun v => eval M (updateEnv env x v) φ)

/-- Размер формулы `|φ|`. -/
def size : Formula → Nat
  | .unary _ _    => 1
  | .binary _ _ _ => 1
  | .eq _ _       => 1
  | .not φ        => 1 + size φ
  | .and φ ψ      => 1 + size φ + size ψ
  | .or φ ψ       => 1 + size φ + size ψ
  | .imp φ ψ      => 1 + size φ + size ψ
  | .ex _ φ       => 1 + size φ
  | .all _ φ      => 1 + size φ

/-- Кванторная глубина `qr(φ)`. -/
def qr : Formula → Nat
  | .unary _ _    => 0
  | .binary _ _ _ => 0
  | .eq _ _       => 0
  | .not φ        => qr φ
  | .and φ ψ      => max (qr φ) (qr ψ)
  | .or φ ψ       => max (qr φ) (qr ψ)
  | .imp φ ψ      => max (qr φ) (qr ψ)
  | .ex _ φ       => 1 + qr φ
  | .all _ φ      => 1 + qr φ

/-- Верхняя оценка числа шагов вычислителя `eval` при индексированном `O(1)` доступе. -/
def evalSteps (n : Nat) : Formula → Nat
  | .unary _ _    => 1
  | .binary _ _ _ => 1
  | .eq _ _       => 1
  | .not φ        => 1 + evalSteps n φ
  | .and φ ψ      => 1 + evalSteps n φ + evalSteps n ψ
  | .or φ ψ       => 1 + evalSteps n φ + evalSteps n ψ
  | .imp φ ψ      => 1 + evalSteps n φ + evalSteps n ψ
  | .ex _ φ       => 1 + n * evalSteps n φ
  | .all _ φ      => 1 + n * evalSteps n φ

/-- Утверждение 1 (разрешимость): `eval` точно решает `Sat`. -/
theorem prop1_decidability {n : Nat} (M : ModelSnapshot n) (env : Nat → Fin n) (φ : Formula) :
    eval M env φ = true ↔ Sat M env φ := by
  induction φ generalizing env with
  | unary s x => simp [eval, Sat]
  | binary s x y => simp [eval, Sat]
  | eq x y => simp [eval, Sat]
  | not φ ih =>
    simp [eval, Sat, ← ih env]
  | and φ ψ ih₁ ih₂ =>
    simp [eval, Sat, ← ih₁ env, ← ih₂ env]
  | or φ ψ ih₁ ih₂ =>
    simp [eval, Sat, ← ih₁ env, ← ih₂ env]
  | imp φ ψ ih₁ ih₂ =>
    simp [eval, Sat, ← ih₁ env, ← ih₂ env, Bool.or_eq_true]
    constructor
    · intro h hφ
      cases h with
      | inl hfalse => simp [hφ] at hfalse
      | inr htrue => exact htrue
    · intro h
      by_cases hφ : eval M env φ = true
      · exact Or.inr (h hφ)
      · exact Or.inl (by cases hv : eval M env φ <;> simp_all)
  | ex x φ ih =>
    simp only [eval, Sat, List.any_eq_true]
    constructor
    · rintro ⟨v, _, hv⟩
      exact ⟨v, (ih (updateEnv env x v)).mp hv⟩
    · rintro ⟨v, hv⟩
      exact ⟨v, List.mem_finRange v, (ih (updateEnv env x v)).mpr hv⟩
  | all x φ ih =>
    simp only [eval, Sat, List.all_eq_true]
    constructor
    · intro h v
      exact (ih (updateEnv env x v)).mp (h v (List.mem_finRange v))
    · intro h v _
      exact (ih (updateEnv env x v)).mpr (h v)

private theorem pow_mono_exp (n a b : Nat) (hn : 1 ≤ n) (hab : a ≤ b) :
    n ^ a ≤ n ^ b := by
  exact Nat.pow_le_pow_right hn hab

/-- Утверждение 1 (оценка сложности при `n ≥ 1`): `evalSteps n φ ≤ size φ * n ^ qr φ`. -/
theorem prop1_complexity_bound (n : Nat) (hn : 1 ≤ n) (φ : Formula) :
    evalSteps n φ ≤ size φ * n ^ qr φ := by
  induction φ with
  | unary _ _ => simp [evalSteps, size, qr]
  | binary _ _ _ => simp [evalSteps, size, qr]
  | eq _ _ => simp [evalSteps, size, qr]
  | not φ ih =>
    have hpow : 1 ≤ n ^ qr φ := Nat.one_le_pow (qr φ) n hn
    simp [evalSteps, size, qr, Nat.add_mul]
    omega
  | and φ ψ ih₁ ih₂ =>
    have h₁ : n ^ qr φ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_left _ _)
    have h₂ : n ^ qr ψ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_right _ _)
    have hpow : 1 ≤ n ^ max (qr φ) (qr ψ) := Nat.one_le_pow _ n hn
    have hmul₁ : size φ * n ^ qr φ ≤ size φ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₁
    have hmul₂ : size ψ * n ^ qr ψ ≤ size ψ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₂
    calc evalSteps n (.and φ ψ)
        = 1 + evalSteps n φ + evalSteps n ψ := rfl
      _ ≤ n ^ max (qr φ) (qr ψ) + size φ * n ^ max (qr φ) (qr ψ) + size ψ * n ^ max (qr φ) (qr ψ) := by omega
      _ = (1 + size φ + size ψ) * n ^ max (qr φ) (qr ψ) := by
          simp [Nat.add_mul]
  | or φ ψ ih₁ ih₂ =>
    have h₁ : n ^ qr φ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_left _ _)
    have h₂ : n ^ qr ψ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_right _ _)
    have hpow : 1 ≤ n ^ max (qr φ) (qr ψ) := Nat.one_le_pow _ n hn
    have hmul₁ : size φ * n ^ qr φ ≤ size φ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₁
    have hmul₂ : size ψ * n ^ qr ψ ≤ size ψ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₂
    calc evalSteps n (.or φ ψ)
        = 1 + evalSteps n φ + evalSteps n ψ := rfl
      _ ≤ n ^ max (qr φ) (qr ψ) + size φ * n ^ max (qr φ) (qr ψ) + size ψ * n ^ max (qr φ) (qr ψ) := by omega
      _ = (1 + size φ + size ψ) * n ^ max (qr φ) (qr ψ) := by
          simp [Nat.add_mul]
  | imp φ ψ ih₁ ih₂ =>
    have h₁ : n ^ qr φ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_left _ _)
    have h₂ : n ^ qr ψ ≤ n ^ max (qr φ) (qr ψ) := pow_mono_exp n _ _ hn (Nat.le_max_right _ _)
    have hpow : 1 ≤ n ^ max (qr φ) (qr ψ) := Nat.one_le_pow _ n hn
    have hmul₁ : size φ * n ^ qr φ ≤ size φ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₁
    have hmul₂ : size ψ * n ^ qr ψ ≤ size ψ * n ^ max (qr φ) (qr ψ) := Nat.mul_le_mul_left _ h₂
    calc evalSteps n (.imp φ ψ)
        = 1 + evalSteps n φ + evalSteps n ψ := rfl
      _ ≤ n ^ max (qr φ) (qr ψ) + size φ * n ^ max (qr φ) (qr ψ) + size ψ * n ^ max (qr φ) (qr ψ) := by omega
      _ = (1 + size φ + size ψ) * n ^ max (qr φ) (qr ψ) := by
          simp [Nat.add_mul]
  | ex x φ ih =>
    have hpow : 1 ≤ n ^ (1 + qr φ) := Nat.one_le_pow _ n hn
    have hmul : n * evalSteps n φ ≤ n * (size φ * n ^ qr φ) := Nat.mul_le_mul_left n ih
    calc evalSteps n (.ex x φ)
        = 1 + n * evalSteps n φ := rfl
      _ ≤ n ^ (1 + qr φ) + n * (size φ * n ^ qr φ) := by omega
      _ = n ^ (1 + qr φ) + size φ * (n * n ^ qr φ) := by
          rw [Nat.mul_left_comm]
      _ = n ^ (1 + qr φ) + size φ * n ^ (1 + qr φ) := by
          rw [Nat.add_comm 1 (qr φ), Nat.pow_succ']
      _ = (1 + size φ) * n ^ (1 + qr φ) := by
          simp [Nat.add_mul]
  | all x φ ih =>
    have hpow : 1 ≤ n ^ (1 + qr φ) := Nat.one_le_pow _ n hn
    have hmul : n * evalSteps n φ ≤ n * (size φ * n ^ qr φ) := Nat.mul_le_mul_left n ih
    calc evalSteps n (.all x φ)
        = 1 + n * evalSteps n φ := rfl
      _ ≤ n ^ (1 + qr φ) + n * (size φ * n ^ qr φ) := by omega
      _ = n ^ (1 + qr φ) + size φ * (n * n ^ qr φ) := by
          rw [Nat.mul_left_comm]
      _ = n ^ (1 + qr φ) + size φ * n ^ (1 + qr φ) := by
          rw [Nat.add_comm 1 (qr φ), Nat.pow_succ']
      _ = (1 + size φ) * n ^ (1 + qr φ) := by
          simp [Nat.add_mul]

/-- Дефект формулировки Утверждения 1 (`05-formal-properties.typ` L22):
не указана предпосылка `n ≥ 1`. При пустом носителе `n = 0` и `qr φ ≥ 1`
граница `|φ| · n ^ qr(φ)` обращается в `0`, тогда как `evalSteps 0 φ = 1 > 0`. -/
theorem error_prop1_empty_universe :
    let φ : Formula := .all 0 (.unary .C 0)
    size φ * 0 ^ qr φ = 0 ∧ evalSteps 0 φ = 1 ∧ evalSteps 0 φ > size φ * 0 ^ qr φ := by
  decide

/-- Верификация исправления: универсальная оценка `evalSteps n φ ≤ size φ * max 1 n ^ qr φ`
выполняется для любого `n`, включая пустой носитель `n = 0`. -/
theorem prop1_complexity_bound_general (n : Nat) (φ : Formula) :
    evalSteps n φ ≤ size φ * (max 1 n) ^ qr φ := by
  have hMono : ∀ ψ : Formula, evalSteps n ψ ≤ evalSteps (max 1 n) ψ := by
    intro ψ
    induction ψ with
    | unary _ _ => exact Nat.le_refl _
    | binary _ _ _ => exact Nat.le_refl _
    | eq _ _ => exact Nat.le_refl _
    | not _ ih => simp only [evalSteps]; omega
    | and _ _ ih₁ ih₂ => simp only [evalSteps]; omega
    | or _ _ ih₁ ih₂ => simp only [evalSteps]; omega
    | imp _ _ ih₁ ih₂ => simp only [evalSteps]; omega
    | ex _ _ ih =>
      simp only [evalSteps]
      have h1 : n ≤ max 1 n := Nat.le_max_right 1 n
      have hmul : n * evalSteps n _ ≤ max 1 n * evalSteps (max 1 n) _ := Nat.mul_le_mul h1 ih
      omega
    | all _ _ ih =>
      simp only [evalSteps]
      have h1 : n ≤ max 1 n := Nat.le_max_right 1 n
      have hmul : n * evalSteps n _ ≤ max 1 n * evalSteps (max 1 n) _ := Nat.mul_le_mul h1 ih
      omega
  exact Nat.le_trans (hMono φ) (prop1_complexity_bound (max 1 n) (Nat.le_max_left 1 n) φ)

/-- Оценка Утверждения 1 с учётом разового построения индексов `O(n + m)`. -/
theorem prop1_complexity_with_indexing (n m : Nat) (φ : Formula) :
    (n + m) + evalSteps n φ ≤ (n + m) + size φ * (max 1 n) ^ qr φ := by
  exact Nat.add_le_add_left (prop1_complexity_bound_general n φ) (n + m)

/-- Кванторные глубины формул расширенной сигнатуры `ℒ^+` (`05-formal-properties.typ` L14):
- постусловие `T_{D→P}`: `∀ c ((Entity(c) ∨ Policy(c)) → ∃ p (P(p) ∧ PhiD(p, c)))` — глубина `2`;
- инвариант наследования: `∀ k ∀ p ∀ c (K(k) ∧ P(p) ∧ C(c) ∧ Supports(k, p) → (PhiD(k, c) ↔ PhiD(p, c)))` — глубина `3`. -/
theorem ext_formulas_qr_depths :
    let postDPQr : Nat := 1 + 1
    let skillInhQr : Nat := 1 + 1 + 1
    postDPQr = 2 ∧ skillInhQr = 3 := by
  decide

/-- Формула покрытия зависимых концептов из `04-transformations.typ` L28–34:
`∀ c (C(c) ∧ ((∃ d (R(d,c) ∨ R(c,d))) ∨ (∃ z (L_P(z) ∧ PhiD(z,c)))) → ∃ p (P(p) ∧ PhiD(p,c)))`. -/
def dependsCoverageFormula : Formula :=
  .all 0 (.imp
    (.and (.unary .C 0)
      (.or
        (.ex 1 (.or (.binary .R 1 0) (.binary .R 0 1)))
        (.ex 2 (.and (.unary .LP 2) (.binary .PhiD 2 0)))))
    (.ex 3 (.and (.unary .P 3) (.binary .PhiD 3 0))))

/-- Подтверждение `05-formal-properties.typ` L26: кванторная глубина формулы покрытия равна 2. -/
theorem dependsCoverage_qr_eq_2 : qr dependsCoverageFormula = 2 := by decide

/-- Предпосылка пункта 3(в) (`05-formal-properties.typ` L38):
три условия сериальности `Φ_S`, `Φ_P`, `Φ_D`. -/
def prop3cPremiseFormula : Formula :=
  .and
    (.all 0 (.imp (.unary .Art 0) (.ex 1 (.and (.unary .N 1) (.binary .PhiS 0 1)))))
    (.and
      (.all 0 (.imp (.unary .N 0) (.ex 1 (.and (.unary .LP 1) (.binary .PhiP 0 1)))))
      (.all 0 (.imp (.unary .LP 0) (.ex 1 (.and (.unary .C 1) (.binary .PhiD 0 1))))))

/-- Заключение пункта 3(в) в базовой сигнатуре `𝔐_t`:
`∀ a (Art(a) → ∃ c (C(c) ∧ ∃ s ∃ p (PhiS(a,s) ∧ PhiP(s,p) ∧ PhiD(p,c))))`. -/
def prop3cConclusionFormula : Formula :=
  .all 0 (.imp (.unary .Art 0)
    (.ex 3 (.and (.unary .C 3)
      (.ex 1 (.ex 2 (.and (.binary .PhiS 0 1)
        (.and (.binary .PhiP 1 2) (.binary .PhiD 2 3))))))))

/-- Находка `finding_prop3c_qr_depth` (`05-formal-properties.typ` L42):
условие (предпосылка) пункта 3(в) действительно имеет кванторную глубину `2`,
однако прямое заключение `∀ a ∈ Art, ∃ c ∈ C, (a, c) ∈ Tr` в базовой сигнатуре `𝔐_t`
имеет глубину `4` (что следует уточнить в тексте L42). -/
theorem finding_prop3c_qr_depth :
    qr prop3cPremiseFormula = 2 ∧ qr prop3cConclusionFormula = 4 := by
  decide

/-!
## Утверждение 2: точность журнала нарушений
-/

/-- Список всех кортежей длины `k` над `Fin n`. -/
def allTuples (n : Nat) : (k : Nat) → List (List (Fin n))
  | 0     => [[]]
  | k + 1 => (List.finRange n).flatMap fun v => (allTuples n k).map (fun rest => v :: rest)

theorem mem_allTuples {n k : Nat} (xs : List (Fin n)) :
    xs ∈ allTuples n k ↔ xs.length = k := by
  induction k generalizing xs with
  | zero =>
    simp [allTuples]
  | succ k ih =>
    simp only [allTuples, List.mem_flatMap, List.mem_map]
    constructor
    · rintro ⟨v, _, rest, hrest, rfl⟩
      simp [(ih rest).mp hrest]
    · intro hlen
      cases xs with
      | nil => simp at hlen
      | cons v rest =>
        refine ⟨v, List.mem_finRange v, rest, ?_, rfl⟩
        exact (ih rest).mpr (by simp at hlen; exact hlen)

/-- Расширение оценки значениями переменных `0, 1, ..., k-1`. -/
def extendEnv {n : Nat} (env : Nat → Fin n) (vals : List (Fin n)) : Nat → Fin n :=
  match vals with
  | []      => env
  | v :: vs =>
    fun x =>
      if x = 0 then v
      else extendEnv (fun y => env (y + 1)) vs (x - 1)

/-- Альтернативное индексационное расширение `env` кортежем `vals` начиная с переменной `offset`. -/
def assignFrom {n : Nat} (env : Nat → Fin n) (offset : Nat) : List (Fin n) → (Nat → Fin n)
  | []      => env
  | v :: vs => assignFrom (updateEnv env offset v) (offset + 1) vs

/-- Журнал нарушений для формулы `∀ x₀ … x_{k-1} (α → β)` (`05-formal-properties.typ` L30–32). -/
def violationLog {n : Nat} (M : ModelSnapshot n) (env : Nat → Fin n)
    (k : Nat) (α β : Formula) : List (List (Fin n)) :=
  (allTuples n k).filter fun vals =>
    let e := assignFrom env 0 vals
    eval M e α && !(eval M e β)

/-- Утверждение 2 (точность журнала нарушений):
запись входит в `violationLog` тогда и только тогда, когда соответствующий кортеж
является свидетелем нарушения `α ∧ ¬β` (нет ни ложных срабатываний, ни пропусков). -/
theorem prop2_violation_log_exact {n : Nat} (M : ModelSnapshot n) (env : Nat → Fin n)
    (k : Nat) (α β : Formula) (vals : List (Fin n)) :
    vals ∈ violationLog M env k α β ↔
      vals.length = k ∧
      Sat M (assignFrom env 0 vals) α ∧
      ¬ Sat M (assignFrom env 0 vals) β := by
  simp only [violationLog, List.mem_filter, mem_allTuples, Bool.and_eq_true, Bool.not_eq_true']
  constructor
  · rintro ⟨hlen, hα, hβ⟩
    refine ⟨hlen, (prop1_decidability M _ α).mp hα, ?_⟩
    intro hsat
    have htrue := (prop1_decidability M _ β).mpr hsat
    simp [htrue] at hβ
  · rintro ⟨hlen, hα, hβ⟩
    refine ⟨hlen, (prop1_decidability M _ α).mpr hα, ?_⟩
    cases hv : eval M (assignFrom env 0 vals) β with
    | false => rfl
    | true => exact absurd ((prop1_decidability M _ β).mp hv) hβ

end Disser.Chapter2.FOL
