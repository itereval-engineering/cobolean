/-!
What COBOL numbers mean, written without the model of the runtime.

This file imports nothing: it does not know `Core`. It says, with exact fractions, what a decimal number is worth and
what "cut", "rounded" and the other modes of ROUNDED mean. `Spec/Arithmetic.lean` and `Spec/Fields.lean` then prove
that the model of the runtime (`Cobol/`) does that. An error in a primitive of the model, which the two sides of the
equivalence theorem share, makes these proofs fail.

Read this file: it is short on purpose, and nothing checks it but you.
-/

namespace Spec

/-- The number `n / 10^s`: `n` without its decimal point, `s` decimals. -/
def value (n : Int) (s : Nat) : Rat := (n : Rat) / (10 : Rat) ^ s

/-! Each definition below says when the whole number `q` is an acceptable result for the exact number `y`.
To keep `t` decimals of `x`, take `y = x * 10^t`: the result is then worth `value q t`. -/

/-- Cut toward zero: the decimals that are not kept are dropped. -/
def Cut (y : Rat) (q : Int) : Prop :=
  (0 ≤ y → (q : Rat) ≤ y ∧ y < q + 1) ∧ (y ≤ 0 → (q : Rat) - 1 < y ∧ y ≤ q)

/-- ROUNDED (NEAREST-AWAY-FROM-ZERO): the nearest, and away from zero when two are as near. -/
def Rounded (y : Rat) (q : Int) : Prop :=
  (0 ≤ y → (q : Rat) - 1 / 2 ≤ y ∧ y < q + 1 / 2) ∧ (y ≤ 0 → (q : Rat) - 1 / 2 < y ∧ y ≤ q + 1 / 2)

/-- NEAREST-TOWARD-ZERO: the nearest, and toward zero when two are as near. -/
def NearZero (y : Rat) (q : Int) : Prop :=
  (0 ≤ y → (q : Rat) - 1 / 2 < y ∧ y ≤ q + 1 / 2) ∧ (y ≤ 0 → (q : Rat) - 1 / 2 ≤ y ∧ y < q + 1 / 2)

/-- NEAREST-EVEN: the nearest, and the even one when two are as near. -/
def NearEven (y : Rat) (q : Int) : Prop :=
  (q : Rat) - 1 / 2 ≤ y ∧ y ≤ q + 1 / 2 ∧ (y = q - 1 / 2 ∨ y = q + 1 / 2 → q % 2 = 0)

/-- AWAY-FROM-ZERO: the next one away from zero, unless the number is whole. -/
def Away (y : Rat) (q : Int) : Prop :=
  (0 ≤ y → (q : Rat) - 1 < y ∧ y ≤ q) ∧ (y ≤ 0 → (q : Rat) ≤ y ∧ y < q + 1)

/-- TOWARD-GREATER -/
def Greater (y : Rat) (q : Int) : Prop := (q : Rat) - 1 < y ∧ y ≤ q

/-- TOWARD-LESSER -/
def Lesser (y : Rat) (q : Int) : Prop := (q : Rat) ≤ y ∧ y < q + 1

/-! Each of them leaves a single possible result: a model that satisfies them has no freedom left. -/

private theorem close {p q : Int} (h : (p : Rat) < q + 1) (h' : (q : Rat) < p + 1) : p = q := by
  have a : ((p : Int) : Rat) < ((q + 1 : Int) : Rat) := by simpa using h
  have b : ((q : Int) : Rat) < ((p + 1 : Int) : Rat) := by simpa using h'
  rw [Rat.intCast_lt_intCast] at a b
  omega

theorem Cut.unique {y : Rat} {p q : Int} (hp : Cut y p) (hq : Cut y q) : p = q := by
  rcases Rat.le_total (a := 0) (b := y) with h | h
  · have := hp.1 h; have := hq.1 h; exact close (by grind) (by grind)
  · have := hp.2 h; have := hq.2 h; exact close (by grind) (by grind)

theorem Rounded.unique {y : Rat} {p q : Int} (hp : Rounded y p) (hq : Rounded y q) : p = q := by
  rcases Rat.le_total (a := 0) (b := y) with h | h
  · have := hp.1 h; have := hq.1 h; exact close (by grind) (by grind)
  · have := hp.2 h; have := hq.2 h; exact close (by grind) (by grind)

theorem NearZero.unique {y : Rat} {p q : Int} (hp : NearZero y p) (hq : NearZero y q) : p = q := by
  rcases Rat.le_total (a := 0) (b := y) with h | h
  · have := hp.1 h; have := hq.1 h; exact close (by grind) (by grind)
  · have := hp.2 h; have := hq.2 h; exact close (by grind) (by grind)

theorem Away.unique {y : Rat} {p q : Int} (hp : Away y p) (hq : Away y q) : p = q := by
  rcases Rat.le_total (a := 0) (b := y) with h | h
  · have := hp.1 h; have := hq.1 h; exact close (by grind) (by grind)
  · have := hp.2 h; have := hq.2 h; exact close (by grind) (by grind)

theorem Greater.unique {y : Rat} {p q : Int} (hp : Greater y p) (hq : Greater y q) : p = q := by
  unfold Greater at hp hq; exact close (by grind) (by grind)

theorem Lesser.unique {y : Rat} {p q : Int} (hp : Lesser y p) (hq : Lesser y q) : p = q := by
  unfold Lesser at hp hq; exact close (by grind) (by grind)

theorem NearEven.unique {y : Rat} {p q : Int} (hp : NearEven y p) (hq : NearEven y q) : p = q := by
  obtain ⟨a, b, e⟩ := hp
  obtain ⟨c, d, f⟩ := hq
  by_cases h : p = q
  · exact h
  · exfalso
    rcases Int.lt_or_gt_of_ne h with h | h
    · have h1 : ((p + 1 : Int) : Rat) ≤ (q : Rat) := Rat.intCast_le_intCast.mpr h
      rw [Rat.intCast_add] at h1
      have h2 : (q : Rat) = p + 1 := by grind
      have h3 : q = p + 1 := by
        have : (q : Rat) = ((p + 1 : Int) : Rat) := by rw [Rat.intCast_add]; exact h2
        exact Rat.intCast_inj.mp this
      have := e (.inr (by grind)); have := f (.inl (by grind)); omega
    · have h1 : ((q + 1 : Int) : Rat) ≤ (p : Rat) := Rat.intCast_le_intCast.mpr h
      rw [Rat.intCast_add] at h1
      have h2 : (p : Rat) = q + 1 := by grind
      have h3 : p = q + 1 := by
        have : (p : Rat) = ((q + 1 : Int) : Rat) := by rw [Rat.intCast_add]; exact h2
        exact Rat.intCast_inj.mp this
      have := e (.inl (by grind)); have := f (.inr (by grind)); omega

end Spec
