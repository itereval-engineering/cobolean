import Spec.Decimal

/-! Lemmas between the exact fractions of `Spec/Decimal.lean` and whole numbers. Nothing here is about the model. -/

namespace Spec

/-! ## Whole numbers and fractions -/

theorem ten_pos (k : Nat) : (0 : Rat) < 10 ^ k := Rat.pow_pos (by decide)
theorem ten_ne (k : Nat) : (10 : Rat) ^ k ≠ 0 := by have := ten_pos k; grind

theorem ten_add (a b : Nat) : (10 : Rat) ^ (a + b) = 10 ^ a * 10 ^ b := by
  induction b with
  | zero => simp
  | succ b ih => rw [← Nat.add_assoc, Rat.pow_succ, ih, Rat.pow_succ, Rat.mul_assoc]

theorem mul_le_iff {a b c : Rat} (h : 0 < c) : a * c ≤ b * c ↔ a ≤ b := by
  constructor
  · intro hh; exact Rat.le_of_mul_le_mul_right hh h
  · intro hh; exact Rat.mul_le_mul_of_nonneg_right hh (Rat.le_of_lt h)

theorem mul_lt_iff {a b c : Rat} (h : 0 < c) : a * c < b * c ↔ a < b := by
  have := mul_le_iff (a := b) (b := a) h
  rw [← Rat.not_le, ← Rat.not_le, this]

theorem cast_ten (k : Nat) : (((10 ^ k : Nat) : Int) : Rat) = (10 : Rat) ^ k := by
  simp

/-- What the fractions say about `a / b`, said with whole numbers. -/
theorem at_fraction {a : Int} {b : Nat} (hb : 0 < b) {y : Rat} (hy : y * (b : Int) = a) (q : Int) :
    ((q : Rat) ≤ y ↔ q * b ≤ a) ∧ (y ≤ q ↔ a ≤ q * b) ∧ (0 ≤ y ↔ 0 ≤ a) ∧ (y ≤ 0 ↔ a ≤ 0) := by
  have h : (0 : Rat) < ((b : Int) : Rat) := by
    have : ((0 : Int) : Rat) < ((b : Int) : Rat) := Rat.intCast_lt_intCast.mpr (by omega)
    simpa using this
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [← mul_le_iff h, hy, ← Rat.intCast_mul, Rat.intCast_le_intCast]
  · rw [← mul_le_iff h, hy, ← Rat.intCast_mul, Rat.intCast_le_intCast]
  · rw [← mul_le_iff h, hy, Rat.zero_mul]; exact Rat.intCast_le_intCast (a := 0)
  · rw [← mul_le_iff h, hy, Rat.zero_mul]; exact Rat.intCast_le_intCast (b := 0)

/-- The same for halves. -/
theorem half_fraction {a : Int} {b : Nat} (hb : 0 < b) {y : Rat} (hy : y * (b : Int) = a) (q : Int) :
    ((q : Rat) - 1 / 2 ≤ y ↔ 2 * (q * b) - b ≤ 2 * a) ∧ (y ≤ (q : Rat) + 1 / 2 ↔ 2 * a ≤ 2 * (q * b) + b) := by
  have h2 : (2 * y) * (b : Int) = ((2 * a : Int) : Rat) := by rw [Rat.intCast_mul, ← hy]; grind
  have l := (at_fraction hb h2 (2 * q - 1)).1
  have r := (at_fraction hb h2 (2 * q + 1)).2.1
  rw [Rat.intCast_sub, Rat.intCast_mul] at l
  rw [Rat.intCast_add, Rat.intCast_mul] at r
  constructor
  · constructor
    · intro h; have := l.mp (by grind); grind
    · intro h; have := l.mpr (by grind); grind
  · constructor
    · intro h; have := r.mp (by grind); grind
    · intro h; have := r.mpr (by grind); grind

theorem lt_iff (a b : Rat) : a < b ↔ ¬ b ≤ a := by rw [Rat.not_le]

/-- `tdiv` cuts. -/
theorem cut_fraction {a : Int} {b : Nat} (hb : 0 < b) {y : Rat} (hy : y * (b : Int) = a) : Cut y (a.tdiv b) := by
  have q := at_fraction hb hy (a.tdiv b)
  have p := at_fraction hb hy (a.tdiv b + 1)
  have m := at_fraction hb hy (a.tdiv b - 1)
  rw [Rat.intCast_add] at p
  rw [Rat.intCast_sub] at m
  have e := Int.tmod_def a b
  have e' : a.tdiv b * b = a - a.tmod b := by rw [e, Int.mul_comm]; omega
  have ep : (a.tdiv b + 1) * (b : Int) = a - a.tmod b + b := by rw [Int.add_mul, e']; omega
  have em : (a.tdiv b - 1) * (b : Int) = a - a.tmod b - b := by rw [Int.sub_mul, e']; omega
  constructor
  · intro h
    have ha := q.2.2.1.mp h
    have := Int.tmod_nonneg (b : Int) ha
    have := Int.tmod_lt_of_pos a (show (0 : Int) < b by omega)
    refine ⟨q.1.mpr (by omega), (lt_iff _ _).mpr fun hh => ?_⟩
    have := p.1.mp hh; omega
  · intro h
    have ha := q.2.2.2.mp h
    have h1 : a.tmod b ≤ 0 := by
      have := Int.tmod_nonneg (b : Int) (show 0 ≤ -a by omega); rw [Int.neg_tmod] at this; omega
    have h2 : -(b : Int) < a.tmod b := by
      have := Int.tmod_lt_of_pos (-a) (show (0 : Int) < b by omega); rw [Int.neg_tmod] at this; omega
    refine ⟨(lt_iff _ _).mpr fun hh => ?_, q.2.1.mpr (by omega)⟩
    have := m.2.1.mp hh; omega

/-- The whole quotient `q` and the rest `r` of `|a| / b`, one more or not: enough for every mode of ROUNDED. -/
theorem signed_quotient (a : Int) {b : Nat} (hb : 0 < b) :
    a.natAbs = b * (a.natAbs / b) + a.natAbs % b ∧ a.natAbs % b < b :=
  ⟨(Nat.div_add_mod _ _).symm, Nat.mod_lt _ hb⟩

/-- A number with its decimals moved. -/
theorem value_shift {n : Int} {s t : Nat} (h : t ≤ s) : (value n s * 10 ^ t) * ((10 ^ (s - t) : Nat) : Int) = n := by
  rw [cast_ten]; unfold value
  have e : (10 : Rat) ^ s = 10 ^ t * 10 ^ (s - t) := by rw [← ten_add]; congr 1; omega
  have := ten_ne t; have := ten_ne (s - t)
  rw [e]; grind

theorem value_up {n : Int} {s t : Nat} (h : s ≤ t) : value n s * 10 ^ t = ((n * 10 ^ (t - s) : Int) : Rat) := by
  unfold value
  have e : (10 : Rat) ^ t = 10 ^ s * 10 ^ (t - s) := by rw [← ten_add]; congr 1; omega
  have := ten_ne s
  rw [e, Rat.intCast_mul, Rat.intCast_pow]
  show _ = (n : Rat) * (10 : Rat) ^ (t - s)
  grind

theorem cut_whole (n : Int) : Cut (n : Rat) n := by
  constructor <;> intro _ <;> constructor <;> grind

theorem rounded_whole (n : Int) : Rounded (n : Rat) n := by
  constructor <;> intro _ <;> constructor <;> grind

theorem Cut.neg {y : Rat} {q : Int} (h : Cut y q) : Cut (-y) (-q) := by
  unfold Cut at *
  rw [Rat.intCast_neg]
  constructor
  · intro hy; have := h.2 (by grind); constructor <;> grind
  · intro hy; have := h.1 (by grind); constructor <;> grind

/-- The same with a divisor of any sign. -/
theorem cut_quotient {a b : Int} (hb : b ≠ 0) {y : Rat} (hy : y * b = a) : Cut y (a.tdiv b) := by
  rcases Int.lt_or_gt_of_ne hb with h | h
  · have e : b = -((b.natAbs : Nat) : Int) := by omega
    have c : Cut (-y) (a.tdiv (b.natAbs : Nat)) := by
      apply cut_fraction (by omega)
      rw [← hy]
      have : ((b.natAbs : Nat) : Int) = -b := by omega
      rw [this, Rat.intCast_neg]; grind
    have := c.neg
    rw [e, Int.tdiv_neg]
    have h2 : - -y = y := by grind
    rwa [h2] at this
  · have e : b = ((b.natAbs : Nat) : Int) := by omega
    rw [e]; apply cut_fraction (by omega); rw [← e]; exact hy

/-- What is cut twice is cut once. -/
theorem Cut.again {y z : Rat} {q : Int} {k : Nat} (h : Cut y q) (e : z * 10 ^ k = y) : Cut z (q.tdiv (10 ^ k : Nat)) := by
  have P := ten_pos k
  have c := cut_fraction (a := q) (b := 10 ^ k) (Nat.pow_pos (by decide)) (y := (q : Rat) / 10 ^ k)
    (by rw [cast_ten]; have := ten_ne k; grind)
  generalize q.tdiv (10 ^ k : Nat) = r at c
  have hw : ((q : Rat) / 10 ^ k) * 10 ^ k = q := by have := ten_ne k; grind
  generalize (q : Rat) / 10 ^ k = w at c hw
  -- the bounds of `w`, said with whole numbers
  have b := at_fraction (a := q) (b := 10 ^ k) (Nat.pow_pos (by decide)) (y := w) (by rw [cast_ten]; exact hw)
  constructor
  · intro hz
    have hy : 0 ≤ y := by rw [← e]; exact Rat.mul_nonneg hz (Rat.le_of_lt P)
    have ⟨l, u⟩ := h.1 hy
    have hq : 0 ≤ q := by
      have : ((-1 : Int) : Rat) < (q : Rat) := by have : ((-1 : Int) : Rat) = -1 := rfl; grind
      have := Rat.intCast_lt_intCast.mp this; omega
    have ⟨cl, cu⟩ := c.1 ((b 0).2.2.1.mpr hq)
    refine ⟨(mul_le_iff P).mp ?_, (mul_lt_iff P).mp ?_⟩
    · have := (mul_le_iff P).mpr cl; rw [hw] at this; rw [e]; exact Rat.le_trans this l
    · have h1 := (b (r + 1)).1
      rw [Rat.intCast_add] at h1
      have h2 : ¬ (r + 1) * ((10 ^ k : Nat) : Int) ≤ q := fun hh => by have := h1.mpr hh; grind
      have h3 : ((q + 1 : Int) : Rat) ≤ (((r + 1) * ((10 ^ k : Nat) : Int) : Int) : Rat) := Rat.intCast_le_intCast.mpr (by omega)
      rw [Rat.intCast_mul, Rat.intCast_add, Rat.intCast_add, cast_ten] at h3
      rw [e]; grind
  · intro hz
    have hy : y ≤ 0 := by
      rw [← e]; have := (mul_le_iff (a := z) (b := 0) P).mpr hz; rwa [Rat.zero_mul] at this
    have ⟨l, u⟩ := h.2 hy
    have hq : q ≤ 0 := by
      have : (q : Rat) < ((1 : Int) : Rat) := by have : ((1 : Int) : Rat) = 1 := rfl; grind
      have := Rat.intCast_lt_intCast.mp this; omega
    have ⟨cl, cu⟩ := c.2 ((b 0).2.2.2.mpr hq)
    refine ⟨(mul_lt_iff P).mp ?_, (mul_le_iff P).mp ?_⟩
    · have h1 := (b (r - 1)).2.1
      rw [Rat.intCast_sub] at h1
      have h2 : ¬ q ≤ (r - 1) * ((10 ^ k : Nat) : Int) := fun hh => by have := h1.mpr hh; grind
      have h3 : (((r - 1) * ((10 ^ k : Nat) : Int) : Int) : Rat) ≤ ((q - 1 : Int) : Rat) := Rat.intCast_le_intCast.mpr (by omega)
      rw [Rat.intCast_mul, Rat.intCast_sub, Rat.intCast_sub, cast_ten] at h3
      rw [e]; grind
    · have := (mul_le_iff P).mpr cu; rw [hw] at this; rw [e]; exact Rat.le_trans u this

/-- `|a| / b` to the nearest, ties up, with the sign of `a`. -/
def nearest (a : Int) (b : Nat) : Int :=
  if a < 0 then -(((2 * a.natAbs + b) / (2 * b) : Nat) : Int) else ((2 * a.natAbs + b) / (2 * b) : Nat)

theorem rounded_fraction {a : Int} {b : Nat} (hb : 0 < b) {y : Rat} (hy : y * (b : Int) = a) : Rounded y (nearest a b) := by
  have s := at_fraction hb hy 0
  have h := half_fraction hb hy (nearest a b)
  have d := Nat.div_add_mod (2 * a.natAbs + b) (2 * b)
  have m := Nat.mod_lt (2 * a.natAbs + b) (show 0 < 2 * b by omega)
  unfold nearest at *
  generalize (2 * a.natAbs + b) / (2 * b) = q at *
  generalize (2 * a.natAbs + b) % (2 * b) = r at *
  have e : 2 * b * q = 2 * (q * b) := by rw [Nat.mul_assoc, Nat.mul_comm b q]
  have z : ((q * b : Nat) : Int) = (q : Int) * b := Int.natCast_mul q b
  have n : -(q : Int) * (b : Int) = -((q * b : Nat) : Int) := by rw [Int.neg_mul, z]
  constructor
  · intro hy0
    have ha := s.2.2.1.mp hy0
    rw [ite_eq_right (by omega)] at h ⊢
    rw [← z] at h
    refine ⟨h.1.mpr (by omega), ?_⟩
    have k := (half_fraction hb hy ((q : Int) + 1)).1
    rw [Rat.intCast_add, Int.add_mul, ← z] at k
    have : ¬ (((q : Int) : Rat) + 1 / 2 ≤ y) := fun hh => by
      have := k.mp (by have : ((1 : Int) : Rat) = 1 := rfl; grind)
      omega
    exact Rat.not_le.mp this
  · intro hy0
    have ha := s.2.2.2.mp hy0
    by_cases hz : a < 0
    · rw [ite_eq_left hz] at h ⊢
      rw [n] at h
      refine ⟨?_, h.2.mpr (by omega)⟩
      have k := (half_fraction hb hy (-(q : Int) - 1)).2
      rw [Rat.intCast_sub, Int.sub_mul, n] at k
      have : ¬ (y ≤ ((-(q : Int) : Int) : Rat) - 1 / 2) := fun hh => by
        have := k.mp (by have : ((1 : Int) : Rat) = 1 := rfl; grind)
        omega
      exact Rat.not_le.mp this
    · have a0 : a = 0 := by omega
      subst a0
      have hq : q = 0 := by
        rcases Nat.eq_zero_or_pos q with h0 | h0
        · exact h0
        · have := Nat.le_mul_of_pos_left b h0; simp at d; omega
      subst hq
      have y0 : y = 0 := Rat.le_antisymm hy0 (s.2.2.1.mpr (by omega))
      subst y0; simp; constructor <;> decide +kernel

/-- Rounding a number already cut further to the right gives the same as rounding the exact number: a quotient kept
with more decimals than the field loses nothing. -/
theorem Rounded.after_cut {y z : Rat} {q r : Int} {k : Nat} (h : Cut y q) (e : z * 10 ^ (k + 1) = y)
    (c : Rounded ((q : Rat) / 10 ^ (k + 1)) r) : Rounded z r := by
  have P := ten_pos (k + 1)
  have hw : ((q : Rat) / 10 ^ (k + 1)) * 10 ^ (k + 1) = q := by have := ten_ne (k + 1); grind
  generalize (q : Rat) / 10 ^ (k + 1) = w at c hw
  have hb : 0 < 10 ^ (k + 1) := Nat.pow_pos (by decide)
  have hw' : w * (((10 ^ (k + 1) : Nat) : Int) : Rat) = q := by rw [cast_ten]; exact hw
  have b := at_fraction hb hw' 0
  have f := half_fraction hb hw' r
  -- the unit is even, so half of it is a whole number
  have ev : ((10 ^ (k + 1) : Nat) : Int) = 2 * (5 * (10 ^ k : Nat) : Int) := by rw [Nat.pow_succ]; omega
  have two : ((2 : Int) : Rat) = 2 := rfl
  have one : ((1 : Int) : Rat) = 1 := rfl
  have H : 2 * (r * (10 ^ (k + 1) : Nat)) - (10 ^ (k + 1) : Nat) ≤ 2 * q → (r : Rat) * 10 ^ (k + 1) - 10 ^ (k + 1) / 2 ≤ q := by
    intro hh
    have := Rat.intCast_le_intCast.mpr hh
    simp only [Rat.intCast_mul, Rat.intCast_sub, cast_ten, two] at this
    grind
  have L : 2 * q ≤ 2 * (r * (10 ^ (k + 1) : Nat)) + (10 ^ (k + 1) : Nat) → (q : Rat) ≤ (r : Rat) * 10 ^ (k + 1) + 10 ^ (k + 1) / 2 := by
    intro hh
    have := Rat.intCast_le_intCast.mpr hh
    simp only [Rat.intCast_mul, Rat.intCast_add, cast_ten, two] at this
    grind
  constructor
  · intro hz
    have hy : 0 ≤ y := by rw [← e]; exact Rat.mul_nonneg hz (Rat.le_of_lt P)
    have ⟨l, u⟩ := h.1 hy
    have hq : 0 ≤ q := by
      have : ((-1 : Int) : Rat) < (q : Rat) := by have : ((-1 : Int) : Rat) = -1 := rfl; grind
      have := Rat.intCast_lt_intCast.mp this; omega
    have ⟨cl, cu⟩ := c.1 (b.2.2.1.mpr hq)
    have h1 := H (f.1.mp cl)
    have h2 : ¬ 2 * ((r + 1) * ((10 ^ (k + 1) : Nat) : Int)) - (10 ^ (k + 1) : Nat) ≤ 2 * q := fun hh => by
      have := (half_fraction hb hw' (r + 1)).1.mpr hh
      rw [Rat.intCast_add] at this; grind
    rw [Int.add_mul] at h2
    have h3 : 2 * (q + 1) ≤ 2 * (r * (10 ^ (k + 1) : Nat)) + (10 ^ (k + 1) : Nat) := by
      generalize r * ((10 ^ (k + 1) : Nat) : Int) = x at *; omega
    have h4 := Rat.intCast_le_intCast.mpr h3
    simp only [Rat.intCast_mul, Rat.intCast_add, cast_ten, two] at h4
    refine ⟨(mul_le_iff P).mp ?_, (mul_lt_iff P).mp ?_⟩ <;> rw [e] <;> grind
  · intro hz
    have hy : y ≤ 0 := by
      rw [← e]; have := (mul_le_iff (a := z) (b := 0) P).mpr hz; rwa [Rat.zero_mul] at this
    have ⟨l, u⟩ := h.2 hy
    have hq : q ≤ 0 := by
      have : (q : Rat) < ((1 : Int) : Rat) := by grind
      have := Rat.intCast_lt_intCast.mp this; omega
    have ⟨cl, cu⟩ := c.2 (b.2.2.2.mpr hq)
    have h1 := L (f.2.mp cu)
    have h2 : ¬ 2 * q ≤ 2 * ((r - 1) * ((10 ^ (k + 1) : Nat) : Int)) + (10 ^ (k + 1) : Nat) := fun hh => by
      have := (half_fraction hb hw' (r - 1)).2.mpr hh
      rw [Rat.intCast_sub] at this; grind
    rw [Int.sub_mul] at h2
    have h3 : 2 * (r * (10 ^ (k + 1) : Nat)) - (10 ^ (k + 1) : Nat) ≤ 2 * (q - 1) := by
      generalize r * ((10 ^ (k + 1) : Nat) : Int) = x at *; omega
    have h4 := Rat.intCast_le_intCast.mpr h3
    simp only [Rat.intCast_mul, Rat.intCast_sub, cast_ten, two] at h4
    refine ⟨(mul_lt_iff P).mp ?_, (mul_le_iff P).mp ?_⟩ <;> rw [e] <;> grind

end Spec
