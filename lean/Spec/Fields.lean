import Spec.Arithmetic
import Spec.Digits
import Spec.Ebcdic

/-!
The fields of the model hold the numbers that `Spec/Formats.lean` says they hold.

`d`, `sc` and `sg` are the digits, the decimals and the S of the PICTURE. A field of the IBM mode keeps, for each byte, the
character it stands for: `toEbcdic` gives the real byte.
-/

namespace Spec
open Core

/-- The bytes `b` of a field hold the whole number `n` (the number without its decimal point). -/
def Holds (d : Nat) (sg : Bool) (u : Usage) (b : Bytes) (n : Int) : Prop :=
  let size := (Kind.num d 0 sg u).size
  match u with
  | .disp => Zoned 0x30 0x30 0x70 false d b n
  | .lead => Zoned 0x30 0x30 0x70 true d b n
  | .sepT => Separate false d b n
  | .sepL => Separate true d b n
  | .comp3 => Packed size sg b n
  | .comp | .compx => Binary size sg b n
  | .comp5 | .index => Binary size sg b.reverse n
  | .zdisp => Zoned 0xF0 (if sg then 0xC0 else 0xF0) 0xD0 false d (toEbcdic b) n
  | .zlead => Zoned 0xF0 (if sg then 0xC0 else 0xF0) 0xD0 true d (toEbcdic b) n
  | .zcomp3 => Packed size sg (toEbcdic b) n
  | .zcomp | .zcomp5 => Binary size sg (toEbcdic b) n

/-- Binary fields whose capacity is that of their bytes, not of their PICTURE. -/
def native (u : Usage) : Bool := u = .comp5 ∨ u = .compx ∨ u = .index ∨ u = .zcomp5
def binary (u : Usage) : Bool := native u ∨ u = .comp ∨ u = .zcomp

/-- The PICTUREs that COBOL allows: 1 to 38 digits, 18 for a binary field. -/
def Valid (d : Nat) (u : Usage) : Prop := 0 < d ∧ (binary u = true → d ≤ 18)

/-- What a field keeps of the whole number `n`: its low-order digits, or its low-order bytes for COMP-5 and COMP-X, without the sign
if the PICTURE has no S. -/
def kept (d : Nat) (sg : Bool) (u : Usage) (n : Int) : Int :=
  let size := (Kind.num d 0 sg u).size
  if native u then if sg then n.bmod (2 ^ (8 * size)) else (n.natAbs % 2 ^ (8 * size) : Nat)
  else if sg then lowDigits d n else (lowDigits d n).natAbs

/-- The whole number that a field can hold without losing anything. -/
def Fits (d : Nat) (sg : Bool) (u : Usage) (n : Int) : Prop :=
  if native u then n.natAbs < 2 ^ (8 * (Kind.num d 0 sg u).size - if sg then 1 else 0) else n.natAbs < 10 ^ d

/-! ## Decimal digits -/

theorem lowDigits_natAbs (d : Nat) (n : Int) : (lowDigits d n).natAbs = n.natAbs % 10 ^ d := by
  unfold lowDigits; rw [Int.natAbs_tmod, Int.natAbs_pow]; rfl

theorem lowDigits_neg (d : Nat) (n : Int) : lowDigits d n < 0 ↔ n < 0 ∧ n.natAbs % 10 ^ d ≠ 0 := by
  rw [← lowDigits_natAbs]
  have h1 : 0 ≤ n → 0 ≤ lowDigits d n := fun h => Int.tmod_nonneg _ h
  have h2 : n ≤ 0 → lowDigits d n ≤ 0 := fun h => by
    have := Int.tmod_nonneg (10 ^ d) (show 0 ≤ -n by omega)
    rw [Int.neg_tmod] at this; unfold lowDigits; omega
  omega

theorem kept_decimal {d : Nat} {sg : Bool} {u : Usage} (h : native u = false) (n : Int) :
    (kept d sg u n).natAbs = n.natAbs % 10 ^ d ∧
    (kept d sg u n < 0 ↔ (decide (n < 0) && sg && n.natAbs % 10 ^ d != 0) = true) := by
  unfold kept
  simp only [h, Bool.false_eq_true, ↓reduceIte]
  have a := lowDigits_natAbs d n
  have b := lowDigits_neg d n
  cases sg
  · simp only [Bool.false_eq_true, ↓reduceIte, Int.natAbs_natCast, a, Bool.and_false, Bool.false_and, true_and]; simp; omega
  · simp only [↓reduceIte, a, b, true_and]; simp

theorem kept_id {d : Nat} {sg : Bool} {u : Usage} {n : Int} (hv : Valid d u) (h : Fits d sg u n) (hs : sg = false → 0 ≤ n) :
    kept d sg u n = n := by
  unfold kept Fits at *
  cases hn : native u
  · simp only [hn, Bool.false_eq_true, ↓reduceIte] at h ⊢
    have : lowDigits d n = n := by
      unfold lowDigits; 
      have e : ((10 : Int) ^ d) = ((10 ^ d : Nat) : Int) := by simp
      rw [e]
      rcases Int.le_total 0 n with h0 | h0
      · exact Int.tmod_eq_of_lt h0 (by omega)
      · have := Int.tmod_eq_of_lt (a := -n) (b := (10 ^ d : Nat)) (by omega) (by omega)
        rw [Int.neg_tmod] at this; omega
    cases sg
    · have := hs rfl; simp; omega
    · simp [this]
  · simp only [hn, ↓reduceIte] at h ⊢
    have hsz : 0 < (Kind.num d 0 sg u).size := by
      cases u <;> simp [native] at hn <;> simp only [Kind.size] <;> (repeat' split) <;> decide
    generalize (Kind.num d 0 sg u).size = z at *
    cases sg
    · have := hs rfl
      simp only [Bool.false_eq_true, ↓reduceIte, Nat.sub_zero] at h ⊢
      rw [Nat.mod_eq_of_lt h]; omega
    · simp only [↓reduceIte] at h ⊢
      have e : (2 : Nat) ^ (8 * z) = 2 ^ (8 * z - 1) * 2 := by rw [← Nat.pow_succ]; congr 1; omega
      have e' : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
      apply Int.bmod_eq_of_le_mul_two <;> omega

theorem append_last {ds : List Nat} {d : Nat} (h : Decimal d ds) (hd : 0 < d) : ∃ r x, ds = r ++ [x] ∧ x ≤ 9 ∧ ∀ y ∈ r, y ≤ 9 := by
  have ne : ds ≠ [] := by intro hh; have := h.1; subst hh; simp at this; omega
  refine ⟨ds.dropLast, ds.getLast ne, (List.dropLast_concat_getLast ne).symm, h.2 _ (List.getLast_mem ne), fun y hy => h.2 y (List.dropLast_subset ds hy)⟩

theorem cons_first {ds : List Nat} {d : Nat} (h : Decimal d ds) (hd : 0 < d) : ∃ x r, ds = x :: r ∧ x ≤ 9 ∧ ∀ y ∈ r, y ≤ 9 := by
  match ds with
  | [] => have := h.1; simp at this; omega
  | x :: r => exact ⟨x, r, rfl, h.2 x List.mem_cons_self, fun y hy => h.2 y (List.mem_cons_of_mem _ hy)⟩

/-! ## EBCDIC -/

theorem codes_ebcdic {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) :
    codes (toEbcdic (ds.map chr)) = ds.map (0xF0 + ·) := by
  unfold codes toEbcdic; rw [List.map_map, List.map_map]
  apply List.map_congr_left; intro d hd; simp only [Function.comp_apply, ebcdic_digit (h d hd)]

/-! ## Writing -/

theorem mod_ten_lt (m d : Nat) : m % 10 ^ d < 10 ^ d := Nat.mod_lt _ (Nat.pow_pos (by decide))

theorem put_zoned {d : Nat} (hd : 0 < d) (sg : Bool) {u : Usage} (hu : u ∈ [.disp, .lead, .sepT, .sepL, .zdisp, .zlead]) (size : Nat) (n : Int) :
    Holds d sg u (putNum d sg u size n) (kept d sg u n) := by
  have hn : native u = false := by simp only [List.mem_cons, List.not_mem_nil, or_false] at hu; rcases hu with rfl | rfl | rfl | rfl | rfl | rfl <;> rfl
  have ⟨k1, k2⟩ := kept_decimal (d := d) (sg := sg) hn n
  obtain ⟨ds, D, v, e⟩ := digitsOf_decimal hd (mod_ten_lt n.natAbs d)
  generalize kept d sg u n = k at *
  have hs' : (decide (n < 0) && sg && n.natAbs % 10 ^ d != 0) = true → sg = true := by
    intro h; simp only [Bool.and_eq_true] at h; exact h.1.2
  simp only [putNum, Holds]
  generalize (decide (n < 0) && sg && n.natAbs % 10 ^ d != 0) = neg at *
  have hs : neg = true → sg = true := hs'
  have mark : ∀ a b : Nat, (if k < 0 then a else b) = if neg then a else b := by
    intro a b; by_cases h : k < 0
    · simp [h, k2.mp h]
    · have : neg = false := by cases neg; rfl; exact absurd (k2.mpr rfl) h
      simp [h, this]
  obtain ⟨r, x, hr, hx, hr9⟩ := append_last D hd
  obtain ⟨x', r', hr', hx', hr9'⟩ := cons_first D hd
  have c1 := code_digit (d := x) (by omega)
  have c2 := code_digit (d := x') (by omega)
  have up : ∀ y ≤ 9, (chr y + 64).toNat = 0x70 + y := by
    intro y hy; rw [UInt8.toNat_add, code_digit (by omega)]; show (48 + y + 64) % 2 ^ 8 = _; omega
  have lastD : (ds.map chr).getLast?.getD 48 = chr x := by simp [hr]
  have dropD : (ds.map chr).dropLast = r.map chr := by simp [hr]
  have consD : ds.map chr = chr x' :: r'.map chr := by simp [hr']
  have allD : ds.map chr = r.map chr ++ [chr x] := by simp [hr]
  have E : ∀ a b, toEbcdic (a ++ b) = toEbcdic a ++ toEbcdic b := fun _ _ => List.map_append
  have E1 : ∀ c, codes (toEbcdic [c]) = [(ebcdicTable[c.toNat]!).toNat] := fun _ => rfl
  have E2 : ∀ c b, codes (toEbcdic (c :: b)) = (ebcdicTable[c.toNat]!).toNat :: codes (toEbcdic b) := fun _ _ => rfl
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hu
  rcases hu with rfl | rfl | rfl | rfl | rfl | rfl
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, lastD, dropD, Bool.false_eq_true, ↓reduceIte, mark]
    refine ⟨r, x, hr, ?_⟩
    cases neg
    · simp only [Bool.false_eq_true, ↓reduceIte, allD, codes_append, codes_digits hr9]; rw [codes_cons, c1]; rfl
    · simp only [↓reduceIte, codes_append, codes_digits hr9]; rw [codes_cons, up x hx]; rfl
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, consD, ↓reduceIte, mark]
    refine ⟨x', r', hr', ?_⟩
    cases neg
    · simp only [Bool.false_eq_true, ↓reduceIte, codes_cons, codes_digits hr9', c2]
    · simp only [↓reduceIte, codes_cons, codes_digits hr9', up x' hx']
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, Bool.false_eq_true, ↓reduceIte, mark, codes_append, codes_digits D.2]
    cases neg <;> rfl
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, ↓reduceIte, mark, codes_cons, codes_digits D.2]
    cases neg <;> rfl
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, lastD, dropD, Bool.false_eq_true, ↓reduceIte, mark]
    refine ⟨r, x, hr, ?_⟩
    cases sg
    · have : neg = false := by cases neg; rfl; exact absurd (hs rfl) (by decide)
      subst this
      simp only [Bool.false_eq_true, ↓reduceIte, allD, E, codes_append, codes_ebcdic hr9, E1, ebcdic_digit hx]
    · simp only [↓reduceIte, E, codes_append, codes_ebcdic hr9, E1, ebcdic_zone hx]
  · refine ⟨ds, D, by rw [v, k1], ?_⟩
    simp only [e, consD, ↓reduceIte, mark]
    refine ⟨x', r', hr', ?_⟩
    cases sg
    · have : neg = false := by cases neg; rfl; exact absurd (hs rfl) (by decide)
      subst this
      simp only [Bool.false_eq_true, ↓reduceIte, E2, codes_ebcdic hr9', ebcdic_digit hx']
    · simp only [↓reduceIte, E2, codes_ebcdic hr9', ebcdic_zone hx']

theorem put_packed (d : Nat) (sg : Bool) {u : Usage} (hu : u = .comp3 ∨ u = .zcomp3) (n : Int) :
    Holds d sg u (putNum d sg u (d / 2 + 1) n) (kept d sg u n) := by
  have hn : native u = false := by rcases hu with rfl | rfl <;> rfl
  have ⟨k1, k2⟩ := kept_decimal (d := d) (sg := sg) hn n
  have lt : n.natAbs % 10 ^ d < 10 ^ ((d / 2 + 1) * 2 - 1) :=
    Nat.lt_of_lt_of_le (mod_ten_lt _ _) (Nat.pow_le_pow_right (by decide) (by omega))
  obtain ⟨ds, D, v, e⟩ := digitsOf_decimal (by omega) lt
  generalize kept d sg u n = k at *
  have sub : ∀ y ≤ 9, chr y - 48 = UInt8.ofNat y := by
    have : ∀ y : Fin 10, chr y - 48 = UInt8.ofNat y := by decide
    intro y hy; exact this ⟨y, by omega⟩
  have core : ∀ neg : Bool, (k < 0 ↔ neg = true) →
      Packed (d / 2 + 1) sg (packNibbles ((ds.map chr).map (· - 48) ++ [if neg then 13 else if sg then 12 else 15])) k := by
    intro neg hk
    have e1 : (ds.map chr).map (· - 48) ++ [if neg then 13 else if sg then (12 : UInt8) else 15] =
        (ds ++ [if k < 0 then 0xD else if sg then 0xC else 0xF]).map UInt8.ofNat := by
      rw [List.map_append, List.map_map]
      congr 1
      · apply List.map_congr_left; intro y hy; exact sub y (D.2 y hy)
      · by_cases h : k < 0
        · simp [h, hk.mp h]
        · have : neg = false := by cases neg; rfl; exact absurd (hk.mpr rfl) h
          cases sg <;> simp [h, this]
    refine ⟨ds, by rw [Nat.mul_comm]; exact D, by rw [v, k1], ?_⟩
    rw [e1]
    apply (packNibbles_halves (d / 2 + 1) _ ?_ ?_).1
    · simp [D.1]; omega
    · intro y hy
      rcases List.mem_append.mp hy with h | h
      · have := D.2 y h; omega
      · simp only [List.mem_singleton] at h; subst h; (repeat' split) <;> decide
  rcases hu with rfl | rfl
  · simp only [putNum, Holds, Kind.size, e]
    exact core _ k2
  · simp only [putNum, Holds, Kind.size, e, ebcdic_back]
    exact core _ k2

/-! ## Binary fields -/

theorem size_pos (d : Nat) (sg : Bool) {u : Usage} (h : binary u = true) : 0 < (Kind.num d 0 sg u).size := by
  cases u <;> simp [binary, native] at h <;> simp only [Kind.size] <;> (repeat' split) <;> decide

theorem size_le (d : Nat) (sg : Bool) {u : Usage} (h : binary u = true) : (Kind.num d 0 sg u).size ≤ 8 := by
  cases u <;> simp [binary, native] at h <;> simp only [Kind.size] <;> (repeat' split) <;> decide

theorem two_bytes (k : Nat) : (2 : Nat) ^ (8 * k) = 256 ^ k := by rw [Nat.pow_mul]

theorem half_bytes {k : Nat} (h : 0 < k) : (256 : Nat) ^ k = 2 ^ (8 * k - 1) * 2 := by
  rw [← two_bytes, ← Nat.pow_succ]; congr 1; omega

/-- A PICTURE of at most 18 digits fits in the bytes of its binary field. -/
theorem picture_fits {d : Nat} (hd : d ≤ 18) (sg : Bool) {u : Usage} (h : u = .comp ∨ u = .zcomp) :
    10 ^ d ≤ 2 ^ (8 * (Kind.num d 0 sg u).size - 1) := by
  have H : ∀ a k, d ≤ a → 10 ^ a ≤ 2 ^ (8 * k - 1) → 10 ^ d ≤ 2 ^ (8 * k - 1) := fun a k h1 h2 =>
    Nat.le_trans (Nat.pow_le_pow_right (by decide) h1) h2
  rcases h with rfl | rfl <;> simp only [Kind.size]
  · split
    · exact H 2 1 (by omega) (by decide)
    · split
      · exact H 4 2 (by omega) (by decide)
      · split
        · exact H 9 4 (by omega) (by decide)
        · exact H 18 8 (by omega) (by decide)
  · split
    · exact H 4 2 (by omega) (by decide)
    · split
      · exact H 9 4 (by omega) (by decide)
      · exact H 18 8 (by omega) (by decide)

/-- Writing `k` in `z` bytes, in two's complement. -/
theorem bytes_hold {z : Nat} (sg : Bool) {x k : Int}
    (hx : x % (256 ^ z : Nat) = if k < 0 then k + 256 ^ z else k)
    (hk : if sg then -(2 ^ (8 * z - 1)) ≤ k ∧ k < 2 ^ (8 * z - 1) else 0 ≤ k ∧ k < 2 ^ (8 * z)) :
    Binary z sg (leBytes z (x % (256 ^ z : Nat)).toNat).reverse k := by
  have P : 0 < 256 ^ z := Nat.pow_pos (by decide)
  have l := Int.emod_nonneg x (show ((256 ^ z : Nat) : Int) ≠ 0 by omega)
  have g := Int.emod_lt_of_pos x (show (0 : Int) < (256 ^ z : Nat) by omega)
  refine ⟨by rw [List.length_reverse, leBytes_length], ?_, hk⟩
  rw [leBytes_number _ _ (by omega), ← hx]; omega

theorem kept_native {d : Nat} {sg : Bool} {u : Usage} (h : native u = true) (n : Int) :
    let z := (Kind.num d 0 sg u).size
    let x := if sg then n else (n.natAbs : Int)
    let k := kept d sg u n
    x % (256 ^ z : Nat) = (if k < 0 then k + 256 ^ z else k) ∧
      if sg then -(2 ^ (8 * z - 1)) ≤ k ∧ k < 2 ^ (8 * z - 1) else 0 ≤ k ∧ k < 2 ^ (8 * z) := by
  have hz := size_pos d sg (u := u) (by simp [binary, h])
  simp only [kept, h, ↓reduceIte]
  generalize (Kind.num d 0 sg u).size = z at *
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c1 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have c3 : ((2 : Int) ^ (8 * z - 1)) = ((2 ^ (8 * z - 1) : Nat) : Int) := by simp
  rw [c1, c2, c3]
  have P : 0 < 256 ^ z := Nat.pow_pos (by decide)
  cases sg
  · simp only [Bool.false_eq_true, ↓reduceIte]
    rw [h2]
    have := Nat.mod_lt n.natAbs P
    omega
  · simp only [↓reduceIte]
    rw [h2]
    have a := Int.bmod_def n (256 ^ z)
    have l := Int.emod_nonneg n (show ((256 ^ z : Nat) : Int) ≠ 0 by omega)
    have g := Int.emod_lt_of_pos n (show (0 : Int) < (256 ^ z : Nat) by omega)
    rw [a]
    split <;> split <;> omega

theorem kept_binary {d : Nat} (hd : d ≤ 18) {sg : Bool} {u : Usage} (h : u = .comp ∨ u = .zcomp) (n : Int) :
    let z := (Kind.num d 0 sg u).size
    let k := kept d sg u n
    k % (256 ^ z : Nat) = (if k < 0 then k + 256 ^ z else k) ∧
      if sg then -(2 ^ (8 * z - 1)) ≤ k ∧ k < 2 ^ (8 * z - 1) else 0 ≤ k ∧ k < 2 ^ (8 * z) := by
  have hz := size_pos d sg (u := u) (by rcases h with rfl | rfl <;> rfl)
  have hf := picture_fits hd sg h
  have hn : native u = false := by rcases h with rfl | rfl <;> rfl
  have ⟨k1, k2⟩ := kept_decimal (d := d) (sg := sg) hn n
  have lt := mod_ten_lt n.natAbs d
  simp only
  generalize kept d sg u n = k at *
  generalize (Kind.num d 0 sg u).size = z at *
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c1 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have c3 : ((2 : Int) ^ (8 * z - 1)) = ((2 ^ (8 * z - 1) : Nat) : Int) := by simp
  rw [c1, c2, c3]
  constructor
  · split
    · have := Int.add_emod_right (a := k) (b := (256 ^ z : Nat))
      rw [← this]; exact Int.emod_eq_of_lt (by omega) (by omega)
    · exact Int.emod_eq_of_lt (by omega) (by omega)
  · cases sg
    · have : ¬ k < 0 := by rw [k2]; simp
      simp only [Bool.false_eq_true, ↓reduceIte]; omega
    · simp only [↓reduceIte]; omega

theorem put_binary {d : Nat} (sg : Bool) {u : Usage} (hu : binary u = true) (hd : d ≤ 18) (n : Int) :
    Holds d sg u (putNum d sg u (Kind.num d 0 sg u).size n) (kept d sg u n) := by
  have hz := size_pos d sg hu
  have nat : native u = true → Binary (Kind.num d 0 sg u).size sg
      (leBytes (Kind.num d 0 sg u).size ((if sg then n else (n.natAbs : Int)) % (256 ^ (Kind.num d 0 sg u).size : Nat)).toNat).reverse
      (kept d sg u n) := fun h => by
    have ⟨a, b⟩ := kept_native (d := d) (sg := sg) h n
    exact bytes_hold sg a b
  have bin : u = .comp ∨ u = .zcomp → ∀ x : Int, x = kept d sg u n → Binary (Kind.num d 0 sg u).size sg
      (leBytes (Kind.num d 0 sg u).size (x % (256 ^ (Kind.num d 0 sg u).size : Nat)).toNat).reverse
      (kept d sg u n) := fun h x hx => by
    subst hx
    have ⟨a, b⟩ := kept_binary hd (sg := sg) h n
    exact bytes_hold sg a b
  have dec : u = .comp ∨ u = .zcomp →
      (if (decide (n < 0) && sg && n.natAbs % 10 ^ d != 0) = true then -((n.natAbs % 10 ^ d : Nat) : Int) else ((n.natAbs % 10 ^ d : Nat) : Int)) = kept d sg u n := by
    intro h
    have hn : native u = false := by rcases h with rfl | rfl <;> rfl
    have ⟨k1, k2⟩ := kept_decimal (d := d) (sg := sg) hn n
    split
    · have := k2.mpr (by assumption); omega
    · have : ¬ kept d sg u n < 0 := fun h => (by assumption : ¬ _) (k2.mp h)
      omega
  cases u <;> simp [binary, native] at hu
  · exact bin (.inl rfl) _ (dec (.inl rfl))
  · simp only [Holds, putNum]
    simpa using nat rfl
  · exact nat rfl
  · simp only [Holds, putNum]
    simpa using nat rfl
  · simp only [Holds, putNum, ebcdic_back]
    exact bin (.inr rfl) _ (dec (.inr rfl))
  · simp only [Holds, putNum, ebcdic_back]
    exact nat rfl

/-- **What the model writes in a numeric field holds the number that the field keeps**, in each of the fourteen formats. -/
theorem put_holds {d : Nat} {u : Usage} (hv : Valid d u) (sg : Bool) (n : Int) :
    Holds d sg u (putNum d sg u (Kind.num d 0 sg u).size n) (kept d sg u n) := by
  cases hb : binary u
  · by_cases hp : u = .comp3 ∨ u = .zcomp3
    · have : (Kind.num d 0 sg u).size = d / 2 + 1 := by rcases hp with rfl | rfl <;> rfl
      rw [this]; exact put_packed d sg hp n
    · apply put_zoned hv.1
      cases u <;> simp_all [binary, native]
  · exact put_binary sg hb (hv.2 hb) n

end Spec
