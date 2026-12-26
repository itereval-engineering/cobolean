import Library.Stored
import Spec.Storage
import Spec.Reading

/-!
The operations of Python on bytes and texts, as those of the model. Lemmas for `Written.lean`, `Read.lean` and `Fast.lean`.
-/

namespace Library
open Core Spec

/-! ## Bytes -/

theorem smallFirst_eq (k n : Nat) : smallFirst k n = leBytes k n := by
  induction k generalizing n with
  | zero => rfl
  | succ k ih => simp only [smallFirst, leBytes, ih]

theorem sumBytes_eq (b : Bytes) : sumBytes b = natLE b := by
  induction b with
  | nil => rfl
  | cons c b ih => simp only [sumBytes, natLE, ih]

theorem to_table : TO_EBCDIC = ebcdicTable.toList := by rfl
theorem of_table : OF_EBCDIC = latinTable.toList := by decide +kernel

theorem translate_to (b : Bytes) : translate b TO_EBCDIC = .ok (toEbcdic b) := by
  unfold translate toEbcdic
  rw [to_table, ite_eq_left (by decide +kernel)]
  simp only [Array.getElem!_toList]

theorem translate_of (b : Bytes) : translate b OF_EBCDIC = .ok (ofEbcdic b) := by
  unfold translate ofEbcdic
  rw [of_table, ite_eq_left (by decide +kernel)]
  simp only [Array.getElem!_toList]

/-! ## Digits -/

/-- The characters of digits. -/
def figures (ds : List Nat) : Text := ds.map Nat.digitChar

theorem figure_facts : ∀ d : Fin 10, isFigure (Nat.digitChar d) = true ∧ (Nat.digitChar d).toNat = 48 + d := by decide

theorem figure {d : Nat} (h : d ≤ 9) : isFigure (Nat.digitChar d) = true ∧ (Nat.digitChar d).toNat = 48 + d := figure_facts ⟨d, by omega⟩

theorem str_nat (m : Nat) : str m = Nat.toDigits 10 m := by
  unfold str; rw [ite_eq_right (by omega)]; rfl

/-- `str(m).rjust(w, "0")`, with the digits written by the model. -/
theorem rjust_digits {m w : Nat} (hw : 0 < w) (h : m < 10 ^ w) :
    ∃ ds, Decimal w ds ∧ number 10 ds = m ∧ rjust (str m) w '0' = figures ds ∧ digitsOf m w = ds.map chr := by
  obtain ⟨ds, h1, h2, h3⟩ := toDigits_number m
  have hl : ds.length ≤ w := by
    have := (Nat.length_toDigits_le_iff (b := 10) (n := m) (by decide) hw).mpr h
    rwa [h3, List.length_map] at this
  have h9 : ∀ d ∈ List.replicate (w - ds.length) 0 ++ ds, d ≤ 9 := by
    intro d hd
    rcases List.mem_append.mp hd with h | h
    · have := (List.mem_replicate.mp h).2; omega
    · exact h1 d h
  refine ⟨List.replicate (w - ds.length) 0 ++ ds, ⟨by simp; omega, h9⟩, by rw [number_zeros, h2], ?_, ?_⟩
  · unfold rjust figures
    rw [str_nat, h3, List.map_append, List.map_replicate, List.length_map]; rfl
  · unfold Core.digitsOf
    simp only [h3, List.map_map, List.length_map, List.map_append, List.map_replicate]
    congr 1
    apply List.map_congr_left
    intro d hd
    exact digitChar_code (h1 d hd)

theorem encode_figures {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) : encode (figures ds) = .ok (ds.map chr) := by
  unfold encode figures
  rw [ite_eq_left]
  · rw [List.map_map]; congr 1; apply List.map_congr_left; intro d hd; exact digitChar_code (h d hd)
  · simp only [List.all_map, List.all_eq_true]; intro d hd
    have := (figure (h d hd)).2; have := h d hd; simp only [Function.comp, decide_eq_true_eq]; omega

theorem encode_append (a b : Text) : encode (a ++ b) = (do let x ← encode a; let y ← encode b; pure (x ++ y)) := by
  unfold encode
  rw [List.all_append, List.map_append]
  cases (a.all fun c => decide (c.toNat < 128)) <;> cases (b.all fun c => decide (c.toNat < 128)) <;> rfl

/-! ## Half bytes -/

theorem hexFigure_digit {d : Nat} (h : d ≤ 15) : hexFigure (Nat.digitChar d) = .ok d := by
  have : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 ∨ d = 4 ∨ d = 5 ∨ d = 6 ∨ d = 7 ∨ d = 8 ∨ d = 9 ∨ d = 10 ∨ d = 11 ∨ d = 12 ∨ d = 13 ∨
    d = 14 ∨ d = 15 := by omega
  rcases this with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem half_byte {x y : Nat} (hx : x ≤ 15) (hy : y ≤ 15) : UInt8.ofNat (16 * x + y) = UInt8.ofNat x * 16 + UInt8.ofNat y := by
  have : ∀ x y : Fin 16, UInt8.ofNat (16 * x + y) = UInt8.ofNat x * 16 + UInt8.ofNat y := by decide +kernel
  exact this ⟨x, by omega⟩ ⟨y, by omega⟩

theorem fromHex_pack : ∀ (k : Nat) (ds : List Nat), ds.length = 2 * k → (∀ d ∈ ds, d ≤ 15) →
    fromHex (figures ds) = .ok (packNibbles (ds.map UInt8.ofNat)) := by
  intro k
  induction k with
  | zero => intro ds h _; have : ds = [] := List.length_eq_zero_iff.mp (by omega); subst this; rfl
  | succ k ih =>
    intro ds h hd
    match ds with
    | x :: y :: r =>
      have i := ih r (by simp at h; omega) fun d hh => hd d (by simp [hh])
      have hx := hd x (by simp); have hy := hd y (by simp)
      unfold figures at *
      simp only [List.map_cons, fromHex, hexFigure_digit hx, hexFigure_digit hy, i, packNibbles, bind, Except.bind, pure, Except.pure, half_byte hx hy]

theorem small_byte {d : Nat} (h : d ≤ 9) : chr d - 48 = UInt8.ofNat d := by
  have : ∀ d : Fin 10, chr d - 48 = UInt8.ofNat d := by decide
  exact this ⟨d, by omega⟩

end Library
