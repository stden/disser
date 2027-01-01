import Disser.Chapter2.Model

namespace Disser.Chapter2.TraceAndImpact

/-!
# Глава 2: Утверждения 3, 4 и 5

Покрываются:
- `typst/parts/section2/05-formal-properties.typ` (L38–66)
-/

/-- Композиция бинарных отношений слева направо: `(a, c) ∈ r₁ ; r₂ ↔ ∃ b, r₁ a b ∧ r₂ b c`. -/
def relComp {α β γ : Type} (r₁ : α → β → Prop) (r₂ : β → γ → Prop) (a : α) (c : γ) : Prop :=
  ∃ b, r₁ a b ∧ r₂ b c

/-- Обратное отношение: `(b, a) ∈ r⁻¹ ↔ (a, b) ∈ r`. -/
def relInv {α β : Type} (r : α → β → Prop) (b : β) (a : α) : Prop :=
  r a b

/-- Тождество `(r₁ ; r₂)⁻¹ = r₂⁻¹ ; r₁⁻¹`. -/
theorem relInv_comp {α β γ : Type} (r₁ : α → β → Prop) (r₂ : β → γ → Prop) :
    ∀ c a, relInv (relComp r₁ r₂) c a ↔ relComp (relInv r₂) (relInv r₁) c a := by
  intro c a
  simp only [relInv, relComp]
  constructor
  · rintro ⟨b, h₁, h₂⟩; exact ⟨b, h₂, h₁⟩
  · rintro ⟨b, h₂, h₁⟩; exact ⟨b, h₁, h₂⟩

/-- Ассоциативность композиции бинарных отношений. -/
theorem relComp_assoc {α β γ δ : Type}
    (r₁ : α → β → Prop) (r₂ : β → γ → Prop) (r₃ : γ → δ → Prop) :
    ∀ a d, relComp (relComp r₁ r₂) r₃ a d ↔ relComp r₁ (relComp r₂ r₃) a d := by
  intro a d
  simp only [relComp]
  constructor
  · rintro ⟨c, ⟨b, h₁, h₂⟩, h₃⟩; exact ⟨b, h₁, c, h₂, h₃⟩
  · rintro ⟨b, h₁, c, h₂, h₃⟩; exact ⟨c, ⟨b, h₁, h₂⟩, h₃⟩

/-- Отношение трассировки «артефакт — концепт»: `Tr = Φ_S ∘ Φ_P ∘ Φ_D`. -/
def Tr {n : Nat} (M : ModelSnapshot n) (a c : Fin n) : Prop :=
  relComp (relComp (fun x y => M.PhiS x y = true) (fun x y => M.PhiP x y = true))
          (fun x y => M.PhiD x y = true) a c

/-- Утверждение 3(а): прямая и обратная трассировка взаимно согласованы:
`(a, c) ∈ Tr ↔ (c, a) ∈ Tr⁻¹ = Φ_D⁻¹ ∘ Φ_P⁻¹ ∘ Φ_S⁻¹`. -/
theorem prop3a_trace_inverse {n : Nat} (M : ModelSnapshot n) (a c : Fin n) :
    Tr M a c ↔
      relComp (relInv (fun x y => M.PhiD x y = true))
              (relComp (relInv (fun x y => M.PhiP x y = true))
                       (relInv (fun x y => M.PhiS x y = true))) c a := by
  simp only [Tr, relComp, relInv]
  constructor
  · rintro ⟨s, ⟨p, hS, hP⟩, hD⟩; exact ⟨s, hD, p, hP, hS⟩
  · rintro ⟨p, hD, s, hP, hS⟩; exact ⟨p, ⟨s, hS, hP⟩, hD⟩

/-- Утверждение 3(б): семейство графов `quadraticFamily k` (`k` артефактов,
1 конструкция, 1 сценарий, `k` концептов) имеет `m = 2*k + 1` пар и `|Tr| = k²`. -/
structure QuadNode (k : Nat) where
  idx : Fin (2 * k + 2)
  deriving DecidableEq

def qArt (k : Nat) (i : Fin k) : Fin (2 * k + 2) :=
  ⟨i.val, by omega⟩

def qConstruct (k : Nat) : Fin (2 * k + 2) :=
  ⟨k, by omega⟩

def qScenario (k : Nat) : Fin (2 * k + 2) :=
  ⟨k + 1, by omega⟩

def qConcept (k : Nat) (j : Fin k) : Fin (2 * k + 2) :=
  ⟨k + 2 + j.val, by omega⟩

def quadraticFamily (k : Nat) : ModelSnapshot (2 * k + 2) where
  isC   := fun x => decide (k + 2 ≤ x.val)
  isLP  := fun x => decide (x.val = k + 1)
  isP   := fun x => decide (x.val = k + 1)
  isK   := fun _ => false
  isN   := fun x => decide (x.val = k)
  isArt := fun x => decide (x.val < k)
  R     := fun _ _ => false
  E     := fun _ _ => false
  PhiD  := fun p c => decide (p.val = k + 1 ∧ k + 2 ≤ c.val)
  PhiP  := fun s p => decide (s.val = k ∧ p.val = k + 1)
  PhiS  := fun a s => decide (a.val < k ∧ s.val = k)
  lp_partition := by
    intro x; simp
  pk_disjoint := by
    intro x; simp
  carrier_union := by
    intro x; simp only [Bool.or_eq_true, decide_eq_true_eq]; omega
  R_typed := by intro x y h; simp at h
  E_typed := by intro x y h; simp at h
  PhiD_typed := by
    intro x y h; simp only [decide_eq_true_eq] at h ⊢; exact h
  PhiP_typed := by
    intro x y h; simp only [decide_eq_true_eq] at h ⊢; exact h
  PhiS_typed := by
    intro x y h; simp only [decide_eq_true_eq] at h ⊢; exact h
  PhiS_total := by
    intro a ha
    simp only [decide_eq_true_eq] at ha
    exact ⟨⟨k, by omega⟩, by simp [ha]⟩
  PhiS_func := by
    intro a s₁ s₂ h₁ h₂
    simp only [decide_eq_true_eq] at h₁ h₂
    ext; omega

/-- Подсчёт пар в отношениях `quadraticFamily k`: `k + 1 + k = 2k + 1`. -/
def quadraticEdgeCount (k : Nat) : Nat := k + 1 + k

theorem quadratic_edge_count_eq (k : Nat) : quadraticEdgeCount k = 2 * k + 1 := by
  unfold quadraticEdgeCount; omega

/-- В `quadraticFamily k` КАЖДАЯ пара `(art i, concept j)` принадлежит `Tr`,
что даёт ровно `k * k = k²` пар в `Tr` при `m = 2k + 1`. -/
theorem prop3b_quadratic_lower_bound (k : Nat) (i j : Fin k) :
    Tr (quadraticFamily k) (qArt k i) (qConcept k j) := by
  refine ⟨qScenario k, ⟨qConstruct k, ?_, ?_⟩, ?_⟩
  · simp [quadraticFamily, qArt, qConstruct]
  · simp [quadraticFamily, qConstruct, qScenario]
  · simp [quadraticFamily, qScenario, qConcept]

/-- Точная характеристика пар в `Tr (quadraticFamily k)`: ровно `Art × C`. -/
theorem prop3b_quadratic_exact (k : Nat) (a c : Fin (2 * k + 2)) :
    Tr (quadraticFamily k) a c ↔ a.val < k ∧ k + 2 ≤ c.val := by
  constructor
  · rintro ⟨p, ⟨s, hS, hP⟩, hD⟩
    simp only [quadraticFamily, decide_eq_true_eq] at hS hP hD
    exact ⟨hS.1, hD.2⟩
  · rintro ⟨ha, hc⟩
    refine ⟨qScenario k, ⟨qConstruct k, ?_, ?_⟩, ?_⟩
    · simp [quadraticFamily, qConstruct, ha]
    · simp [quadraticFamily, qConstruct, qScenario]
    · simp [quadraticFamily, qScenario, hc]

/-- Дефект формулировки Утверждения 3(б) (`05-formal-properties.typ` L38):
при `m = 0` и `n ≥ 1` (пустое множество рёбер, но непустое множество артефактов/концептов)
выражения `O(m)` и `O(|Art| · m)` обращаются в `0`, тогда как сам обход/обращение
к структуре требует хотя бы 1 шага (следует писать `O(m + 1)` / `O(n + m)`). -/
theorem error_prop3b_zero_edges :
    let m : Nat := 0
    let artCount : Nat := 1
    m = 0 ∧ artCount * m = 0 ∧ (1 : Nat) > m := by
  decide

/-- Верификация исправления Утверждения 3(б): оценки `m + 1` и `|Art| · (m + 1)`
не вырождаются в ноль при `m = 0`. -/
theorem prop3b_nonzero_bound (m artCount : Nat) :
    1 ≤ m + 1 ∧ artCount ≤ artCount * (m + 1) := by
  refine ⟨by omega, ?_⟩
  calc artCount = artCount * 1 := by simp
    _ ≤ artCount * (m + 1) := Nat.mul_le_mul_left artCount (by omega)

/-- Утверждение 3(в): если каждый артефакт отображён в конструкцию, каждая конструкция
связана с элементом `L_P`, а каждый элемент `L_P` — с концептом, то для любого `a ∈ Art`
найдётся `c ∈ C` с `(a, c) ∈ Tr`. -/
theorem prop3c_total_coverage {n : Nat} (M : ModelSnapshot n)
    (hS : ∀ a, M.isArt a = true → ∃ s, M.isN s = true ∧ M.PhiS a s = true)
    (hP : ∀ s, M.isN s = true → ∃ p, M.isLP p = true ∧ M.PhiP s p = true)
    (hD : ∀ p, M.isLP p = true → ∃ c, M.isC c = true ∧ M.PhiD p c = true) :
    ∀ a, M.isArt a = true → ∃ c, M.isC c = true ∧ Tr M a c := by
  intro a ha
  rcases hS a ha with ⟨s, hs, hAS⟩
  rcases hP s hs with ⟨p, hp, hSP⟩
  rcases hD p hp with ⟨c, hc, hPC⟩
  exact ⟨c, hc, p, ⟨s, hAS, hSP⟩, hPC⟩

/-- Находка `finding_prop3c_redundant_premise`: первое условие п. 3(в)
(`∀ a ∈ Art, ∃ s ∈ N, Φ_S(a, s)`) автоматически следует из тотальности и типизации `Φ_S`,
уже заданных в `05-formal-properties.typ` L16. -/
theorem finding_prop3c_redundant_premise {n : Nat} (M : ModelSnapshot n) :
    ∀ a, M.isArt a = true → ∃ s, M.isN s = true ∧ M.PhiS a s = true := by
  intro a ha
  rcases M.PhiS_total a ha with ⟨s, hAS⟩
  exact ⟨s, (M.PhiS_typed a s hAS).2, hAS⟩

/-!
## Утверждение 4: завершаемость и точность анализа влияния (Кнастер — Тарский)
-/

abbrev SetB (n : Nat) := Fin n → Bool

def subsetB {n : Nat} (X Y : SetB n) : Prop :=
  ∀ x, X x = true → Y x = true

def cardB {n : Nat} (X : SetB n) : Nat :=
  ((List.finRange n).filter (fun x => X x)).length

private theorem filter_length_le {α : Type} (xs : List α) (p q : α → Bool)
    (h : ∀ x ∈ xs, p x = true → q x = true) :
    (xs.filter p).length ≤ (xs.filter q).length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have ih' := ih (fun y hy => h y (List.mem_cons_of_mem x hy))
    have hx := h x (List.mem_cons_self ..)
    cases hp : p x <;> cases hq : q x
    · simp [List.filter, hp, hq]; exact ih'
    · simp [List.filter, hp, hq]; omega
    · exfalso
      have := hx hp
      simp [hq] at this
    · simp [List.filter, hp, hq]; exact ih'

private theorem filter_length_lt_of_witness {α : Type} (xs : List α) (p q : α → Bool)
    (h : ∀ x ∈ xs, p x = true → q x = true)
    (w : α) (hw : w ∈ xs) (hpw : p w = false) (hqw : q w = true) :
    (xs.filter p).length < (xs.filter q).length := by
  induction xs with
  | nil => simp at hw
  | cons x xs ih =>
    simp only [List.mem_cons] at hw
    have hrest : ∀ y ∈ xs, p y = true → q y = true :=
      fun y hy => h y (List.mem_cons_of_mem x hy)
    cases hw with
    | inl hEq =>
      subst hEq
      have hle := filter_length_le xs p q hrest
      simp [List.filter, hpw, hqw]
      omega
    | inr hMem =>
      have hlt := ih hrest hMem
      have hx := h x List.mem_cons_self
      cases hpx : p x <;> cases hqx : q x
      · simp [List.filter, hpx, hqx]; exact hlt
      · simp [List.filter, hpx, hqx]; omega
      · exfalso; have := hx hpx; simp [hqx] at this
      · simp [List.filter, hpx, hqx]; exact hlt

theorem cardB_le_n {n : Nat} (X : SetB n) : cardB X ≤ n := by
  unfold cardB
  calc ((List.finRange n).filter (fun x => X x)).length
      ≤ (List.finRange n).length := List.length_filter_le _ _
    _ = n := List.length_finRange

theorem cardB_mono {n : Nat} {X Y : SetB n} (h : subsetB X Y) : cardB X ≤ cardB Y :=
  filter_length_le (List.finRange n) X Y (fun x _ hx => h x hx)

theorem cardB_strict_mono {n : Nat} {X Y : SetB n} (h : subsetB X Y)
    (hneq : ∃ w, X w = false ∧ Y w = true) : cardB X < cardB Y := by
  rcases hneq with ⟨w, hXw, hYw⟩
  exact filter_length_lt_of_witness (List.finRange n) X Y (fun x _ hx => h x hx)
    w (List.mem_finRange w) hXw hYw

/-- Оператор распространения влияния `F(X) = δ ∪ {y | ∃ x ∈ X, D x y}`. -/
def stepOp {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n) (X : SetB n) : SetB n :=
  fun y => delta y || (List.finRange n).any (fun x => X x && D x y)

/-- Монотонность оператора `stepOp`. -/
theorem stepOp_mono {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    {X Y : SetB n} (h : subsetB X Y) :
    subsetB (stepOp D delta X) (stepOp D delta Y) := by
  intro y hy
  simp only [stepOp, Bool.or_eq_true, List.any_eq_true, Bool.and_eq_true] at hy ⊢
  cases hy with
  | inl hd => exact Or.inl hd
  | inr hex =>
    rcases hex with ⟨x, _, hXx, hDxy⟩
    exact Or.inr ⟨x, List.mem_finRange x, h x hXx, hDxy⟩

/-- Итерация `X_0 = δ, X_{k+1} = F(X_k)`. -/
def iterOp {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n) : Nat → SetB n
  | 0     => delta
  | k + 1 => stepOp D delta (iterOp D delta k)

theorem iterOp_subset_succ {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n) (k : Nat) :
    subsetB (iterOp D delta k) (iterOp D delta (k + 1)) := by
  induction k with
  | zero =>
    intro y hy
    simp only [iterOp, stepOp, Bool.or_eq_true]
    exact Or.inl hy
  | succ k ih =>
    exact stepOp_mono D delta ih

theorem iterOp_fix_persist {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    {k : Nat} (h : iterOp D delta k = iterOp D delta (k + 1)) :
    ∀ j, k ≤ j → iterOp D delta j = iterOp D delta (j + 1) := by
  intro j hkj
  induction j with
  | zero =>
    have : k = 0 := by omega
    subst this; exact h
  | succ j ih =>
    by_cases heq : k = j + 1
    · subst heq; exact h
    · have hprev := ih (by omega)
      show stepOp D delta (iterOp D delta j) = stepOp D delta (iterOp D delta (j + 1))
      rw [hprev]

private theorem iterOp_stabilizes_aux {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    (k : Nat) (budget : Nat)
    (hbud : n - cardB (iterOp D delta k) ≤ budget) :
    iterOp D delta (k + budget) = iterOp D delta (k + budget + 1) := by
  induction budget generalizing k with
  | zero =>
    have hcard_ge : n ≤ cardB (iterOp D delta k) := by omega
    have hsub := iterOp_subset_succ D delta k
    funext y
    cases h1 : iterOp D delta k y with
    | true => exact (hsub y h1).symm
    | false =>
      cases h2 : iterOp D delta (k + 1) y with
      | false => rfl
      | true =>
        have hlt := cardB_strict_mono hsub ⟨y, h1, h2⟩
        have hle := cardB_le_n (iterOp D delta (k + 1))
        omega
  | succ b ih =>
    by_cases hEq : iterOp D delta k = iterOp D delta (k + 1)
    · exact iterOp_fix_persist D delta hEq (k + (b + 1)) (by omega)
    · have hsub := iterOp_subset_succ D delta k
      have hwit : ∃ w, iterOp D delta k w = false ∧ iterOp D delta (k + 1) w = true := by
        cases hDec : (List.finRange n).find? (fun w => !(iterOp D delta k w) && iterOp D delta (k + 1) w) with
        | some w =>
          have hmem := List.find?_some hDec
          simp only [Bool.and_eq_true, Bool.not_eq_true'] at hmem
          exact ⟨w, hmem.1, hmem.2⟩
        | none =>
          exfalso
          apply hEq
          funext w
          have hnone := List.find?_eq_none.mp hDec w (List.mem_finRange w)
          simp only [Bool.and_eq_true, Bool.not_eq_true', not_and] at hnone
          cases h1 : iterOp D delta k w with
          | true => exact (hsub w h1).symm
          | false =>
            cases h2 : iterOp D delta (k + 1) w with
            | false => rfl
            | true => exact absurd h2 (hnone h1)
      have hlt := cardB_strict_mono hsub hwit
      have hres := ih (k + 1) (by omega)
      have hidx : k + 1 + b = k + (b + 1) := by omega
      rw [hidx] at hres
      exact hres

/-- Утверждение 4 (стабилизация за `≤ n` шагов): `X_n = F(X_n)`. -/
theorem prop4_stabilizes_in_n_steps {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n) :
    iterOp D delta n = stepOp D delta (iterOp D delta n) := by
  have h := iterOp_stabilizes_aux D delta 0 n (by omega)
  simp only [Nat.zero_add] at h
  exact h

/-- Уточнённая граница: при непустом `δ` (и `n ≥ 1`) стабилизация происходит не более чем за `n - 1` шагов. -/
theorem prop4_stabilizes_in_n_minus_1_of_nonempty {n : Nat} (D : Fin n → Fin n → Bool)
    (delta : SetB n) (d₀ : Fin n) (hd : delta d₀ = true) :
    iterOp D delta (n - 1) = stepOp D delta (iterOp D delta (n - 1)) := by
  have hpos : 1 ≤ cardB delta := by
    unfold cardB
    have hmem : d₀ ∈ (List.finRange n).filter (fun x => delta x) :=
      List.mem_filter.mpr ⟨List.mem_finRange d₀, hd⟩
    exact List.length_pos_of_mem hmem
  have h := iterOp_stabilizes_aux D delta 0 (n - 1) (by change n - cardB delta ≤ n - 1; omega)
  simp only [Nat.zero_add] at h
  exact h

/-- При `δ = ∅` стабилизация происходит за 0 шагов. -/
theorem prop4_empty_delta_zero_steps {n : Nat} (D : Fin n → Fin n → Bool) :
    iterOp D (fun _ => false) 0 = stepOp D (fun _ => false) (iterOp D (fun _ => false) 0) := by
  funext y
  simp [iterOp, stepOp]

/-- Утверждение 4 (наименьшая неподвижная точка): `iterOp D delta n` содержится
в любой неподвижной точке `X`, удовлетворяющей `stepOp D delta X = X`. -/
theorem prop4_least_fixpoint {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    (X : SetB n) (hfix : stepOp D delta X = X) :
    subsetB (iterOp D delta n) X := by
  have hstep : ∀ k, subsetB (iterOp D delta k) X := by
    intro k
    induction k with
    | zero =>
      intro y hy
      rw [← hfix]
      simp only [stepOp, Bool.or_eq_true]
      exact Or.inl hy
    | succ k ih =>
      intro y hy
      rw [← hfix]
      exact stepOp_mono D delta ih y hy
  exact hstep n

/-- Достижимость из множества `delta` за не более чем `k` шагов. -/
inductive ReachIn {α : Type} (r : α → α → Bool) (delta : α → Bool) : Nat → α → Prop where
  | base (k : Nat) {x : α} : delta x = true → ReachIn r delta k x
  | step (k : Nat) {x y : α} : ReachIn r delta k x → r x y = true → ReachIn r delta (k + 1) y

/-- Утверждение 4 (точное совпадение итерации с достижимостью за `≤ k` шагов). -/
theorem prop4_iter_iff_reachIn {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    (k : Nat) (y : Fin n) :
    iterOp D delta k y = true ↔ ReachIn D delta k y := by
  induction k generalizing y with
  | zero =>
    constructor
    · intro h; exact ReachIn.base 0 h
    · intro h; cases h with | base _ hd => exact hd
  | succ k ih =>
    simp only [iterOp, stepOp, Bool.or_eq_true, List.any_eq_true, Bool.and_eq_true]
    constructor
    · intro h
      cases h with
      | inl hd => exact ReachIn.base (k + 1) hd
      | inr hex =>
        rcases hex with ⟨x, _, hXx, hDxy⟩
        exact ReachIn.step k ((ih x).mp hXx) hDxy
    · intro h
      cases h with
      | base _ hd => exact Or.inl hd
      | step _ hx hDxy => exact Or.inr ⟨_, List.mem_finRange _, (ih _).mpr hx, hDxy⟩

/-- Достижимость в графе `D` из множества `delta` (произвольной длины). -/
def ReachFrom {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n) (y : Fin n) : Prop :=
  ∃ x : Fin n, delta x = true ∧ Reach D x y

private theorem reach_append_edge {α : Type} {r : α → α → Bool} {x y z : α}
    (h1 : Reach r x y) (h2 : r y z = true) : Reach r x z := by
  induction h1 with
  | refl _ => exact Reach.step h2 (Reach.refl z)
  | step hxy _ ih => exact Reach.step hxy (ih h2)

private theorem reachIn_implies_reachFrom {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    {k : Nat} {y : Fin n} (h : ReachIn D delta k y) : ReachFrom D delta y := by
  induction h with
  | base _ hd => exact ⟨_, hd, Reach.refl _⟩
  | step _ _ hDxy ih =>
    rcases ih with ⟨s, hs, hreach⟩
    exact ⟨s, hs, reach_append_edge hreach hDxy⟩

/-- Утверждение 4 (точность относительно полной достижимости в `D`). -/
theorem prop4_exact_reachability {n : Nat} (D : Fin n → Fin n → Bool) (delta : SetB n)
    (y : Fin n) :
    iterOp D delta n y = true ↔ ReachFrom D delta y := by
  constructor
  · intro h
    exact reachIn_implies_reachFrom D delta ((prop4_iter_iff_reachIn D delta n y).mp h)
  · rintro ⟨s, hs, hreach⟩
    have hfix := prop4_stabilizes_in_n_steps D delta
    have hclosed : ∀ x z, iterOp D delta n x = true → D x z = true → iterOp D delta n z = true := by
      intro x z hx hDxz
      rw [hfix]
      simp only [stepOp, Bool.or_eq_true, List.any_eq_true, Bool.and_eq_true]
      exact Or.inr ⟨x, List.mem_finRange x, hx, hDxz⟩
    have hstart : iterOp D delta n s = true :=
      (prop4_iter_iff_reachIn D delta n s).mpr (ReachIn.base n hs)
    have hWalk : ∀ {a b : Fin n}, Reach D a b → iterOp D delta n a = true → iterOp D delta n b = true := by
      intro a b hr ha
      induction hr with
      | refl _ => exact ha
      | step hxy _ ih => exact ih (hclosed _ _ ha hxy)
    exact hWalk hreach hstart

/-!
## Утверждение 5: сохранение инвариантов при вероятностной генерации
-/

/-- Переход с независимой проверкой инварианта `PhiHard` и типовой/синтаксической проверки ПОЯ. -/
def GuardedStep {State : Type} (PhiHard syntaxOk : State → Prop) (_s₁ s₂ : State) : Prop :=
  PhiHard s₂ ∧ syntaxOk s₂

/-- Достижимость из `s₀` за конечное число принятых переходов (для любого генератора). -/
inductive ReachableGuarded {State : Type} (PhiHard syntaxOk : State → Prop) :
    State → State → Prop where
  | refl (s : State) : ReachableGuarded PhiHard syntaxOk s s
  | step {s₀ _s₁ s₂ : State} :
      ReachableGuarded PhiHard syntaxOk s₀ s₁ →
      GuardedStep PhiHard syntaxOk s₁ s₂ →
      ReachableGuarded PhiHard syntaxOk s₀ s₂

/-- Утверждение 5: при произвольном (сколь угодно ненадёжном) генераторе каждое
достижимое принятыми переходами состояние удовлетворяет `PhiHard`. -/
theorem prop5_invariant_preservation {State : Type}
    (PhiHard syntaxOk : State → Prop) (s₀ s : State)
    (h₀ : PhiHard s₀)
    (hreach : ReachableGuarded PhiHard syntaxOk s₀ s) :
    PhiHard s := by
  induction hreach with
  | refl => exact h₀
  | step _ hstep _ => exact hstep.1

/-- Подтверждение оговорки `05-formal-properties.typ` L65:
Утверждение 5 не гарантирует живости (существования принятого перехода). -/
theorem prop5_no_liveness_guarantee :
    ∃ (PhiHard syntaxOk : Nat → Prop) (s₀ : Nat),
      PhiHard s₀ ∧ ∀ s, ¬ (s ≠ s₀ ∧ GuardedStep PhiHard syntaxOk s₀ s) := by
  refine ⟨fun s => s = 0, fun _ => True, 0, rfl, ?_⟩
  intro s ⟨hne, hstep⟩
  exact hne hstep.1

/-- Объединённый граф зависимостей `D_t ∪ D_{t+1}` на общем конечном носителе `U_t ∪ U_{t+1}`
при добавлении/удалении элементов между версиями (Утверждение 4). -/
def unionGraph {n : Nat} (D₁ D₂ : Fin n → Fin n → Bool) (x y : Fin n) : Bool :=
  D₁ x y || D₂ x y

theorem prop4_union_stabilizes_and_contains {n : Nat}
    (D₁ D₂ : Fin n → Fin n → Bool) (delta : SetB n) :
    let D := unionGraph D₁ D₂
    iterOp D delta n = stepOp D delta (iterOp D delta n) ∧
    subsetB (iterOp D₁ delta n) (iterOp D delta n) := by
  refine ⟨prop4_stabilizes_in_n_steps (unionGraph D₁ D₂) delta, ?_⟩
  intro y hy
  have hMono : ∀ k z, iterOp D₁ delta k z = true → iterOp (unionGraph D₁ D₂) delta k z = true := by
    intro k
    induction k with
    | zero => intro z hz; exact hz
    | succ k ih =>
      intro z hz
      simp only [iterOp, stepOp, Bool.or_eq_true, List.any_eq_true, Bool.and_eq_true] at hz ⊢
      cases hz with
      | inl hd => exact Or.inl hd
      | inr hex =>
        rcases hex with ⟨x, hxMem, hXz, hDxz⟩
        exact Or.inr ⟨x, hxMem, ih x hXz, by simp [unionGraph, hDxz]⟩
  exact hMono n y hy

end Disser.Chapter2.TraceAndImpact
