import Library.Python
import Cobol.Runtime

/-!
The calculations of the Python library are those of the model.

`Library/Python.lean` is the text of runtimes/python/cobolrt.py, rewritten by a program. Each theorem says, for every
number, that the function gives the number of the model with the same decimals, raises SizeError where the model says ON
SIZE ERROR, raises CobolError where the model makes no claim, and never fails in another way. With `lean/Spec`, which
proves the model against a definition written apart, the calculation of the library is therefore the one of that
definition.
-/

namespace Library
open Core

def toV (a : Dec) : V := .num a.n a.s

/-- The two ends are the same. `crash` is never the same as anything. -/
def Same : R Dec → M V → Prop
  | .ok a, .ok b => b = toV a
  | .error .size, .error .size => True
  | .error .cobol, .error (.model _) => True
  | _, _ => False

/-! ## The operations of Python -/

@[simp] theorem absolute_eq (a : Int) : absolute a = a.natAbs := by unfold absolute; split <;> omega

theorem pow_nat (a : Int) (k : Nat) : pow a k = .ok (a ^ k) := by simp [pow]
theorem pow_eq (a : Int) {b : Int} (k : Nat) (h : b = k) : pow a b = .ok (a ^ k) := by subst h; exact pow_nat a k

theorem ten_pos (k : Nat) : (0 : Int) < 10 ^ k := Int.pow_pos (by decide)
theorem ten_ne (k : Nat) : (10 : Int) ^ k ≠ 0 := by have := ten_pos k; omega
theorem ten_cast (k : Nat) : (10 : Int) ^ k = ((10 ^ k : Nat) : Int) := by simp

theorem floordiv_nat (a b : Nat) (h : b ≠ 0) : floordiv a b = .ok ((a / b : Nat) : Int) := by
  have : (b : Int) ≠ 0 := by omega
  simp only [floordiv, this, ↓reduceIte]
  rw [Int.fdiv_eq_ediv_of_nonneg _ (by omega)]; rfl

theorem mod_nat (a b : Nat) (h : b ≠ 0) : mod a b = .ok ((a % b : Nat) : Int) := by
  have : (b : Int) ≠ 0 := by omega
  simp only [mod, this, ↓reduceIte]
  rw [Int.fmod_eq_emod_of_nonneg _ (by omega)]; rfl

/-- A quotient toward zero, from the quotient of the sizes and the two signs. -/
theorem signed_quotient (a b : Int) :
    (if (decide (a < 0)) = (decide (b < 0)) then ((a.natAbs / b.natAbs : Nat) : Int) else -((a.natAbs / b.natAbs : Nat) : Int)) = a.tdiv b := by
  simp only [decide_eq_decide]
  rcases Int.natAbs_eq a with h | h <;> rcases Int.natAbs_eq b with k | k <;> generalize a.natAbs = x at * <;>
    generalize b.natAbs = y at * <;> subst h <;> subst k
  · rw [ite_eq_left (by omega)]; rfl
  · rw [Int.tdiv_neg]
    by_cases hy : y = 0
    · subst hy; simp
    · rw [ite_eq_right (by omega)]; rfl
  · rw [Int.neg_tdiv]
    by_cases hx : x = 0
    · subst hx; simp
    · rw [ite_eq_right (by omega)]; rfl
  · rw [Int.neg_tdiv, Int.tdiv_neg, Int.neg_neg]
    by_cases hx : x = 0
    · subst hx; simp
    · by_cases hy : y = 0
      · subst hy; simp
      · rw [ite_eq_left (by omega)]; rfl

/-! ## The small functions -/

theorem ite_ok {α : Type} {c : Prop} [Decidable c] (a b : α) :
    (if c then (Except.ok a : R α) else .ok b) = .ok (if c then a else b) := by split <;> rfl

/-- The steps of a calculation. -/
macro "steps" : tactic => `(tactic| simp only [bind, Except.bind, pure, Except.pure, ite_ok, num, absolute_eq])

theorem chop_eq (f : Nat) (n : Int) {d : Int} (h : d ≠ 0) : py_chop f n d = .ok (n.tdiv d) := by
  unfold py_chop
  steps
  rw [floordiv_nat _ _ (by omega)]
  steps
  simp only [decide_eq_true_eq]
  rw [signed_quotient]

theorem tdiv_eq (f : Nat) (n : Int) {d : Int} (h : d ≠ 0) : py_tdiv f n d = .ok (n.tdiv d) := by
  unfold py_tdiv
  split
  · rename_i c
    simp only [Bool.and_eq_true, decide_eq_true_eq] at c
    simp only [floordiv, h, ↓reduceIte]
    rw [Int.fdiv_eq_tdiv_of_nonneg c.1 (by omega)]
  · exact chop_eq f n h

theorem tidy_eq (n : Int) (s f : Nat) (h : s < f) : py_tidy f n s = .ok ((Numbers.tidy n s).1, ((Numbers.tidy n s).2 : Int)) := by
  unfold py_tidy
  have key : ∀ (s f : Nat) (n : Int), s < f → ∀ test step,
      (∀ (n : Int) (s : Nat), test (n, (s : Int)) = .ok (decide (0 < s ∧ n % 10 = 0))) →
      (∀ (n : Int) (s : Nat), step (n, ((s + 1 : Nat) : Int)) = .ok (n / 10, (s : Int))) →
      loop f test step (n, (s : Int)) = .ok ((Numbers.tidy n s).1, ((Numbers.tidy n s).2 : Int)) := by
    intro s
    induction s with
    | zero =>
      intro f n h test step ht _
      obtain ⟨f, rfl⟩ : ∃ g, f = g + 1 := ⟨f - 1, by omega⟩
      unfold loop; rw [ht]; simp [bind, Except.bind, pure, Except.pure, Numbers.tidy]
    | succ s ih =>
      intro f n h test step ht hs
      obtain ⟨f, rfl⟩ : ∃ g, f = g + 1 := ⟨f - 1, by omega⟩
      unfold loop; rw [ht]
      simp only [bind, Except.bind, pure, Except.pure, Numbers.tidy, show 0 < s + 1 by omega, true_and, decide_eq_true_eq]
      split
      · rw [hs]; exact ih f (n / 10) (by omega) test step ht hs
      · rfl
  steps
  rw [key s f n h]
  · intro n s
    have : mod n 10 = .ok (n % 10) := by
      simp only [mod]; rw [Int.fmod_eq_emod_of_nonneg _ (by decide)]; rfl
    rw [this]
    by_cases c : 0 < s
    · simp [c]
    · simp [c]
  · intro n s
    have : floordiv n 10 = .ok (n / 10) := by
      simp only [floordiv]; rw [Int.fdiv_eq_ediv_of_nonneg _ (by decide)]; rfl
    rw [this]
    simp only [Except.ok.injEq, Prod.mk.injEq, true_and]; omega

theorem near_eq (f a b : Nat) (h : b ≠ 0) : py_near f a b = .ok (Numbers.near a b : Int) := by
  unfold py_near
  have e : (2 : Int) * a + b = ((2 * a + b : Nat) : Int) := by omega
  have e' : (2 : Int) * b = ((2 * b : Nat) : Int) := by omega
  rw [e, e', floordiv_nat _ _ (by omega)]; rfl

theorem round_eq (f : Nat) (n : Int) (s t : Nat) :
    py_round f n s t = .ok ((round n s t).1, ((round n s t).2 : Int)) := by
  unfold py_round Numbers.round
  by_cases h : s ≤ t
  · simp [h, pure, Except.pure]
  · simp only [Int.ofNat_le, h, decide_false, Bool.false_eq_true, ↓reduceIte]
    steps
    rw [pow_eq 10 (s - t) (by omega)]
    steps
    rw [ten_cast, near_eq _ _ _ (by have := Nat.pow_pos (n := s - t) (show 0 < 10 by decide); omega)]
    simp

/-! ## ON SIZE ERROR and the number that a statement stores -/

def usageName : Usage → String
  | .disp => "disp" | .lead => "lead" | .sepT => "sepT" | .sepL => "sepL" | .comp3 => "comp3" | .comp => "comp"
  | .comp5 => "comp5" | .index => "index" | .zdisp => "zdisp" | .zlead => "zlead" | .zcomp3 => "zcomp3"
  | .zcomp => "zcomp" | .zcomp5 => "zcomp5"

/-- The `Num` of the library for a PICTURE. -/
def format (d sc : Nat) (sg : Bool) (u : Usage) : Format := ⟨d, sc, (Kind.num d sc sg u).size, sg, usageName u⟩

theorem bits (n : Int) (b : Nat) : bitLength n ≤ b ↔ n.natAbs < 2 ^ b := by
  unfold bitLength
  split
  · subst_vars; simp [Nat.pow_pos]
  · rename_i h
    rw [← Nat.log2_lt (by omega)]; omega

theorem size_pos (d sc : Nat) (sg : Bool) : 0 < (Kind.num d sc sg .comp5).size ∧ 0 < (Kind.num d sc sg .index).size ∧ 0 < (Kind.num d sc sg .zcomp5).size := by
  simp only [Kind.size]; grind

theorem fits_eq (f d sc : Nat) (sg : Bool) (u : Usage) (n : Int) :
    py_fits f (format d sc sg u) n = .ok (fits d sg u (Kind.num d sc sg u).size n) := by
  have p := size_pos d sc sg
  have dec : ∀ u, (usageName u == "comp5" || usageName u == "index" || usageName u == "zcomp5") = false →
      py_fits f (format d sc sg u) n = .ok (decide (n.natAbs < 10 ^ d)) := by
    intro u h
    unfold py_fits
    simp only [format, h, Bool.false_eq_true, ↓reduceIte]
    steps
    rw [pow_nat]; steps
    rw [ten_cast]; simp only [Int.ofNat_lt]
  have bin : ∀ u, (usageName u == "comp5" || usageName u == "index" || usageName u == "zcomp5") = true →
      0 < (Kind.num d sc sg u).size →
      py_fits f (format d sc sg u) n = .ok (decide (n.natAbs < 2 ^ ((Kind.num d sc sg u).size * 8 - (if sg then 1 else 0)))) := by
    intro u h q
    unfold py_fits
    simp only [show (format d sc sg u).usage = usageName u from rfl, show (format d sc sg u).size = ((Kind.num d sc sg u).size : Int) from rfl,
      show (format d sc sg u).signed = sg from rfl, h, ↓reduceIte]
    steps
    have e : (((Kind.num d sc sg u).size : Int) * 8 - ofBool sg) = (((Kind.num d sc sg u).size * 8 - (if sg then 1 else 0) : Nat) : Int) := by
      cases sg <;> simp [ofBool] <;> omega
    simp only [e, bits]
    cases sg <;> simp
  cases u
  case comp5 => rw [bin _ (by decide) p.1]; rfl
  case index => rw [bin _ (by decide) p.2.1]; rfl
  case zcomp5 => rw [bin _ (by decide) p.2.2]; rfl
  all_goals rw [dec _ (by decide)]; rfl

/-! ## The calculations -/

theorem same_num (n : Int) (s : Nat) : Same (.ok ⟨n, s⟩) (.ok (.num n s)) := rfl

theorem dec_nat (n : Int) (s : Nat) : dec n s = ⟨n, s⟩ := by
  unfold dec; rw [ite_eq_right (by omega)]; rfl
theorem dec_eq (n : Int) {s : Int} (k : Nat) (h : s = k) : dec n s = ⟨n, k⟩ := by subst h; exact dec_nat n k

theorem same_ok {r : R Dec} {n : Int} {s : Nat} (h : r = .ok ⟨n, s⟩) : Same r (.ok (.num n s)) := by subst h; rfl

theorem div_same (f : Nat) (a b : Dec) : Same (py_div f a b) (div (toV a) (toV b)) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  unfold py_div Numbers.div toV
  steps
  by_cases hm : m = 0
  · simp [hm, Same, throw, throwThe, MonadExceptOf.throw]
  · by_cases hn : n = 0
    · simp [hm, hn, Same, whole', toV]
    · simp only [hm, hn, decide_false, Bool.false_eq_true, ↓reduceIte, QUOTIENT_DECIMALS]
      rw [pow_eq 10 (Numbers.quotientDecimals + (s - t) + t - s) (by unfold Numbers.quotientDecimals; omega)]
      steps
      rw [chop_eq _ _ hm]
      steps
      exact same_ok (by rw [dec_eq _ (Numbers.quotientDecimals + (s - t)) (by unfold Numbers.quotientDecimals; omega)])

theorem quotient_same (f : Nat) (a b : Dec) (d : Nat) : Same (py_quotient f a b d) (quotient (toV a) (toV b) d) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  unfold py_quotient quotient toV
  steps
  by_cases hm : m = 0
  · simp [hm, Same, throw, throwThe, MonadExceptOf.throw]
  · simp only [hm, decide_false, Bool.false_eq_true, ↓reduceIte]
    rw [pow_eq 10 (d + t) (by omega), pow_nat]
    steps
    rw [tdiv_eq _ _ (Int.mul_ne_zero hm (ten_ne s))]
    steps
    exact same_ok (by rw [dec_nat])

theorem low_digits_eq (f : Nat) (neg : Bool) (q i d : Nat) :
    py_low_digits f (if neg then -(q : Int) else q) i d = .ok ⟨Text.signed neg (q % 10 ^ i), d⟩ := by
  unfold py_low_digits
  rw [pow_nat]
  steps
  rw [ten_cast, mod_nat _ _ (by have := Nat.pow_pos (n := i) (show 0 < 10 by decide); omega)]
  steps
  rw [dec_nat]
  unfold Text.signed
  cases neg
  · simp [show ¬ ((q : Int) < 0) by omega]
  · by_cases hq : q = 0
    · subst hq; simp
    · simp only [show (-(q : Int) < 0) by omega, ↓reduceIte, decide_true, Int.natAbs_neg, Int.natAbs_natCast]

theorem as_picture_same (f : Nat) (a : Dec) (i d : Nat) : Same (py_as_picture f a i d) (.ok (asPicture a.n a.s i d)) := by
  unfold py_as_picture asPicture
  steps
  rw [pow_nat, pow_nat]
  steps
  rw [ten_cast, ten_cast, ← Int.natCast_mul, floordiv_nat _ _ (by have := Nat.pow_pos (n := a.s) (show 0 < 10 by decide); omega)]
  steps
  rw [low_digits_eq]
  exact same_ok rfl

theorem as_picture_rounded_same (f : Nat) (a : Dec) (i d : Nat) : Same (py_as_picture_rounded f a i d) (.ok (asPictureRounded a.n a.s i d)) := by
  unfold py_as_picture_rounded asPictureRounded
  steps
  rw [pow_nat, pow_nat]
  steps
  have p := Nat.pow_pos (n := a.s) (show 0 < 10 by decide)
  have e : (2 : Int) * a.n.natAbs * 10 ^ d + 10 ^ a.s = ((2 * a.n.natAbs * 10 ^ d + 10 ^ a.s : Nat) : Int) := by simp
  have e' : (2 : Int) * 10 ^ a.s = ((2 * 10 ^ a.s : Nat) : Int) := by simp
  rw [e, e', floordiv_nat _ _ (by omega)]
  steps
  rw [low_digits_eq]
  exact same_ok rfl

theorem cut_same (f : Nat) (a : Dec) (i d : Nat) : Same (py_cut f a i d) (cut (toV a) i d) := by
  obtain ⟨n, s⟩ := a
  unfold py_cut cut toV shift
  steps
  have e : ∀ w : Int, (decide ((w.natAbs : Int) ≥ 10 ^ (i + d)) = true) = (10 ^ (i + d) ≤ w.natAbs) := by
    intro w; rw [ten_cast]; simp only [decide_eq_true_eq, ge_iff_le, Int.ofNat_le]
  by_cases h : s ≤ d
  · simp only [Int.ofNat_le, h, decide_true, ↓reduceIte]
    rw [pow_eq 10 (d - s) (by omega), pow_eq 10 (i + d) (by omega)]
    steps
    simp only [e]
    split
    · trivial
    · exact same_ok (by rw [dec_nat])
  · simp only [Int.ofNat_le, h, decide_false, Bool.false_eq_true, ↓reduceIte]
    rw [pow_eq 10 (s - d) (by omega), pow_eq 10 (i + d) (by omega)]
    steps
    rw [tdiv_eq _ _ (ten_ne _)]
    steps
    simp only [e]
    split
    · trivial
    · exact same_ok (by rw [dec_nat])

/-- `div` gives a number or stops for the size, as the model. -/
theorem same_cases {r : R Dec} {m : M V} (h : Same r m) :
    (∃ q, r = .ok q ∧ m = .ok (toV q)) ∨ (r = .error .size ∧ m = .error .size) ∨ (r = .error .cobol ∧ ∃ w, m = .error (.model w)) := by
  unfold Same at h
  split at h
  · exact .inl ⟨_, rfl, by rw [h]⟩
  · exact .inr (.inl ⟨rfl, rfl⟩)
  · exact .inr (.inr ⟨rfl, _, rfl⟩)
  · exact h.elim

theorem remainder_same (f : Nat) (a b : Dec) (d : Nat) : Same (py_remainder f a b d) (remainder (toV a) (toV b) d) := by
  unfold py_remainder Numbers.remainder
  rcases same_cases (div_same f a b) with ⟨⟨q, u⟩, h, k⟩ | ⟨h, k⟩ | ⟨h, w, k⟩
  · obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
    rw [h, k]
    unfold toV
    steps
    by_cases c : u > d
    · simp only [show ((u : Int) > d) by omega, c, decide_true, ↓reduceIte]
      rw [pow_eq 10 (u - d) (by omega)]
      steps
      rw [chop_eq _ _ (ten_ne _)]
      steps
      rw [pow_eq 10 (max s (d + t) - s) (by omega), pow_eq 10 (max s (d + t) - d - t) (by omega)]
      steps
      exact same_ok (by rw [dec_eq _ (max s (d + t)) (by omega)])
    · simp only [show ¬ ((u : Int) > d) by omega, c, decide_false, Bool.false_eq_true, ↓reduceIte]
      rw [pow_eq 10 (max s (u + t) - s) (by omega), pow_eq 10 (max s (u + t) - u - t) (by omega)]
      steps
      exact same_ok (by rw [dec_eq _ (max s (u + t)) (by omega)])
  · rw [h, k]; trivial
  · rw [h, k]; trivial

theorem compare_eq (f : Nat) (a b : Dec) (op : CmpOp) :
    ∃ c : Int, py_cmpdec f a b = .ok c ∧ cmp op (toV a) (toV b) = .ok (op.holds c 0) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  unfold py_cmpdec cmp toV
  steps
  rw [pow_eq 10 (max s t - s) (by omega), pow_eq 10 (max s t - t) (by omega)]
  refine ⟨_, rfl, ?_⟩
  suffices ∀ x y : Int, op.holds x y = op.holds (ofBool (decide (x > y)) - ofBool (decide (x < y))) 0 by exact congrArg Except.ok (this _ _)
  intro x y
  rcases Int.lt_trichotomy x y with h | h | h
  · cases op <;> simp [CmpOp.holds, ofBool, h, show ¬ x > y by omega, show x ≠ y by omega, show x ≤ y by omega, show ¬ y ≤ x by omega]
  · subst h; cases op <;> simp [CmpOp.holds, ofBool]
  · cases op <;> simp [CmpOp.holds, ofBool, h, show ¬ x < y by omega, show x ≠ y by omega, show y ≤ x by omega, show ¬ x ≤ y by omega]

theorem ten_nat_ne (k : Nat) : 10 ^ k ≠ 0 := by have := Nat.pow_pos (n := k) (show 0 < 10 by decide); omega

theorem round_to_same (f : Nat) (a : Dec) (d : Nat) (mode : String) (known : mode ∈ ["even", "near-zero", "away", "up", "down"]) :
    Same (py_round_to f a d mode) (roundTo a.n a.s d (bytes mode)) := by
  obtain ⟨n, s⟩ := a
  unfold py_round_to roundTo
  steps
  by_cases h : s ≤ d
  · simp [h, Same, toV]
  · simp only [Int.ofNat_le, h, decide_false, Bool.false_eq_true, ↓reduceIte]
    rw [pow_eq 10 (s - d) (by omega)]
    steps
    have dm : divmod (n.natAbs : Int) (10 ^ (s - d)) = .ok (((n.natAbs / 10 ^ (s - d) : Nat) : Int), ((n.natAbs % 10 ^ (s - d) : Nat) : Int)) := by
      have z := ten_nat_ne (s - d)
      have a := floordiv_nat n.natAbs _ z
      have b := mod_nat n.natAbs _ z
      rw [← ten_cast] at a b
      simp only [divmod, floordiv, mod, ten_ne, ↓reduceIte, Except.ok.injEq] at a b ⊢
      rw [a, b]
    rw [dm]
    steps
    have odd : ∀ q : Nat, mod (q : Int) 2 = .ok ((q % 2 : Nat) : Int) := fun q => mod_nat q 2 (by decide)
    rw [odd]
    generalize n.natAbs / 10 ^ (s - d) = q
    generalize hr : n.natAbs % 10 ^ (s - d) = r
    have two : ∀ u : Nat, ((2 : Int) * r > 10 ^ u) = (2 * r > 10 ^ u) := by intro u; rw [ten_cast]; simp only [gt_iff_lt, eq_iff_iff]; omega
    have two' : ∀ u : Nat, ((2 : Int) * r = 10 ^ u) = (2 * r = 10 ^ u) := by intro u; rw [ten_cast]; simp only [eq_iff_iff]; omega
    have sg : ∀ b : Bool, ((q : Int) + ofBool b) * (if n < 0 then -1 else 1) = (if n < 0 then -((if b then q + 1 else q : Nat) : Int) else ((if b then q + 1 else q : Nat) : Int)) := by
      intro b; split <;> cases b <;> simp [ofBool] <;> omega
    have sg' : ∀ b : Bool, ((q : Int) + ofBool b) * (if decide (n < 0) = true then -1 else 1) = (if n < 0 then -((if b then q + 1 else q : Nat) : Int) else ((if b then q + 1 else q : Nat) : Int)) := by
      intro b; rw [← sg]; simp only [decide_eq_true_eq]
    simp only [two, two', dec_nat]
    have nz : ∀ q : Nat, (decide (((q % 2 : Nat) : Int) = 1)) = (q % 2 == 1) := by
      intro q; rw [Bool.eq_iff_iff]; simp only [decide_eq_true_eq, beq_iff_eq]; omega
    have pos : decide ((r : Int) > 0) = decide (r > 0) := by simp
    have even : (if decide (2 * r > 10 ^ (s - d)) = true then (Except.ok true : R Bool)
        else if decide (2 * r = 10 ^ (s - d)) = true then .ok (decide (((q % 2 : Nat) : Int) = 1)) else .ok false) =
        .ok (2 * r > 10 ^ (s - d) || 2 * r == 10 ^ (s - d) && q % 2 == 1) := by
      by_cases a : 2 * r > 10 ^ (s - d) <;> by_cases b : 2 * r = 10 ^ (s - d) <;> simp only [a, b, nz, decide_true, decide_false, ↓reduceIte] <;> simp [b]
    simp only [List.mem_cons, List.not_mem_nil, or_false] at known
    have ne : bytes "near-zero" ≠ bytes "even" ∧ bytes "away" ≠ bytes "even" ∧ bytes "away" ≠ bytes "near-zero" ∧ bytes "up" ≠ bytes "even" ∧
      bytes "up" ≠ bytes "near-zero" ∧ bytes "up" ≠ bytes "away" ∧ bytes "down" ≠ bytes "even" ∧ bytes "down" ≠ bytes "near-zero" ∧
      bytes "down" ≠ bytes "away" ∧ bytes "down" ≠ bytes "up" := by decide +kernel
    obtain ⟨n1, n2, n3, n4, n5, n6, n7, n8, n9, n10⟩ := ne
    have get : ∀ (e z w u o : Bool), lookup mode [("even", e), ("near-zero", z), ("away", w), ("up", u), ("down", o)] =
        .ok (if mode = "even" then e else if mode = "near-zero" then z else if mode = "away" then w else if mode = "up" then u else o) := by
      intro e z w u o
      rcases known with rfl | rfl | rfl | rfl | rfl <;> simp [lookup]
    rw [even]
    steps
    rw [get]
    steps
    simp only [pos]
    rcases known with rfl | rfl | rfl | rfl | rfl <;>
      simp only [n1, n2, n3, n4, n5, n6, n7, n8, n9, n10, ↓reduceIte, String.reduceEq] <;>
      refine same_ok (congrArg (fun z => Except.ok (Dec.mk z d)) ((sg' _).trans ?_)) <;>
      by_cases neg : n < 0 <;> simp [neg]

theorem argument_quotient_same (f : Nat) (a b : Dec) (r : Nat) (h : a.s < f) (h' : b.s < f) :
    Same (py_argument_quotient f a b r) (Numbers.argumentQuotient (toV a) (toV b) r) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  unfold py_argument_quotient Numbers.argumentQuotient toV
  steps
  have two : mod (r : Int) 2 = .ok ((r % 2 : Nat) : Int) := by
    simp only [mod]; rw [Int.fmod_eq_emod_of_nonneg _ (by decide)]; rfl
  have one : (((r % 2 : Nat) : Int) = 1) = (r % 2 = 1) := by apply propext; omega
  have above : ((r : Int) ≥ 2) = (r ≥ 2) := by apply propext; omega
  have same (n m : Int) (s t : Nat) : Same (py_div f (dec n s) (dec m t)) (Numbers.div (.num n s) (.num m t)) := by
    rw [dec_nat, dec_nat]; exact div_same f ⟨n, s⟩ ⟨m, t⟩
  by_cases hm : m = 0
  · simp only [hm, decide_true, ↓reduceIte]; exact same_num 0 0
  · simp only [hm, decide_false, Bool.false_eq_true, ↓reduceIte, two, one, above, tidy_eq _ _ _ h, tidy_eq _ _ _ h', Numbers.tidied]
    by_cases c : r % 2 = 1 <;> by_cases d : r ≥ 2 <;> simp only [c, d, decide_true, decide_false, Bool.false_eq_true, ↓reduceIte] <;> exact same ..

theorem power_same (f : Nat) (a b : Dec) (h : a.s < f) (h' : b.s < f) : Same (py_power f a b) (Numbers.pow (toV a) (toV b)) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  unfold py_power Numbers.pow toV
  steps
  by_cases c : n = 0 ∧ m ≠ 0
  · simp only [c, decide_true, Bool.and_self, ↓reduceIte, and_self, ne_eq, not_false_eq_true]
    exact same_num 0 0
  · split
    · rename_i z
      exact absurd ⟨of_decide_eq_true (Bool.and_eq_true_iff.mp z).1, of_decide_eq_true (Bool.and_eq_true_iff.mp z).2⟩ c
    rw [tidy_eq _ _ _ h']
    steps
    generalize Numbers.tidy m t = z
    obtain ⟨e, u⟩ := z
    simp only
    by_cases u0 : u = 0
    · subst u0
      cases e with
      | negSucc e =>
        have : decide (Int.negSucc e < 0) = true := by simp [Int.negSucc_lt_zero]
        simp only [this, Bool.true_or, Bool.or_true, ↓reduceIte]
        trivial
      | ofNat e =>
        show Same _ (if e > Numbers.maxExponent then bad "exponent above 9999" else if e = 0 then (if n = 0 then bad "0 ** 0" else .ok (.num 1 0))
          else .ok (.num ((Numbers.tidy n s).1 ^ e) ((Numbers.tidy n s).2 * e)))
        have neg : decide (Int.ofNat e < 0) = false := by simp
        have over : decide (Int.ofNat e > MAX_EXPONENT) = decide (e > Numbers.maxExponent) := by
          rw [decide_eq_decide]; unfold MAX_EXPONENT Numbers.maxExponent; simp only [Int.ofNat_eq_natCast]; omega
        have whole : decide (((0 : Nat) : Int) ≠ 0) = false := by decide
        simp only [neg, over, whole, Bool.false_or, decide_eq_true_eq]
        by_cases big : e > Numbers.maxExponent
        · rw [ite_eq_left big, ite_eq_left big]; trivial
        · rw [ite_eq_right big, ite_eq_right big]
          by_cases e0 : e = 0
          · subst e0
            by_cases n0 : n = 0
            · simp only [n0, ↓reduceIte]; trivial
            · simp only [n0, ↓reduceIte]; exact same_num 1 0
          · have : ¬ (Int.ofNat e = 0) := by simp only [Int.ofNat_eq_natCast]; omega
            simp only [e0, this, ↓reduceIte]
            rw [tidy_eq _ _ _ h]
            steps
            rw [show Library.pow (Numbers.tidy n s).1 (Int.ofNat e) = _ from pow_nat _ e]
            steps
            exact same_ok (by rw [dec_eq _ ((Numbers.tidy n s).2 * e) (by simp)])
    · have : decide ((u : Int) ≠ 0) = true := by simp [u0]
      simp only [this, Bool.true_or, ↓reduceIte]
      split
      · exact absurd (congrArg Prod.snd ‹_ = _›) u0
      · trivial

/-! ### The functions of `prim`: here the name that the program calls gives the function of the model -/

variable (env : Env) (st : St)

def nat (n : Nat) : V := .num n 0

theorem floor_same (f : Nat) (a : Dec) : Same (py_floor f a) (prim env st "floor" [toV a]) := by
  unfold py_floor
  steps
  rw [pow_nat]; steps
  simp only [floordiv, ten_ne, ↓reduceIte]
  exact same_num _ 0

theorem intpart_same (f : Nat) (a : Dec) : Same (py_intpart f a) (prim env st "intpart" [toV a]) := by
  unfold py_intpart
  steps
  rw [pow_nat]; steps
  rw [tdiv_eq _ _ (ten_ne _)]
  exact same_num _ 0

theorem fabs_same (f : Nat) (a : Dec) : Same (py_fabs f a) (prim env st "fabs" [toV a]) := by
  unfold py_fabs
  steps
  rw [dec_nat]; exact same_num _ _

theorem within_same (f : Nat) (a : Dec) (d : Nat) : Same (py_within f a d) (prim env st "within" [toV a, nat d]) := by
  unfold py_within
  steps
  rw [pow_eq 10 (d + a.s) (by omega)]
  steps
  have e : ((a.n.natAbs : Int) ≥ 10 ^ (d + a.s)) = (a.n.natAbs ≥ 10 ^ (d + a.s)) := by rw [ten_cast]; simp only [ge_iff_le, Int.ofNat_le]
  show Same _ (if a.n.natAbs ≥ 10 ^ ((d : Int).toNat + a.s) then _ else _)
  simp only [e, decide_eq_true_eq, Int.toNat_natCast]
  split
  · trivial
  · exact same_num _ _

theorem whole_within_same (f : Nat) (a : Dec) (d : Nat) (g : Int) :
    Same (py_whole_within f a d g) (prim env st "whole_within" [toV a, nat d, .num g 0]) := by
  obtain ⟨n, s⟩ := a
  unfold py_whole_within
  steps
  rw [pow_nat, pow_nat]
  steps
  simp only [divmod, ten_ne, ↓reduceIte]
  show Same _ (if n.tdiv (10 ^ s) * 10 ^ s ≠ n ∨ (n.tdiv (10 ^ s)).natAbs ≥ 10 ^ ((d : Int).toNat) ∨ (g = 0 ∧ n.tdiv (10 ^ s) < 0) then _ else _)
  have p := ten_pos s
  have m := Int.fmod_add_mul_fdiv n (10 ^ s)
  by_cases r : n.fmod (10 ^ s) = 0
  · have q : n.tdiv (10 ^ s) = n.fdiv (10 ^ s) := by
      rw [r, Int.zero_add] at m
      conv => lhs; rw [← m]
      exact Int.mul_tdiv_cancel_left _ (ten_ne s)
    have back : n.fdiv (10 ^ s) * 10 ^ s = n := by rw [Int.mul_comm]; omega
    have e : ∀ w : Int, ((w.natAbs : Int) ≥ 10 ^ d) = (w.natAbs ≥ 10 ^ d) := by intro w; rw [ten_cast]; simp only [ge_iff_le, Int.ofNat_le]
    rw [q]
    simp only [r, back, e, Int.toNat_natCast, ne_eq, not_true_eq_false, false_or, decide_false, Bool.false_eq_true, ↓reduceIte]
    by_cases c : (n.fdiv (10 ^ s)).natAbs ≥ 10 ^ d ∨ g = 0 ∧ n.fdiv (10 ^ s) < 0
    · rw [ite_eq_left c, ite_eq_left (by simpa [and_comm] using c)]; trivial
    · rw [ite_eq_right c, ite_eq_right (by simpa [and_comm] using c)]; exact same_num _ 0
  · have : n.tdiv (10 ^ s) * 10 ^ s ≠ n := by
      intro h
      apply r
      rw [← h]; exact Int.mul_fmod_left _ _
    simp only [r, this, ne_eq, not_false_eq_true, decide_true, ↓reduceIte, true_or]
    trivial

theorem fmod_same (f : Nat) (x y : Int) : Same (py_fmod f ⟨x, 0⟩ ⟨y, 0⟩) (prim env st "fmod" [.num x 0, .num y 0]) := by
  unfold py_fmod
  steps
  show Same _ (if y = 0 then _ else _)
  by_cases h : y = 0
  · subst h; trivial
  · simp only [h, floordiv, ↓reduceIte, decide_false]
    have := Int.fmod_def x y
    rw [this]; exact same_num _ 0

theorem frem_same (f : Nat) (x y : Int) : Same (py_frem f ⟨x, 0⟩ ⟨y, 0⟩) (prim env st "frem" [.num x 0, .num y 0]) := by
  unfold py_frem
  steps
  show Same _ (if y = 0 then _ else _)
  by_cases h : y = 0
  · subst h; trivial
  · simp only [h, tdiv_eq _ _ h, ↓reduceIte, decide_false]
    have := Int.tmod_def x y
    rw [this]; exact same_num _ 0

/-- MOD and REM of a number with decimals: neither the library nor the model answers. -/
theorem fmod_frem_decimals (f : Nat) (a b : Dec) (h : a.s ≠ 0 ∨ b.s ≠ 0) :
    Same (py_fmod f a b) (prim env st "fmod" [toV a, toV b]) ∧ Same (py_frem f a b) (prim env st "frem" [toV a, toV b]) := by
  obtain ⟨n, s⟩ := a; obtain ⟨m, t⟩ := b
  have c : (decide ((s : Int) ≠ 0) || decide ((t : Int) ≠ 0)) = true := by
    rw [Bool.or_eq_true, decide_eq_true_eq, decide_eq_true_eq]; simp only at h; omega
  unfold py_fmod py_frem
  steps
  have model : ∀ g ∈ ["fmod", "frem"], ∃ w, prim env st g [toV ⟨n, s⟩, toV ⟨m, t⟩] = .error (.model w) := by
    intro g hg
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hg
    cases s with
    | succ s => rcases hg with rfl | rfl <;> exact ⟨_, rfl⟩
    | zero => cases t with
      | succ t => rcases hg with rfl | rfl <;> exact ⟨_, rfl⟩
      | zero => simp at h
  obtain ⟨_, e⟩ := model "fmod" (by simp)
  obtain ⟨_, e'⟩ := model "frem" (by simp)
  rw [e, e']
  constructor <;> split
  · trivial
  · rename_i no; exact absurd c no
  · trivial
  · rename_i no; exact absurd c no

/-! ## The faster ways that `Library/Python.lean` leaves out -/

theorem tdiv_tdiv (a m : Int) (k : Nat) : (a.tdiv m).tdiv (10 ^ k) = a.tdiv (m * 10 ^ k) := by
  rw [ten_cast]
  generalize 10 ^ k = t
  have key : ∀ x y : Nat, ((x : Int).tdiv y).tdiv t = (x : Int).tdiv (y * t) := by
    intro x y
    show ((x / y / t : Nat) : Int) = ((x / (y * t) : Nat) : Int)
    rw [Nat.div_div_eq_div_mul]
  rcases Int.natAbs_eq a with h | h <;> rcases Int.natAbs_eq m with j | j <;> rw [h, j] <;>
    simp only [Int.neg_tdiv, Int.tdiv_neg, Int.neg_mul, Int.neg_neg, key]

/-- `div` first asks the decimal module for the quotient cut to 200 digits, then cuts it to `c` decimals. With a quotient
below 10^61 and `c` below 98, the first cut keeps `k` decimals, with `k` at least `c`: the second one gives the number of
the general way. TRUSTED: that the decimal module does these two cuts; checks/numbers_vs_model.py tries them. -/
theorem div_shortcut (n : Int) {m : Int} {c k : Nat} (h : c ≤ k) :
    ((n * 10 ^ k).tdiv m).tdiv (10 ^ (k - c)) = (n * 10 ^ c).tdiv m := by
  have e : n * 10 ^ k = n * 10 ^ c * 10 ^ (k - c) := by
    rw [Int.mul_assoc, ← Int.pow_add]; congr 2; omega
  rw [e, tdiv_tdiv, Int.mul_tdiv_mul_of_pos_left _ _ (ten_pos _)]

/-- `fmod` of two whole numbers is `a % b` at once: the general way gives the same. -/
theorem fmod_shortcut (x y : Int) : x.fmod y = x - y * x.fdiv y := Int.fmod_def x y

end Library
