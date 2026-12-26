import Cobol.Runtime
import Spec.Fractions

/-!
The calculations of the model (`Cobol/Numbers.lean`, `Cobol/Runtime.lean`, `Cobol/Text.lean`) give what `Spec/Decimal.lean`
says. Every theorem is about all numbers, of any size and any number of decimals, positive or negative.
-/

namespace Spec
open Core

theorem value_zero (s : Nat) : value 0 s = 0 := by
  show ((0 : Int) : Rat) / _ = 0
  rw [Rat.div_def]; exact Rat.zero_mul _

theorem value_whole (n : Int) : value n 0 = n := by
  unfold value; rw [Rat.pow_zero, Rat.div_def]; grind

theorem zero_div' (x : Rat) : 0 / x = 0 := by rw [Rat.div_def]; exact Rat.zero_mul _

/-! ## + - * and comparisons: exact -/

theorem add_exact (v w : Int) (s t : Nat) :
    ∃ n u, add (.num v s) (.num w t) = .ok (.num n u) ∧ value n u = value v s + value w t := by
  refine ⟨_, _, rfl, ?_⟩
  have a := value_up (n := v) (Nat.le_max_left s t)
  have b := value_up (n := w) (Nat.le_max_right s t)
  have := ten_ne (max s t)
  show ((_ + _ : Int) : Rat) / _ = _
  rw [Rat.intCast_add, ← a, ← b]; grind

theorem sub_exact (v w : Int) (s t : Nat) :
    ∃ n u, sub (.num v s) (.num w t) = .ok (.num n u) ∧ value n u = value v s - value w t := by
  refine ⟨_, _, rfl, ?_⟩
  have a := value_up (n := v) (Nat.le_max_left s t)
  have b := value_up (n := w) (Nat.le_max_right s t)
  have := ten_ne (max s t)
  show ((_ - _ : Int) : Rat) / _ = _
  rw [Rat.intCast_sub, ← a, ← b]; grind

theorem mul_value (v w : Int) (s t : Nat) : value (v * w) (s + t) = value v s * value w t := by
  unfold value
  have := ten_ne s; have := ten_ne t
  rw [Rat.intCast_mul, ten_add]; grind

theorem mul_exact (v w : Int) (s t : Nat) :
    ∃ n u, mul (.num v s) (.num w t) = .ok (.num n u) ∧ value n u = value v s * value w t :=
  ⟨_, _, rfl, mul_value v w s t⟩

theorem neg_exact (v : Int) (s : Nat) :
    ∃ n u, neg (.num v s) = .ok (.num n u) ∧ value n u = -value v s := by
  refine ⟨_, _, rfl, ?_⟩
  unfold value; rw [Rat.intCast_neg]; grind

/-- The six comparisons of COBOL, on the exact numbers. -/
def compares (op : CmpOp) (x y : Rat) : Prop := match op with
  | .eq => x = y | .ne => x ≠ y | .lt => x < y | .le => x ≤ y | .gt => y < x | .ge => y ≤ x

theorem cmp_exact (op : CmpOp) (v w : Int) (s t : Nat) :
    ∃ b, cmp op (.num v s) (.num w t) = .ok b ∧ (b = true ↔ compares op (value v s) (value w t)) := by
  refine ⟨_, rfl, ?_⟩
  have a := value_up (n := v) (Nat.le_max_left s t)
  have b := value_up (n := w) (Nat.le_max_right s t)
  have P := ten_pos (max s t)
  generalize v * 10 ^ (max s t - s) = x at *
  generalize w * 10 ^ (max s t - t) = y at *
  have le1 : value v s ≤ value w t ↔ x ≤ y := by rw [← mul_le_iff P, a, b, Rat.intCast_le_intCast]
  have le2 : value w t ≤ value v s ↔ y ≤ x := by rw [← mul_le_iff P, a, b, Rat.intCast_le_intCast]
  have eq : value v s = value w t ↔ x = y := by
    rw [Rat.le_antisymm_iff, le1, le2]; omega
  cases op <;> simp [CmpOp.holds, compares, lt_iff, le1, le2, eq]

/-! ## Fewer decimals: cut, ROUNDED, ROUNDED MODE -/

/-- A number stored without ROUNDED is cut at the decimals of the field. -/
theorem shift_cut (v : Int) (s t : Nat) : Cut (value v s * 10 ^ t) (shift v s t) := by
  unfold shift
  split
  · rw [value_up (by assumption)]; exact cut_whole _
  · have := cut_fraction (a := v) (b := 10 ^ (s - t)) (Nat.pow_pos (by decide)) (value_shift (n := v) (show t ≤ s by omega))
    simpa using this

theorem round_nearest {s t : Nat} (h : t < s) (v : Int) : round v s t = (nearest v (10 ^ (s - t)), t) := by
  unfold round nearest Numbers.near
  simp only [show ¬ s ≤ t by omega, ↓reduceIte]

/-- A number stored with ROUNDED: the nearest at the decimals of the field, away from zero for a half. -/
theorem round_rounded (v : Int) (s t : Nat) : Rounded (value v s * 10 ^ t) (shift (round v s t).1 (round v s t).2 t) := by
  by_cases h : s ≤ t
  · have : round v s t = (v, s) := by simp [round, h]
    rw [this]; simp only [shift, h, ↓reduceIte]
    rw [value_up h]; exact rounded_whole _
  · rw [round_nearest (by omega)]
    simp only [shift, Nat.le_refl, ↓reduceIte, Nat.sub_self, Int.pow_zero, Int.mul_one]
    exact rounded_fraction (Nat.pow_pos (by decide)) (value_shift (show t ≤ s by omega))

/-- What each word of ROUNDED MODE means. -/
def mode : String → Rat → Int → Prop
  | "even" => NearEven
  | "near-zero" => NearZero
  | "away" => Away
  | "up" => Greater
  | "down" => Lesser
  | _ => fun _ _ => False

/-- The modes, said with whole numbers, for the fraction `v / b`. -/
theorem mode_of {v : Int} {b : Nat} (hb : 0 < b) {y : Rat} (hy : y * (b : Int) = v) (Q : Int) :
    ((2 * (Q * b) - b ≤ 2 * v ∧ 2 * v ≤ 2 * (Q * b) + b ∧ (2 * v = 2 * (Q * b) - b ∨ 2 * v = 2 * (Q * b) + b → Q % 2 = 0)) → NearEven y Q) ∧
    ((0 ≤ v → 2 * (Q * b) - b < 2 * v ∧ 2 * v ≤ 2 * (Q * b) + b) ∧ (v ≤ 0 → 2 * (Q * b) - b ≤ 2 * v ∧ 2 * v < 2 * (Q * b) + b) → NearZero y Q) ∧
    ((0 ≤ v → Q * b - b < v ∧ v ≤ Q * b) ∧ (v ≤ 0 → Q * b ≤ v ∧ v < Q * b + b) → Away y Q) ∧
    ((Q * b - b < v ∧ v ≤ Q * b) → Greater y Q) ∧ ((Q * b ≤ v ∧ v < Q * b + b) → Lesser y Q) := by
  have ⟨a1, a2, a3, a4⟩ := at_fraction hb hy Q
  have ⟨h1, h2⟩ := half_fraction hb hy Q
  have p1 := (at_fraction hb hy (Q + 1)).1
  have p2 := (at_fraction hb hy (Q - 1)).2.1
  have q1 := (half_fraction hb hy (Q + 1)).1
  have q2 := (half_fraction hb hy (Q - 1)).2
  have one : ((1 : Int) : Rat) = 1 := rfl
  rw [Rat.intCast_add, one, Int.add_mul, Int.one_mul] at p1 q1
  rw [Rat.intCast_sub, one, Int.sub_mul, Int.one_mul] at p2 q2
  have q1' : (Q : Rat) + 1 / 2 ≤ y ↔ 2 * (Q * b) + b ≤ 2 * v := by
    rw [show (Q : Rat) + 1 / 2 = Q + 1 - 1 / 2 by grind, q1]; omega
  have q2' : y ≤ (Q : Rat) - 1 / 2 ↔ 2 * v ≤ 2 * (Q * b) - b := by
    rw [show (Q : Rat) - 1 / 2 = Q - 1 + 1 / 2 by grind, q2]; omega
  generalize Q * (b : Int) = X at *
  refine ⟨fun ⟨x, z, w⟩ => ⟨h1.mpr x, h2.mpr z, fun h => w ?_⟩, fun ⟨x, z⟩ => ⟨fun h => ?_, fun h => ?_⟩, fun ⟨x, z⟩ => ⟨fun h => ?_, fun h => ?_⟩,
    fun ⟨x, z⟩ => ⟨?_, a2.mpr z⟩, fun ⟨x, z⟩ => ⟨a1.mpr x, ?_⟩⟩
  · rcases h with h | h
    · left; have := q2'.mp (by rw [h]; exact Rat.le_refl); omega
    · right; have := q1'.mp (by rw [h]; exact Rat.le_refl); omega
  · have := x (a3.mp h)
    exact ⟨Rat.not_le.mp fun hh => by have := q2'.mp hh; omega, h2.mpr this.2⟩
  · have := z (a4.mp h)
    exact ⟨h1.mpr this.1, Rat.not_le.mp fun hh => by have := q1'.mp hh; omega⟩
  · have := x (a3.mp h)
    exact ⟨Rat.not_le.mp fun hh => by have := p2.mp hh; omega, a2.mpr this.2⟩
  · have := z (a4.mp h)
    exact ⟨a1.mpr this.1, Rat.not_le.mp fun hh => by have := p1.mp hh; omega⟩
  · exact Rat.not_le.mp fun hh => by have := p2.mp hh; omega
  · exact Rat.not_le.mp fun hh => by have := p1.mp hh; omega

/-- Nothing to do when the number has no more decimals than the field. -/
theorem roundTo_exact {s d : Nat} (h : s ≤ d) (v : Int) (m : Bytes) : roundTo v s d m = .ok (.num v s) := by
  simp [roundTo, h]

theorem roundTo_mode {s d : Nat} (h : d < s) (v : Int) {m : String} (hm : m ∈ ["even", "near-zero", "away", "up", "down"]) :
    ∃ q, roundTo v s d (bytes m) = .ok (.num q d) ∧ mode m (value v s * 10 ^ d) q := by
  have hb : 0 < 10 ^ (s - d) := Nat.pow_pos (by decide)
  have hy := value_shift (n := v) (show d ≤ s by omega)
  have ⟨e, l⟩ := signed_quotient v hb
  have M := mode_of hb hy
  unfold roundTo
  simp only [show ¬ s ≤ d by omega, ↓reduceIte]
  generalize value v s * 10 ^ d = y at *
  generalize 10 ^ (s - d) = b at *
  generalize v.natAbs / b = q at *
  generalize v.natAbs % b = r at *
  rw [Nat.mul_comm] at e
  have z : ((q * b : Nat) : Int) = (q : Int) * b := Int.natCast_mul q b
  -- the result is `q` or `q + 1`, with the sign of `v`
  have two : ∀ more : Bool, ∃ Q : Int, (if v < 0 then -((if more then q + 1 else q : Nat) : Int) else ((if more then q + 1 else q : Nat) : Int)) = Q ∧
      Q * b = (if v < 0 then -1 else 1) * ((q * b : Nat) + if more then (b : Int) else 0) ∧
      Q % 2 = (if more then (q + 1 : Nat) else q : Nat) % 2 := by
    intro more
    refine ⟨_, rfl, ?_, ?_⟩
    · cases more <;> by_cases hv : v < 0 <;> simp [hv, Int.neg_mul, Int.add_mul, Int.neg_add]
    · cases more <;> by_cases hv : v < 0 <;> simp [hv] <;> omega
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hm
  rcases hm with rfl | rfl | rfl | rfl | rfl
  · rw [ite_eq_left (show bytes "even" = bytes "even" from rfl)]
    have ⟨Q, h1, h2, h3⟩ := two (2 * r > b || 2 * r == b && q % 2 == 1)
    refine ⟨Q, by rw [← h1], (M Q).1 ?_⟩
    generalize Q * (b : Int) = X at *
    by_cases h5 : 2 * r > b <;> by_cases h6 : 2 * r = b <;> by_cases h7 : q % 2 = 1 <;> by_cases hv : v < 0 <;>
      simp [h5, h6, h7, hv] at h2 h3 <;> omega
  · rw [ite_eq_right (show bytes "near-zero" ≠ bytes "even" by decide), ite_eq_left rfl]
    have ⟨Q, h1, h2, _⟩ := two (2 * r > b)
    refine ⟨Q, by rw [← h1], (M Q).2.1 ?_⟩
    generalize Q * (b : Int) = X at *
    by_cases h5 : 2 * r > b <;> by_cases hv : v < 0 <;> simp [h5, hv] at h2 <;> omega
  · rw [ite_eq_right (show bytes "away" ≠ bytes "even" by decide), ite_eq_right (show bytes "away" ≠ bytes "near-zero" by decide), ite_eq_left rfl]
    have ⟨Q, h1, h2, _⟩ := two (r > 0)
    refine ⟨Q, by rw [← h1], (M Q).2.2.1 ?_⟩
    generalize Q * (b : Int) = X at *
    by_cases h5 : r > 0 <;> by_cases hv : v < 0 <;> simp [h5, hv] at h2 <;> omega
  · rw [ite_eq_right (show bytes "up" ≠ bytes "even" by decide), ite_eq_right (show bytes "up" ≠ bytes "near-zero" by decide),
      ite_eq_right (show bytes "up" ≠ bytes "away" by decide), ite_eq_left rfl]
    have ⟨Q, h1, h2, _⟩ := two (r > 0 && v > 0)
    refine ⟨Q, by rw [← h1], (M Q).2.2.2.1 ?_⟩
    generalize Q * (b : Int) = X at *
    by_cases h5 : r > 0 <;> by_cases hv : v < 0 <;> by_cases hv' : v > 0 <;> simp [h5, hv, hv'] at h2 <;> omega
  · rw [ite_eq_right (show bytes "down" ≠ bytes "even" by decide), ite_eq_right (show bytes "down" ≠ bytes "near-zero" by decide),
      ite_eq_right (show bytes "down" ≠ bytes "away" by decide), ite_eq_right (show bytes "down" ≠ bytes "up" by decide), ite_eq_left rfl]
    have ⟨Q, h1, h2, _⟩ := two (r > 0 && v < 0)
    refine ⟨Q, by rw [← h1], (M Q).2.2.2.2 ?_⟩
    generalize Q * (b : Int) = X at *
    by_cases h5 : r > 0 <;> by_cases hv : v < 0 <;> simp [h5, hv] at h2 <;> omega

/-! ## Division -/

theorem quotient_scaled {n m : Int} {s t u : Nat} (hm : m ≠ 0) (h : s ≤ u + t) :
    Cut (value n s / value m t * 10 ^ u) ((n * 10 ^ (u + t - s)).tdiv m) := by
  apply cut_quotient hm
  have a := value_up (n := n) h
  have : (m : Rat) ≠ 0 := by
    intro hh; exact hm (Rat.intCast_inj.mp (hh.trans (rfl : (0 : Rat) = ((0 : Int) : Rat))))
  have := ten_ne s; have := ten_ne t; have := ten_ne u
  rw [← a, ten_add]
  unfold value; grind

/-- A quotient is cut toward zero after at least 38 decimals; a division by zero is ON SIZE ERROR. -/
theorem div_cut (n m : Int) (s t : Nat) :
    if m = 0 then div (.num n s) (.num m t) = .error .size
    else ∃ q u, div (.num n s) (.num m t) = .ok (.num q u) ∧ Cut (value n s / value m t * 10 ^ u) q ∧ (n ≠ 0 → 38 ≤ u) := by
  split
  · subst_vars; exact Numbers.div_zero n s t
  · rename_i hm
    by_cases hn : n = 0
    · subst hn
      refine ⟨0, 0, by simp [div, hm], ?_, by simp⟩
      have : value 0 s / value m t * 10 ^ 0 = ((0 : Int) : Rat) := by
        rw [value_zero, zero_div', Rat.zero_mul]; rfl
      rw [this]; exact cut_whole 0
    · refine ⟨(n * 10 ^ (38 + (s - t) + t - s)).tdiv m, 38 + (s - t),
        by simp only [div, hm, hn, ↓reduceIte, Numbers.quotientDecimals], ?_, fun _ => ?_⟩
      · exact quotient_scaled hm (by omega)
      · omega

/-- IBM: a quotient kept with `d` decimals. -/
theorem quotient_cut (n m : Int) (s t d : Nat) :
    if m = 0 then quotient (.num n s) (.num m t) d = .error .size
    else ∃ q, quotient (.num n s) (.num m t) d = .ok (.num q d) ∧ Cut (value n s / value m t * 10 ^ d) q := by
  split
  · subst_vars; simp [quotient]
  · rename_i hm
    refine ⟨(n * 10 ^ (d + t)).tdiv (m * 10 ^ s), by simp only [quotient, hm, ↓reduceIte], ?_⟩
    have h10 : (10 : Int) ^ s ≠ 0 := by have : (0 : Int) < 10 ^ s := Int.pow_pos (by decide); omega
    apply cut_quotient (Int.mul_ne_zero hm h10)
    have : (m : Rat) ≠ 0 := by
      intro hh; exact hm (Rat.intCast_inj.mp (hh.trans (rfl : (0 : Rat) = ((0 : Int) : Rat))))
    have := ten_ne s; have := ten_ne t; have := ten_ne d
    simp only [Rat.intCast_mul, Rat.intCast_pow]
    show value n s / value m t * 10 ^ d * ((m : Rat) * (10 : Rat) ^ s) = (n : Rat) * (10 : Rat) ^ (d + t)
    rw [ten_add]; unfold value; grind

/-- COMPUTE X ROUNDED = A / B: the quotient is first cut after 38 decimals, then rounded at the `t` decimals of X. The
result is the exact fraction rounded once. -/
theorem div_then_round {n m : Int} {s t' t : Nat} (hm : m ≠ 0) (ht : t < 38) :
    ∃ q u, div (.num n s) (.num m t') = .ok (.num q u) ∧
      Rounded (value n s / value m t' * 10 ^ t) (shift (round q u t).1 (round q u t).2 t) := by
  have d := div_cut n m s t'
  simp only [hm, ↓reduceIte] at d
  obtain ⟨q, u, e, c, k⟩ := d
  refine ⟨q, u, e, ?_⟩
  by_cases hn : n = 0
  · subst hn
    have hq : div (.num 0 s) (.num m t') = .ok (.num 0 0) := by simp [div, hm]
    rw [hq] at e
    simp only [Except.ok.injEq, V.num.injEq] at e
    obtain ⟨rfl, rfl⟩ := e
    have : value 0 s / value m t' * 10 ^ t = value 0 0 * 10 ^ t := by
      rw [value_zero, value_zero, zero_div']
    rw [this]; exact round_rounded 0 0 t
  · have hu := k hn
    have r := round_rounded q u t
    have hk : u = t + ((u - t - 1) + 1) := by omega
    apply Rounded.after_cut (k := u - t - 1) c
    · have e10 : (10 : Rat) ^ u = 10 ^ t * 10 ^ (u - t - 1 + 1) := by rw [← ten_add, ← hk]
      rw [e10]; grind
    · have e10 : (10 : Rat) ^ u = 10 ^ t * 10 ^ (u - t - 1 + 1) := by rw [← ten_add, ← hk]
      have : value q u * 10 ^ t = (q : Rat) / 10 ^ (u - t - 1 + 1) := by
        unfold value; rw [e10]
        have := ten_ne t; have := ten_ne (u - t - 1 + 1); grind
      rwa [this] at r

/-- COMPUTE X = A / B without ROUNDED: the exact fraction, cut once at the decimals of X. -/
theorem div_then_cut {n m : Int} {s t' t : Nat} (hm : m ≠ 0) (ht : t ≤ 38) :
    ∃ q u, div (.num n s) (.num m t') = .ok (.num q u) ∧ Cut (value n s / value m t' * 10 ^ t) (shift q u t) := by
  have d := div_cut n m s t'
  simp only [hm, ↓reduceIte] at d
  obtain ⟨q, u, e, c, k⟩ := d
  refine ⟨q, u, e, ?_⟩
  by_cases hn : n = 0
  · subst hn
    have hq : div (.num 0 s) (.num m t') = .ok (.num 0 0) := by simp [div, hm]
    rw [hq] at e
    simp only [Except.ok.injEq, V.num.injEq] at e
    obtain ⟨rfl, rfl⟩ := e
    have : value 0 s / value m t' * 10 ^ t = value 0 0 * 10 ^ t := by rw [value_zero, value_zero, zero_div']
    rw [this]; exact shift_cut 0 0 t
  · have hu := k hn
    have e10 : (10 : Rat) ^ u = 10 ^ t * 10 ^ (u - t) := by rw [← ten_add]; congr 1; omega
    have a := Cut.again (z := value n s / value m t' * 10 ^ t) (k := u - t) c (by rw [e10]; grind)
    unfold shift
    split
    · have : u = t := by omega
      subst this; simpa using c
    · simpa using a

/-- REMAINDER: `a - q * b`, exactly, where `q` is the quotient cut at the decimals of its field. -/
theorem remainder_exact {n m : Int} {s t d : Nat} (hm : m ≠ 0) (hd : d ≤ 38) :
    ∃ q r u, remainder (.num n s) (.num m t) d = .ok (.num r u) ∧ Cut (value n s / value m t * 10 ^ d) q ∧
      value r u = value n s - value q d * value m t := by
  have ⟨q, u, e, c⟩ := div_then_cut (n := n) (s := s) (t' := t) hm hd
  have x := div_cut n m s t
  simp only [hm, ↓reduceIte] at x
  obtain ⟨q', u', e', _, k⟩ := x
  rw [e] at e'
  simp only [Except.ok.injEq, V.num.injEq] at e'
  obtain ⟨rfl, rfl⟩ := e'
  refine ⟨shift q u d, ?_⟩
  -- the quotient that `remainder` uses is worth the same
  have key : ∃ q' u', (if u > d then (q.tdiv (10 ^ (u - d)), d) else (q, u)) = (q', u') ∧ value q' u' = value (shift q u d) d := by
    by_cases h : u > d
    · exact ⟨q.tdiv (10 ^ (u - d)), d, by rw [ite_eq_left h], by simp [shift, show ¬ u ≤ d by omega]⟩
    · refine ⟨q, u, by rw [ite_eq_right h], ?_⟩
      have a := value_up (n := q) (show u ≤ d by omega)
      have := ten_ne d
      simp only [shift, show u ≤ d by omega, ↓reduceIte]
      unfold value at *; rw [← a]; grind
  obtain ⟨q', u', h1, h2⟩ := key
  refine ⟨_, _, by simp only [remainder, e, bind, Except.bind, h1]; rfl, c, ?_⟩
  rw [← h2]
  have a := value_up (n := n) (Nat.le_max_left s (u' + t))
  have b := value_up (n := q' * m) (Nat.le_max_right s (u' + t))
  rw [mul_value, show max s (u' + t) - (u' + t) = max s (u' + t) - u' - t by omega] at b
  have := ten_ne (max s (u' + t))
  show ((_ - _ : Int) : Rat) / _ = _
  rw [Rat.intCast_sub, ← a, ← b]; grind

/-! ## Powers -/

theorem tidy_value (v : Int) (s : Nat) : value (Numbers.tidy v s).1 (Numbers.tidy v s).2 = value v s := by
  induction s generalizing v with
  | zero => rfl
  | succ s ih =>
    unfold Numbers.tidy
    split
    · rw [ih]
      have h : v = v / 10 * 10 := by omega
      have h' : (v : Rat) = ((v / 10 : Int) : Rat) * 10 := by
        have := congrArg (fun x : Int => (x : Rat)) h
        simpa [Rat.intCast_mul] using this
      unfold value
      have := ten_ne s
      rw [h', Rat.pow_succ]; grind
    · rfl

theorem pow_value (n : Int) (s e : Nat) : value (n ^ e) (s * e) = value n s ^ e := by
  induction e with
  | zero => simp [value]; decide +kernel
  | succ e ih => rw [Rat.pow_succ, ← ih, ← mul_value, Int.pow_succ, Nat.mul_succ]

/-- `a ** b`: the exact power. A zero stays zero whatever the exponent; the rest has a whole exponent, or stops. -/
theorem pow_exact {n e r : Int} {s t u : Nat} (h : pow (.num n s) (.num e t) = .ok (.num r u)) :
    (n = 0 ∧ e ≠ 0 ∧ value r u = 0) ∨ ∃ k : Nat, value e t = (k : Int) ∧ value r u = value n s ^ k := by
  unfold pow at h
  dsimp only at h
  split at h
  · left
    simp only [Except.ok.injEq, V.num.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    exact ⟨by omega, by omega, value_zero 0⟩
  · right
    have he := tidy_value e t
    split at h
    · rename_i k hk
      rw [hk] at he
      have hv : value e t = ((k : Int) : Rat) := by rw [← he]; exact value_whole _
      refine ⟨k, hv, ?_⟩
      split at h
      · simp [bad] at h
      · split at h
        · split at h
          · simp [bad] at h
          · rename_i k0 _
            simp only [Except.ok.injEq, V.num.injEq] at h
            obtain ⟨rfl, rfl⟩ := h
            subst k0; rw [Rat.pow_zero, value_whole]; rfl
        · simp only [Except.ok.injEq, V.num.injEq] at h
          obtain ⟨rfl, rfl⟩ := h
          rw [pow_value, tidy_value]
    · simp [bad] at h

theorem tidy_zeros (e k : Nat) : Numbers.tidy ((e * 10 ^ k : Nat) : Int) k = ((e : Int), 0) := by
  induction k with
  | zero => simp [Numbers.tidy]
  | succ k ih =>
    have h : ((e * 10 ^ (k + 1) : Nat) : Int) = ((e * 10 ^ k : Nat) : Int) * 10 := by rw [Nat.pow_succ, ← Nat.mul_assoc]; simp
    unfold Numbers.tidy
    rw [h, ite_eq_left (by omega), Int.mul_ediv_cancel _ (by decide), ih]

/-- The model calculates every power of a number that is not zero, for a whole exponent up to 9999. -/
theorem pow_succeeds {n : Int} (hn : n ≠ 0) (s : Nat) {e : Nat} (he : e ≤ 9999) (k : Nat) :
    ∃ r u, pow (.num n s) (.num ((e * 10 ^ k : Nat) : Int) k) = .ok (.num r u) := by
  unfold pow
  simp only [hn, false_and, ↓reduceIte, tidy_zeros]
  split
  · rename_i e' h
    have : e' = e := by have := congrArg Prod.fst h; simp at this; omega
    subst this
    rw [ite_eq_right (show ¬ e' > Numbers.maxExponent by show ¬ e' > 9999; omega)]
    split <;> exact ⟨_, _, rfl⟩
  · rename_i h; exact absurd rfl (h e)

/-! ## What a field keeps of a calculated number -/

/-- The digits that a field of `d` digits can hold, with the sign. -/
def lowDigits (d : Nat) (n : Int) : Int := n.tmod (10 ^ d)

theorem scaled_fraction (n : Int) (s d : Nat) : value n s * 10 ^ d * ((10 ^ s : Nat) : Int) = ((n * 10 ^ d : Int) : Rat) := by
  rw [cast_ten, Rat.intCast_mul, Rat.intCast_pow]
  have := ten_ne s
  show _ = (n : Rat) * (10 : Rat) ^ d
  unfold value; grind

theorem signed_low (n : Int) (q i : Nat) (Q : Int) (h : Q = if n < 0 then -(q : Int) else q) :
    Text.signed (n < 0) (q % 10 ^ i) = lowDigits i Q := by
  subst h
  unfold Text.signed lowDigits
  by_cases hn : n < 0
  · simp only [hn, decide_true, ↓reduceIte, Int.neg_tmod]
    rw [Int.natCast_emod]; rw [Int.tmod_eq_emod_of_nonneg (by omega)]; simp
  · simp only [hn, decide_false, ↓reduceIte]
    rw [Int.natCast_emod]; rw [Int.tmod_eq_emod_of_nonneg (by omega)]; simp

theorem natAbs_scaled (n : Int) (d : Nat) : (n * 10 ^ d).natAbs = n.natAbs * 10 ^ d := by
  rw [Int.natAbs_mul, Int.natAbs_pow]; rfl

theorem scaled_neg (n : Int) (d : Nat) : n * 10 ^ d < 0 ↔ n < 0 := by
  have : (0 : Int) < 10 ^ d := Int.pow_pos (by decide)
  constructor
  · intro h; exact Int.not_le.mp fun hh => by have := Int.mul_nonneg hh (Int.le_of_lt this); omega
  · intro h; exact Int.mul_neg_of_neg_of_pos h this

/-- An edited field without ROUNDED: cut at its decimals, then its low-order digits. -/
theorem asPicture_cut (n : Int) (s i d : Nat) :
    ∃ q, Cut (value n s * 10 ^ d) q ∧ asPicture n s i d = .num (lowDigits i q) d := by
  refine ⟨_, cut_fraction (Nat.pow_pos (by decide)) (scaled_fraction n s d), ?_⟩
  unfold asPicture
  rw [signed_low n _ i _ ?_]
  have a := natAbs_scaled n d
  have b := scaled_neg n d
  rw [← a]
  generalize n * 10 ^ d = x at *
  by_cases hn : n < 0
  · have : x = -(x.natAbs : Int) := by have := b.mpr hn; omega
    rw [ite_eq_left hn]; conv => lhs; rw [this]
    rw [Int.neg_tdiv]; rfl
  · have : x = (x.natAbs : Int) := by have := fun h => hn (b.mp h); omega
    rw [ite_eq_right hn]; conv => lhs; rw [this]
    rfl

/-- The same with ROUNDED. -/
theorem asPictureRounded_rounded (n : Int) (s i d : Nat) :
    ∃ q, Rounded (value n s * 10 ^ d) q ∧ asPictureRounded n s i d = .num (lowDigits i q) d := by
  refine ⟨_, rounded_fraction (Nat.pow_pos (by decide)) (scaled_fraction n s d), ?_⟩
  unfold asPictureRounded nearest
  rw [signed_low n _ i _ ?_]
  simp only [natAbs_scaled, scaled_neg, Nat.mul_assoc]

/-- IBM: an intermediate result, cut at `d` decimals; it stops when more than `i` digits are left before the point. -/
theorem cut_cut (n : Int) (s i d : Nat) :
    ∃ q, Cut (value n s * 10 ^ d) q ∧
      cut (.num n s) i d = if q.natAbs < 10 ^ (i + d) then .ok (.num q d) else bad "intermediate result too large" := by
  refine ⟨shift n s d, shift_cut n s d, ?_⟩
  unfold cut
  by_cases h : (shift n s d).natAbs < 10 ^ (i + d)
  · simp [h, show ¬ 10 ^ (i + d) ≤ (shift n s d).natAbs by omega]
  · simp [h, show 10 ^ (i + d) ≤ (shift n s d).natAbs by omega]

end Spec
