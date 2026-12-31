import Disser.Chapter3.DSLReliability

namespace Disser.Chapter3.LLMAlgorithms

/-!
# Алгоритмы обучения и работы (инференса) больших языковых моделей (LLM)

Самодостаточная исполняемая формализация в чистом Lean 4 (`Nat`, `Int`, `List`,
без `Float`, `sorry` и пользовательских аксиом):

- Часть A — работа (инференс): BPE-токенизация, Causal Self-Attention и KV-кэш,
  монотонные веса Softmax, Greedy (`argmaxIdx`), Top-k, Constrained Decoding и
  авторегрессионная генерация.
- Часть B — обучение: Next-Token Prediction (pretraining), накопление градиентов,
  обратное распространение ошибки (точное правило цепочки), градиентный спуск,
  SFT с маскированием промпта, LoRA, DPO, GRPO и мост RLVR к `SemanticKernel`.
-/

open Disser.Chapter3.DSLReliability

/-!
## Часть A: алгоритмы работы (инференса) LLM
-/

/-! ### 1. BPE-токенизация -/

/-- Правило слияния пары соседних токенов `(left, right) ↦ merged`. -/
structure MergeRule where
  left   : Nat
  right  : Nat
  merged : Nat
  deriving DecidableEq, Repr

/-- Один жадный проход BPE-слияния слева направо. -/
def bpeApplyOnce (r : MergeRule) : List Nat → List Nat
  | [] => []
  | [x] => [x]
  | x :: y :: rest =>
    if x = r.left ∧ y = r.right then
      r.merged :: bpeApplyOnce r rest
    else
      x :: bpeApplyOnce r (y :: rest)

/-- Последовательное применение списка правил слияния. -/
def bpeEncode : List MergeRule → List Nat → List Nat
  | [], ts => ts
  | r :: rs, ts => bpeEncode rs (bpeApplyOnce r ts)

/-- Обратное раскрытие одного правила слияния. -/
def bpeExpandOnce (r : MergeRule) : List Nat → List Nat
  | [] => []
  | x :: rest =>
    if x = r.merged then
      r.left :: r.right :: bpeExpandOnce r rest
    else
      x :: bpeExpandOnce r rest

/-- Декодирование BPE (применение раскрытий в обратном порядке). -/
def bpeDecode (rules : List MergeRule) (ts : List Nat) : List Nat :=
  rules.reverse.foldl (fun acc r => bpeExpandOnce r acc) ts

/-- Слияние не увеличивает длину последовательности токенов. -/
theorem bpeApplyOnce_length_le (r : MergeRule) (ts : List Nat) :
    (bpeApplyOnce r ts).length ≤ ts.length := by
  induction ts using bpeApplyOnce.induct (r := r) with
  | case1 => simp [bpeApplyOnce]
  | case2 x => simp [bpeApplyOnce]
  | case3 x y rest h ih =>
    simp only [bpeApplyOnce, h.1, h.2, and_self, ↓reduceIte, List.length_cons]
    omega
  | case4 x y rest h ih =>
    simp only [bpeApplyOnce, h, ↓reduceIte, List.length_cons]
    have hlen : (y :: rest).length = rest.length + 1 := rfl
    omega

/-- Полное BPE-кодирование не увеличивает длину последовательности токенов. -/
theorem bpeEncode_length_le (rules : List MergeRule) (ts : List Nat) :
    (bpeEncode rules ts).length ≤ ts.length := by
  induction rules generalizing ts with
  | nil => simp [bpeEncode]
  | cons r rs ih =>
    simp only [bpeEncode]
    exact Nat.le_trans (ih (bpeApplyOnce r ts)) (bpeApplyOnce_length_le r ts)

/-- Если новый идентификатор `r.merged` свежий (не встречался в `ts`),
раскрытие правила точно восстанавливает исходную последовательность. -/
theorem bpe_roundtrip_fresh (r : MergeRule) (ts : List Nat)
    (hFresh : r.merged ∉ ts) :
    bpeExpandOnce r (bpeApplyOnce r ts) = ts := by
  induction ts using bpeApplyOnce.induct (r := r) with
  | case1 => simp [bpeApplyOnce, bpeExpandOnce]
  | case2 x =>
    have hx : x ≠ r.merged := by
      intro heq
      apply hFresh
      simp [heq]
    simp [bpeApplyOnce, bpeExpandOnce, hx]
  | case3 x y rest h ih =>
    have hrest : r.merged ∉ rest := by
      intro hmem
      apply hFresh
      simp [hmem]
    rcases h with ⟨hx, hy⟩
    simp only [bpeApplyOnce, hx, hy, and_self, ↓reduceIte, bpeExpandOnce]
    congr 1
    exact congrArg (r.right :: ·) (ih hrest)
  | case4 x y rest h ih =>
    have hx : x ≠ r.merged := by
      intro heq
      apply hFresh
      simp [heq]
    have htail : r.merged ∉ y :: rest := by
      intro hmem
      apply hFresh
      simp [hmem]
    simp only [bpeApplyOnce, h, ↓reduceIte, bpeExpandOnce, hx]
    congr 1
    exact ih htail

/-! ### 2. Causal Self-Attention и KV-кэш -/

/-- Скалярное произведение векторов. -/
def dot : List Int → List Int → Int
  | [], _ => 0
  | _, [] => 0
  | x :: xs, y :: ys => x * y + dot xs ys

/-- Причинная маска весов внимания: сохраняет позиции `j ≤ pos`, обнуляет `j > pos`. -/
def causalWeightsAux (pos idx : Nat) : List Nat → List Nat
  | [] => []
  | w :: ws => (if idx ≤ pos then w else 0) :: causalWeightsAux pos (idx + 1) ws

def causalWeights (pos : Nat) (ws : List Nat) : List Nat :=
  causalWeightsAux pos 0 ws

/-- Взвешенная сумма скалярных значений `vs` с весами `ws`. -/
def weightedSumScalar : List Nat → List Int → Int
  | [], _ => 0
  | _, [] => 0
  | w :: ws, v :: vs => Int.ofNat w * v + weightedSumScalar ws vs

private theorem weightedSumScalar_causalAux_eq (pos idx : Nat) (ws : List Nat)
    (v₁ v₂ : List Int)
    (hAgree : ∀ k, idx + k ≤ pos → v₁[k]? = v₂[k]?) :
    weightedSumScalar (causalWeightsAux pos idx ws) v₁ =
    weightedSumScalar (causalWeightsAux pos idx ws) v₂ := by
  induction ws generalizing idx v₁ v₂ with
  | nil =>
    simp [causalWeightsAux, weightedSumScalar]
  | cons w ws ih =>
    by_cases hle : idx ≤ pos
    · have h0 : v₁[0]? = v₂[0]? := hAgree 0 (by omega)
      cases v₁ with
      | nil =>
        cases v₂ with
        | nil => simp [causalWeightsAux, weightedSumScalar]
        | cons b bs => simp at h0
      | cons a as =>
        cases v₂ with
        | nil => simp at h0
        | cons b bs =>
          simp only [List.getElem?_cons_zero, Option.some.injEq] at h0
          subst h0
          simp only [causalWeightsAux, hle, ↓reduceIte, weightedSumScalar]
          congr 1
          exact ih (idx + 1) as bs (fun k hk => by
            have := hAgree (k + 1) (by omega)
            simpa using this)
    · -- Для `idx > pos` все оставшиеся веса обнулены причинной маской.
      have zero_tail : ∀ (j : Nat) (us : List Nat) (vs : List Int),
          pos < j → weightedSumScalar (causalWeightsAux pos j us) vs = 0 := by
        intro j us
        induction us generalizing j with
        | nil => intro vs _; simp [causalWeightsAux, weightedSumScalar]
        | cons u us ihu =>
          intro vs hgt
          have hnot : ¬ (j ≤ pos) := by omega
          cases vs with
          | nil => simp [causalWeightsAux, hnot, weightedSumScalar]
          | cons v vs' =>
            simp only [causalWeightsAux, hnot, ↓reduceIte, weightedSumScalar]
            change 0 * v + weightedSumScalar (causalWeightsAux pos (j + 1) us) vs' = 0
            rw [Int.zero_mul, Int.zero_add]
            exact ihu (j + 1) vs' (by omega)
      rw [zero_tail idx (w :: ws) v₁ (by omega), zero_tail idx (w :: ws) v₂ (by omega)]

/-- Отсутствие утечки из будущего в Causal Self-Attention: изменение значений `v`
на позициях `j > pos` не влияет на выход внимания в позиции `pos`. -/
theorem causal_attention_no_future_leak (pos : Nat) (ws : List Nat)
    (v₁ v₂ : List Int)
    (hAgree : ∀ j, j ≤ pos → v₁[j]? = v₂[j]?) :
    weightedSumScalar (causalWeights pos ws) v₁ =
    weightedSumScalar (causalWeights pos ws) v₂ := by
  exact weightedSumScalar_causalAux_eq pos 0 ws v₁ v₂ (fun k hk => hAgree k (by omega))

/-- KV-кэш: пары `(key, value)` для обработанного префикса токенов. -/
structure KVCache where
  keys : List (List Int)
  vals : List (List Int)
  deriving DecidableEq, Repr

/-- Добавление нового токена в KV-кэш. -/
def appendKV (cache : KVCache) (k v : List Int) : KVCache :=
  ⟨cache.keys ++ [k], cache.vals ++ [v]⟩

/-- Вычисление скалярных оценок внимания `q · k_i` по списку ключей. -/
def attentionScores (q : List Int) (keys : List (List Int)) : List Int :=
  keys.map (dot q)

/-- Точная эквивалентность инкрементального KV-кэша и полного пересчёта ключей
на префиксе `tokens ++ [tok]`. -/
theorem kvCache_exact_equivalence (keyProj valProj : Nat → List Int)
    (tokens : List Nat) (tok : Nat) (q : List Int) :
    let cache : KVCache := ⟨tokens.map keyProj, tokens.map valProj⟩
    let cache' := appendKV cache (keyProj tok) (valProj tok)
    attentionScores q cache'.keys =
      attentionScores q ((tokens ++ [tok]).map keyProj) := by
  simp [appendKV, attentionScores, List.map_append]

/-! ### 3. Монотонные веса Softmax, Greedy (`argmaxIdx`), Top-k и Constrained Decoding -/

/-- Целочисленный строго положительный монотонный аналог `exp(x - minScore)`. -/
def scoreToWeight (minScore x : Int) : Nat :=
  2 ^ (x - minScore).toNat

/-- Все веса Softmax строго положительны. -/
theorem scoreToWeight_pos (minScore x : Int) :
    1 ≤ scoreToWeight minScore x := by
  unfold scoreToWeight
  exact Nat.one_le_two_pow

/-- Монотонность весов Softmax по логитам. -/
theorem scoreToWeight_mono (minScore x y : Int)
    (_hx : minScore ≤ x) (hxy : x ≤ y) :
    scoreToWeight minScore x ≤ scoreToWeight minScore y := by
  unfold scoreToWeight
  exact Nat.pow_le_pow_right (by decide : 0 < 2) (by omega)

/-- Жадный выбор индекса с максимальным логитом. -/
def argmaxAux (idx : Nat) (bestIdx : Nat) (bestVal : Int) : List Int → Nat
  | [] => bestIdx
  | x :: xs =>
    if bestVal < x then
      argmaxAux (idx + 1) idx x xs
    else
      argmaxAux (idx + 1) bestIdx bestVal xs

def argmaxIdx : List Int → Option Nat
  | [] => none
  | x :: xs => some (argmaxAux 1 0 x xs)

private theorem argmaxAux_spec (logits : List Int) (idx bestIdx : Nat) (bestVal : Int)
    (xs : List Int)
    (hBestBound : bestIdx < logits.length)
    (hBestVal : ∀ h : bestIdx < logits.length, logits[bestIdx] = bestVal)
    (hSuffix : ∀ k, (hk : k < xs.length) →
      ∃ hidx : idx + k < logits.length, logits[idx + k] = xs[k])
    (hPrior : ∀ j, (hj : j < idx) → (hl : j < logits.length) → logits[j] ≤ bestVal) :
    let res := argmaxAux idx bestIdx bestVal xs
    ∃ hres : res < logits.length, ∀ j, (hj : j < idx + xs.length) → (hl : j < logits.length) →
      logits[j] ≤ logits[res] := by
  induction xs generalizing idx bestIdx bestVal with
  | nil =>
    simp only [argmaxAux, List.length_nil, Nat.add_zero]
    refine ⟨hBestBound, ?_⟩
    intro j hj hl
    rw [hBestVal hBestBound]
    exact hPrior j hj hl
  | cons x xs ih =>
    have hx := hSuffix 0 (by simp)
    simp only [Nat.add_zero, List.getElem_cons_zero] at hx
    rcases hx with ⟨hidxLt, hidxEq⟩
    have hSuffix' : ∀ k, (hk : k < xs.length) →
        ∃ hidx : (idx + 1) + k < logits.length, logits[(idx + 1) + k] = xs[k] := by
      intro k hk
      have h := hSuffix (k + 1) (by simp; omega)
      have heq : idx + (k + 1) = (idx + 1) + k := by omega
      rcases h with ⟨hl', hv'⟩
      exact ⟨heq ▸ hl', by simpa [heq] using hv'⟩
    by_cases hlt : bestVal < x
    · simp only [argmaxAux, hlt, ↓reduceIte]
      have hPrior' : ∀ j, (hj : j < idx + 1) → (hl : j < logits.length) → logits[j] ≤ x := by
        intro j hj hl
        by_cases hjEq : j = idx
        · subst hjEq
          rw [hidxEq]
          omega
        · have := hPrior j (by omega) hl
          omega
      have res := ih (idx + 1) idx x hidxLt (fun _ => hidxEq) hSuffix' hPrior'
      simpa [Nat.add_assoc, Nat.add_comm 1 xs.length] using res
    · simp only [argmaxAux, hlt, ↓reduceIte]
      have hPrior' : ∀ j, (hj : j < idx + 1) → (hl : j < logits.length) → logits[j] ≤ bestVal := by
        intro j hj hl
        by_cases hjEq : j = idx
        · subst hjEq
          rw [hidxEq]
          omega
        · exact hPrior j (by omega) hl
      have res := ih (idx + 1) bestIdx bestVal hBestBound hBestVal hSuffix' hPrior'
      simpa [Nat.add_assoc, Nat.add_comm 1 xs.length] using res

/-- Теорема оптимальности жадного декодирования (`argmaxIdx`). -/
theorem argmaxIdx_maximizes (logits : List Int) (i : Nat)
    (h : argmaxIdx logits = some i) :
    ∃ hi : i < logits.length, ∀ j (hj : j < logits.length), logits[j] ≤ logits[i] := by
  cases logits with
  | nil => simp [argmaxIdx] at h
  | cons x xs =>
    simp only [argmaxIdx, Option.some.injEq] at h
    have hSpec := argmaxAux_spec (x :: xs) 1 0 x xs
      (by simp)
      (fun _ => rfl)
      (fun k hk => ⟨by simp; omega, by
        have hidx : 1 + k = k + 1 := Nat.add_comm 1 k
        simp [hidx]⟩)
      (fun j hj hl => by
        have hj0 : j = 0 := by omega
        subst hj0
        exact Int.le_refl _)
    rw [h] at hSpec
    refine ⟨hSpec.1, ?_⟩
    intro j hj
    exact hSpec.2 j (by simpa [Nat.add_comm] using hj) hj

/-- Вставка пары `(tokenId, score)` с сохранением убывания оценки (для Top-k). -/
def insertDesc (p : Nat × Int) : List (Nat × Int) → List (Nat × Int)
  | [] => [p]
  | q :: qs => if q.2 ≤ p.2 then p :: q :: qs else q :: insertDesc p qs

def sortDesc : List (Nat × Int) → List (Nat × Int)
  | [] => []
  | p :: ps => insertDesc p (sortDesc ps)

/-- Фильтр Top-k по убыванию логитов. -/
def topKFilter (k : Nat) (pairs : List (Nat × Int)) : List (Nat × Int) :=
  (sortDesc pairs).take k

private theorem insertDesc_length (p : Nat × Int) (qs : List (Nat × Int)) :
    (insertDesc p qs).length = qs.length + 1 := by
  induction qs with
  | nil => simp [insertDesc]
  | cons q qs ih =>
    unfold insertDesc
    by_cases h : q.2 ≤ p.2
    · simp [h]
    · simp [h, ih]

private theorem sortDesc_length (ps : List (Nat × Int)) :
    (sortDesc ps).length = ps.length := by
  induction ps with
  | nil => simp [sortDesc]
  | cons p ps ih =>
    simp [sortDesc, insertDesc_length, ih]

/-- Top-k возвращает не более `k` и не более исходного числа кандидатов. -/
theorem topKFilter_length_le (k : Nat) (pairs : List (Nat × Int)) :
    (topKFilter k pairs).length ≤ k ∧ (topKFilter k pairs).length ≤ pairs.length := by
  simp only [topKFilter, List.length_take, sortDesc_length]
  omega

/-- Вспомогательный шаг обновления лучшего допустимого кандидата. -/
def updateBest (keep : Bool) (idx : Nat) (x : Int) (best : Option (Nat × Int)) :
    Option (Nat × Int) :=
  if keep then
    match best with
    | none => some (idx, x)
    | some (bi, bv) => if bv < x then some (idx, x) else some (bi, bv)
  else best

/-- Ограниченное декодирование: жадный выбор только среди допустимых токенов `allowed`. -/
def constrainedArgmaxAux (allowed : Nat → Bool) (idx : Nat)
    (best : Option (Nat × Int)) : List Int → Option (Nat × Int)
  | [] => best
  | x :: xs =>
    constrainedArgmaxAux allowed (idx + 1) (updateBest (allowed idx) idx x best) xs

def constrainedArgmax (allowed : Nat → Bool) (logits : List Int) : Option Nat :=
  (constrainedArgmaxAux allowed 0 none logits).map Prod.fst

private theorem constrainedArgmaxAux_spec (allowed : Nat → Bool) (logits : List Int)
    (idx : Nat) (best : Option (Nat × Int)) (xs : List Int)
    (hBest : ∀ bi bv, best = some (bi, bv) →
      allowed bi = true ∧ ∃ hbi : bi < logits.length, logits[bi] = bv)
    (hSuffix : ∀ k, (hk : k < xs.length) →
      ∃ hidx : idx + k < logits.length, logits[idx + k] = xs[k])
    (hPrior : ∀ j, (hj : j < idx) → (hl : j < logits.length) → allowed j = true →
      ∃ bi bv, best = some (bi, bv) ∧ logits[j] ≤ bv) :
    ∀ ri rv, constrainedArgmaxAux allowed idx best xs = some (ri, rv) →
      allowed ri = true ∧
      (∃ hri : ri < logits.length, logits[ri] = rv) ∧
      (∀ j, (hj : j < idx + xs.length) → (hl : j < logits.length) → allowed j = true →
        logits[j] ≤ rv) := by
  induction xs generalizing idx best with
  | nil =>
    intro ri rv hres
    simp only [constrainedArgmaxAux] at hres
    have hb := hBest ri rv hres
    refine ⟨hb.1, hb.2, ?_⟩
    intro j hj hl hall
    rcases hPrior j (by simpa using hj) hl hall with ⟨bi, bv, hbeq, hle⟩
    rw [hres] at hbeq
    cases hbeq
    exact hle
  | cons x xs ih =>
    have hx := hSuffix 0 (by simp)
    simp only [Nat.add_zero, List.getElem_cons_zero] at hx
    rcases hx with ⟨hidxLt, hidxEq⟩
    have hSuffix' : ∀ k, (hk : k < xs.length) →
        ∃ hidx : (idx + 1) + k < logits.length, logits[(idx + 1) + k] = xs[k] := by
      intro k hk
      have h := hSuffix (k + 1) (by simp; omega)
      have heq : idx + (k + 1) = (idx + 1) + k := by omega
      rcases h with ⟨hl', hv'⟩
      exact ⟨heq ▸ hl', by simpa [heq] using hv'⟩
    let best' := updateBest (allowed idx) idx x best
    have hBest' : ∀ bi bv, best' = some (bi, bv) →
        allowed bi = true ∧ ∃ hbi : bi < logits.length, logits[bi] = bv := by
      intro bi bv hb'
      cases ha : allowed idx with
      | false =>
        have : best = some (bi, bv) := by simpa [best', updateBest, ha] using hb'
        exact hBest bi bv this
      | true =>
        cases hprev : best with
        | none =>
          have : some (idx, x) = some (bi, bv) := by simpa [best', updateBest, ha, hprev] using hb'
          cases this
          exact ⟨ha, hidxLt, hidxEq⟩
        | some p =>
          by_cases hlt : p.2 < x
          · have : some (idx, x) = some (bi, bv) := by
              simpa [best', updateBest, ha, hprev, hlt] using hb'
            cases this
            exact ⟨ha, hidxLt, hidxEq⟩
          · have hp : p.1 = bi ∧ p.2 = bv := by
              simpa [best', updateBest, ha, hprev, hlt] using hb'
            rcases hp with ⟨rfl, rfl⟩
            exact hBest p.1 p.2 hprev
    have hPrior' : ∀ j, (hj : j < idx + 1) → (hl : j < logits.length) → allowed j = true →
        ∃ bi bv, best' = some (bi, bv) ∧ logits[j] ≤ bv := by
      intro j hj hl hall
      by_cases hjEq : j = idx
      · subst hjEq
        have hval : logits[j] = x := by simpa [Nat.add_zero] using hidxEq
        cases hprev : best with
        | none =>
          refine ⟨j, x, by simp [best', updateBest, hall, hprev], by rw [hval]; omega⟩
        | some p =>
          by_cases hlt : p.2 < x
          · refine ⟨j, x, by simp [best', updateBest, hall, hprev, hlt], by rw [hval]; omega⟩
          · refine ⟨p.1, p.2, by simp [best', updateBest, hall, hprev, hlt], by rw [hval]; omega⟩
      · rcases hPrior j (by omega) hl hall with ⟨bi, bv, hbeq, hle⟩
        cases ha : allowed idx with
        | false =>
          exact ⟨bi, bv, by simp [best', updateBest, ha, hbeq], hle⟩
        | true =>
          by_cases hlt : bv < x
          · exact ⟨idx, x, by simp [best', updateBest, ha, hbeq, hlt], by omega⟩
          · exact ⟨bi, bv, by simp [best', updateBest, ha, hbeq, hlt], hle⟩
    intro ri rv hres
    have hres' : constrainedArgmaxAux allowed (idx + 1) best' xs = some (ri, rv) := by
      simpa [constrainedArgmaxAux, best'] using hres
    have out := ih (idx + 1) best' hBest' hSuffix' hPrior' ri rv hres'
    simpa [Nat.add_assoc, Nat.add_comm 1 xs.length] using out

/-- Корректность и оптимальность ограниченного декодирования (`constrainedArgmax`). -/
theorem constrainedArgmax_sound (allowed : Nat → Bool) (logits : List Int) (i : Nat)
    (h : constrainedArgmax allowed logits = some i) :
    allowed i = true ∧
    ∃ hi : i < logits.length, ∀ j (hj : j < logits.length),
      allowed j = true → logits[j] ≤ logits[i] := by
  unfold constrainedArgmax at h
  cases hres : constrainedArgmaxAux allowed 0 none logits with
  | none => simp [hres] at h
  | some p =>
    simp [hres] at h
    subst h
    have hSpec := constrainedArgmaxAux_spec allowed logits 0 none logits
      (fun _ _ hb => by cases hb)
      (fun k hk => ⟨by omega, by simp⟩)
      (fun j hj => by omega)
      p.1 p.2 hres
    refine ⟨hSpec.1, hSpec.2.1.1, ?_⟩
    intro j hj hall
    have hle := hSpec.2.2 j (by simpa using hj) hj hall
    have heq : logits[p.1]'(hSpec.2.1.1) = p.2 := hSpec.2.1.2
    omega

/-! ### 4. Авторегрессионная генерация -/

/-- Цикл авторегрессионной генерации с ограничением бюджета токенов и стоп-токеном `eos`. -/
def autoregressiveGenerate (nextTok : List Nat → Option Nat) (eos : Nat) :
    Nat → List Nat → List Nat
  | 0, seq => seq
  | budget + 1, seq =>
    match nextTok seq with
    | none => seq
    | some t =>
      if t = eos then seq ++ [t]
      else autoregressiveGenerate nextTok eos budget (seq ++ [t])

/-- Длина результата авторегрессионной генерации ограничена `prompt.length + budget`. -/
theorem autoregressiveGenerate_length_bound (nextTok : List Nat → Option Nat) (eos : Nat)
    (budget : Nat) (prompt : List Nat) :
    (autoregressiveGenerate nextTok eos budget prompt).length ≤ prompt.length + budget := by
  induction budget generalizing prompt with
  | zero => simp [autoregressiveGenerate]
  | succ k ih =>
    unfold autoregressiveGenerate
    cases nextTok prompt with
    | none => simp
    | some t =>
      by_cases heos : t = eos
      · simp [heos]
      · simp only [heos, ↓reduceIte]
        have h := ih (prompt ++ [t])
        simp only [List.length_append, List.length_singleton] at h
        omega

/-!
## Часть B: алгоритмы обучения LLM
-/

/-! ### 5. Next-Token Prediction (Pretraining) и накопление градиентов -/

/-- Формирование обучающих пар `(prefix, next_token)` для претренинга. -/
def ntpPairsAux (pref : List Nat) : List Nat → List (List Nat × Nat)
  | [] => []
  | t :: ts => (pref, t) :: ntpPairsAux (pref ++ [t]) ts

def ntpPairs : List Nat → List (List Nat × Nat)
  | [] => []
  | t :: ts => ntpPairsAux [t] ts

private theorem ntpPairsAux_length (pref ts : List Nat) :
    (ntpPairsAux pref ts).length = ts.length := by
  induction ts generalizing pref with
  | nil => simp [ntpPairsAux]
  | cons t ts ih => simp [ntpPairsAux, ih]

/-- Для последовательности длины `n` образуется ровно `n - 1` пар next-token prediction. -/
theorem ntpPairs_length (seq : List Nat) :
    (ntpPairs seq).length = seq.length - 1 := by
  cases seq with
  | nil => simp [ntpPairs]
  | cons t ts => simp [ntpPairs, ntpPairsAux_length]

/-- Сумма градиентов (1D). -/
def sumGrads (xs : List Int) : Int :=
  xs.foldl (· + ·) 0

private theorem foldl_add_init (acc : Int) (xs : List Int) :
    xs.foldl (· + ·) acc = acc + xs.foldl (· + ·) 0 := by
  induction xs generalizing acc with
  | nil => simp
  | cons x xs ih =>
    simp only [List.foldl_cons]
    rw [ih (acc + x), ih (0 + x)]
    omega

/-- Точная эквивалентность накопления градиентов по микробатчам и полного батча. -/
theorem grad_accumulation_equiv (b₁ b₂ : List Int) :
    sumGrads (b₁ ++ b₂) = sumGrads b₁ + sumGrads b₂ := by
  unfold sumGrads
  rw [List.foldl_append]
  exact foldl_add_init (b₁.foldl (· + ·) 0) b₂

/-! ### 6. Обратное распространение ошибки (Backpropagation / Chain Rule) -/

/-- Прямой проход двухслойной скалярной модели и квадратичная функция потерь. -/
def sqLoss (w₁ w₂ x y : Int) : Int :=
  (w₂ * (w₁ * x) - y) * (w₂ * (w₁ * x) - y)

/-- Градиент по `w₁`, явно факторизованный по правилу цепочки `dL/dh * dh/dw₁`. -/
def backpropGradW1 (w₁ w₂ x y : Int) : Int :=
  let h := w₁ * x
  let dL_dh := 2 * (w₂ * h - y) * w₂
  let dh_dw1 := x
  dL_dh * dh_dw1

/-- Точное правило цепочки: приращение функции потерь при возмущении `w₁ + δ`
равно линейному члену `δ * backpropGradW1` плюс неотрицательная кривизна `(δ * w₂ * x)²`. -/
theorem backprop_chain_rule_exact (w₁ w₂ x y δ : Int) :
    sqLoss (w₁ + δ) w₂ x y - sqLoss w₁ w₂ x y =
      δ * backpropGradW1 w₁ w₂ x y + (δ * w₂ * x) * (δ * w₂ * x) := by
  unfold sqLoss backpropGradW1
  dsimp only
  have ha : w₂ * ((w₁ + δ) * x) - y = (w₂ * (w₁ * x) - y) + δ * w₂ * x := by
    rw [Int.add_mul, Int.mul_add]
    have hcomm : w₂ * (δ * x) = δ * w₂ * x := by
      rw [← Int.mul_assoc, Int.mul_comm w₂ δ]
    omega
  rw [ha]
  have aux : ∀ r d : Int, (r + d) * (r + d) - r * r = 2 * r * d + d * d := by
    intro r d
    have h2 : r * d + r * d = 2 * r * d := by
      calc r * d + r * d
          = (1 + 1) * (r * d) := by rw [Int.add_mul, Int.one_mul]
        _ = 2 * (r * d) := rfl
        _ = 2 * r * d := (Int.mul_assoc 2 r d).symm
    rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_comm d r]
    omega
  rw [aux]
  have hgrad : δ * (2 * (w₂ * (w₁ * x) - y) * w₂ * x) =
      2 * (w₂ * (w₁ * x) - y) * (δ * w₂ * x) := by
    have hr : w₂ * x * δ = δ * w₂ * x := by
      rw [Int.mul_comm (w₂ * x) δ, ← Int.mul_assoc]
    calc δ * (2 * (w₂ * (w₁ * x) - y) * w₂ * x)
        = (2 * (w₂ * (w₁ * x) - y) * w₂ * x) * δ := Int.mul_comm _ _
      _ = 2 * (w₂ * (w₁ * x) - y) * (w₂ * x * δ) := by
            rw [Int.mul_assoc (2 * (w₂ * (w₁ * x) - y)) w₂ x,
                Int.mul_assoc (2 * (w₂ * (w₁ * x) - y)) (w₂ * x) δ]
      _ = 2 * (w₂ * (w₁ * x) - y) * (δ * w₂ * x) := by rw [hr]
  rw [hgrad]

/-! ### 7. Градиентный спуск (монотонное убывание потерь) -/

/-- Квадратичная функция потерь. -/
def quadLoss (target w : Int) : Int :=
  (w - target) * (w - target)

/-- Точный целочисленный шаг градиентного спуска с темпом обучения `η = 1/2`. -/
def gdStepHalf (target w : Int) : Int :=
  w + (target - w) / 2

/-- Монотонное неубывание качества: шаг `gdStepHalf` не увеличивает `quadLoss`. -/
theorem gdStepHalf_monotone (target w : Int) :
    quadLoss target (gdStepHalf target w) ≤ quadLoss target w := by
  unfold quadLoss gdStepHalf
  have hstep : w + (target - w) / 2 - target = (target - w) / 2 - (target - w) := by omega
  rw [hstep]
  have aux : ∀ d : Int, (d / 2 - d) * (d / 2 - d) ≤ d * d := by
    intro d
    let e : Int := d / 2 - d
    have hdiff : (d - e) * (d + e) = d * d - e * e := by
      rw [Int.sub_mul, Int.mul_add, Int.mul_add, Int.mul_comm e d]
      omega
    have hmul : 0 ≤ (d - e) * (d + e) := by
      by_cases hnonneg : 0 ≤ d
      · exact Int.mul_nonneg (by omega) (by omega)
      · have h1 : d - e ≤ 0 := by omega
        have h2 : d + e ≤ 0 := by omega
        have hneg : 0 ≤ (-(d - e)) * (-(d + e)) := Int.mul_nonneg (by omega) (by omega)
        rwa [Int.neg_mul_neg] at hneg
    change e * e ≤ d * d
    omega
  have hd_eq : (w - target) * (w - target) = (target - w) * (target - w) := by
    have : w - target = -(target - w) := by omega
    rw [this, Int.neg_mul_neg]
  rw [hd_eq]
  exact aux (target - w)

/-! ### 8. SFT (Supervised Fine-Tuning с маскированием промпта) -/

/-- Сумма потерь только по токенам ответа (`i ≥ promptLen`). -/
def sftMaskedLoss (promptLen : Nat) (losses : List Nat) : Nat :=
  (losses.drop promptLen).sum

/-- Изменение потерь на токенах промпта (индекс `< promptLen`) не влияет на SFT-loss. -/
theorem sft_prompt_loss_invariant (promptLen : Nat) (p₁ p₂ resp : List Nat)
    (h1 : p₁.length = promptLen) (h2 : p₂.length = promptLen) :
    sftMaskedLoss promptLen (p₁ ++ resp) = sftMaskedLoss promptLen (p₂ ++ resp) := by
  simp [sftMaskedLoss, h1, h2]

/-! ### 9. LoRA (Low-Rank Adaptation) -/

/-- Векторное сложение и нулевая матрица `rows × cols`. -/
def vecAdd : List Int → List Int → List Int
  | [], _ => []
  | _, [] => []
  | x :: xs, y :: ys => (x + y) :: vecAdd xs ys

def matAdd : List (List Int) → List (List Int) → List (List Int)
  | [], _ => []
  | _, [] => []
  | r₁ :: rs₁, r₂ :: rs₂ => vecAdd r₁ r₂ :: matAdd rs₁ rs₂

def zeroRow (cols : Nat) : List Int :=
  List.replicate cols 0

def zeroMat (rows cols : Nat) : List (List Int) :=
  List.replicate rows (zeroRow cols)

def vecScale (s : Int) (v : List Int) : List Int :=
  v.map (fun x => s * x)

def linComb (coeffs : List Int) (rows : List (List Int)) (cols : Nat) : List Int :=
  match coeffs, rows with
  | [], _ => zeroRow cols
  | _, [] => zeroRow cols
  | c :: cs, r :: rs => vecAdd (vecScale c r) (linComb cs rs cols)

/-- Матричное умножение `B * A` (где `A` имеет `cols` столбцов). -/
def matMul (B A : List (List Int)) (cols : Nat) : List (List Int) :=
  B.map (fun rowB => linComb rowB A cols)

private theorem vecAdd_zero_right (v : List Int) :
    vecAdd v (zeroRow v.length) = v := by
  induction v with
  | nil => simp [vecAdd]
  | cons x xs ih =>
    simp [vecAdd, zeroRow, List.replicate_succ]
    simpa [zeroRow] using ih

private theorem vecScale_zero (v : List Int) :
    vecScale 0 v = zeroRow v.length := by
  induction v with
  | nil => simp [vecScale, zeroRow]
  | cons x xs ih =>
    simp [vecScale, zeroRow, List.replicate_succ]
    simpa [vecScale, zeroRow] using ih

private theorem linComb_zero_coeffs (n : Nat) (A : List (List Int)) (cols : Nat)
    (hA : ∀ r ∈ A, r.length = cols) :
    linComb (zeroRow n) A cols = zeroRow cols := by
  induction n generalizing A with
  | zero => simp [zeroRow, linComb]
  | succ k ih =>
    cases A with
    | nil => simp [zeroRow, List.replicate_succ, linComb]
    | cons r rs =>
      have hr : r.length = cols := hA r (by simp)
      have hrs : ∀ r' ∈ rs, r'.length = cols := fun r' hm => hA r' (by simp [hm])
      simp only [zeroRow, List.replicate_succ, linComb]
      rw [vecScale_zero, hr]
      have hrec : linComb (zeroRow k) rs cols = zeroRow cols := ih rs hrs
      have hrec' : linComb (List.replicate k 0) rs cols = List.replicate cols 0 := by
        simpa [zeroRow] using hrec
      rw [hrec']
      have hadd := vecAdd_zero_right (zeroRow cols)
      simpa [zeroRow, List.length_replicate] using hadd

/-- Нулевая инициализация матрицы `B` в LoRA точно сохраняет базовую модель `W₀`. -/
theorem lora_zero_init_preserves_base (W₀ A : List (List Int)) (r cols : Nat)
    (hW₀ : ∀ row ∈ W₀, row.length = cols)
    (hA : ∀ row ∈ A, row.length = cols) :
    matAdd W₀ (matMul (zeroMat W₀.length r) A cols) = W₀ := by
  induction W₀ with
  | nil => simp [matAdd]
  | cons w ws ih =>
    have hw : w.length = cols := hW₀ w (by simp)
    have hws : ∀ row ∈ ws, row.length = cols := fun row hm => hW₀ row (by simp [hm])
    simp only [List.length_cons, zeroMat, List.replicate_succ, matMul, List.map_cons, matAdd]
    congr 1
    · rw [linComb_zero_coeffs r A cols hA, ← hw]
      exact vecAdd_zero_right w
    · simpa [zeroMat, matMul] using ih hws

/-- Сжатие числа обучаемых параметров LoRA при `2 * r < d`. -/
theorem lora_param_compression (d r : Nat) (hd : 0 < d) (hr : 2 * r < d) :
    2 * d * r < d * d := by
  calc 2 * d * r
      = d * (2 * r) := by
          rw [Nat.mul_comm 2 d, Nat.mul_assoc]
    _ < d * d := Nat.mul_lt_mul_of_pos_left hr hd

/-! ### 10. Preference Alignment (DPO, GRPO) и мост RLVR к `SemanticKernel` -/

/-- Линейный маржин предпочтения в DPO: `β · ((π(y_w) - ref(y_w)) - (π(y_l) - ref(y_l)))`. -/
def dpoMargin (beta piW piL refW refL : Int) : Int :=
  beta * ((piW - refW) - (piL - refL))

/-- При `β > 0` маржин DPO строго возрастает по лог-вероятности предпочитаемого ответа `y_w`. -/
theorem dpoMargin_monotone_chosen (beta piW₁ piW₂ piL refW refL : Int)
    (hbeta : 0 < beta) (hW : piW₁ < piW₂) :
    dpoMargin beta piW₁ piL refW refL < dpoMargin beta piW₂ piL refW refL := by
  unfold dpoMargin
  exact Int.mul_lt_mul_of_pos_left (by omega) hbeta

/-- При `β > 0` маржин DPO строго убывает по лог-вероятности отклонённого ответа `y_l`. -/
theorem dpoMargin_antitone_rejected (beta piW piL₁ piL₂ refW refL : Int)
    (hbeta : 0 < beta) (hL : piL₁ < piL₂) :
    dpoMargin beta piW piL₂ refW refL < dpoMargin beta piW piL₁ refW refL := by
  unfold dpoMargin
  exact Int.mul_lt_mul_of_pos_left (by omega) hbeta

/-- Масштабированные центрированные преимущества GRPO: `n · r_i - ∑ r_j`. -/
def grpoScaledAdvantages (rs : List Int) : List Int :=
  let n : Int := Int.ofNat rs.length
  let s : Int := rs.foldl (· + ·) 0
  rs.map (fun r => n * r - s)

private theorem sumGrads_map_linear (n s : Int) (xs : List Int) :
    sumGrads (xs.map (fun r => n * r - s)) = n * sumGrads xs - Int.ofNat xs.length * s := by
  induction xs with
  | nil => simp [sumGrads]
  | cons x xs ih =>
    have hcons : (x :: xs) = [x] ++ xs := rfl
    rw [List.map_cons, show ((n * x - s) :: xs.map (fun r => n * r - s)) =
          [n * x - s] ++ xs.map (fun r => n * r - s) from rfl,
        grad_accumulation_equiv, ih, hcons, grad_accumulation_equiv]
    simp only [sumGrads, List.foldl_cons, List.foldl_nil, Int.zero_add, List.length_append,
      List.length_singleton]
    have hlen : Int.ofNat (1 + xs.length) = 1 + Int.ofNat xs.length := by
      rw [Int.ofNat_eq_natCast, Int.ofNat_eq_natCast]; omega
    rw [hlen, Int.mul_add, Int.add_mul, Int.one_mul]
    omega

/-- Центрирование GRPO: сумма всех преимуществ в группе всегда точно равна нулю. -/
theorem grpo_advantages_zero_sum (rs : List Int) :
    (grpoScaledAdvantages rs).foldl (· + ·) 0 = 0 := by
  unfold grpoScaledAdvantages
  have h := sumGrads_map_linear (Int.ofNat rs.length) (rs.foldl (· + ·) 0) rs
  unfold sumGrads at h
  rw [h]
  omega

/-- Верифицируемая награда RLVR, порождаемая статическим валидатором `Огр` ПОЯ. -/
def dslVerifiableReward {AST : Type} (checkOgr : AST → Bool) (a : AST) : Nat :=
  if checkOgr a then 1 else 0

/-- Мост RLVR к семантическому ядру ПОЯ: награда равна `1` тогда и только тогда,
когда кандидат удовлетворяет `K.valid`, и гарантирует предметный инвариант ядра
на всех входах `x`. -/
theorem rlvr_dsl_reward_sound {AST In Out : Type}
    (K : SemanticKernel AST In Out)
    (checkOgr : AST → Bool)
    (hCheck : ∀ a, checkOgr a = true ↔ K.valid a)
    (a : AST) :
    (dslVerifiableReward checkOgr a = 1 ↔ K.valid a) ∧
    (∀ (hR : dslVerifiableReward checkOgr a = 1) (x : In),
      K.kernelInv x (K.interp ⟨a, (by
        unfold dslVerifiableReward at hR
        cases hc : checkOgr a with
        | false => simp [hc] at hR
        | true => exact (hCheck a).mp hc)⟩ x)) := by
  constructor
  · constructor
    · intro hR
      unfold dslVerifiableReward at hR
      cases hc : checkOgr a with
      | false => simp [hc] at hR
      | true => exact (hCheck a).mp hc
    · intro hv
      unfold dslVerifiableReward
      simp [(hCheck a).mpr hv]
  · intro hR x
    exact K.kernel_sound _ x

end Disser.Chapter3.LLMAlgorithms
