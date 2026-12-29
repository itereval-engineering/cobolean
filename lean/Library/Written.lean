import Library.Bytes

/-! The bytes that the Python library writes in a numeric field are those of the model. -/

namespace Library
open Core Spec

/-- `n.to_bytes(size, order, signed=signed)` when the number fits. -/
theorem toBytes_eq {n : Int} {z : Nat} (hz : 0 < z) {sg : Bool}
    (h : if sg then -(2 ^ (8 * z - 1)) ≤ n ∧ n < 2 ^ (8 * z - 1) else 0 ≤ n ∧ n < 2 ^ (8 * z)) :
    toBytes n z "big" sg = .ok (leBytes z (n % (256 ^ z : Nat)).toNat).reverse ∧
    toBytes n z "little" sg = .ok (leBytes z (n % (256 ^ z : Nat)).toNat) := by
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c1 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have c3 : ((2 : Int) ^ (8 * z - 1)) = ((2 ^ (8 * z - 1) : Nat) : Int) := by simp
  have e : (if n < 0 then n + 2 ^ (8 * z) else n) = n % (256 ^ z : Nat) := by
    rw [c2, c3] at h
    rw [c2, h2]
    generalize 256 ^ z = p at *
    by_cases hn : n < 0
    · rw [ite_eq_left hn, ← Int.add_emod_right, Int.emod_eq_of_lt] <;> cases sg <;> simp at h <;> omega
    · rw [ite_eq_right hn, Int.emod_eq_of_lt] <;> cases sg <;> simp at h <;> omega
  unfold toBytes
  simp only [Int.toNat_natCast, e, smallFirst_eq]
  have no : ∀ P : Prop, P → ¬ ((z : Int) < 1 ∨ ¬ P) := fun P p c => c.elim (by omega) (fun q => q p)
  constructor <;> rw [ite_eq_right (no _ h)] <;> simp

theorem rjust_length {m w : Nat} (hw : 0 < w) (h : m < 10 ^ w) : (rjust (str m) w '0').length = w := by
  obtain ⟨ds, D, _, e, _⟩ := rjust_digits hw h; rw [e, figures, List.length_map, D.1]

theorem encoded {m w : Nat} (hw : 0 < w) (h : m < 10 ^ w) : encode (rjust (str m) w '0') = .ok (digitsOf m w) := by
  obtain ⟨ds, D, _, e, e'⟩ := rjust_digits hw h; rw [e, e', encode_figures D.2]

/-- The text of the packed digits and of the sign, once read by `bytes.fromhex`. -/
theorem packed {m z : Nat} (hz : 0 < z) (h : m < 10 ^ (z * 2 - 1)) {c : Char} {s : Nat} (hs : s ≤ 15) (hc : c = Nat.digitChar s) :
    fromHex (rjust (str m) (z * 2 - 1 : Nat) '0' ++ [c]) =
      .ok (packNibbles ((digitsOf m (z * 2 - 1)).map (· - 48) ++ [UInt8.ofNat s])) := by
  obtain ⟨ds, D, _, e, e'⟩ := rjust_digits (w := z * 2 - 1) (by omega) h
  have t : rjust (str m) (z * 2 - 1 : Nat) '0' ++ [c] = figures (ds ++ [s]) := by rw [e, hc]; simp [figures]
  rw [t, fromHex_pack z _ (by simp [D.1]; omega)]
  · rw [e', List.map_append, List.map_map]
    congr 3
    apply List.map_congr_left; intro x hx; exact (small_byte (D.2 x hx)).symm
  · intro x hx
    rcases List.mem_append.mp hx with h | h
    · have := D.2 x h; omega
    · simp at h; omega

/-! ## A byte of a field -/

theorem byteAt_first (c : UInt8) (r : Bytes) : byteAt (c :: r) 0 = .ok (c.toNat : Int) := rfl
theorem byteAt_last (c : UInt8) (r : Bytes) : byteAt (r ++ [c]) (-1) = .ok (c.toNat : Int) := by
  unfold byteAt item
  have : (-1 : Int) + ((r ++ [c]).length : Int) = (r.length : Int) := by simp; omega
  simp only [show (-1 : Int) < 0 by decide, ↓reduceIte, this, show ¬ ((r.length : Int) < 0) by omega, Int.toNat_natCast, List.getElem?_concat_length]; rfl

theorem setByte_first (c : UInt8) (r : Bytes) {v : Int} (h : 0 ≤ v ∧ v ≤ 255) : setByte (c :: r) 0 v = .ok (UInt8.ofNat v.toNat :: r) := by
  unfold setByte
  simp only [show ¬ ((0 : Int) < 0) by decide, ↓reduceIte]
  rw [ite_eq_right (by simp; omega)]; rfl
theorem setByte_last (c : UInt8) (r : Bytes) {v : Int} (h : 0 ≤ v ∧ v ≤ 255) : setByte (r ++ [c]) (-1) v = .ok (r ++ [UInt8.ofNat v.toNat]) := by
  unfold setByte
  have : (-1 : Int) + ((r ++ [c]).length : Int) = (r.length : Int) := by simp; omega
  simp only [show (-1 : Int) < 0 by decide, ↓reduceIte, this]
  rw [ite_eq_right (by simp; omega)]
  simp

/-- The byte that carries the sign, on IBM. -/
theorem zone_place : ∀ (neg : Bool) (d : Fin 10),
    (do let t ← byteAt (if neg then MINUS else PLUS) (((chr d).toNat : Int) - 48); pure (decide (0 ≤ t ∧ t ≤ 255), UInt8.ofNat t.toNat) : R _).toOption
      = some (true, zoneDigit neg (chr d)) := by decide +kernel

theorem zone_byte (neg : Bool) {d : Nat} (h : d ≤ 9) :
    ∃ v : Int, byteAt (if neg then MINUS else PLUS) (((chr d).toNat : Int) - 48) = .ok v ∧ (0 ≤ v ∧ v ≤ 255) ∧
      UInt8.ofNat v.toNat = zoneDigit neg (chr d) := by
  have := zone_place neg ⟨d, by omega⟩
  revert this
  cases byteAt (if neg then MINUS else PLUS) (((chr d).toNat : Int) - 48) with
  | error e => intro h; simp [bind, Except.bind, Except.toOption] at h
  | ok v => intro h; simp [bind, Except.bind, pure, Except.pure, Except.toOption] at h; exact ⟨v, rfl, h.1, h.2⟩

theorem high_byte {d : Nat} (h : d ≤ 9) : (0 ≤ ((chr d).toNat : Int) + 64 ∧ ((chr d).toNat : Int) + 64 ≤ 255) ∧
    UInt8.ofNat (((chr d).toNat : Int) + 64).toNat = chr d + 64 := by
  have : ∀ d : Fin 10, (0 ≤ ((chr d).toNat : Int) + 64 ∧ ((chr d).toNat : Int) + 64 ≤ 255) ∧
    UInt8.ofNat (((chr d).toNat : Int) + 64).toNat = chr d + 64 := by decide
  exact this ⟨d, by omega⟩

/-! ## The formats -/

theorem ite_ok' {α : Type} {c : Bool} (a b : α) : (if c = true then (Except.ok a : R α) else .ok b) = .ok (if c then a else b) := by split <;> rfl

theorem low_number (n : Int) (d : Nat) : mod (n.natAbs : Int) (10 ^ d) = .ok ((n.natAbs % 10 ^ d : Nat) : Int) := by
  rw [ten_cast]; exact mod_nat _ _ (ten_nat_ne d)

theorem native_number (n : Int) (z : Nat) : mod n (256 ^ z) = .ok (n % (256 ^ z : Nat)) := by
  have c1 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have hp : 0 < 256 ^ z := Nat.pow_pos (by decide)
  unfold mod
  rw [c1, ite_eq_right (by omega), Int.fmod_eq_emod_of_nonneg _ (by omega)]

theorem bytes_pos (d sc : Nat) (sg : Bool) (u : Usage) (hd : 0 < d) : 0 < (Kind.num d sc sg u).size := by
  cases u <;> simp only [Kind.size] <;> (repeat' split) <;> omega

theorem native_fits (x : Int) (z : Nat) : 0 ≤ x % (256 ^ z : Nat) ∧ x % (256 ^ z : Nat) < 2 ^ (8 * z) := by
  have h2 := two_bytes z
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have hp : 0 < 256 ^ z := Nat.pow_pos (by decide)
  rw [c2, h2]; exact ⟨Int.emod_nonneg _ (by omega), Int.emod_lt_of_pos _ (by omega)⟩

theorem reversed (b : Bytes) : ofEbcdic b.reverse = (ofEbcdic b).reverse := List.map_reverse

/-- The text of a packed number, in both formats. -/
theorem packed_number {m d : Nat} (h : m < 10 ^ d) (neg sg : Bool) :
    fromHex (rjust (str m) (((d / 2 + 1 : Nat) : Int) * 2 - 1) '0' ++ (if neg then "d" else if sg then "c" else "f").toList) =
      .ok (packNibbles ((digitsOf m ((d / 2 + 1) * 2 - 1)).map (· - 48) ++ [if neg then 13 else if sg then 12 else 15])) := by
  have w : ((d / 2 + 1 : Nat) : Int) * 2 - 1 = (((d / 2 + 1) * 2 - 1 : Nat) : Int) := by omega
  have b : m < 10 ^ ((d / 2 + 1) * 2 - 1) := Nat.lt_of_lt_of_le h (Nat.pow_le_pow_right (by decide) (by omega))
  rw [w]
  cases neg
  · cases sg
    · exact packed (c := 'f') (by omega) b (s := 15) (by decide) (by decide)
    · exact packed (c := 'c') (by omega) b (s := 12) (by decide) (by decide)
  · simp only [↓reduceIte]; exact packed (c := 'd') (by omega) b (s := 13) (by decide) (by decide)

/-- The two's complement of a number that the PICTURE allows. -/
theorem picture_bytes {d sc : Nat} (hd : d ≤ 18) (sg : Bool) {u : Usage} (hu : u = .comp ∨ u = .zcomp) {m : Nat} (h : m < 10 ^ d) (n : Int) :
    toBytes (if (decide (n < 0) && sg) = true then -(m : Int) else m) (Kind.num d sc sg u).size "big" sg =
      .ok (leBytes (Kind.num d sc sg u).size
        ((if (decide (n < 0) && sg && m != 0) = true then -(m : Int) else m) % (256 ^ (Kind.num d sc sg u).size : Nat)).toNat).reverse := by
  have hz : 0 < (Kind.num d sc sg u).size := Spec.size_pos d sg (u := u) (by rcases hu with rfl | rfl <;> rfl)
  have hf : 10 ^ d ≤ 2 ^ (8 * (Kind.num d sc sg u).size - 1) := picture_fits hd sg hu
  generalize (Kind.num d sc sg u).size = z at *
  have e : (if (decide (n < 0) && sg && m != 0) = true then -(m : Int) else m) = if (decide (n < 0) && sg) = true then -(m : Int) else m := by
    by_cases hm : m = 0
    · subst hm; simp
    · simp [hm]
  rw [e]
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have c3 : ((2 : Int) ^ (8 * z - 1)) = ((2 ^ (8 * z - 1) : Nat) : Int) := by simp
  refine (toBytes_eq hz ?_).1
  rw [c2, c3]
  cases sg <;> cases decide (n < 0) <;> simp <;> omega

/-- **The bytes that `_put_num` gives are those of the model**, in each of the fourteen formats and for every number. -/
theorem put_num_same (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) (n : Int) :
    py_put_num f (format d sc sg u) n = .ok (putNum d sg u (Kind.num d sc sg u).size n) := by
  have hz := bytes_pos d sc sg u hv.1
  unfold py_put_num
  simp only [show (format d sc sg u).digits = (d : Int) from rfl, show (format d sc sg u).usage = usageName u from rfl,
    show (format d sc sg u).signed = sg from rfl, show (format d sc sg u).size = ((Kind.num d sc sg u).size : Int) from rfl]
  have low := low_number n d
  have nat := native_number (if sg then n else (n.natAbs : Int)) (Kind.num d sc sg u).size
  have fit := native_fits (if sg then n else (n.natAbs : Int)) (Kind.num d sc sg u).size
  have hm := mod_ten_lt n.natAbs d
  have nz : decide (((n.natAbs % 10 ^ d : Nat) : Int) ≠ 0) = (n.natAbs % 10 ^ d != 0) := by
    by_cases h : n.natAbs % 10 ^ d = 0
    · rw [h]; rfl
    · rw [decide_eq_true (by omega)]; simp [h]
  have text := encoded hv.1 hm
  obtain ⟨ds, D, _, _, e⟩ := rjust_digits hv.1 hm
  obtain ⟨r, x, hr, hx, _⟩ := append_last D hv.1
  obtain ⟨y, q, hq, hy, _⟩ := cons_first D hv.1
  have ends : digitsOf (n.natAbs % 10 ^ d) d = r.map chr ++ [chr x] := by rw [e, hr]; simp
  have starts : digitsOf (n.natAbs % 10 ^ d) d = chr y :: q.map chr := by rw [e, hq]; simp
  have hb : binary u = true → d ≤ 18 := hv.2
  clear e hr hq D
  cases u
  all_goals simp only [usageName, String.reduceEq, String.reduceBEq, decide_true, decide_false, Bool.or_false, Bool.or_true, Bool.false_eq_true, ↓reduceIte, pow_nat]
  all_goals steps
  all_goals simp only [low, nat, nz, putNum]
  all_goals generalize n.natAbs % 10 ^ d = m at *
  all_goals generalize hneg : (decide (n < 0) && sg && m != 0) = neg
  case compx => rw [(toBytes_eq hz (sg := false) fit).1, Int.emod_emod_of_dvd _ (Int.dvd_refl _)]
  case comp5 => rw [(toBytes_eq hz (sg := false) fit).2, Int.emod_emod_of_dvd _ (Int.dvd_refl _)]
  case index => rw [(toBytes_eq hz (sg := false) fit).2, Int.emod_emod_of_dvd _ (Int.dvd_refl _)]
  case zcomp5 => rw [(toBytes_eq hz (sg := false) fit).1, Int.emod_emod_of_dvd _ (Int.dvd_refl _)]; simp only [translate_of, reversed]
  case comp => rw [picture_bytes (hb rfl) sg (.inl rfl) hm n, hneg]
  case zcomp => rw [picture_bytes (hb rfl) sg (.inr rfl) hm n, hneg]; simp only [translate_of, reversed]
  case comp3 => simp only [Kind.size]; rw [packed_number hm]
  case zcomp3 => simp only [Kind.size]; rw [packed_number hm]; simp only [translate_of]
  case sepT => cases neg <;> simp only [encode_append, text, ↓reduceIte, Bool.false_eq_true] <;> rfl
  case sepL => cases neg <;> simp only [encode_append, text, ↓reduceIte, Bool.false_eq_true] <;> rfl
  case disp =>
    simp only [text, ends, byteAt_last, setByte_last _ _ (high_byte hx).1, (high_byte hx).2, List.dropLast_concat, List.getLast?_concat, Option.getD_some, ite_ok]
  case lead =>
    simp only [text, starts, byteAt_first, setByte_first _ _ (high_byte hy).1, (high_byte hy).2, ite_ok]
    cases neg <;> rfl
  case zdisp =>
    obtain ⟨v, b1, b2, b3⟩ := zone_byte neg hx
    simp only [text, ends, byteAt_last, b1, setByte_last _ _ b2, b3, List.dropLast_concat, List.getLast?_concat, Option.getD_some, ite_ok]
  case zlead =>
    obtain ⟨v, b1, b2, b3⟩ := zone_byte neg hy
    simp only [text, starts, byteAt_first, b1, setByte_first _ _ b2, b3, ite_ok]
    cases sg <;> rfl

/-- The bytes that `Num` counts for a PICTURE are those of the model. -/
theorem size_same (f d sc : Nat) (sg : Bool) (u : Usage) : py_size f d (usageName u) = .ok ((Kind.num d sc sg u).size : Int) := by
  have half : floordiv (d : Int) 2 = .ok ((d / 2 : Nat) : Int) := floordiv_nat d 2 (by decide)
  unfold py_size
  cases u
  all_goals simp only [usageName, String.reduceBEq, Bool.or_false, Bool.or_true, Bool.false_eq_true, ↓reduceIte, Kind.size]
  all_goals simp only [bind, Except.bind, pure, Except.pure, ite_ok, half, decide_eq_true_eq]
  all_goals congr 1
  all_goals grind

end Library
