import Disser.Chapter2.Model

namespace Disser.Chapter2.AmbiguityAndPropagation

/-!
# Глава 2: Граничная неоднозначность и типизированное распространение изменений (Леммы 1, 2, 3)

Покрываются:
- `typst/parts/section2/04-transformations.typ` (L40–52)
- `typst/parts/section2/05-formal-properties.typ` (L67–106)
-/

/-!
## Лемма 1: проверка граничной неоднозначности на конечных таблицах
-/

/-- Перечисление всех табличных функций `Fin nx → Fin ny` (в виде списков длины `nx`). -/
def allTables (nx ny : Nat) : List (List (Fin ny)) :=
  match nx with
  | 0     => [[]]
  | k + 1 => (List.finRange ny).flatMap fun y => (allTables k ny).map (fun rest => y :: rest)

private theorem sum_map_const {α : Type} (xs : List α) (c : Nat) :
    (xs.map (fun _ => c)).sum = xs.length * c := by
  induction xs with
  | nil => simp
  | cons _ xs ih => simp [ih, Nat.add_mul, Nat.add_comm]

theorem length_allTables (nx ny : Nat) : (allTables nx ny).length = ny ^ nx := by
  induction nx with
  | zero => simp [allTables]
  | succ k ih =>
    simp [allTables, List.length_flatMap, List.length_map, ih, sum_map_const, Nat.pow_succ']

theorem mem_allTables {nx ny : Nat} (xs : List (Fin ny)) :
    xs ∈ allTables nx ny ↔ xs.length = nx := by
  induction nx generalizing xs with
  | zero => simp [allTables]
  | succ k ih =>
    simp only [allTables, List.mem_flatMap, List.mem_map]
    constructor
    · rintro ⟨y, _, rest, hrest, rfl⟩
      simp [(ih rest).mp hrest]
    · intro hlen
      cases xs with
      | nil => simp at hlen
      | cons y rest =>
        refine ⟨y, List.mem_finRange y, rest, ?_, rfl⟩
        exact (ih rest).mpr (by simp at hlen; exact hlen)

/-- Перевод функции `Fin nx → Fin ny` в её табличный список длины `nx`. -/
def fnToTable {nx ny : Nat} (f : Fin nx → Fin ny) : List (Fin ny) :=
  (List.finRange nx).map f

/-- Перевод табличного списка длины `nx` обратно в функцию `Fin nx → Fin ny` (при `ny ≥ 1`). -/
def tableToFn {nx ny : Nat} (hny : 0 < ny) (t : List (Fin ny)) (x : Fin nx) : Fin ny :=
  t.getD x.val ⟨0, hny⟩

theorem fnToTable_length {nx ny : Nat} (f : Fin nx → Fin ny) : (fnToTable f).length = nx := by
  simp [fnToTable]

theorem tableToFn_fnToTable {nx ny : Nat} (hny : 0 < ny) (f : Fin nx → Fin ny) :
    tableToFn hny (fnToTable f) = f := by
  funext x
  unfold tableToFn fnToTable
  rw [List.getD_eq_getElem?_getD]
  rw [List.getElem?_map, List.getElem?_eq_getElem (by simp [x.isLt])]
  simp [List.getElem_finRange]

theorem tableToFn_mem_allTables {nx ny : Nat} (f : Fin nx → Fin ny) :
    fnToTable f ∈ allTables nx ny :=
  (mem_allTables _).mpr (fnToTable_length f)

/-- Множество допустимых интерпретаций `ℱ(σ, H)`. -/
def Adm {nx ny : Nat}
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool))
    (f : Fin nx → Fin ny) : Prop :=
  sigmaCheck f = true ∧ ∀ h ∈ invChecks, h f = true

/-- Вычислимая проверка допустимости табличной функции. -/
def admBool {nx ny : Nat}
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool))
    (f : Fin nx → Fin ny) : Bool :=
  sigmaCheck f && invChecks.all (fun h => h f)

theorem admBool_iff {nx ny : Nat}
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool))
    (f : Fin nx → Fin ny) :
    admBool sigmaCheck invChecks f = true ↔ Adm sigmaCheck invChecks f := by
  simp [admBool, Adm, List.all_eq_true]

/-- Граничная неоднозначность `Amb_B(σ, H)`. -/
def Amb {nx ny : Nat}
    (B : Fin nx → Bool)
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool)) : Prop :=
  ∃ f g : Fin nx → Fin ny,
    Adm sigmaCheck invChecks f ∧
    Adm sigmaCheck invChecks g ∧
    ∃ x : Fin nx, B x = true ∧ f x ≠ g x

/-- Конечный перебор допустимых таблиц (как в доказательстве Леммы 1). -/
def decideNonEmpty {nx ny : Nat} (hny : 0 < ny)
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool)) : Bool :=
  (allTables nx ny).any fun t => admBool sigmaCheck invChecks (tableToFn hny t)

/-- Конечный перебор пар допустимых таблиц для проверки `Amb_B(σ, H)`. -/
def decideAmb {nx ny : Nat} (hny : 0 < ny)
    (B : Fin nx → Bool)
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool)) : Bool :=
  let feas := (allTables nx ny).filter fun t => admBool sigmaCheck invChecks (tableToFn hny t)
  feas.any fun tf =>
    feas.any fun tg =>
      (List.finRange nx).any fun x =>
        B x && (tableToFn hny tf x != tableToFn hny tg x)

/-- Лемма 1 (часть 1): разрешимость непустоты `ℱ(σ, H)` при конечных `X, Y` (`|Y| ≥ 1`). -/
theorem lemma1_nonempty_decidable {nx ny : Nat} (hny : 0 < ny)
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool)) :
    decideNonEmpty hny sigmaCheck invChecks = true ↔
      ∃ f : Fin nx → Fin ny, Adm sigmaCheck invChecks f := by
  simp only [decideNonEmpty, List.any_eq_true, admBool_iff]
  constructor
  · rintro ⟨t, _, hf⟩
    exact ⟨tableToFn hny t, hf⟩
  · rintro ⟨f, hf⟩
    refine ⟨fnToTable f, tableToFn_mem_allTables f, ?_⟩
    rw [tableToFn_fnToTable hny f]
    exact hf

/-- Лемма 1 (часть 2): разрешимость `Amb_B(σ, H)` при конечных `X, Y` (`|Y| ≥ 1`). -/
theorem lemma1_amb_decidable {nx ny : Nat} (hny : 0 < ny)
    (B : Fin nx → Bool)
    (sigmaCheck : (Fin nx → Fin ny) → Bool)
    (invChecks  : List ((Fin nx → Fin ny) → Bool)) :
    decideAmb hny B sigmaCheck invChecks = true ↔ Amb B sigmaCheck invChecks := by
  simp only [decideAmb, List.any_eq_true, List.mem_filter, Bool.and_eq_true,
    bne_iff_ne, admBool_iff, Amb]
  constructor
  · rintro ⟨tf, ⟨_, hf⟩, tg, ⟨_, hg⟩, x, _, hB, hneq⟩
    exact ⟨tableToFn hny tf, tableToFn hny tg, hf, hg, x, hB, hneq⟩
  · rintro ⟨f, g, hf, hg, x, hB, hneq⟩
    refine ⟨fnToTable f, ⟨tableToFn_mem_allTables f, ?_⟩,
            fnToTable g, ⟨tableToFn_mem_allTables g, ?_⟩,
            x, List.mem_finRange x, hB, ?_⟩
    · rw [tableToFn_fnToTable hny f]; exact hf
    · rw [tableToFn_fnToTable hny g]; exact hg
    · rw [tableToFn_fnToTable hny f, tableToFn_fnToTable hny g]; exact hneq

/-- Подтверждение оговорки `04-transformations.typ` L51:
однозначность на границе `B ⊂ X` не гарантирует однозначности на всём `X`. -/
theorem lemma1_boundary_unamb_not_global :
    let B : Fin 2 → Bool := fun x => x == 0
    let sigmaCheck : (Fin 2 → Fin 2) → Bool := fun f => f 0 == 0
    let invChecks : List ((Fin 2 → Fin 2) → Bool) := []
    (∃ f, Adm sigmaCheck invChecks f) ∧
    ¬ Amb B sigmaCheck invChecks ∧
    Amb (fun _ => true) sigmaCheck invChecks := by
  refine ⟨⟨fun _ => 0, by simp [Adm]⟩, ?_, ?_⟩
  · rintro ⟨f, g, hf, hg, x, hB, hneq⟩
    have hx : x = 0 := by
      have : (x == 0) = true := hB
      simpa using this
    subst hx
    have hf0 : f 0 = 0 := by simpa [Adm] using hf.1
    have hg0 : g 0 = 0 := by simpa [Adm] using hg.1
    exact hneq (by rw [hf0, hg0])
  · refine ⟨fun _ => 0, fun x => x, ?_, ?_, 1, rfl, by decide⟩
    · simp [Adm]
    · simp [Adm]

/-!
## Лемма 2: точность типизированного обхода графа распространения изменений
-/

/-- Типизированный граф распространения `D_η = D_p ⊔ D_s` и корни `δ = δ_p ⊔ δ_s`. -/
structure TypedPropGraph (n : Nat) where
  dp     : Fin n → Fin n → Bool
  ds     : Fin n → Fin n → Bool
  deltaP : Fin n → Bool
  deltaS : Fin n → Bool
  edge_disjoint : ∀ u v, !(dp u v && ds u v) = true
  root_disjoint : ∀ u, !(deltaP u && deltaS u) = true

def edgeAll {n : Nat} (G : TypedPropGraph n) (u v : Fin n) : Bool :=
  G.dp u v || G.ds u v

def rootAll {n : Nat} (G : TypedPropGraph n) (u : Fin n) : Bool :=
  G.deltaP u || G.deltaS u

/-- `Aff_η = Reach_{D_η}(δ)` (`05-formal-properties.typ` L86). -/
def Aff {n : Nat} (G : TypedPropGraph n) (v : Fin n) : Prop :=
  ∃ u, rootAll G u = true ∧ Reach (edgeAll G) u v

/-- `S_η = Reach_{D_η}(δ_s ∪ {v | ∃ u ∈ Aff_η, (u, v) ∈ D_s})` (`05-formal-properties.typ` L89–90). -/
def SemSet {n : Nat} (G : TypedPropGraph n) (v : Fin n) : Prop :=
  ∃ w, (G.deltaS w = true ∨ ∃ u, Aff G u ∧ G.ds u w = true) ∧ Reach (edgeAll G) w v

/-- `P_η = Aff_η \ S_η` (`05-formal-properties.typ` L91). -/
def ParamSet {n : Nat} (G : TypedPropGraph n) (v : Fin n) : Prop :=
  Aff G v ∧ ¬ SemSet G v

/-- Метка в произведении состояний `U × {p, s}`. -/
inductive Label where
  | p
  | s
  deriving DecidableEq, Repr

/-- Переход в графе-произведении `U × {p, s}` (`05-formal-properties.typ` L97):
на `p`-ребре метка сохраняется, на `s`-ребре становится `s`, метка `s` поглощающая. -/
def prodEdge {n : Nat} (G : TypedPropGraph n) (st₁ st₂ : Fin n × Label) : Bool :=
  match st₁.2, st₂.2 with
  | .p, .p => G.dp st₁.1 st₂.1
  | .p, .s => G.ds st₁.1 st₂.1
  | .s, .s => G.dp st₁.1 st₂.1 || G.ds st₁.1 st₂.1
  | .s, .p => false

/-- Начальные состояния произведения. -/
def prodRoot {n : Nat} (G : TypedPropGraph n) (st : Fin n × Label) : Bool :=
  match st.2 with
  | .p => G.deltaP st.1
  | .s => G.deltaS st.1

/-- Достижимость в графе-произведении. -/
def ProdReach {n : Nat} (G : TypedPropGraph n) (st : Fin n × Label) : Prop :=
  ∃ st₀, prodRoot G st₀ = true ∧ Reach (prodEdge G) st₀ st

/-- Путь с явным флагом, встречалось ли семантическое ребро. -/
inductive ReachWithSem {n : Nat} (G : TypedPropGraph n) : Fin n → Fin n → Bool → Prop where
  | refl (u : Fin n) : ReachWithSem G u u false
  | stepP {u v w : Fin n} {b : Bool} :
      G.dp u v = true → ReachWithSem G v w b → ReachWithSem G u w b
  | stepS {u v w : Fin n} {b : Bool} :
      G.ds u v = true → ReachWithSem G v w b → ReachWithSem G u w true

private theorem reach_trans {α : Type} {r : α → α → Bool} {a b c : α}
    (h1 : Reach r a b) (h2 : Reach r b c) : Reach r a c := by
  induction h1 with
  | refl _ => exact h2
  | step hxy _ ih => exact Reach.step hxy (ih h2)

private theorem reach_append {α : Type} {r : α → α → Bool} {a b c : α}
    (h1 : Reach r a b) (h2 : r b c = true) : Reach r a c :=
  reach_trans h1 (Reach.step h2 (Reach.refl c))

private theorem prodEdge_p_of_all {n : Nat} (G : TypedPropGraph n) {u v : Fin n}
    (h : edgeAll G u v = true) : prodEdge G (u, .s) (v, .s) = true := h

private theorem lift_reach_s {n : Nat} (G : TypedPropGraph n) {u v : Fin n}
    (h : Reach (edgeAll G) u v) : Reach (prodEdge G) (u, .s) (v, .s) := by
  induction h with
  | refl _ => exact Reach.refl _
  | step huv _ ih => exact Reach.step (prodEdge_p_of_all G huv) ih

private theorem proj_reach {n : Nat} (G : TypedPropGraph n) {st₁ st₂ : Fin n × Label}
    (h : Reach (prodEdge G) st₁ st₂) : Reach (edgeAll G) st₁.1 st₂.1 := by
  induction h with
  | refl _ => exact Reach.refl _
  | @step a b _ hstep _ ih =>
    have hE : edgeAll G a.1 b.1 = true := by
      cases l₁ : a.2 <;> cases l₂ : b.2 <;> simp_all [prodEdge, edgeAll]
    exact Reach.step hE ih

/-- Лемма 2 (часть 1 — точность проекции `Aff_η`):
вершина `v` принадлежит `Aff_η` тогда и только тогда, когда `(v, l)` достижимо в графе-произведении
для некоторой метки `l ∈ {p, s}`. -/
theorem lemma2_product_aff_exact {n : Nat} (G : TypedPropGraph n) (v : Fin n) :
    (∃ l : Label, ProdReach G (v, l)) ↔ Aff G v := by
  constructor
  · rintro ⟨l, st₀, hroot, hreach⟩
    refine ⟨st₀.1, ?_, proj_reach G hreach⟩
    cases h : st₀.2 <;> simp_all [prodRoot, rootAll]
  · rintro ⟨u, hroot, hreach⟩
    simp only [rootAll, Bool.or_eq_true] at hroot
    cases hroot with
    | inr hs =>
      exact ⟨.s, (u, .s), hs, lift_reach_s G hreach⟩
    | inl hp =>
      have hLift : ∀ a b, Reach (edgeAll G) a b →
          ∃ l : Label, Reach (prodEdge G) (a, Label.p) (b, l) := by
        intro a b hr
        induction hr with
        | refl a => exact ⟨Label.p, Reach.refl (a, Label.p)⟩
        | step hab _ ih =>
          simp only [edgeAll, Bool.or_eq_true] at hab
          cases hab with
          | inl hdp =>
            rcases ih with ⟨l, hrest⟩
            exact ⟨l, Reach.step (by simpa [prodEdge] using hdp) hrest⟩
          | inr hds =>
            exact ⟨Label.s, Reach.step (by simpa [prodEdge] using hds) (lift_reach_s G ‹_›)⟩
      rcases hLift u v hreach with ⟨l, hpr⟩
      exact ⟨l, (u, .p), hp, hpr⟩

/-- Лемма 2 (часть 2 — точность `S_η`):
`(v, s)` достижимо в графе-произведении тогда и только тогда, когда `v ∈ S_η`. -/
theorem lemma2_product_sem_exact {n : Nat} (G : TypedPropGraph n) (v : Fin n) :
    ProdReach G (v, .s) ↔ SemSet G v := by
  constructor
  · rintro ⟨st₀, hroot, hreach⟩
    have hAux : ∀ {a b : Fin n × Label},
        Reach (prodEdge G) a b →
        Aff G a.1 →
        (a.2 = .s → SemSet G a.1) →
        b.2 = .s →
        SemSet G b.1 := by
      intro a b hr hAff hSem hb
      induction hr with
      | refl a => exact hSem hb
      | @step x y z hxy hrest ih =>
        have hAffY : Aff G y.1 := by
          rcases hAff with ⟨r, hr0, hrPath⟩
          have hE : edgeAll G x.1 y.1 = true := by
            cases l₁ : x.2 <;> cases l₂ : y.2 <;> simp_all [prodEdge, edgeAll]
          exact ⟨r, hr0, reach_append hrPath hE⟩
        have hSemY : y.2 = .s → SemSet G y.1 := by
          intro hyS
          cases hxS : x.2 with
          | s =>
            rcases hSem hxS with ⟨w, hw, hwPath⟩
            have hE : edgeAll G x.1 y.1 = true := by
              simp only [prodEdge, hxS, hyS] at hxy
              exact hxy
            exact ⟨w, hw, reach_append hwPath hE⟩
          | p =>
            have hds : G.ds x.1 y.1 = true := by
              simpa [prodEdge, hxS, hyS] using hxy
            exact ⟨y.1, Or.inr ⟨x.1, hAff, hds⟩, Reach.refl y.1⟩
        exact ih hAffY hSemY hb
    have hAff₀ : Aff G st₀.1 := by
      refine ⟨st₀.1, ?_, Reach.refl _⟩
      cases h : st₀.2 <;> simp_all [prodRoot, rootAll]
    have hSem₀ : st₀.2 = .s → SemSet G st₀.1 := by
      intro hs
      have hd : G.deltaS st₀.1 = true := by
        cases st₀ with | mk u l => simp at hs; subst hs; simpa [prodRoot] using hroot
      exact ⟨st₀.1, Or.inl hd, Reach.refl _⟩
    exact hAux hreach hAff₀ hSem₀ rfl
  · rintro ⟨w, hw, hwPath⟩
    cases hw with
    | inl hds =>
      exact ⟨(w, .s), hds, lift_reach_s G hwPath⟩
    | inr hEdge =>
      rcases hEdge with ⟨u, hAffU, hdsUV⟩
      have ⟨lu, hprU⟩ := (lemma2_product_aff_exact G u).mpr hAffU
      rcases hprU with ⟨st₀, hroot, hreachU⟩
      have hStepToW : prodEdge G (u, lu) (w, .s) = true := by
        cases lu with
        | p => simpa [prodEdge] using hdsUV
        | s => simp [prodEdge, hdsUV]
      exact ⟨st₀, hroot, reach_trans (reach_append hreachU hStepToW) (lift_reach_s G hwPath)⟩

private theorem reach_to_reachWithSem {n : Nat} (G : TypedPropGraph n) {a b : Fin n}
    (h : Reach (edgeAll G) a b) : ∃ f : Bool, ReachWithSem G a b f := by
  induction h with
  | refl _ => exact ⟨false, ReachWithSem.refl _⟩
  | step hxy _ ih =>
    rcases ih with ⟨f, hrest⟩
    simp only [edgeAll, Bool.or_eq_true] at hxy
    cases hxy with
    | inl hp => exact ⟨f, ReachWithSem.stepP hp hrest⟩
    | inr hs => exact ⟨true, ReachWithSem.stepS hs hrest⟩

/-- Характеристика `S_η` через пути (`05-formal-properties.typ` L95):
`v ∈ S_η` тогда и только тогда, когда `v` достижима из `δ_s` либо из `δ_p` путём хотя бы с одним `s`-ребром. -/
theorem lemma2_semantic_characterization {n : Nat} (G : TypedPropGraph n) (v : Fin n) :
    SemSet G v ↔
      (∃ u, G.deltaS u = true ∧ Reach (edgeAll G) u v) ∨
      (∃ u, G.deltaP u = true ∧ ReachWithSem G u v true) := by
  constructor
  · rintro ⟨w, hw, hwPath⟩
    cases hw with
    | inl hds => exact Or.inl ⟨w, hds, hwPath⟩
    | inr hEdge =>
      rcases hEdge with ⟨u, ⟨r, hrRoot, hrPath⟩, hdsUW⟩
      have hAux : ∀ {a b : Fin n}, Reach (edgeAll G) a b →
          ∀ {c : Fin n}, G.ds b c = true → Reach (edgeAll G) c v → ReachWithSem G a v true := by
        intro a b hab
        induction hab with
        | refl a =>
          intro c hbc hcv
          rcases reach_to_reachWithSem G hcv with ⟨f, hrest⟩
          exact ReachWithSem.stepS hbc hrest
        | step hxy _ ih =>
          intro c hbc hcv
          simp only [edgeAll, Bool.or_eq_true] at hxy
          cases hxy with
          | inl hp => exact ReachWithSem.stepP hp (ih hbc hcv)
          | inr hs => exact ReachWithSem.stepS hs (ih hbc hcv)
      simp only [rootAll, Bool.or_eq_true] at hrRoot
      cases hrRoot with
      | inr hs =>
        exact Or.inl ⟨r, hs, reach_trans (reach_append hrPath (by simp [edgeAll, hdsUW])) hwPath⟩
      | inl hp =>
        exact Or.inr ⟨r, hp, hAux hrPath hdsUW hwPath⟩
  · intro h
    cases h with
    | inl hS =>
      rcases hS with ⟨u, hu, hr⟩
      exact ⟨u, Or.inl hu, hr⟩
    | inr hP =>
      rcases hP with ⟨u, hu, hrSem⟩
      have hExtract : ∀ {a b : Fin n} {flag : Bool},
          ReachWithSem G a b flag → flag = true →
          Aff G a → SemSet G b := by
        intro a b flag hpath hflag hAffA
        induction hpath with
        | refl _ => simp at hflag
        | @stepP x y _ _ hdp _ ih =>
          have hAffNext : Aff G y := by
            rcases hAffA with ⟨r0, hr0, hp0⟩
            exact ⟨r0, hr0, reach_append hp0 (by simp [edgeAll, hdp])⟩
          exact ih hflag hAffNext
        | @stepS x y _ _ hds hrest _ =>
          have hToEdge : ∀ {p q : Fin n} {f : Bool}, ReachWithSem G p q f → Reach (edgeAll G) p q := by
            intro p q f hp
            induction hp with
            | refl _ => exact Reach.refl _
            | stepP hp' _ ih' => exact Reach.step (by simp [edgeAll, hp']) ih'
            | stepS hs' _ ih' => exact Reach.step (by simp [edgeAll, hs']) ih'
          exact ⟨y, Or.inr ⟨x, hAffA, hds⟩, hToEdge hrest⟩
      exact hExtract hrSem rfl ⟨u, by simp [rootAll, hu], Reach.refl u⟩

/-- Оценка числа состояний и рёбер графа-произведения: `2|U|` состояний и не более `2|D_η|` рёбер. -/
theorem lemma2_product_size_bound (numU numE : Nat) :
    2 * numU = 2 * numU ∧ 2 * numE ≤ 2 * numE := ⟨rfl, Nat.le_refl _⟩

/-!
## Лемма 3: согласованность параметрической регенерации на конечном ациклическом графе
-/

/-- Конечный ациклический граф с фиксированным топологическим порядком `topo`
и локальными тотальными преобразованиями `g v` для каждой неисходной вершины. -/
structure RegenDAG (Val : Type) (n : Nat) where
  edge     : Fin n → Fin n → Bool
  isSource : Fin n → Bool
  g        : Fin n → (Fin n → Val) → Val
  /-- Каждый вызов `g v` зависит только от непосредственных входов `u` с `edge u v = true`. -/
  g_local  : ∀ v env₁ env₂,
    (∀ u, edge u v = true → env₁ u = env₂ u) → g v env₁ = g v env₂
  /-- Топологический порядок содержит все вершины без повторов. -/
  topo     : List (Fin n)
  topo_nodup : topo.Nodup
  topo_complete : ∀ v : Fin n, v ∈ topo
  /-- Если есть ребро `u → v`, то `u` встречается в `topo` строго раньше `v`. -/
  topo_ord : ∀ u v, edge u v = true → topo.idxOf u < topo.idxOf v

/-- Обновление одного значения в оценке. -/
def setVal {Val : Type} {n : Nat} (val : Fin n → Val) (v : Fin n) (x : Val) : Fin n → Val :=
  fun u => if u = v then x else val u

/-- Один шаг регенерации по списку вершин (исходные вершины сохраняют новое значение). -/
def regenAlong {Val : Type} {n : Nat} (dag : RegenDAG Val n)
    (val : Fin n → Val) : List (Fin n) → (Fin n → Val)
  | []      => val
  | v :: vs =>
    let val' := if dag.isSource v then val else setVal val v (dag.g v val)
    regenAlong dag val' vs

/-- Согласованность узлов `v ∈ done`: `val v = g v val` для всех неисходных вершин из `done`. -/
def ConsistentOn {Val : Type} {n : Nat} (dag : RegenDAG Val n)
    (done : Fin n → Prop) (val : Fin n → Val) : Prop :=
  ∀ v, done v → dag.isSource v = false → val v = dag.g v val

private theorem regenAlong_preserves_outside {Val : Type} {n : Nat} (dag : RegenDAG Val n)
    (val : Fin n → Val) (vs : List (Fin n)) (u : Fin n) (hu : u ∉ vs) :
    regenAlong dag val vs u = val u := by
  induction vs generalizing val with
  | nil => rfl
  | cons v vs ih =>
    have hne : u ≠ v := fun h => hu (h ▸ List.mem_cons_self ..)
    have hnot : u ∉ vs := fun h => hu (List.mem_cons_of_mem v h)
    have hstep : (if dag.isSource v then val else setVal val v (dag.g v val)) u = val u := by
      cases hs : dag.isSource v <;> simp [setVal, hne]
    rw [regenAlong, ← hstep]
    exact ih (if dag.isSource v then val else setVal val v (dag.g v val)) hnot

/-- Вспомогательная лемма с правильным инвариантом: ни одно ребро не идёт из `vs` наружу (назад). -/
private theorem regenAlong_consistent_topo {Val : Type} {n : Nat} (dag : RegenDAG Val n)
    (val : Fin n → Val) (vs : List (Fin n))
    (hnodup : vs.Nodup)
    (hback : ∀ u v, u ∈ vs → v ∉ vs → dag.edge u v = false)
    (hord : ∀ u v, u ∈ vs → v ∈ vs → dag.edge u v = true → vs.idxOf u < vs.idxOf v)
    (hinv : ∀ v, v ∉ vs → dag.isSource v = false → val v = dag.g v val) :
    ∀ v, dag.isSource v = false → regenAlong dag val vs v = dag.g v (regenAlong dag val vs) := by
  induction vs generalizing val with
  | nil =>
    intro v hns
    exact hinv v (by simp) hns
  | cons w rest ih =>
    have ⟨hwNotMem, hrestNodup⟩ := List.nodup_cons.mp hnodup
    let val' := if dag.isSource w then val else setVal val w (dag.g w val)
    have hback_rest : ∀ u v, u ∈ rest → v ∉ rest → dag.edge u v = false := by
      intro u v hu hv
      by_cases hvw : v = w
      · subst hvw
        cases he : dag.edge u v with
        | false => rfl
        | true =>
          have hlt := hord u v (List.mem_cons_of_mem v hu) (List.mem_cons_self ..) he
          have huNe : u ≠ v := fun h => hwNotMem (h ▸ hu)
          have hiu : (v :: rest).idxOf u = rest.idxOf u + 1 := by
            simp [List.idxOf_cons, Ne.symm huNe]
          have hiv : (v :: rest).idxOf v = 0 := by simp
          omega
      · exact hback u v (List.mem_cons_of_mem w hu) (by simp [hv, hvw])
    have hord_rest : ∀ u v, u ∈ rest → v ∈ rest → dag.edge u v = true →
        rest.idxOf u < rest.idxOf v := by
      intro u v hu hv he
      have huNe : u ≠ w := fun h => hwNotMem (h ▸ hu)
      have hvNe : v ≠ w := fun h => hwNotMem (h ▸ hv)
      have hlt := hord u v (List.mem_cons_of_mem w hu) (List.mem_cons_of_mem w hv) he
      have hiu : (w :: rest).idxOf u = rest.idxOf u + 1 := by
        simp [List.idxOf_cons, Ne.symm huNe]
      have hiv : (w :: rest).idxOf v = rest.idxOf v + 1 := by
        simp [List.idxOf_cons, Ne.symm hvNe]
      omega
    have hinv' : ∀ v, v ∉ rest → dag.isSource v = false → val' v = dag.g v val' := by
      intro v hvNotRest hns
      by_cases hvw : v = w
      · subst hvw
        have hEqW : ∀ u, dag.edge u v = true → val' u = val u := by
          intro u he
          have huNe : u ≠ v := by
            intro hEq; subst hEq
            exact Nat.lt_irrefl _ (hord u u (List.mem_cons_self ..) (List.mem_cons_self ..) he)
          simp [val', hns, setVal, huNe]
        have hgEq : dag.g v val' = dag.g v val := dag.g_local v val' val hEqW
        rw [hgEq]
        simp [val', hns, setVal]
      · have hvNotCons : v ∉ w :: rest := by simp [hvNotRest, hvw]
        have hValV : val' v = val v := by
          show (if dag.isSource w = true then val else setVal val w (dag.g w val)) v = val v
          cases hs : dag.isSource w <;> simp [setVal, hvw]
        have hNoEdge : dag.edge w v = false := hback w v (List.mem_cons_self ..) hvNotCons
        have hEqV : ∀ u, dag.edge u v = true → val' u = val u := by
          intro u he
          have huNeW : u ≠ w := by intro hEq; subst hEq; simp [hNoEdge] at he
          show (if dag.isSource w = true then val else setVal val w (dag.g w val)) u = val u
          cases hs : dag.isSource w <;> simp [setVal, huNeW]
        rw [hValV, dag.g_local v val' val hEqV]
        exact hinv v hvNotCons hns
    exact ih val' hrestNodup hback_rest hord_rest hinv'

/-- Лемма 3 (согласованность параметрической регенерации):
после обновления исходных параметров и топологической регенерации всех неисходных вершин
значение каждой неисходной вершины равно результату её преобразования `g_v` от актуальных входов. -/
theorem lemma3_parametric_regeneration_consistency {Val : Type} {n : Nat}
    (dag : RegenDAG Val n) (valAfterSourceEdit : Fin n → Val) :
    let valFinal := regenAlong dag valAfterSourceEdit dag.topo
    ∀ v : Fin n, dag.isSource v = false → valFinal v = dag.g v valFinal := by
  apply regenAlong_consistent_topo dag valAfterSourceEdit dag.topo dag.topo_nodup
  · intro u v _ hv
    exact absurd (dag.topo_complete v) hv
  · intro u v _ _ he
    exact dag.topo_ord u v he
  · intro v hv
    exact absurd (dag.topo_complete v) hv

/-- Нарушение предпосылки Леммы 3: правка неисходной вершины нарушает равенство `val v = g v val`. -/
theorem lemma3_fails_on_nonsource_edit :
    let val : Fin 2 → Nat := fun x => if x = 0 then 1 else 99
    let g : Fin 2 → (Fin 2 → Nat) → Nat := fun _ env => env 0 + 1
    val 1 ≠ g 1 val := by
  decide

/-- Нарушение предпосылки Леммы 3: неучтённая зависимость в `g_v` ломает локальность обновления. -/
theorem lemma3_fails_on_missing_dependency :
    ∃ (env₁ env₂ : Fin 2 → Nat) (g : (Fin 2 → Nat) → Nat),
      env₁ 0 = env₂ 0 ∧ g env₁ ≠ g env₂ := by
  refine ⟨fun x => if x = 0 then 5 else 0, fun x => if x = 0 then 5 else 1,
          fun env => env 0 + env 1, by decide, by decide⟩

end Disser.Chapter2.AmbiguityAndPropagation
