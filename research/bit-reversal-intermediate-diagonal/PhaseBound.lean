import Mathlib.LinearAlgebra.Matrix.Rank

open Matrix Module
/-!
Rank obstruction for a diagonal between two contiguous convolutions.
The README proves the permutation-specific hypotheses. See the final
theorem `PhaseBound.width` for the amount of necessary padding.
Lean v4.36.0, Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842.
-/
namespace PhaseBound

variable {K m n p : Type} [Field K] [Fintype m] [Fintype n] [Fintype p]

/-- Rank distance over an arbitrary field, also for rectangular matrices. -/
noncomputable def gap (A B : Matrix m n K) : ℕ := (A - B).rank

omit [Fintype m] in
theorem triangle (A B C : Matrix m n K) :
    gap A C ≤ gap A B + gap B C := by
  have h (X Y : Matrix m n K) : (X + Y).rank ≤ X.rank + Y.rank := by
    unfold Matrix.rank
    rw [mulVecLin_add]
    exact le_trans (Submodule.finrank_mono (LinearMap.range_add_le _ _))
      (Submodule.finrank_add_le_finrank_add_finrank _ _)
  simpa [gap, sub_add_sub_cancel] using h (A - B) (B - C)

omit [Fintype m] in
theorem exchange (A B : Matrix m n K) : gap A B = gap B A := by
  have hn (X : Matrix m n K) : (-X).mulVecLin = -X.mulVecLin := by
    apply eq_neg_of_add_eq_zero_left
    rw [← Matrix.mulVecLin_add, neg_add_cancel]
    ext i j
    simp
  unfold gap Matrix.rank
  rw [← neg_sub B A, hn, LinearMap.range_neg]

omit [Fintype p] in
theorem onLeft (A : Matrix p m K) (B C : Matrix m n K) :
    gap (A * B) (A * C) ≤ gap B C := by
  unfold gap
  rw [← Matrix.mul_sub]
  exact rank_mul_le_right _ _

omit [Fintype m] in
theorem onRight (A B : Matrix m n K) (C : Matrix n p K) :
    gap (A * C) (B * C) ≤ gap A B := by
  unfold gap
  rw [← Matrix.sub_mul]
  exact rank_mul_le_left _ _

omit [Fintype p] in
theorem cancelLeft (A : Matrix p m K) (B C : Matrix m n K) :
    A.rank + gap B C ≤ gap (A * B) (A * C) + Fintype.card m := by
  unfold gap
  rw [← Matrix.mul_sub]
  exact rank_mul_ge _ _

omit [Fintype m] in
theorem cancelRight (A B : Matrix m n K) (C : Matrix n p K) :
    gap A B + C.rank ≤ gap (A * C) (B * C) + Fintype.card n := by
  unfold gap
  rw [← Matrix.sub_mul]
  exact rank_mul_ge _ _

/-- Commutator transfer through an almost-square injection.
No inverse, division or characteristic restriction is needed. -/
theorem transfer (T R : Matrix m m K) (S V : Matrix n n K) (B : Matrix m n K) :
    gap (T * R) (R * T) + B.rank ≤ Fintype.card m +
      2 * gap (T * B) (B * S) + 2 * gap (R * B) (B * V) + gap (S * V) (V * S) := by
  have a := cancelRight (T * R) (R * T) B
  rw [Matrix.mul_assoc, Matrix.mul_assoc] at a
  have b := onLeft T (R * B) (B * V)
  have c := onRight (T * B) (B * S) V
  rw [Matrix.mul_assoc, Matrix.mul_assoc] at c
  have d := onLeft B (S * V) (V * S)
  have e := onRight (R * B) (B * V) S
  rw [Matrix.mul_assoc, Matrix.mul_assoc, exchange (R * (B * S))] at e
  have f := onLeft R (T * B) (B * S)
  rw [exchange (R * (T * B))] at f
  have g := triangle (T * (R * B)) (T * (B * V)) (B * (S * V))
  have i := triangle (B * (V * S)) (R * (B * S)) (R * (T * B))
  have j := triangle (T * (R * B)) (B * (S * V)) (B * (V * S))
  have l := triangle (T * (R * B)) (B * (V * S)) (R * (T * B))
  omega

/-- A repeated phase value forces a large eigenspace downstairs. -/
theorem fiber (R : Matrix m m K) (V : Matrix n n K) (B : Matrix m n K)
    (W : Matrix m m K) (Z : Matrix n n K) (hz : W * B = B * Z) :
    B.rank + gap V Z ≤ Fintype.card n + gap (R * B) (B * V) + gap R W := by
  have a := cancelLeft B V Z
  have b := onRight R W B
  rw [hz] at b
  have c := triangle (B * V) (R * B) (B * Z)
  rw [exchange (B * V) (R * B)] at c
  omega

/-- If P = A D B intertwines the shifts S and U, the phase ratio R
on the middle window approximately represents V, where V S = U.
The term k allows the phase to vanish. -/
theorem ratio (A : Matrix n m K) (D T R : Matrix m m K) (B : Matrix m n K)
    (S U V : Matrix n n K) (t k : ℕ)
    (wide : Fintype.card m = Fintype.card n + t)
    (full : ((A * D) * B).rank = Fintype.card n)
    (rot : S.rank = Fintype.card n)
    (target : S * ((A * D) * B) = ((A * D) * B) * U)
    (rel : V * S = U)
    (left : gap (A * T) (S * A) ≤ 2) (right : gap (T * B) (B * S) ≤ 2)
    (phase : gap (D * (R * T)) (T * D) ≤ k) :
    gap (R * B) (B * V) ≤ 4 + t + k := by
  have ad := rank_mul_le_left (A * D) B
  have h₁ := onRight (A * (D * (R * T))) (A * (T * D)) B
  have h₂ := onLeft A (D * (R * T)) (T * D)
  have h₃ := onRight (A * T) (S * A) (D * B)
  have h₄ := triangle ((A * (D * (R * T))) * B) ((A * (T * D)) * B)
    (((A * D) * B) * U)
  have h₅ := cancelLeft (A * D) (R * (T * B)) (B * U)
  have h₆ := onLeft R (T * B) (B * S)
  have h₇ := triangle (R * (B * S)) (R * (T * B)) (B * U)
  rw [exchange (R * (T * B)) (R * (B * S))] at h₆
  have h₈ := cancelRight (R * B) (B * V) S
  rw [Matrix.mul_assoc, Matrix.mul_assoc, rel] at h₈
  simp only [Matrix.mul_assoc] at h₁ h₃ h₄ h₅ target
  rw [target] at h₃
  omega

/-- Rectangular obstruction. The shift and target data are exposed
as rank hypotheses so the result can be reused for other permutations.
The final hypothesis says that few changes, together with small fibers,
bound the number of positions in a cyclic list. -/
theorem obstruction [DecidableEq n] [DecidableEq m]
    (A : Matrix n m K) (D T R : Matrix m m K) (B : Matrix m n K)
    (S U V : Matrix n n K) (t k h cycles : ℕ)
    (wide : Fintype.card m = Fintype.card n + t)
    (full : ((A * D) * B).rank = Fintype.card n)
    (rot : S.rank = Fintype.card n)
    (target : S * ((A * D) * B) = ((A * D) * B) * U)
    (rel : V * S = U)
    (left : gap (A * T) (S * A) ≤ 2) (right : gap (T * B) (B * S) ≤ 2)
    (phase : gap (D * (R * T)) (T * D) ≤ k)
    (changes : gap (S * V) (V * S) ≤ h)
    (eigen : ∀ x : K, Fintype.card n ≤ gap V (x • (1 : Matrix n n K)) + cycles)
    (runs : ∀ w : ℕ, (∀ x : K, Fintype.card m ≤ gap R (x • (1 : Matrix m m K)) + w) →
      Fintype.card m ≤ max 1 (gap (T * R) (R * T)) * w) :
    Fintype.card m ≤ (h + 12 + 3 * t + 2 * k) * (cycles + 4 + 2 * t + k) := by
  have low := rank_mul_le_right (A * D) B
  have r := ratio A D T R B S U V t k wide full rot target rel left right phase
  have c := transfer T R S V B
  have f (x : K) : Fintype.card m ≤ gap R (x • (1 : Matrix m m K)) +
      (cycles + 4 + 2 * t + k) := by
    have a := fiber R V B (x • (1 : Matrix m m K)) (x • (1 : Matrix n n K))
      (by rw [Matrix.smul_mul, Matrix.mul_smul, Matrix.one_mul, Matrix.mul_one])
    have e := eigen x
    omega
  have d : max 1 (gap (T * R) (R * T)) ≤ h + 12 + 3 * t + 2 * k := by omega
  exact le_trans (runs _ f) (Nat.mul_le_mul_right _ d)

/-- With N = x*y and h+13 ≤ x/16, even allowing a zero on each
of the t spare coordinates forces at least x/16 spare positions. -/
theorem padding {x y t h k cycles : ℕ}
    (hx : 16 * (h + 13) ≤ x) (hy : x ≤ y) (hk : k ≤ t)
    (hc : cycles ≤ x + y)
    (bound : x * y + t ≤ (h + 1 + 12 + 3 * t + 2 * k) * (cycles + 4 + 2 * t + k)) :
    x ≤ 16 * t := by
  by_contra ht
  have a : 8 * (h + 1 + 12 + 3 * t + 2 * k) ≤ 3 * x := by omega
  have b : 4 * (cycles + 4 + 2 * t + k) ≤ 9 * y := by omega
  have m := Nat.mul_le_mul a b
  rw [mul_mul_mul_comm, mul_mul_mul_comm 3] at m
  have p : 0 < x * y := Nat.mul_pos (by omega) (by omega)
  omega

variable [DecidableEq m]

open Finset

private theorem sameRank [DecidableEq K] (a b : m → K) :
    gap (diagonal a) (diagonal b) = (univ.filter fun i => a i ≠ b i).card := by
  rw [gap, diagonal_sub, rank_diagonal, Fintype.card_subtype]
  simp [sub_ne_zero]

/-- All values on a nonconstant cyclic list occur at a change. -/
theorem runBound (T : Matrix m m K) (r : m → K) (prev : m → m)
    (cyclic : ∀ a b : m, ∃ j : ℕ, prev^[j] a = b)
    (perm : T.rank = Fintype.card m)
    (shift : ∀ d : m → K, T * diagonal d = diagonal (d ∘ prev) * T)
    (w : ℕ) (freq : ∀ x : K, Fintype.card m ≤ gap (diagonal r) (x • (1 : Matrix m m K)) + w) :
    Fintype.card m ≤ max 1 (gap (T * diagonal r) (diagonal r * T)) * w := by
  classical
  let cuts := univ.filter fun i => r (prev i) ≠ r i
  let values := univ.image r
  have hf (x : K) : (univ.filter fun i => r i = x).card ≤ w := by
    have f := freq x
    rw [Matrix.smul_one_eq_diagonal, sameRank] at f
    have u := Finset.card_filter_add_card_filter_not (s := univ) (fun i => r i = x)
    rw [card_univ] at u
    have f' : Fintype.card m ≤ (univ.filter fun i => ¬ r i = x).card + w := by
      simpa only [Ne] using f
    omega
  have hc : cuts.card ≤ gap (T * diagonal r) (diagonal r * T) := by
    have b := cancelRight (diagonal (r ∘ prev)) (diagonal r) T
    rw [perm, sameRank, ← shift] at b
    exact Nat.le_of_add_le_add_right b
  have hv : values.card ≤ max 1 cuts.card := by
    by_cases const : ∀ i j, r i = r j
    · apply le_trans _ (le_max_left _ _)
      apply Finset.card_le_one.mpr
      intro x hx y hy
      obtain ⟨i, _, rfl⟩ := mem_image.mp hx
      obtain ⟨j, _, rfl⟩ := mem_image.mp hy
      exact const i j
    have sub : values ⊆ cuts.image r := by
      intro x hx
      obtain ⟨i, _, rfl⟩ := mem_image.mp hx
      by_contra miss
      have path (j : ℕ) : r (prev^[j] i) = r i := by
        induction j with
        | zero => rfl
        | succ j ih =>
          rw [Function.iterate_succ_apply']
          by_contra bad
          exact miss (mem_image.mpr ⟨prev^[j] i,
            mem_filter.mpr ⟨mem_univ _, by rw [ih]; exact bad⟩, ih⟩)
      have atPoint (a : m) : r a = r i := by
        obtain ⟨j, hj⟩ := cyclic i a
        rw [← hj]
        exact path j
      exact const fun a b => (atPoint a).trans (atPoint b).symm
    exact le_trans (card_le_card sub) (le_trans card_image_le (le_max_right _ _))
  have count : (univ : Finset m).card =
      ∑ x ∈ values, (univ.filter fun i => r i = x).card :=
    card_eq_sum_card_fiberwise (f := r) fun i hi => mem_image_of_mem _ hi
  rw [card_univ] at count
  have tot := sum_le_card_nsmul values (fun x => (univ.filter fun i => r i = x).card)
    w (fun x _ => hf x)
  rw [← count, smul_eq_mul] at tot
  exact le_trans tot (Nat.mul_le_mul_right _ (le_trans hv (max_le_max_left _ hc)))

/-- A diagonal may vanish. Only zero positions can obstruct division. -/
theorem ratioCost (T : Matrix m m K) (d : m → K) (prev : m → m)
    (shift : ∀ a : m → K, T * diagonal a = diagonal (a ∘ prev) * T) :
    gap (diagonal d * (diagonal (fun i => d (prev i) / d i) * T)) (T * diagonal d)
      ≤ Fintype.card m - (diagonal d).rank := by
  classical
  rw [← Matrix.mul_assoc, diagonal_mul_diagonal, shift]
  apply le_trans (onRight _ _ _)
  rw [sameRank, rank_diagonal, ← Fintype.card_subtype_compl, Fintype.card_subtype]
  apply card_le_card
  intro i hi
  refine mem_filter.mpr ⟨mem_univ _, ?_⟩
  intro hn
  exact (mem_filter.mp hi).2 (mul_div_cancel₀ _ hn)

/-- The obstruction for an arbitrary diagonal, specialized to the
two rank bounds used for bit reversal. The hypotheses about the
target permutation are independent of the convolution factors. -/
theorem windowBound [DecidableEq n]
    (A : Matrix n m K) (d : m → K) (T : Matrix m m K) (B : Matrix m n K)
    (S U V : Matrix n n K) (t h x y : ℕ)
    (wide : Fintype.card m = Fintype.card n + t)
    (full : ((A * diagonal d) * B).rank = Fintype.card n)
    (rot : S.rank = Fintype.card n)
    (target : S * ((A * diagonal d) * B) = ((A * diagonal d) * B) * U)
    (rel : V * S = U)
    (left : gap (A * T) (S * A) ≤ 2) (right : gap (T * B) (B * S) ≤ 2)
    (prev : m → m) (cyclic : ∀ a b : m, ∃ j : ℕ, prev^[j] a = b)
    (perm : T.rank = Fintype.card m)
    (shift : ∀ a : m → K, T * diagonal a = diagonal (a ∘ prev) * T)
    (changes : gap (S * V) (V * S) ≤ h + 1)
    (eigen : ∀ z : K, Fintype.card n ≤ gap V (z • (1 : Matrix n n K)) + (x + y)) :
    Fintype.card m ≤ (h + 13 + 5 * t) * (x + y + 4 + 3 * t) := by
  have a := rank_mul_le_left (A * diagonal d) B
  have b := rank_mul_le_right A (diagonal d)
  have phase : gap (diagonal d * (diagonal (fun i => d (prev i) / d i) * T))
      (T * diagonal d) ≤ t := le_trans (ratioCost T d prev shift) (by omega)
  have z := obstruction A (diagonal d) T _ B S U V t t (h + 1) (x + y)
    wide full rot target rel left right phase changes eigen (runBound T _ prev cyclic perm shift)
  rw [show h + 1 + 12 + 3 * t + 2 * t = h + 13 + 5 * t by omega,
      show x + y + 4 + 2 * t + t = x + y + 4 + 3 * t by omega] at z
  exact z

/-- For h ≥ 18 one has 16(h+13) ≤ 2^(h/2). -/
theorem scale (h : ℕ) (hh : 18 ≤ h) : 16 * (h + 13) ≤ 2 ^ (h / 2) := by
  induction h using Nat.strong_induction_on with
  | ind h ih =>
    by_cases lo : h < 20
    · have hh' : h = 18 ∨ h = 19 := by omega
      rcases hh' with rfl | rfl <;> decide
    · have prev := ih (h - 2) (by omega) (by omega)
      rw [show h / 2 = (h - 2) / 2 + 1 by omega, pow_succ]
      omega

/-- The two target-specific rank hypotheses remain explicit:
few exceptional columns in the shift commutator and a uniform
upper bound on eigenspace dimensions. -/
theorem width [DecidableEq n]
    (A : Matrix n m K) (d : m → K) (T : Matrix m m K) (B : Matrix m n K)
    (S U V : Matrix n n K) (t h : ℕ)
    (large : 18 ≤ h) (size : Fintype.card n = 2 ^ h)
    (wide : Fintype.card m = Fintype.card n + t)
    (full : ((A * diagonal d) * B).rank = Fintype.card n)
    (rot : S.rank = Fintype.card n)
    (target : S * ((A * diagonal d) * B) = ((A * diagonal d) * B) * U)
    (rel : V * S = U)
    (left : gap (A * T) (S * A) ≤ 2) (right : gap (T * B) (B * S) ≤ 2)
    (prev : m → m) (cyclic : ∀ a b : m, ∃ j : ℕ, prev^[j] a = b)
    (perm : T.rank = Fintype.card m)
    (shift : ∀ a : m → K, T * diagonal a = diagonal (a ∘ prev) * T)
    (changes : gap (S * V) (V * S) ≤ h + 1)
    (eigen : ∀ z : K, Fintype.card n ≤ gap V (z • (1 : Matrix n n K)) +
      (2 ^ (h / 2) + 2 ^ (h - h / 2))) :
    2 ^ (h / 2) ≤ 16 * t := by
  have b := windowBound A d T B S U V t h _ _ wide full rot target rel left right
    prev cyclic perm shift changes eigen
  let x := 2 ^ (h / 2)
  let y := 2 ^ (h - h / 2)
  have xy : x * y = Fintype.card n := by
    unfold x y
    rw [← pow_add, show h / 2 + (h - h / 2) = h by omega, size]
  have hy : x ≤ y := Nat.pow_le_pow_right (by decide) (by omega)
  apply padding (t := t) (k := t) (cycles := x + y) (scale h large) hy le_rfl le_rfl
  rw [xy, ← wide, show h + 1 + 12 + 3 * t + 2 * t = h + 13 + 5 * t by omega,
      show x + y + 4 + 2 * t + t = x + y + 4 + 3 * t by omega]
  exact b

end PhaseBound
#print axioms PhaseBound.width
#print axioms PhaseBound.windowBound
#print axioms PhaseBound.padding
#check PhaseBound.width
