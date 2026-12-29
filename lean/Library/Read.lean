import Library.Written

/-! What the Python library reads in a numeric field is what the model reads, whatever the bytes. -/

namespace Library
open Core Spec

/-- The two ends are the same, for a whole number. `crash` is never the same as anything. -/
def SameInt : R Int → M Int → Prop
  | .ok a, .ok b => a = b
  | .error .cobol, .error (.model _) => True
  | _, _ => False

/-! ## Characters -/

theorem byteDigits_eq {b : Bytes} (h : b ≠ []) : byteDigits b = b.all Core.isDigit := by
  unfold byteDigits
  have : b.isEmpty = false := by simpa using h
  rw [this]
  simp only [Bool.not_false, Bool.true_and]
  congr 1

theorem char_back {n : Nat} (h : n < 256) : (Char.ofNat n).toNat = n := by
  have : ∀ n : Fin 256, (Char.ofNat n).toNat = n := by decide +kernel
  exact this ⟨n, h⟩

theorem digit_range {c : UInt8} (h : Core.isDigit c = true) : 48 ≤ c.toNat ∧ c.toNat ≤ 57 := by
  simp only [Core.isDigit, Bool.and_eq_true, decide_eq_true_eq, UInt8.le_iff_toNat_le] at h; exact h

theorem natOf_text (b : Bytes) : ∀ a, (b.map fun c => Char.ofNat c.toNat).foldl (fun n c => n * 10 + (c.toNat - 48)) a =
    b.foldl (fun n c => n * 10 + (c.toNat - 48)) a := by
  induction b with
  | nil => intro a; rfl
  | cons c b ih => intro a; simp only [List.map_cons, List.foldl_cons, char_back c.toNat_lt, ih]

theorem decode_digits {b : Bytes} (h : b.all Core.isDigit = true) : decode b = .ok (b.map fun c => Char.ofNat c.toNat) := by
  unfold decode
  rw [ite_eq_left]
  rw [List.all_eq_true] at h ⊢
  intro c hc; have := digit_range (h c hc); simp only [decide_eq_true_eq]; omega

theorem text_digits {b : Bytes} (hb : b ≠ []) (h : b.all Core.isDigit = true) : textDigits (b.map fun c => Char.ofNat c.toNat) = true := by
  unfold textDigits
  rw [List.all_eq_true] at h
  simp only [List.isEmpty_map, Bool.and_eq_true, Bool.not_eq_true', List.isEmpty_eq_false_iff, List.all_map, List.all_eq_true]
  refine ⟨hb, fun c hc => ?_⟩
  have := digit_range (h c hc)
  simp only [Function.comp, isFigure, char_back c.toNat_lt, Bool.and_eq_true, decide_eq_true_eq]; exact this

theorem bytesInt_digits {b : Bytes} (hb : b ≠ []) (h : b.all Core.isDigit = true) : bytesInt b = .ok (natOf b : Int) := by
  unfold bytesInt
  rw [decode_digits h]; simp only [bind, Except.bind, textInt, text_digits hb h, ↓reduceIte]
  congr 2; exact natOf_text b 0

/-- The end of `_get_num` for characters. -/
theorem finish_plus {b : Bytes} (hb : b ≠ []) :
    SameInt (if (!byteDigits b) = true then .error .cobol else bytesInt b) (readDigits false b) := by
  rw [byteDigits_eq hb]; unfold readDigits
  cases h : b.all Core.isDigit
  · exact True.intro
  · rw [bytesInt_digits hb h]; exact rfl

theorem finish_minus {b : Bytes} (hb : b ≠ []) {r : R Int} (h : ∀ t, bytesInt b = .ok t → r = .ok (-t)) :
    SameInt (if (!byteDigits b) = true then .error .cobol else r) (readDigits true b) := by
  rw [byteDigits_eq hb]; unfold readDigits
  cases k : b.all Core.isDigit
  · exact True.intro
  · rw [h _ (bytesInt_digits hb k)]; exact rfl

theorem popByte_first (c : UInt8) (r : Bytes) : popByte (c :: r) 0 = .ok (c.toNat, r) := rfl
theorem popByte_last (c : UInt8) (r : Bytes) : popByte (r ++ [c]) (-1) = .ok (c.toNat, r) := by
  unfold popByte
  rw [byteAt_last]
  have : (-1 : Int) + ((r ++ [c]).length : Int) = (r.length : Int) := by simp; omega
  simp only [bind, Except.bind, pure, Except.pure, show (-1 : Int) < 0 by decide, ↓reduceIte, this, Int.toNat_natCast]
  rw [List.eraseIdx_append_of_length_le (Nat.le_refl _)]; simp

theorem byteIn_byte (c : UInt8) (b : Bytes) : byteIn c.toNat b = .ok (b.contains c) := by
  unfold byteIn
  have := c.toNat_lt
  rw [ite_eq_right (by omega)]; simp

/-! ## The zones of IBM -/

def zoneFacts (c : UInt8) : Bool :=
  if (PLUS ++ MINUS).contains c then
    match placeOf (if MINUS.contains c then MINUS else PLUS) c.toNat with
    | .ok v => decide (0 ≤ 48 + v ∧ 48 + v ≤ 255) && unzone c == (MINUS.contains c, UInt8.ofNat (48 + v).toNat)
    | .error _ => false
  else unzone c == (false, c)

theorem zones_all : (List.range 256).all (fun i => zoneFacts (UInt8.ofNat i)) = true := by decide +kernel

theorem zone_facts (c : UInt8) : zoneFacts c = true := by
  have := List.all_eq_true.mp zones_all c.toNat (List.mem_range.mpr c.toNat_lt)
  simpa using this

theorem no_zone {c : UInt8} (h : (PLUS ++ MINUS).contains c = false) : unzone c = (false, c) := by
  have := zone_facts c; unfold zoneFacts at this; rw [h] at this; simpa using this

theorem a_zone {c : UInt8} (h : (PLUS ++ MINUS).contains c = true) :
    ∃ v, placeOf (if MINUS.contains c then MINUS else PLUS) c.toNat = .ok v ∧ (0 ≤ 48 + v ∧ 48 + v ≤ 255) ∧
      unzone c = (MINUS.contains c, UInt8.ofNat (48 + v).toNat) := by
  have := zone_facts c; unfold zoneFacts at this; rw [h] at this
  simp only [↓reduceIte] at this
  split at this
  · rename_i v e; simp only [Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at this; exact ⟨v, e, this.1, this.2⟩
  · exact absurd this (by decide)

/-! ## The sign over the digit, in GnuCOBOL -/

theorem over_digit (c : UInt8) : (decide ((112 : Int) ≤ c.toNat) && decide ((c.toNat : Int) ≤ 121)) = (112 ≤ c && c ≤ 121) := by
  simp only [UInt8.le_iff_toNat_le]
  congr 1 <;> rw [decide_eq_decide] <;> simp <;> omega

theorem under_digit {c : UInt8} (h : (112 ≤ c && c ≤ 121) = true) : (0 ≤ (c.toNat : Int) - 64 ∧ (c.toNat : Int) - 64 ≤ 255) ∧
    UInt8.ofNat ((c.toNat : Int) - 64).toNat = c - 64 := by
  have k : (List.range 256).all (fun i => !(112 ≤ UInt8.ofNat i && UInt8.ofNat i ≤ 121) ||
    UInt8.ofNat (((UInt8.ofNat i).toNat : Int) - 64).toNat == UInt8.ofNat i - 64) = true := by decide +kernel
  have := List.all_eq_true.mp k c.toNat (List.mem_range.mpr c.toNat_lt)
  simp only [UInt8.ofNat_toNat, h, Bool.not_true, Bool.false_or, beq_iff_eq] at this
  refine ⟨?_, this⟩
  simp only [Bool.and_eq_true, decide_eq_true_eq, UInt8.le_iff_toNat_le] at h
  have h1 := h.1; have := c.toNat_lt
  simp at h1; omega

/-! ## Binary -/

theorem fromBytes_eq (b : Bytes) (hb : 0 < b.length) (sg : Bool) (order : Bytes) (name : String)
    (h : name = "big" ∧ order = b.reverse ∨ name = "little" ∧ order = b) :
    fromBytes b name sg = .ok (if (sg && decide (2 ^ (b.length * 8 - 1) ≤ natLE order)) = true then (natLE order : Int) - (2 ^ (b.length * 8) : Nat) else natLE order) := by
  have ne : b ≠ [] := by intro h; subst h; simp at hb
  have c2 : ((2 : Int) ^ (8 * b.length)) = ((2 ^ (8 * b.length) : Nat) : Int) := by simp
  unfold fromBytes
  rcases h with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;>
    simp only [↓reduceIte, String.reduceEq, bind, Except.bind, pure, Except.pure, sumBytes_eq, Nat.mul_comm _ 8, c2, Bool.and_eq_true, decide_eq_true_eq, ne_eq, ne, not_false_eq_true, true_and]

/-! ## Half bytes -/

theorem half_digit {h : UInt8} (hh : h.toNat ≤ 15) : isFigure (Nat.digitChar h.toNat) = !(decide (9 < h)) ∧
    (h ≤ 9 → (Nat.digitChar h.toNat).toNat - 48 = (h + 48).toNat - 48) ∧
    ['c', 'd', 'f'].contains (Nat.digitChar h.toNat) = !(decide (h < 12) || h == 14) ∧
    (Nat.digitChar h.toNat = 'd' ↔ h = 13) ∧ (Nat.digitChar h.toNat = '0' ↔ h = 0) := by
  have k : ∀ i : Fin 16, isFigure (Nat.digitChar i) = !(decide (9 < UInt8.ofNat i)) ∧
      (UInt8.ofNat i ≤ 9 → (Nat.digitChar i).toNat - 48 = (UInt8.ofNat i + 48).toNat - 48) ∧
      ['c', 'd', 'f'].contains (Nat.digitChar i) = !(decide (UInt8.ofNat i < 12) || UInt8.ofNat i == 14) ∧
      (Nat.digitChar i = 'd' ↔ UInt8.ofNat i = 13) ∧ (Nat.digitChar i = '0' ↔ UInt8.ofNat i = 0) := by decide +kernel
  have := k ⟨h.toNat, by omega⟩
  simpa using this

/-- The characters of `b.hex()`, from the half bytes of the model. -/
def shown (ns : Bytes) : Text := ns.map fun h => Nat.digitChar h.toNat
def halfBytes (b : Bytes) : Bytes := b.flatMap fun c => [c / 16, c % 16]

theorem hex_shown (b : Bytes) : hex b = shown (halfBytes b) := by
  unfold hex shown halfBytes
  induction b with
  | nil => rfl
  | cons c b ih => simp only [List.flatMap_cons, List.map_append, ih]; simp [UInt8.toNat_div, UInt8.toNat_mod]

theorem halfBytes_small (b : Bytes) : ∀ h ∈ halfBytes b, h.toNat ≤ 15 := by
  intro h hh
  simp only [halfBytes, List.mem_flatMap, List.mem_cons, List.not_mem_nil, or_false] at hh
  obtain ⟨c, _, e⟩ := hh
  have := c.toNat_lt
  rcases e with rfl | rfl
  · rw [UInt8.toNat_div]; simp; omega
  · rw [UInt8.toNat_mod]; simp; omega

theorem halfBytes_length (b : Bytes) : (halfBytes b).length = 2 * b.length := by
  unfold halfBytes
  induction b with
  | nil => rfl
  | cons c b ih => simp only [List.flatMap_cons, List.length_append, ih, List.length_cons, List.length_nil]; omega

theorem slice_last {α : Type} (r : List α) (c : α) : slice (r ++ [c]) none (some (-1)) = r := by
  unfold slice edge
  have : min (r.length + 1) (-1 + ((r.length : Int) + 1)).toNat = r.length := by omega
  simp [this]

theorem textAt_last (r : Text) (c : Char) : textAt (r ++ [c]) (-1) = .ok [c] := by
  unfold textAt item
  have : (-1 : Int) + ((r ++ [c]).length : Int) = (r.length : Int) := by simp; omega
  simp only [show (-1 : Int) < 0 by decide, ↓reduceIte, this, show ¬ ((r.length : Int) < 0) by omega, Int.toNat_natCast, List.getElem?_concat_length]; rfl

theorem shown_digits {ns : Bytes} (hn : ns ≠ []) (hs : ∀ h ∈ ns, h.toNat ≤ 15) : textDigits (shown ns) = !(ns.any (9 < ·)) := by
  unfold textDigits shown
  have : (ns.map fun h => Nat.digitChar h.toNat).isEmpty = false := by simpa using hn
  rw [this, Bool.not_false, Bool.true_and, List.all_map, List.any_eq_not_all_not, Bool.not_not]
  clear this hn
  induction ns with
  | nil => rfl
  | cons h ns ih =>
    simp only [List.all_cons, ih fun x hx => hs x (List.mem_cons_of_mem _ hx), Function.comp]
    rw [(half_digit (hs h List.mem_cons_self)).1]

theorem shown_fold : ∀ {ns : Bytes}, (∀ h ∈ ns, h.toNat ≤ 15) → ns.any (9 < ·) = false → ∀ a,
    (shown ns).foldl (fun n c => n * 10 + (c.toNat - 48)) a = (ns.map (· + 48)).foldl (fun n c => n * 10 + (c.toNat - 48)) a
  | [], _, _, _ => rfl
  | h :: ns, hs, h9, a => by
    simp only [List.any_cons, Bool.or_eq_false_iff, decide_eq_false_iff_not] at h9
    have le : h ≤ 9 := UInt8.not_lt.mp h9.1
    have i := shown_fold (fun x hx => hs x (List.mem_cons_of_mem _ hx)) h9.2 (a * 10 + ((Nat.digitChar h.toNat).toNat - 48))
    simp only [shown, List.map_cons, List.foldl_cons] at i ⊢
    rw [i, (half_digit (hs h List.mem_cons_self)).2.1 le]

theorem shown_number {ns : Bytes} (hs : ∀ h ∈ ns, h.toNat ≤ 15) (h9 : ns.any (9 < ·) = false) : written (shown ns) = natOf (ns.map (· + 48)) :=
  shown_fold hs h9 0

/-! ## The formats -/

theorem split_last {b : Bytes} (h : b ≠ []) : ∃ p c, b = p ++ [c] := ⟨b.dropLast, b.getLast h, (List.dropLast_concat_getLast h).symm⟩

/-- What `_get_num` asks to the text of a packed field, with the answers of the model. -/
theorem half_bytes_read {ns : Bytes} (hl : 2 ≤ ns.length) (hs : ∀ h ∈ ns, h.toNat ≤ 15) :
    ∃ (c y : UInt8), textAt (shown ns) (-1) = .ok [Nat.digitChar c.toNat] ∧ ns.getLast?.getD 0 = c ∧
      textAt (shown ns) 0 = .ok [Nat.digitChar y.toNat] ∧ ns.dropLast.head? = some y ∧ y.toNat ≤ 15 ∧ c.toNat ≤ 15 ∧
      textDigits (slice (shown ns) none (some (-1))) = !(ns.dropLast.any (9 < ·)) ∧
      (ns.dropLast.any (9 < ·) = false → textInt (slice (shown ns) none (some (-1))) = .ok (natOf (ns.dropLast.map (· + 48)) : Int)) ∧
      textAt (slice (shown ns) none (some (-1))) 0 = .ok [Nat.digitChar y.toNat] := by
  obtain ⟨p, c, rfl⟩ := split_last (b := ns) (by intro h; subst h; simp at hl)
  have hp : p ≠ [] := by intro h; subst h; simp at hl
  have hsp : ∀ h ∈ p, h.toNat ≤ 15 := fun x hx => hs x (List.mem_append_left _ hx)
  have e : shown (p ++ [c]) = shown p ++ [Nat.digitChar c.toNat] := by simp [shown]
  have dig := shown_digits hp hsp
  obtain ⟨y, q, hq⟩ : ∃ y q, p = y :: q := by cases p with | nil => exact absurd rfl hp | cons y q => exact ⟨y, q, rfl⟩
  refine ⟨c, y, by rw [e, textAt_last], by simp, by rw [hq]; rfl, by rw [List.dropLast_concat, hq]; rfl, hsp y (by simp [hq]), hs c (by simp), ?_, ?_, by rw [e, slice_last, hq]; rfl⟩
  · rw [e, slice_last, List.dropLast_concat, dig]
  · rw [e, slice_last, List.dropLast_concat]
    intro h9
    unfold textInt; rw [dig, h9, shown_number hsp h9]; rfl

theorem forty_five : ([43, 45] : Bytes).contains 45 = true ∧ decide (((45 : UInt8).toNat : Int) = 45) = true := by decide

set_option hygiene false in
/-- The packed formats: `x` is the field, in EBCDIC on IBM. -/
macro "packed_case " x:term : tactic => `(tactic| (
  obtain ⟨c, y, a1, a2, a3, a4, hy, hc, a5, a6, _⟩ := half_bytes_read (ns := halfBytes $x)
    (by rw [halfBytes_length]; first | omega | (rw [show (toEbcdic b).length = b.length from List.length_map _]; omega)) (halfBytes_small _)
  have hc := half_digit hc
  have hy := half_digit hy
  have k1 : decide ([Nat.digitChar c.toNat] = ['d']) = (c == 13) := by
    rw [Bool.eq_iff_iff]; simp only [decide_eq_true_eq, List.cons.injEq, and_true, beq_iff_eq]; exact hc.2.2.2.1
  have k2 : decide ([Nat.digitChar y.toNat] ≠ ['0']) = (some y != some 0) := by
    rw [Bool.eq_iff_iff]; simp only [decide_eq_true_eq, ne_eq, List.cons.injEq, and_true, bne_iff_ne, Option.some.injEq]; exact not_congr hy.2.2.2.2
  unfold readPacked
  simp only [show ($x).flatMap (fun c => [c / 16, c % 16]) = halfBytes $x from rfl]
  simp only [hex_shown, a1, a2, a3, a4, a5, parity, even, charIn, hc.2.2.1, k1, k2, Bool.not_not]
  generalize halfBytes $x = ns at *
  cases h9 : ns.dropLast.any (9 < ·)
  · simp only [a6 h9]
    generalize hs : (decide (c < 12) || c == 14) = s
    have e : (false || decide (c < 12) || c == 14) = s := by rw [Bool.false_or]; exact hs
    simp only [e]
    cases s
    · cases d % 2 == 0 <;> cases some y != some 0 <;> cases c == 13 <;> cases sg <;> first | exact True.intro | exact rfl
    · exact True.intro
  · exact True.intro))

/-- **What `_get_num` reads is what the model reads**, in each of the fourteen formats and for all bytes, valid or not. -/
theorem get_num_same (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) (b : Bytes) (hb : b.length = (Kind.num d sc sg u).size) :
    SameInt (py_get_num f (format d sc sg u) b) (getNum d sg u (Kind.num d sc sg u).size b) := by
  have hz := bytes_pos d sc sg u hv.1
  have ne : b ≠ [] := by intro h; subst h; simp at hb; omega
  have parity : mod (d : Int) 2 = .ok ((d % 2 : Nat) : Int) := mod_nat d 2 (by decide)
  have even : decide (((d % 2 : Nat) : Int) = 0) = (d % 2 == 0) := by rw [Bool.eq_iff_iff]; simp; omega
  unfold py_get_num
  simp only [show (format d sc sg u).digits = (d : Int) from rfl, show (format d sc sg u).usage = usageName u from rfl,
    show (format d sc sg u).signed = sg from rfl]
  have hd := hv.1
  rw [← hb]
  cases u
  all_goals simp only [usageName, String.reduceEq, String.reduceBEq, decide_true, decide_false, Bool.or_false, Bool.or_true, Bool.not_true, Bool.false_eq_true, ↓reduceIte, pow_nat]
  all_goals simp only [bind, Except.bind, pure, Except.pure, ite_ok, absolute_eq, translate_to, throw, throwThe, MonadExceptOf.throw]
  case comp => rw [fromBytes_eq b (by omega) sg _ _ (.inl ⟨rfl, rfl⟩)]; exact rfl
  case compx => rw [fromBytes_eq b (by omega) sg _ _ (.inl ⟨rfl, rfl⟩)]; exact rfl
  case comp5 => rw [fromBytes_eq b (by omega) sg _ _ (.inr ⟨rfl, rfl⟩)]; exact rfl
  case index => rw [fromBytes_eq b (by omega) sg _ _ (.inr ⟨rfl, rfl⟩)]; exact rfl
  case zcomp5 =>
    have l : (toEbcdic b).length = b.length := List.length_map _
    rw [fromBytes_eq (toEbcdic b) (by omega) sg _ _ (.inl ⟨rfl, rfl⟩), l]; exact rfl
  case zcomp =>
    have l : (toEbcdic b).length = b.length := List.length_map _
    rw [fromBytes_eq (toEbcdic b) (by omega) sg _ _ (.inl ⟨rfl, rfl⟩), l]
    simp only [getNum]
    generalize (if (sg && decide (2 ^ (b.length * 8 - 1) ≤ natLE (toEbcdic b).reverse)) = true
      then (natLE (toEbcdic b).reverse : Int) - (2 ^ (b.length * 8) : Nat) else natLE (toEbcdic b).reverse) = n
    have e : decide ((n.natAbs : Int) ≥ 10 ^ d) = decide (10 ^ d ≤ n.natAbs) := by rw [decide_eq_decide, ten_cast]; omega
    rw [e]
    by_cases h : 10 ^ d ≤ n.natAbs <;> simp only [h, decide_true, decide_false, ↓reduceIte, Bool.false_eq_true]
    · exact True.intro
    · exact rfl
  case comp3 =>
    simp only [Kind.size] at hb
    rw [get_comp3]
    packed_case b
  case zcomp3 =>
    simp only [Kind.size] at hb
    rw [get_zcomp3]
    packed_case (toEbcdic b)
  case sepT =>
    obtain ⟨p, c, rfl⟩ := split_last ne
    have hp : p ≠ [] := by intro h; subst h; simp [Kind.size] at hb; omega
    simp only [popByte_last, byteIn_byte]
    by_cases h1 : c = 43
    · subst h1; exact (get_sepT d sg false _ p) ▸ finish_plus hp
    · by_cases h2 : c = 45
      · subst h2; simp only [forty_five, Bool.not_true, Bool.false_eq_true, ↓reduceIte]; exact (get_sepT d sg true _ p) ▸ finish_minus hp fun t h => by rw [h]
      · have : ([43, 45] : Bytes).contains c = false := by simp [h1, h2]
        rw [this]
        have e : getNum d sg .sepT (p ++ [c]).length (p ++ [c]) = bad "invalid sign" := by
          simp only [getNum, List.getLast?_concat]; split <;> simp_all
        rw [e]; exact True.intro
  case sepL =>
    obtain ⟨c, p, rfl⟩ : ∃ c p, b = c :: p := by cases b with | nil => exact absurd rfl ne | cons c p => exact ⟨c, p, rfl⟩
    have hp : p ≠ [] := by intro h; subst h; simp [Kind.size] at hb; omega
    simp only [popByte_first, byteIn_byte]
    by_cases h1 : c = 43
    · subst h1; exact (get_sepL d sg false _ p) ▸ finish_plus hp
    · by_cases h2 : c = 45
      · subst h2; simp only [forty_five, Bool.not_true, Bool.false_eq_true, ↓reduceIte]; exact (get_sepL d sg true _ p) ▸ finish_minus hp fun t h => by rw [h]
      · have : ([43, 45] : Bytes).contains c = false := by simp [h1, h2]
        rw [this]
        have e : getNum d sg .sepL (c :: p).length (c :: p) = bad "invalid sign" := by
          simp only [getNum]; split <;> simp_all
        rw [e]; exact True.intro
  case disp =>
    obtain ⟨p, c, rfl⟩ := split_last ne
    rw [get_disp]
    simp only [byteAt_last, over_digit, Bool.and_assoc]
    cases sg
    · exact finish_plus (by simp)
    · cases h : (112 ≤ c && c ≤ 121)
      · simp only [Bool.and_false, Bool.false_eq_true, ↓reduceIte]; exact finish_plus (by simp)
      · simp only [Bool.and_true, ↓reduceIte, setByte_last _ _ (under_digit h).1, (under_digit h).2]; exact finish_minus (by simp) fun t h => by rw [h]
  case lead =>
    obtain ⟨c, p, rfl⟩ : ∃ c p, b = c :: p := by cases b with | nil => exact absurd rfl ne | cons c p => exact ⟨c, p, rfl⟩
    rw [get_lead]
    simp only [byteAt_first, over_digit, Bool.and_assoc]
    cases sg
    · exact finish_plus (by simp)
    · cases h : (112 ≤ c && c ≤ 121)
      · simp only [Bool.and_false, Bool.false_eq_true, ↓reduceIte]; exact finish_plus (by simp)
      · simp only [Bool.and_true, ↓reduceIte, setByte_first _ _ (under_digit h).1, (under_digit h).2]; exact finish_minus (by simp) fun t h => by rw [h]
  case zdisp =>
    obtain ⟨p, c, rfl⟩ := split_last ne
    rw [get_zdisp]
    simp only [byteAt_last, byteIn_byte]
    cases sg
    · exact finish_plus (by simp)
    · cases h : (PLUS ++ MINUS).contains c
      · simp only [no_zone h, Bool.false_eq_true, ↓reduceIte]; exact finish_plus (by simp)
      · obtain ⟨v, b1, b2, b3⟩ := a_zone h
        simp only [↓reduceIte, b1, setByte_last _ _ b2, b3]
        cases MINUS.contains c
        · exact finish_plus (by simp)
        · exact finish_minus (by simp) fun t h => by rw [h]; rfl
  case zlead =>
    obtain ⟨c, p, rfl⟩ : ∃ c p, b = c :: p := by cases b with | nil => exact absurd rfl ne | cons c p => exact ⟨c, p, rfl⟩
    rw [get_zlead]
    simp only [byteAt_first, byteIn_byte]
    cases sg
    · exact finish_plus (by simp)
    · cases h : (PLUS ++ MINUS).contains c
      · simp only [no_zone h, Bool.false_eq_true, ↓reduceIte]; exact finish_plus (by simp)
      · obtain ⟨v, b1, b2, b3⟩ := a_zone h
        simp only [↓reduceIte, b1, setByte_first _ _ b2, b3]
        cases MINUS.contains c
        · exact finish_plus (by simp)
        · exact finish_minus (by simp) fun t h => by rw [h]; rfl

end Library
