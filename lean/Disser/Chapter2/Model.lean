namespace Disser.Chapter2

/-!
# Глава 2: Многоуровневая модель `M = ⟨L_D, L_P, L_S, Φ, Ψ⟩` и преобразования

Покрываются:
- `typst/parts/section2/02-knowledge-model.typ`
- `typst/parts/section2/03-lifecycle.typ`
- `typst/parts/section2/04-transformations.typ` (L1–39)
- `typst/parts/section2/05-formal-properties.typ` (L6–18)
-/

/-- Классификация концептов онтологического уровня `L_D`. -/
inductive ConceptKind where
  | entity
  | event
  | policy
  deriving DecidableEq, Repr

/-- Объявление атрибута `a ∈ Name × C × T_A` (`02-knowledge-model.typ` L13). -/
structure AttrDecl (Name C TA : Type) where
  name  : Name
  owner : C
  ty    : TA

/-- Онтологический граф `G_D = (C, R, A)`. -/
structure OntologyGraph (C Name TA : Type) where
  concepts : C → Bool
  kindOf   : C → ConceptKind
  rel      : C → C → Bool
  attrs    : List (AttrDecl Name C TA)

/-- Кортеж сценария `p = ⟨goal, context, actors, constraints⟩` (`02-knowledge-model.typ` L17). -/
structure Scenario (Goal Ctx Actor Constr : Type) where
  goal        : Goal
  context     : Ctx
  actors      : List Actor
  constraints : List Constr

/-- Кортеж навыка агента `k = ⟨p, I_k, O_k, pre_k, A_k, post_k, stop_k⟩` (`02-knowledge-model.typ` L23–24). -/
structure Skill (P ArtSpec Pre Act Post Stop : Type) where
  scenario  : P
  inputs    : List ArtSpec
  outputs   : List ArtSpec
  pre       : Pre
  actions   : List Act
  post      : Post
  stop      : Stop
  maxBudget : Nat

/-- Метамодель уровня программных конструкций `Meta = ⟨N, E, T⟩` (`02-knowledge-model.typ` L30). -/
structure Metamodel (N T : Type) where
  nodes : N → Bool
  edges : N → N → Bool
  types : T → Bool

/-- Элемент журнала версий `Ψ` (`02-knowledge-model.typ` L32). -/
structure VersionEntry (LayerState Elem : Type) where
  time   : Nat
  state  : LayerState
  traces : Elem → List Elem

/-- Конечная реляционная структура `𝔐_t = ⟨U; C, L_P, P, K, N, Art; R, E, Φ_D, Φ_P, Φ_S⟩`
(`05-formal-properties.typ` L10–16).

Обратите внимание: в тексте L12 явно задана дизъюнктность `P ∩ K = ∅` (и `L_P = P ∪ K`),
но НЕ зафиксирована попарная дизъюнктность уровней `C, L_P, N, Art`. Поэтому структура
`ModelSnapshot` намеренно не требует попарной дизъюнктности уровней — это позволяет
формально воспроизвести дефект `error_layer_disjointness_omitted` ниже. -/
structure ModelSnapshot (n : Nat) where
  isC   : Fin n → Bool
  isLP  : Fin n → Bool
  isP   : Fin n → Bool
  isK   : Fin n → Bool
  isN   : Fin n → Bool
  isArt : Fin n → Bool
  R     : Fin n → Fin n → Bool
  E     : Fin n → Fin n → Bool
  PhiD  : Fin n → Fin n → Bool
  PhiP  : Fin n → Fin n → Bool
  PhiS  : Fin n → Fin n → Bool
  lp_partition  : ∀ x, isLP x = (isP x || isK x)
  pk_disjoint   : ∀ x, !(isP x && isK x)
  carrier_union : ∀ x, isC x || isLP x || isN x || isArt x
  R_typed       : ∀ x y, R x y = true → isC x = true ∧ isC y = true
  E_typed       : ∀ x y, E x y = true → isN x = true ∧ isN y = true
  PhiD_typed    : ∀ x y, PhiD x y = true → isLP x = true ∧ isC y = true
  PhiP_typed    : ∀ x y, PhiP x y = true → isN x = true ∧ isLP y = true
  PhiS_typed    : ∀ x y, PhiS x y = true → isArt x = true ∧ isN y = true
  PhiS_total    : ∀ a, isArt a = true → ∃ s, PhiS a s = true
  PhiS_func     : ∀ a s₁ s₂, PhiS a s₁ = true → PhiS a s₂ = true → s₁ = s₂

/-- Дополнительный инвариант попарной дизъюнктности уровней `C, L_P, N, Art`,
который отсутствует в формулировке `05-formal-properties.typ` L12. -/
def LayersDisjoint {n : Nat} (M : ModelSnapshot n) : Prop :=
  (∀ x, !(M.isC x && M.isLP x) = true) ∧
  (∀ x, !(M.isC x && M.isN x) = true) ∧
  (∀ x, !(M.isC x && M.isArt x) = true) ∧
  (∀ x, !(M.isLP x && M.isN x) = true) ∧
  (∀ x, !(M.isLP x && M.isArt x) = true) ∧
  (∀ x, !(M.isN x && M.isArt x) = true)

/-- Обобщённый предикат `depends(c)` из `04-transformations.typ` L32–34. -/
def depends {n : Nat} (M : ModelSnapshot n) (c : Fin n) : Prop :=
  (∃ d : Fin n, M.R d c = true ∨ M.R c d = true) ∨
  (∃ z : Fin n, M.isLP z = true ∧ M.PhiD z c = true)

/-- Формула покрытия зависимых концептов сценариями из `04-transformations.typ` L28. -/
def dependsCoverage {n : Nat} (M : ModelSnapshot n) : Prop :=
  ∀ c : Fin n, M.isC c = true → depends M c → ∃ p : Fin n, M.isP p = true ∧ M.PhiD p c = true

/-- Инвариант наследования концептов навыками `Φ_D(k) = Φ_D(p)` (`02-knowledge-model.typ` L28). -/
def SkillInheritsScenario {n : Nat} (M : ModelSnapshot n) : Prop :=
  ∀ k : Fin n, M.isK k = true → ∃ p : Fin n, M.isP p = true ∧ ∀ c, M.PhiD k c = M.PhiD p c

/-- Ослабленная версия `depends(c)` без ветви навыков `K` (только `R` и `P`). -/
def dependsNoSkills {n : Nat} (M : ModelSnapshot n) (c : Fin n) : Prop :=
  (∃ d : Fin n, M.R d c = true ∨ M.R c d = true) ∨
  (∃ p : Fin n, M.isP p = true ∧ M.PhiD p c = true)

def dependsCoverageNoSkills {n : Nat} (M : ModelSnapshot n) : Prop :=
  ∀ c : Fin n, M.isC c = true → dependsNoSkills M c → ∃ p : Fin n, M.isP p = true ∧ M.PhiD p c = true

/-- Находка `finding_depends_skill_redundancy`: при выполнении инварианта наследования
`Φ_D(k) = Φ_D(p)` ветвь `∃ z ∈ L_P, Φ_D(z, c)` в `depends(c)` не добавляет ни одного
нового нарушения формулы покрытия по сравнению с `dependsNoSkills`. -/
theorem finding_depends_skill_redundancy {n : Nat} (M : ModelSnapshot n)
    (hInh : SkillInheritsScenario M) :
    dependsCoverage M ↔ dependsCoverageNoSkills M := by
  constructor
  · intro hCov c hc hDep
    apply hCov c hc
    cases hDep with
    | inl hR => exact Or.inl hR
    | inr hP =>
      rcases hP with ⟨p, hp, hPhi⟩
      refine Or.inr ⟨p, ?_, hPhi⟩
      rw [M.lp_partition, hp]
      simp
  · intro hCov c hc hDep
    cases hDep with
    | inl hR => exact hCov c hc (Or.inl hR)
    | inr hLP =>
      rcases hLP with ⟨z, hz, hPhi⟩
      rw [M.lp_partition] at hz
      cases hp : M.isP z with
      | true => exact ⟨z, hp, hPhi⟩
      | false =>
        have hk : M.isK z = true := by
          simp [hp] at hz
          exact hz
        rcases hInh z hk with ⟨p, hpp, hEq⟩
        refine ⟨p, hpp, ?_⟩
        rw [← hEq c]
        exact hPhi

/-- Симметризованный граф зависимостей `D` из утверждения 4 (`05-formal-properties.typ` L46). -/
def symDepGraph {n : Nat} (M : ModelSnapshot n) (x y : Fin n) : Bool :=
  M.R x y || M.R y x ||
  M.E x y || M.E y x ||
  M.PhiD x y || M.PhiD y x ||
  M.PhiP x y || M.PhiP y x ||
  M.PhiS x y || M.PhiS y x

/-- Рефлексивно-транзитивное замыкание отношения (за конечное число шагов). -/
inductive Reach {α : Type} (r : α → α → Bool) : α → α → Prop where
  | refl (x : α) : Reach r x x
  | step {x y z : α} : r x y = true → Reach r y z → Reach r x z

/-- Дефект спецификации `error_layer_disjointness_omitted`:
в `05-formal-properties.typ` L12 не запрещено пересечение уровней `C, L_P, N, Art`.
На `Fin 2` строим допустимую по всем аксиомам `ModelSnapshot` структуру, в которой
вершина `0` принадлежит одновременно `C` и `N` (`0 ∈ C ∩ N`), `1 ∈ Art`,
причём нет НИ ОДНОЙ связи `Φ_D` или `Φ_P` (онтология и процессы изолированы),
однако ребро `R(0, 0)` внутри `C` и `Φ_S(1, 0)` создают путь из концепта `0`
к артефакту `1` (и к узлу метамодели `0`), нарушая разделение уровней. -/
def overlappingLevelsModel : ModelSnapshot 2 where
  isC   := fun x => x == 0
  isLP  := fun _ => false
  isP   := fun _ => false
  isK   := fun _ => false
  isN   := fun x => x == 0
  isArt := fun x => x == 1
  R     := fun x y => (x == 0) && (y == 0)
  E     := fun _ _ => false
  PhiD  := fun _ _ => false
  PhiP  := fun _ _ => false
  PhiS  := fun a s => (a == 1) && (s == 0)
  lp_partition  := by decide
  pk_disjoint   := by decide
  carrier_union := by decide
  R_typed       := by decide
  E_typed       := by decide
  PhiD_typed    := by decide
  PhiP_typed    := by decide
  PhiS_typed    := by decide
  PhiS_total    := by decide
  PhiS_func     := by decide

theorem error_layer_disjointness_omitted :
    ¬ LayersDisjoint overlappingLevelsModel ∧
    overlappingLevelsModel.isC 0 = true ∧
    overlappingLevelsModel.isN 0 = true ∧
    overlappingLevelsModel.isArt 1 = true ∧
    (∀ x y, overlappingLevelsModel.PhiD x y = false) ∧
    (∀ x y, overlappingLevelsModel.PhiP x y = false) ∧
    Reach (symDepGraph overlappingLevelsModel) 0 1 := by
  refine ⟨?_, by decide, by decide, by decide, by decide, by decide, ?_⟩
  · intro h
    have hCN := h.2.1 0
    revert hCN; decide
  · exact Reach.step (by decide : symDepGraph overlappingLevelsModel 0 1 = true) (Reach.refl 1)

/-- Исправленное определение конечной реляционной структуры `𝔐_t`:
добавлены непустота носителя (`1 ≤ n`) и попарная дизъюнктность уровней `C, L_P, N, Art`. -/
structure DisjointModelSnapshot (n : Nat) extends ModelSnapshot n where
  nonempty : 1 ≤ n
  disjoint : LayersDisjoint toModelSnapshot

/-- Верификация исправления: при попарной непересекаемости уровней и пустых `Φ_D`, `Φ_P`
никакой концепт `c ∈ C` не достижим до артефакта `a ∈ Art` в симметризованном графе `D`. -/
theorem disjoint_layers_no_spurious_cross_edge {n : Nat}
    (M : DisjointModelSnapshot n)
    (hNoD : ∀ x y, M.PhiD x y = false)
    (hNoP : ∀ x y, M.PhiP x y = false)
    (c a : Fin n) (hc : M.isC c = true) (ha : M.isArt a = true) :
    ¬ Reach (symDepGraph M.toModelSnapshot) c a := by
  have hStayC : ∀ x y, M.isC x = true → symDepGraph M.toModelSnapshot x y = true → M.isC y = true := by
    intro x y hx hxy
    simp only [symDepGraph, hNoD, hNoP, Bool.or_false, Bool.or_eq_true] at hxy
    rcases hxy with ((((hR1 | hR2) | hE1) | hE2) | hS1) | hS2
    · exact (M.R_typed x y hR1).2
    · exact (M.R_typed y x hR2).1
    · exfalso
      have hN := (M.E_typed x y hE1).1
      have hCN := M.disjoint.2.1 x
      simp [hx, hN] at hCN
    · exfalso
      have hN := (M.E_typed y x hE2).2
      have hCN := M.disjoint.2.1 x
      simp [hx, hN] at hCN
    · exfalso
      have hArt := (M.PhiS_typed x y hS1).1
      have hCA := M.disjoint.2.2.1 x
      simp [hx, hArt] at hCA
    · exfalso
      have hN := (M.PhiS_typed y x hS2).2
      have hCN := M.disjoint.2.1 x
      simp [hx, hN] at hCN
  have hReachC : ∀ {x y : Fin n}, Reach (symDepGraph M.toModelSnapshot) x y →
      M.isC x = true → M.isC y = true := by
    intro x y hr hx
    induction hr with
    | refl _ => exact hx
    | step hxy _ ih => exact ih (hStayC _ _ hx hxy)
  intro hr
  have hcA : M.isC a = true := hReachC hr hc
  have hCA := M.disjoint.2.2.1 a
  simp [hcA, ha] at hCA

/-- Расширенная конечная реляционная структура `𝔐_t^+` (`05-formal-properties.typ` L14):
добавлены унарные предикаты классификации концептов `Entity/Event/Policy` (разбиение `C`)
и бинарное отношение поддержки сценария навыком `Supports ⊆ K × P`. -/
structure ExtendedModelSnapshot (n : Nat) extends DisjointModelSnapshot n where
  isEntity : Fin n → Bool
  isEvent  : Fin n → Bool
  isPolicy : Fin n → Bool
  supports : Fin n → Fin n → Bool
  c_partition : ∀ x, isC x = (isEntity x || isEvent x || isPolicy x)
  ee_disjoint : ∀ x, !(isEntity x && isEvent x) = true
  ep_disjoint : ∀ x, !(isEntity x && isPolicy x) = true
  evp_disjoint : ∀ x, !(isEvent x && isPolicy x) = true
  supports_typed : ∀ k p, supports k p = true → isK k = true ∧ isP p = true

/-- Постусловие `T_{D→P}` в расширенной структуре `𝔐_t^+`. -/
def postDP_ext {n : Nat} (M : ExtendedModelSnapshot n) : Prop :=
  ∀ c : Fin n, (M.isEntity c = true ∨ M.isPolicy c = true) →
    ∃ p : Fin n, M.isP p = true ∧ M.PhiD p c = true

/-- Инвариант наследования концептов навыками `Φ_D(k) = Φ_D(p)` в расширенной структуре `𝔐_t^+`. -/
def skillInheritance_ext {n : Nat} (M : ExtendedModelSnapshot n) : Prop :=
  ∀ k p c : Fin n, M.isK k = true → M.isP p = true → M.isC c = true →
    M.supports k p = true → (M.PhiD k c = M.PhiD p c)

/-- Вычислимая разрешимость `postDP_ext` и `skillInheritance_ext` над `𝔐_t^+`. -/
def evalPostDPExt {n : Nat} (M : ExtendedModelSnapshot n) : Bool :=
  (List.finRange n).all fun c =>
    !(M.isEntity c || M.isPolicy c) ||
    (List.finRange n).any fun p => M.isP p && M.PhiD p c

def evalSkillInheritanceExt {n : Nat} (M : ExtendedModelSnapshot n) : Bool :=
  (List.finRange n).all fun k =>
    (List.finRange n).all fun p =>
      (List.finRange n).all fun c =>
        !(M.isK k && M.isP p && M.isC c && M.supports k p) ||
        (M.PhiD k c == M.PhiD p c)

theorem postDP_ext_decidable {n : Nat} (M : ExtendedModelSnapshot n) :
    evalPostDPExt M = true ↔ postDP_ext M := by
  simp only [evalPostDPExt, postDP_ext, List.all_eq_true, List.any_eq_true,
    Bool.or_eq_true, Bool.not_eq_true', Bool.and_eq_true]
  constructor
  · intro h c hEP
    have hc := h c (List.mem_finRange c)
    rcases hc with hfalse | ⟨p, _, hp, hD⟩
    · exfalso
      cases hEP with
      | inl hE => simp [hE] at hfalse
      | inr hP => simp [hP] at hfalse
    · exact ⟨p, hp, hD⟩
  · intro h c _
    by_cases hEP : M.isEntity c = true ∨ M.isPolicy c = true
    · rcases h c hEP with ⟨p, hp, hD⟩
      exact Or.inr ⟨p, List.mem_finRange p, hp, hD⟩
    · refine Or.inl ?_
      cases hE : M.isEntity c <;> cases hP : M.isPolicy c <;> simp_all

theorem skillInheritance_ext_decidable {n : Nat} (M : ExtendedModelSnapshot n) :
    evalSkillInheritanceExt M = true ↔ skillInheritance_ext M := by
  simp only [evalSkillInheritanceExt, skillInheritance_ext, List.all_eq_true,
    Bool.or_eq_true, Bool.not_eq_true', beq_iff_eq]
  constructor
  · intro h k p c hk hp hc hsup
    have hres := h k (List.mem_finRange k) p (List.mem_finRange p) c (List.mem_finRange c)
    rcases hres with hfalse | heq
    · exfalso; simp [hk, hp, hc, hsup] at hfalse
    · exact heq
  · intro h k _ p _ c _
    by_cases hall : M.isK k = true ∧ M.isP p = true ∧ M.isC c = true ∧ M.supports k p = true
    · rcases hall with ⟨hk, hp, hc, hsup⟩
      exact Or.inr (h k p c hk hp hc hsup)
    · refine Or.inl ?_
      cases hk : M.isK k <;> cases hp : M.isP p <;> cases hc : M.isC c <;> cases hs : M.supports k p <;> simp_all

/-- Тройка преобразования `⟨pre, op, post⟩` (`04-transformations.typ` L3). -/
structure Transform (Src Dst : Type) where
  pre  : Src → Prop
  op   : Src → Dst
  post : Src → Dst → Prop

/-- Корректность запуска преобразования на допустимом входе. -/
def TransformSound {Src Dst : Type} (T : Transform Src Dst) : Prop :=
  ∀ s, T.pre s → T.post s (T.op s)

/-- Шаблон оператора `T_{D→P}` (`04-transformations.typ` L14–18). -/
inductive TDPAction where
  | createEntityScenario
  | createPolicyScenario
  | extendEventScenario
  deriving DecidableEq, Repr

def opDP : ConceptKind → TDPAction
  | .entity => .createEntityScenario
  | .policy => .createPolicyScenario
  | .event  => .extendEventScenario

/-- Постусловие `T_{D→P}` требует покрытия каждой сущности и политики хотя бы одним сценарием. -/
def postDP {n : Nat} (M : ModelSnapshot n) (kind : Fin n → ConceptKind) : Prop :=
  ∀ c, M.isC c = true → (kind c = .entity ∨ kind c = .policy) →
    ∃ p, M.isP p = true ∧ M.PhiD p c = true

/-- Этапы жизненного цикла ПОЯ (`03-lifecycle.typ`). -/
inductive LifecycleStage where
  | init
  | domainAnalysis
  | design
  | validation
  | maintenance
  deriving DecidableEq, Repr

/-- Направление возврата по причине расхождения (`03-lifecycle.typ` L22). -/
inductive DiscrepancyCause where
  | ambiguousTerm
  | weakExpressiveness
  | wrongCodegen
  deriving DecidableEq, Repr

def rollbackTarget : DiscrepancyCause → LifecycleStage
  | .ambiguousTerm      => .domainAnalysis
  | .weakExpressiveness => .design
  | .wrongCodegen       => .validation

end Disser.Chapter2
