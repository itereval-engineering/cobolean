import Cobol.Runtime
import Spec.Formats
import Spec.Decimal

/-! Lemmas between the digits and bytes of the model and those of `Spec/Formats.lean`. -/

namespace Spec
open Core

theorem number_append (base : Nat) (a b : List Nat) : number base (a ++ b) = number base a * base ^ b.length + number base b := by
  induction a with
  | nil => simp [number]
  | cons d a ih =>
    simp only [List.cons_append, number, ih, List.length_append, Nat.pow_add, Nat.add_mul, Nat.mul_assoc, Nat.add_assoc]

theorem number_zeros (base k : Nat) (ds : List Nat) : number base (List.replicate k 0 ++ ds) = number base ds := by
  induction k with
  | zero => rfl
  | succ k ih => rw [List.replicate_succ, List.cons_append, number, ih]; omega

theorem number_lt {base : Nat} (_ : 0 < base) {ds : List Nat} (h : ∀ d ∈ ds, d < base) : number base ds < base ^ ds.length := by
  induction ds with
  | nil => simp [number]
  | cons d ds ih =>
    have := ih fun x hx => h x (List.mem_cons_of_mem _ hx)
    have hd := h d List.mem_cons_self
    simp only [number, List.length_cons, Nat.pow_succ]
    have := Nat.mul_le_mul_right (base ^ ds.length) (show d + 1 ≤ base by omega)
    rw [Nat.add_mul, Nat.mul_comm base] at this
    omega

theorem Decimal.lt {w : Nat} {ds : List Nat} (h : Decimal w ds) : number 10 ds < 10 ^ w := by
  rw [← h.1]; exact number_lt (by decide) fun d hd => by have := h.2 d hd; omega

/-- The digits that `Nat.toDigits` writes. -/
theorem toDigits_number (n : Nat) : ∃ ds, (∀ d ∈ ds, d ≤ 9) ∧ number 10 ds = n ∧
    Nat.toDigits 10 n = ds.map Nat.digitChar := by
  induction n using Nat.strongRecOn with
  | _ n ih =>
    rw [Nat.toDigits_eq_ite (by decide)]
    split
    · exact ⟨[n], by simp; omega, by simp [number], rfl⟩
    · obtain ⟨ds, h1, h2, h3⟩ := ih (n / 10) (by omega)
      refine ⟨ds ++ [n % 10], ?_, ?_, by simp [h3]⟩
      · intro d hd
        rcases List.mem_append.mp hd with h | h
        · exact h1 d h
        · simp at h; omega
      · rw [number_append, h2]; simp [number]; omega

/-- The character of a digit. -/
def chr (d : Nat) : UInt8 := UInt8.ofNat (48 + d)

theorem digitChar_code {d : Nat} (h : d ≤ 9) : UInt8.ofNat d.digitChar.toNat = chr d := by
  have : ∀ d : Fin 10, UInt8.ofNat (Nat.digitChar d).toNat = chr d := by decide
  exact this ⟨d, by omega⟩

/-- The characters of `n`, on `w` places. -/
theorem digitsOf_decimal {n w : Nat} (hw : 0 < w) (h : n < 10 ^ w) :
    ∃ ds, Decimal w ds ∧ number 10 ds = n ∧ Core.digitsOf n w = ds.map chr := by
  obtain ⟨ds, h1, h2, h3⟩ := toDigits_number n
  have hl : ds.length ≤ w := by
    have := (Nat.length_toDigits_le_iff (b := 10) (n := n) (by decide) hw).mpr h
    rwa [h3, List.length_map] at this
  refine ⟨List.replicate (w - ds.length) 0 ++ ds, ⟨by simp; omega, ?_⟩, by rw [number_zeros, h2], ?_⟩
  · intro d hd
    rcases List.mem_append.mp hd with h | h
    · have := (List.mem_replicate.mp h).2; omega
    · exact h1 d h
  · unfold Core.digitsOf
    simp only [h3, List.map_map, List.length_map, List.map_append, List.map_replicate]
    congr 1
    apply List.map_congr_left
    intro d hd
    exact digitChar_code (h1 d hd)

theorem code_digit {d : Nat} (h : d ≤ 207) : (chr d).toNat = 48 + d := by
  unfold chr; rw [UInt8.toNat_ofNat']; omega

theorem codes_digits {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) : codes (ds.map chr) = ds.map (48 + ·) := by
  unfold codes; rw [List.map_map]
  apply List.map_congr_left
  intro d hd
  exact code_digit (by have := h d hd; omega)

/-! ## Half bytes -/

theorem packNibbles_halves : ∀ (k : Nat) (ds : List Nat), ds.length = 2 * k → (∀ d ∈ ds, d ≤ 15) →
    halves (packNibbles (ds.map UInt8.ofNat)) = ds ∧ (packNibbles (ds.map UInt8.ofNat)).length = k := by
  intro k
  induction k with
  | zero => intro ds h _; have : ds = [] := List.length_eq_zero_iff.mp (by omega); subst this; exact ⟨rfl, rfl⟩
  | succ k ih =>
    intro ds h hd
    match ds with
    | a :: b :: r =>
      have ⟨i, j⟩ := ih r (by simp at h; omega) fun d hh => hd d (by simp [hh])
      have ha := hd a (by simp); have hb := hd b (by simp)
      have hc : (UInt8.ofNat a * 16 + UInt8.ofNat b).toNat = a * 16 + b := by
        rw [UInt8.toNat_add, UInt8.toNat_mul, UInt8.toNat_ofNat', UInt8.toNat_ofNat']
        show ((a % 2 ^ 8 * 16) % 2 ^ 8 + b % 2 ^ 8) % 2 ^ 8 = _
        omega
      constructor
      · unfold halves codes at *
        simp only [List.map_cons, packNibbles, List.flatMap_cons, hc, i]
        have : (a * 16 + b) / 16 = a := by omega
        have : (a * 16 + b) % 16 = b := by omega
        simp [*]
      · simp [packNibbles, j]

/-! ## Binary -/

theorem leBytes_length (k n : Nat) : (leBytes k n).length = k := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => simp [leBytes, ih]

theorem natLE_number (b : List UInt8) : natLE b = number 256 (codes b.reverse) := by
  induction b with
  | nil => rfl
  | cons c b ih =>
    unfold codes at *
    rw [natLE, List.reverse_cons, List.map_append, number_append, ← ih]; simp [number]; omega

theorem leBytes_number (k n : Nat) (h : n < 256 ^ k) : number 256 (codes (leBytes k n).reverse) = n := by
  rw [← natLE_number]
  induction k generalizing n with
  | zero => simp at h; simp [leBytes, natLE, h]
  | succ k ih =>
    rw [Nat.pow_succ] at h
    rw [leBytes, natLE, ih _ (by omega), UInt8.toNat_ofNat']; omega

/-! ## Reading digits -/

theorem natOf_go (ds : List Nat) (h : ∀ d ∈ ds, d ≤ 9) (a : Nat) :
    (ds.map chr).foldl (fun n c => n * 10 + (c.toNat - 48)) a = a * 10 ^ ds.length + number 10 ds := by
  induction ds generalizing a with
  | nil => simp [number]
  | cons d ds ih =>
    have hd := h d List.mem_cons_self
    rw [List.map_cons, List.foldl_cons, ih fun x hx => h x (List.mem_cons_of_mem _ hx), code_digit (by omega)]
    simp only [number, List.length_cons, Nat.pow_succ]
    rw [show 48 + d - 48 = d by omega, Nat.add_mul, Nat.mul_assoc, Nat.mul_comm 10, Nat.add_assoc]

theorem natOf_digits {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) : natOf (ds.map chr) = number 10 ds := by
  unfold natOf; rw [natOf_go ds h]; simp

theorem isDigit_code {d : Nat} (h : d ≤ 9) : Core.isDigit (chr d) = true := by
  have : ∀ d : Fin 10, Core.isDigit (chr d) = true := by decide
  exact this ⟨d, by omega⟩

theorem all_digits {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) : (ds.map chr).all Core.isDigit = true := by
  simp only [List.all_map, List.all_eq_true]
  intro d hd; exact isDigit_code (h d hd)

/-- Bytes whose codes are known. -/
theorem bytes_of_codes {b : List UInt8} {cs : List Nat} (h : codes b = cs) : b = cs.map UInt8.ofNat := by
  subst h; unfold codes; rw [List.map_map]
  conv => lhs; rw [← List.map_id b]
  apply List.map_congr_left; intro c _; simp

theorem codes_append (a b : List UInt8) : codes (a ++ b) = codes a ++ codes b := List.map_append
theorem codes_cons (c : UInt8) (b : List UInt8) : codes (c :: b) = c.toNat :: codes b := rfl

end Spec
