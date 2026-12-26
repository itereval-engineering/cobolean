import Spec.Fields

/-! What the model reads in a numeric field is the number that its bytes hold. -/

namespace Spec
open Core

theorem digits_of_ebcdic : ∀ {b : Bytes} {ds : List Nat}, (∀ d ∈ ds, d ≤ 9) → codes (toEbcdic b) = ds.map (0xF0 + ·) → b = ds.map chr
  | [], [], _, _ => rfl
  | [], _ :: _, _, h => by simp [codes, toEbcdic] at h
  | _ :: _, [], _, h => by simp [codes, toEbcdic] at h
  | c :: b, d :: ds, h9, h => by
    simp only [codes, toEbcdic, List.map_cons, List.cons.injEq] at h
    obtain ⟨e1, e2⟩ := h
    rw [(of_ebcdic (h9 d List.mem_cons_self)).1 e1, digits_of_ebcdic (fun x hx => h9 x (List.mem_cons_of_mem _ hx)) e2]; rfl

/-- The character of a digit with the zone of a negative number, in GnuCOBOL. -/
def high (d : Nat) : UInt8 := UInt8.ofNat (0x70 + d)

theorem unzone_zone : (List.range 10).all (fun d => unzone (chr d) == (false, chr d) &&
    unzone (zoneDigit true (chr d)) == (true, chr d) && unzone (zoneDigit false (chr d)) == (false, chr d) &&
    high d - 64 == chr d && 112 ≤ high d && high d ≤ 121 && !(112 ≤ chr d)) = true := by
  decide +kernel

theorem unzoned {d : Nat} (h : d ≤ 9) : unzone (chr d) = (false, chr d) ∧ (∀ neg, unzone (zoneDigit neg (chr d)) = (neg, chr d)) ∧
    high d - 64 = chr d ∧ (112 ≤ high d ∧ high d ≤ 121) ∧ ¬ 112 ≤ chr d := by
  have := List.all_eq_true.mp unzone_zone d (List.mem_range.mpr (by omega))
  simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq, Bool.not_eq_true', decide_eq_false_iff_not] at this
  obtain ⟨⟨⟨⟨⟨⟨a, b⟩, c⟩, e⟩, f⟩, g⟩, i⟩ := this
  exact ⟨a, fun neg => by cases neg; exact c; exact b, e, ⟨f, g⟩, i⟩

theorem codes_length (b : List UInt8) : (codes b).length = b.length := List.length_map _

theorem split_codes {b : List UInt8} {x y : List Nat} (h : codes b = x ++ y) :
    ∃ p q, b = p ++ q ∧ codes p = x ∧ codes q = y := by
  refine ⟨b.take x.length, b.drop x.length, (List.take_append_drop _ _).symm, ?_, ?_⟩
  · unfold codes at *; rw [List.map_take, h]; simp
  · unfold codes at *; rw [List.map_drop, h]; simp

theorem one_code {q : List UInt8} {y : Nat} (h : codes q = [y]) : ∃ c, q = [c] ∧ c.toNat = y := by
  match q with
  | [] => simp [codes] at h
  | [c] => exact ⟨c, rfl, by simpa [codes] using h⟩
  | _ :: _ :: _ => simp [codes] at h

theorem digits_of_codes {b : List UInt8} {ds : List Nat} (h : codes b = ds.map (0x30 + ·)) : b = ds.map chr := by
  rw [bytes_of_codes h, List.map_map]; rfl

/-- The value of the digits, with the sign. -/
theorem signed_abs (n : Int) : (if decide (n < 0) = true then -(n.natAbs : Int) else (n.natAbs : Int)) = n := by
  by_cases h : n < 0 <;> simp [h] <;> omega

/-- The common part of `getNum` for characters. -/
def readDigits (neg : Bool) (b : Bytes) : M Int :=
  if b.all Core.isDigit then .ok (if neg then -(natOf b : Int) else natOf b) else bad "invalid digits"

theorem readDigits_ok {ds : List Nat} {n : Int} (h9 : ∀ y ∈ ds, y ≤ 9) (hv : number 10 ds = n.natAbs) :
    readDigits (decide (n < 0)) (ds.map chr) = .ok n := by
  unfold readDigits
  rw [all_digits h9, natOf_digits h9, hv, signed_abs n]; rfl

theorem get_disp (d : Nat) (sg : Bool) (size : Nat) (p : Bytes) (c : UInt8) : getNum d sg .disp size (p ++ [c]) =
    if (sg && 112 ≤ c && c ≤ 121) = true then readDigits true (p ++ [c - 64]) else readDigits false (p ++ [c]) := by
  simp only [getNum, readDigits, List.getLast?_append, List.getLast?_singleton, Option.some_or, Option.getD_some, List.dropLast_concat]

theorem get_lead (d : Nat) (sg : Bool) (size : Nat) (p : Bytes) (c : UInt8) : getNum d sg .lead size (c :: p) =
    if (sg && 112 ≤ c && c ≤ 121) = true then readDigits true ((c - 64) :: p) else readDigits false (c :: p) := by
  simp only [getNum, readDigits]

theorem get_zdisp (d : Nat) (sg : Bool) (size : Nat) (p : Bytes) (c : UInt8) : getNum d sg .zdisp size (p ++ [c]) =
    readDigits (if sg then unzone c else (false, c)).1 (p ++ [(if sg then unzone c else (false, c)).2]) := by
  simp only [getNum, readDigits, List.getLast?_append, List.getLast?_singleton, Option.some_or, Option.getD_some, List.dropLast_concat]

theorem get_zlead (d : Nat) (sg : Bool) (size : Nat) (p : Bytes) (c : UInt8) : getNum d sg .zlead size (c :: p) =
    readDigits (if sg then unzone c else (false, c)).1 ((if sg then unzone c else (false, c)).2 :: p) := by
  simp only [getNum, readDigits]

theorem get_sepT (d : Nat) (sg neg : Bool) (size : Nat) (p : Bytes) :
    getNum d sg .sepT size (p ++ [if neg then 45 else 43]) = readDigits neg p := by
  cases neg <;> simp only [getNum, readDigits, List.getLast?_append, List.getLast?_singleton, Option.some_or, List.dropLast_concat] <;> rfl

theorem get_sepL (d : Nat) (sg neg : Bool) (size : Nat) (p : Bytes) :
    getNum d sg .sepL size ((if neg then 45 else 43) :: p) = readDigits neg p := by
  cases neg <;> simp only [getNum, readDigits] <;> rfl

theorem ebcdic_append (a b : Bytes) : toEbcdic (a ++ b) = toEbcdic a ++ toEbcdic b := List.map_append

theorem ebcdic_split {b : Bytes} {x y : List Nat} (h : codes (toEbcdic b) = x ++ y) :
    ∃ p q, b = p ++ q ∧ codes (toEbcdic p) = x ∧ codes (toEbcdic q) = y := by
  refine ⟨b.take x.length, b.drop x.length, (List.take_append_drop _ _).symm, ?_, ?_⟩
  · unfold codes toEbcdic at *; rw [List.map_take, List.map_take, h]; simp
  · unfold codes toEbcdic at *; rw [List.map_drop, List.map_drop, h]; simp

theorem ebcdic_one {q : Bytes} {y : Nat} (h : codes (toEbcdic q) = [y]) : ∃ c, q = [c] ∧ (ebcdicTable[c.toNat]!).toNat = y := by
  match q with
  | [] => simp [codes, toEbcdic] at h
  | [c] => simp only [codes, toEbcdic, List.map_cons, List.map_nil, List.cons.injEq, and_true] at h; exact ⟨c, rfl, h⟩
  | _ :: _ :: _ => simp [codes, toEbcdic] at h

/-- The character with the sign, on IBM. -/
theorem ibm_mark {sg : Bool} {n : Int} {c : UInt8} {x : Nat} (hx : x ≤ 9) (hs : n < 0 → sg = true)
    (h : (ebcdicTable[c.toNat]!).toNat = (if n < 0 then 0xD0 else if sg then 0xC0 else 0xF0) + x) :
    (if sg then unzone c else (false, c)) = (decide (n < 0), chr x) := by
  have ⟨_, u2, _⟩ := unzoned hx
  have ⟨o1, o2⟩ := of_ebcdic (c := c) hx
  by_cases hn : n < 0
  · have := o2 true (by simpa [hn] using h)
    simp [hs hn, hn, this, u2]
  · cases sg
    · have := o1 (by simpa [hn] using h)
      simp [hn, this]
    · have := o2 false (by simpa [hn] using h)
      simp [hn, this, u2]

theorem get_zoned {d : Nat} {sg : Bool} {u : Usage} (hu : u ∈ [.disp, .lead, .sepT, .sepL, .zdisp, .zlead]) {size : Nat} {b : Bytes} {n : Int}
    (h : Holds d sg u b n) (hs : sg = false → 0 ≤ n) : getNum d sg u size b = .ok n := by
  have neg_signed : n < 0 → sg = true := by intro h; cases sg; exact absurd (hs rfl) (by omega); rfl
  -- the character with the sign, in GnuCOBOL
  have gnu : ∀ {c : UInt8} {x : Nat}, x ≤ 9 → c.toNat = (if n < 0 then 0x70 else 0x30) + x →
      (sg && 112 ≤ c && c ≤ 121) = decide (n < 0) ∧ (if n < 0 then c - 64 else c) = chr x := by
    intro c x hx hc
    have ⟨_, _, u3, ⟨u4, u5⟩, u6⟩ := unzoned hx
    by_cases hn : n < 0
    · have hc2 : c = high x := by rw [← UInt8.ofNat_toNat (x := c), hc]; simp only [hn, ↓reduceIte]; rfl
      simp only [neg_signed hn, hc2, u4, u5, hn, u3, decide_true, Bool.and_self, ↓reduceIte, and_self]
    · have hc2 : c = chr x := by rw [← UInt8.ofNat_toNat (x := c), hc]; simp only [hn, ↓reduceIte]; rfl
      simp only [hc2, u6, hn, decide_false, Bool.and_false, Bool.false_and, ↓reduceIte, and_self]
  have sep : ∀ {c : UInt8}, c.toNat = (if n < 0 then 0x2D else 0x2B) → c = if decide (n < 0) = true then 45 else 43 := by
    intro c hc
    rw [← UInt8.ofNat_toNat (x := c), hc]; by_cases hn : n < 0 <;> simp only [hn, ↓reduceIte, decide_true, decide_false, Bool.false_eq_true] <;> rfl
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hu
  rcases hu with rfl | rfl | rfl | rfl | rfl | rfl
  · obtain ⟨ds, D, v, r, x, hr, hc⟩ := h
    obtain ⟨p, q, rfl, hp, hq⟩ := split_codes hc
    obtain ⟨c, rfl, hc'⟩ := one_code hq
    have R := readDigits_ok D.2 v
    have ⟨g1, g2⟩ := gnu (D.2 x (by simp [hr])) hc'
    rw [hr, List.map_append] at R
    rw [get_disp, g1, digits_of_codes hp]
    by_cases hn : n < 0 <;> simp only [hn, decide_true, decide_false, ↓reduceIte, Bool.false_eq_true] at g2 R ⊢ <;> rw [g2] <;> exact R
  · obtain ⟨ds, D, v, x, r, hr, hc⟩ := h
    match b, hc with
    | c :: p, hc =>
      injection hc with hc' hp
      have R := readDigits_ok D.2 v
      have ⟨g1, g2⟩ := gnu (D.2 x (by simp [hr])) hc'
      rw [hr, List.map_cons] at R
      rw [get_lead, g1, digits_of_codes hp]
      by_cases hn : n < 0 <;> simp only [hn, decide_true, decide_false, ↓reduceIte, Bool.false_eq_true] at g2 R ⊢ <;> rw [g2] <;> exact R
  · obtain ⟨ds, D, v, hc⟩ := h
    simp only [Bool.false_eq_true, ↓reduceIte] at hc
    obtain ⟨p, q, rfl, hp, hq⟩ := split_codes hc
    obtain ⟨c, rfl, hc'⟩ := one_code hq
    rw [sep hc', get_sepT, digits_of_codes hp]; exact readDigits_ok D.2 v
  · obtain ⟨ds, D, v, hc⟩ := h
    simp only [↓reduceIte] at hc
    match b, hc with
    | c :: p, hc =>
      injection hc with hc' hp
      rw [sep hc', get_sepL, digits_of_codes hp]; exact readDigits_ok D.2 v
  · obtain ⟨ds, D, v, r, x, hr, hc⟩ := h
    obtain ⟨p, q, rfl, hp, hq⟩ := ebcdic_split hc
    obtain ⟨c, rfl, hc'⟩ := ebcdic_one hq
    have R := readDigits_ok D.2 v
    rw [hr, List.map_append] at R
    rw [get_zdisp, ibm_mark (D.2 x (by simp [hr])) neg_signed hc', digits_of_ebcdic (fun y hy => D.2 y (by simp [hr, hy])) hp]
    exact R
  · obtain ⟨ds, D, v, x, r, hr, hc⟩ := h
    match b, hc with
    | c :: p, hc =>
      simp only [codes, toEbcdic, List.map_cons, List.cons.injEq] at hc
      obtain ⟨hc', hp⟩ := hc
      have R := readDigits_ok D.2 v
      rw [hr, List.map_cons] at R
      rw [get_zlead, ibm_mark (D.2 x (by simp [hr])) neg_signed hc', digits_of_ebcdic (fun y hy => D.2 y (by simp [hr, hy])) hp]
      exact R

/-! ## COMP-3 -/

theorem halves_of (b : Bytes) : halves b = (b.flatMap fun c => [c / 16, c % 16]).map UInt8.toNat := by
  unfold halves codes
  induction b with
  | nil => rfl
  | cons c b ih => simp only [List.map_cons, List.flatMap_cons, List.map_append, ih]; simp [UInt8.toNat_div, UInt8.toNat_mod]

/-- `getNum` for the half bytes `ns` of a packed field. -/
def readPacked (d : Nat) (sg ibm : Bool) (ns : Bytes) : M Int :=
  let ds := ns.dropLast
  let s := ns.getLast?.getD 0
  if ds.any (9 < ·) || s < 12 || s == 14 || (d % 2 == 0 && ds.head? != some 0) then bad "invalid packed data"
  else if s == 13 && !sg && ibm then bad "negative packed data without S"
  else .ok (if s == 13 && sg then -(natOf (ds.map (· + 48)) : Int) else natOf (ds.map (· + 48)))

theorem get_comp3 (d : Nat) (sg : Bool) (size : Nat) (b : Bytes) :
    getNum d sg .comp3 size b = readPacked d sg false (b.flatMap fun c => [c / 16, c % 16]) := by
  simp [getNum, readPacked]

theorem get_zcomp3 (d : Nat) (sg : Bool) (size : Nat) (b : Bytes) :
    getNum d sg .zcomp3 size b = readPacked d sg true ((toEbcdic b).flatMap fun c => [c / 16, c % 16]) := by
  simp [getNum, readPacked]

theorem small_digits : (List.range 10).all (fun d => !(9 < UInt8.ofNat d) && UInt8.ofNat d + 48 == chr d) = true := by decide +kernel

theorem read_packed {d : Nat} {sg ibm : Bool} {b : Bytes} {n : Int} (h : Packed (d / 2 + 1) sg b n) (hs : sg = false → 0 ≤ n)
    (hd : n.natAbs < 10 ^ d) : readPacked d sg ibm (b.flatMap fun c => [c / 16, c % 16]) = .ok n := by
  obtain ⟨ds, D, v, hh⟩ := h
  rw [halves_of] at hh
  have e := bytes_of_codes (b := b.flatMap fun c => [c / 16, c % 16]) hh
  rw [e, List.map_append]
  have small : ∀ y ∈ ds, ¬ (9 < UInt8.ofNat y) ∧ UInt8.ofNat y + 48 = chr y := by
    intro y hy
    have := List.all_eq_true.mp small_digits y (List.mem_range.mpr (by have := D.2 y hy; omega))
    simpa [Bool.and_eq_true] using this
  have a1 : (ds.map UInt8.ofNat).any (9 < ·) = false := by
    rw [List.any_map, List.any_eq_false]; intro y hy; simpa using (small y hy).1
  have a2 : (ds.map UInt8.ofNat).map (· + 48) = ds.map chr := by
    rw [List.map_map]; apply List.map_congr_left; intro y hy; exact (small y hy).2
  have a3 : (d % 2 == 0 && (ds.map UInt8.ofNat).head? != some 0) = false := by
    by_cases ev : d % 2 = 0
    · match ds, D, v with
      | [], D, _ => have := D.1; simp at this; omega
      | y :: r, D, v =>
        have : y = 0 := by
          have l : r.length = d := by have := D.1; simp at this; omega
          simp only [number, l] at v
          rcases Nat.eq_zero_or_pos y with h0 | h0
          · exact h0
          · have := Nat.mul_le_mul_right (10 ^ d) h0; omega
        subst this; simp
    · simp [ev]
  have V := natOf_digits D.2
  unfold readPacked
  simp only [List.map_cons, List.map_nil, List.dropLast_concat, List.getLast?_append, List.getLast?_singleton, Option.some_or, Option.getD_some, a1, a2, a3, V, v]
  by_cases hn : n < 0
  · have : sg = true := by cases sg; exact absurd (hs rfl) (by omega); rfl
    subst this
    simp [hn]; omega
  · cases sg <;> simp [hn] <;> omega

/-! ## Binary -/

theorem get_binary {z : Nat} {sg : Bool} {b : Bytes} {n : Int} (hz : 0 < z) (h : Binary z sg b n) :
    (if (sg && decide (2 ^ (z * 8 - 1) ≤ number 256 (codes b))) = true then (number 256 (codes b) : Int) - (2 ^ (z * 8) : Nat)
      else (number 256 (codes b) : Int)) = n := by
  obtain ⟨_, v, r⟩ := h
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c1 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have c3 : ((2 : Int) ^ (8 * z - 1)) = ((2 ^ (8 * z - 1) : Nat) : Int) := by simp
  rw [c1] at v
  rw [c2, c3] at r
  rw [Nat.mul_comm z 8]
  generalize number 256 (codes b) = x at *
  cases sg
  · simp only [Bool.false_eq_true, ↓reduceIte, Bool.false_and] at r ⊢
    rw [ite_eq_right (by omega)] at v; omega
  · simp only [↓reduceIte, Bool.true_and, decide_eq_true_eq] at r ⊢
    split at v <;> split <;> omega

/-- **What the model reads in a numeric field is the number that its bytes hold**, in each of the thirteen formats. -/
theorem get_holds {d : Nat} {sg : Bool} {u : Usage} (hv : Valid d u) {b : Bytes} {n : Int} (h : Holds d sg u b n)
    (hs : sg = false → 0 ≤ n) (hd : native u = false → n.natAbs < 10 ^ d) :
    getNum d sg u (Kind.num d 0 sg u).size b = .ok n := by
  cases hb : binary u
  · by_cases hp : u = .comp3 ∨ u = .zcomp3
    · rcases hp with rfl | rfl
      · rw [get_comp3]; exact read_packed h hs (hd rfl)
      · rw [get_zcomp3]; exact read_packed h hs (hd rfl)
    · apply get_zoned _ h hs
      cases u <;> simp_all [binary, native]
  · have hz := size_pos d sg hb
    cases u <;> simp [binary, native] at hb <;> have B := get_binary hz h
    · simp only [getNum, natLE_number, List.reverse_reverse]; rw [B]
    · simp only [getNum, natLE_number]; rw [B]
    · simp only [getNum, natLE_number]; rw [B]
    · simp only [getNum, natLE_number, List.reverse_reverse]; rw [B]
      have := hd rfl
      simp [show ¬ 10 ^ d ≤ n.natAbs by omega]
    · simp only [getNum, natLE_number, List.reverse_reverse]; rw [B]

end Spec
