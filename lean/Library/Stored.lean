import Library.Correct

namespace Library
open Core

/-! ## The number that a statement stores -/

def modeName : Store → String
  | .move => "value" | .round => "rounded" | .check => "checked" | .checkround => "checked_rounded" | .raw => "raw"

/-- `_kept` once the number is at the decimals of the field. -/
def checks (fuel : Nat) (k : Format) (neg : Bool) (mode : String) (n : Int) : R Int := do
  let a ← (if (mode == "checked" || mode == "checked_rounded") then (do let t ← py_fits fuel k n; pure (!t)) else pure false : R Bool)
  if a then throw .size
  else
    let b ← (if neg then (do let b ← (if k.signed then (do let b ← (if (!(k.usage == "comp" || k.usage == "comp5" || k.usage == "compx" || k.usage == "index" || k.usage == "zcomp" || k.usage == "zcomp5")) then (do let t ← pow (10 : Int) k.digits; let r ← mod (absolute n) t; pure (decide (r = (0 : Int)))) else pure false : R Bool); pure b) else pure false : R Bool); pure b) else pure false : R Bool)
    if (b && ((decide (mode = "value")) || ((decide (mode = "rounded")) && (decide (n ≠ 0))))) then throw .cobol
    else
      let c ← (if ((k.usage == "comp" || k.usage == "compx")) then (do let c ← (if (decide (mode = "value")) then (do let t ← pow (2 : Int) (64 : Int); pure (decide ((absolute n) ≥ t))) else pure false : R Bool); pure c) else pure false : R Bool)
      if c then throw .cobol else pure n

theorem kept_steps (f : Nat) (k : Format) (n s : Int) (mode : String) :
    py_kept f k n s mode = (do
      let z ← (if (mode == "rounded" || mode == "checked_rounded") then py_round f n s k.scale else pure (n, s) : R (Int × Int))
      let w ← (if (decide (z.2 ≤ k.scale)) then (do let t ← pow (10 : Int) (k.scale - z.2); pure (z.1 * t)) else (do let t ← pow (10 : Int) (z.2 - k.scale); let q ← py_tdiv f z.1 t; pure q) : R Int)
      checks f k (decide (n < 0)) mode w) := by
  unfold py_kept checks
  split
  · rfl
  · rfl

theorem shift_eq (f : Nat) (n : Int) (s sc : Nat) :
    (if (decide ((s : Int) ≤ sc)) then (do let t ← pow (10 : Int) (sc - s); pure (n * t)) else (do let t ← pow (10 : Int) (s - sc); let q ← py_tdiv f n t; pure q) : R Int)
      = .ok (shift n s sc) := by
  unfold shift
  by_cases h : s ≤ sc
  · simp only [Int.ofNat_le, h, decide_true, ↓reduceIte]
    rw [pow_eq 10 (sc - s) (by omega)]; rfl
  · simp only [Int.ofNat_le, h, decide_false, Bool.false_eq_true, ↓reduceIte]
    rw [pow_eq 10 (s - sc) (by omega)]; steps
    rw [tdiv_eq _ _ (ten_ne _)]

theorem size_error (C : Prop) [Decidable C] (b : Bool) : ((if C then b else false) = true) = (C ∧ b = true) := by simp

theorem overflow (U M L : Prop) [Decidable U] [Decidable M] [Decidable L] :
    ((if U then (if M then decide L else false) else false) = true) = (U ∧ M ∧ L) := by
  by_cases U <;> by_cases M <;> simp [*]

theorem negative_zero (N U Z : Prop) [Decidable N] [Decidable U] [Decidable Z] (sg : Bool) :
    (if decide N = true then (if sg = true then (if decide U = true then .ok (decide Z) else .ok false) else .ok false)
      else .ok false : R Bool) = .ok (decide (N ∧ sg = true ∧ U ∧ Z)) := by
  by_cases N <;> by_cases U <;> cases sg <;> simp [*]

theorem lost (N G U Z M D W : Prop) [Decidable N] [Decidable G] [Decidable U] [Decidable Z] [Decidable M] [Decidable D] [Decidable W] :
    ((decide (N ∧ G ∧ U ∧ Z) && (decide M || decide D && decide W)) = true) = (N ∧ G ∧ U ∧ Z ∧ (M ∨ D ∧ W)) := by
  simp [and_assoc]

/-- The conditions of `checks`, written as in the model. -/
theorem checks_eq (f d sc : Nat) (sg : Bool) (u : Usage) {m : Store} (hm : m ≠ .raw) (n w : Int) :
    checks f (format d sc sg u) (decide (n < 0)) (modeName m) w =
      if (m = .check ∨ m = .checkround) ∧ !fits d sg u (Kind.num d sc sg u).size w then .error .size
      else if n < 0 ∧ sg ∧ (u ≠ .comp ∧ u ≠ .comp5 ∧ u ≠ .compx ∧ u ≠ .index ∧ u ≠ .zcomp ∧ u ≠ .zcomp5)
          ∧ w.natAbs % 10 ^ d = 0 ∧ (m = .move ∨ m = .round ∧ w ≠ 0) then .error .cobol
      else if (u = .comp ∨ u = .compx) ∧ m = .move ∧ 2 ^ 64 ≤ w.natAbs then .error .cobol
      else .ok w := by
  have two : pow (2 : Int) 64 = .ok (2 ^ 64) := pow_nat 2 64
  have low : mod (w.natAbs : Int) (10 ^ d) = .ok ((w.natAbs % 10 ^ d : Nat) : Int) := by
    rw [ten_cast]; exact mod_nat _ _ (ten_nat_ne d)
  have big : decide ((w.natAbs : Int) ≥ 2 ^ 64) = decide (2 ^ 64 ≤ w.natAbs) := by rw [decide_eq_decide]; omega
  have m1 : (modeName m == "checked" || modeName m == "checked_rounded") = decide (m = .check ∨ m = .checkround) := by cases m <;> decide
  have m2 : decide (modeName m = "value") = decide (m = .move) := by cases m <;> decide
  have m3 : decide (modeName m = "rounded") = decide (m = .round) := by cases m <;> decide
  have u1 : (!(usageName u == "comp" || usageName u == "comp5" || usageName u == "compx" || usageName u == "index" || usageName u == "zcomp" || usageName u == "zcomp5")) =
      decide (u ≠ .comp ∧ u ≠ .comp5 ∧ u ≠ .compx ∧ u ≠ .index ∧ u ≠ .zcomp ∧ u ≠ .zcomp5) := by cases u <;> decide
  have u2 : (usageName u == "comp" || usageName u == "compx") = decide (u = .comp ∨ u = .compx) := by cases u <;> decide
  have zero : decide (((w.natAbs % 10 ^ d : Nat) : Int) = 0) = decide (w.natAbs % 10 ^ d = 0) := by rw [decide_eq_decide]; omega
  unfold checks
  simp only [fits_eq, show (format d sc sg u).digits = (d : Int) from rfl, show (format d sc sg u).usage = usageName u from rfl,
    show (format d sc sg u).signed = sg from rfl, pow_nat, two, m1, m2, m3, u1, u2]
  steps
  simp only [low, zero, big]
  generalize fits d sg u (Kind.num d sc sg u).size w = fit
  rw [negative_zero]
  simp only [lost]
  simp only [decide_eq_true_eq]
  simp only [size_error, decide_eq_true_eq]
  rfl

/-- The number at the decimals of the field, before the checks. -/
def aligned (m : Store) (n : Int) (s sc : Nat) : Int :=
  shift (if m = .round ∨ m = .checkround then round n s sc else (n, s)).1 (if m = .round ∨ m = .checkround then round n s sc else (n, s)).2 sc

theorem kept_eq (f d sc : Nat) (sg : Bool) (u : Usage) {m : Store} (hm : m ≠ .raw) (n : Int) (s : Nat) :
    py_kept f (format d sc sg u) n s (modeName m) =
      checks f (format d sc sg u) (decide (n < 0)) (modeName m) (aligned m n s sc) := by
  unfold aligned
  rw [kept_steps]
  simp only [show (format d sc sg u).scale = (sc : Int) from rfl, round_eq]
  cases m <;> simp only [modeName] <;> first | exact absurd rfl hm | (simp only [String.reduceBEq, Bool.or_false, Bool.or_true, Bool.false_eq_true, ↓reduceIte, reduceCtorEq, or_false, or_true, or_self]; exact congrArg (fun x : R Int => x >>= checks f _ _ _) (shift_eq f _ _ sc))

/-- What `Storage._put` does for a numeric field, once `_kept` gave the number: the bytes of `_put_num`. -/
theorem stored_same (st : St) (f d sc : Nat) (sg : Bool) (u : Usage) (off : Nat) (m : Store) (hm : m ≠ .raw) (n : Int) (s : Nat) :
    match py_kept f (format d sc sg u) n s (modeName m) with
    | .ok w => putKind st (.num d sc sg u) off m (.num n s) = .ok (st.write off (putNum d sg u (Kind.num d sc sg u).size w))
    | .error .size => putKind st (.num d sc sg u) off m (.num n s) = .error .size
    | .error .cobol => ∃ w, putKind st (.num d sc sg u) off m (.num n s) = .error (.model w)
    | .error .crash => False := by
  rw [kept_eq f d sc sg u hm]
  rw [checks_eq f d sc sg u hm]
  unfold putKind aligned
  simp only
  generalize shift (if m = .round ∨ m = .checkround then round n s sc else (n, s)).1 (if m = .round ∨ m = .checkround then round n s sc else (n, s)).2 sc = w
  by_cases A : (m = .check ∨ m = .checkround) ∧ (!fits d sg u (Kind.num d sc sg u).size w) = true
  · rw [ite_eq_left A, ite_eq_left A]
  · rw [ite_eq_right A, ite_eq_right A]
    by_cases B : n < 0 ∧ sg = true ∧ (u ≠ .comp ∧ u ≠ .comp5 ∧ u ≠ .compx ∧ u ≠ .index ∧ u ≠ .zcomp ∧ u ≠ .zcomp5)
        ∧ w.natAbs % 10 ^ d = 0 ∧ (m = .move ∨ m = .round ∧ w ≠ 0)
    · rw [ite_eq_left B, ite_eq_left B]; exact ⟨_, rfl⟩
    · rw [ite_eq_right B, ite_eq_right B]
      by_cases C : (u = .comp ∨ u = .compx) ∧ m = .move ∧ 2 ^ 64 ≤ w.natAbs
      · rw [ite_eq_left C, ite_eq_left C]; exact ⟨_, rfl⟩
      · rw [ite_eq_right C, ite_eq_right C]

end Library
