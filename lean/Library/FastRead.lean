import Library.Read

/-! The faster ways that the Python library has to read a number (`_value_of`, `_reader`) give what `_get_num` gives. -/

namespace Library
open Core Spec

/-- What a program gets for the whole number `n` read in a field with `sc` decimals. -/
def valueAt (sc : Nat) (n : Int) : Value := if sc = 0 then .int n else .decimal (decide (n < 0)) n.natAbs sc

/-- The general way: `Storage._load` in the mode `value`. -/
def slowRead (f : Nat) (k : Format) (b : Bytes) : R Value := do
  let v ← py_get_num f k b
  if k.scale ≠ 0 then scaleb (← decimal (.int v)) (-k.scale) else pure (.int v)

theorem slowRead_eq (f d sc : Nat) (sg : Bool) (u : Usage) (b : Bytes) :
    slowRead f (format d sc sg u) b = (py_get_num f (format d sc sg u) b).map (valueAt sc) := by
  unfold slowRead valueAt
  simp only [show (format d sc sg u).scale = (sc : Int) from rfl]
  cases py_get_num f (format d sc sg u) b with
  | error e => rfl
  | ok n =>
    by_cases h : sc = 0
    · subst h; rfl
    · simp [h, bind, Except.bind, decimal, scaleb, Except.map]

/-- The fast ways end with this. -/
theorem scaled (sc : Nat) (n : Int) (h : sc ≠ 0) :
    (do let t ← decimal (.int n); scaleb t (-(sc : Int)) : R Value) = .ok (valueAt sc n) := by
  simp [valueAt, h, bind, Except.bind, decimal, scaleb]

/-- When the model reads a number, `_get_num` reads it. -/
theorem get_ok (f : Nat) {d : Nat} (sc : Nat) {sg : Bool} {u : Usage} (hv : Valid d u) {b : Bytes} (hb : b.length = (Kind.num d sc sg u).size) {n : Int}
    (h : getNum d sg u (Kind.num d sc sg u).size b = .ok n) : py_get_num f (format d sc sg u) b = .ok n := by
  have := get_num_same f sc sg hv b hb
  rw [h] at this
  revert this
  cases py_get_num f (format d sc sg u) b with
  | ok a => intro h; exact congrArg _ h
  | error e => intro h; cases e <;> exact absurd h (by simp [SameInt])

/-! ## `Decimal` of a text -/

theorem figures_fold : ∀ {ds : List Nat}, (∀ d ∈ ds, d ≤ 9) → ∀ a,
    (figures ds).foldl (fun n c => n * 10 + (c.toNat - 48)) a = a * 10 ^ ds.length + number 10 ds
  | [], _, a => by simp [figures, number]
  | d :: ds, h, a => by
    have i := figures_fold (fun x hx => h x (List.mem_cons_of_mem _ hx)) (a * 10 + d)
    simp only [figures, List.map_cons, List.foldl_cons] at i ⊢
    rw [(figure (h d List.mem_cons_self)).2, show 48 + d - 48 = d by omega, i]
    simp only [number, List.length_cons, Nat.pow_succ]
    rw [Nat.add_mul, Nat.mul_assoc, Nat.mul_comm 10, Nat.add_assoc]

theorem written_figures {ds : List Nat} (h : ∀ d ∈ ds, d ≤ 9) : written (figures ds) = number 10 ds := by
  unfold written; rw [figures_fold h]; simp

theorem written_str (n : Nat) : textDigits (str n) = true ∧ written (str n) = n := by
  obtain ⟨ds, h1, h2, h3⟩ := toDigits_number n
  have e : (Nat.toDigits 10 n).length > 0 := Nat.length_toDigits_pos
  rw [str_nat, h3] at *
  constructor
  · unfold textDigits
    simp only [Bool.and_eq_true, Bool.not_eq_true', List.isEmpty_eq_false_iff, List.all_map, List.all_eq_true]
    exact ⟨by intro h; rw [h] at e; simp at e, fun d hd => (figure (h1 d hd)).1⟩
  · exact (written_figures h1).trans h2

theorem decimalText_eq {t : Text} (h : textDigits t = true) (sc : Nat) :
    decimalText (t ++ (['E', '-'] ++ str sc)) = .ok (.decimal false (written t) sc) := by
  have ⟨s1, s2⟩ := written_str sc
  have a : ∀ x ∈ t, isFigure x = true := by
    unfold textDigits at h; simp only [Bool.and_eq_true, List.all_eq_true] at h; exact h.2
  unfold decimalText
  rw [List.dropWhile_append_of_pos a, List.takeWhile_append_of_pos a]
  have e : isFigure 'E' = false := by decide
  simp only [List.cons_append, List.nil_append, List.dropWhile_cons, List.takeWhile_cons, e, Bool.false_eq_true, ↓reduceIte, List.append_nil, h, s1, s2, and_self]

/-! ## The last character, from a table -/

theorem signed_last_all : (List.range 256).all (fun i => let c := UInt8.ofNat i
    match get (c.toNat : Int) SIGNED_LAST with
    | some (s, v) => let over := 112 ≤ c && c ≤ 121; let c' := if over then c - 64 else c
      Core.isDigit c' && v == ((c'.toNat - 48 : Nat) : Int) && s == (if over then -1 else 1)
    | none => true) = true := by decide +kernel

theorem zone_last_all : (List.range 256).all (fun i => let c := UInt8.ofNat i
    match get (c.toNat : Int) ZONE_LAST with
    | some (s, v) => Core.isDigit (unzone c).2 && v == (((unzone c).2.toNat - 48 : Nat) : Int) && s == (if (unzone c).1 then -1 else 1)
    | none => true) = true := by decide +kernel

theorem signed_last {c : UInt8} {s v : Int} (h : get (c.toNat : Int) SIGNED_LAST = some (s, v)) :
    let over := 112 ≤ c && c ≤ 121; let c' := if over then c - 64 else c
    Core.isDigit c' = true ∧ v = ((c'.toNat - 48 : Nat) : Int) ∧ s = (if over then -1 else 1) := by
  have := List.all_eq_true.mp signed_last_all c.toNat (List.mem_range.mpr c.toNat_lt)
  simp only [UInt8.ofNat_toNat, h] at this
  rw [Bool.and_eq_true, Bool.and_eq_true, beq_iff_eq, beq_iff_eq] at this
  exact ⟨this.1.1, this.1.2, this.2⟩

theorem zone_last {c : UInt8} {s v : Int} (h : get (c.toNat : Int) ZONE_LAST = some (s, v)) :
    Core.isDigit (unzone c).2 = true ∧ v = (((unzone c).2.toNat - 48 : Nat) : Int) ∧ s = (if (unzone c).1 then -1 else 1) := by
  have := List.all_eq_true.mp zone_last_all c.toNat (List.mem_range.mpr c.toNat_lt)
  simp only [UInt8.ofNat_toNat, h, Bool.and_eq_true, beq_iff_eq] at this
  exact ⟨this.1.1, this.1.2, this.2⟩

/-- A digit has no sign. -/
theorem plain_digit {c : UInt8} (h : Core.isDigit c = true) : (112 ≤ c && c ≤ 121) = false ∧ unzone c = (false, c) := by
  have k : (List.range 256).all (fun i => let c := UInt8.ofNat i; !Core.isDigit c || (!(112 ≤ c && c ≤ 121) && unzone c == (false, c))) = true := by decide +kernel
  have := List.all_eq_true.mp k c.toNat (List.mem_range.mpr c.toNat_lt)
  simp only [UInt8.ofNat_toNat, h, Bool.not_true, Bool.false_or] at this
  rw [Bool.and_eq_true, Bool.not_eq_true', beq_iff_eq] at this
  exact this

theorem natOf_last (p : Bytes) (c : UInt8) : natOf (p ++ [c]) = natOf p * 10 + (c.toNat - 48) := by simp [natOf]

/-- The digits before the last one, `b"0"` if there is none. -/
theorem before_last {p : Bytes} (h : p = [] ∨ byteDigits p = true) :
    p.all Core.isDigit = true ∧ bytesInt (if p.isEmpty then [48] else p) = .ok (natOf p : Int) := by
  by_cases e : p = []
  · subst e; exact ⟨rfl, rfl⟩
  · have hd := h.resolve_left e
    rw [byteDigits_eq e] at hd
    have : p.isEmpty = false := by simpa using e
    rw [this]; exact ⟨hd, bytesInt_digits e hd⟩

theorem signed_digits (neg : Bool) {p : Bytes} {c : UInt8} (hp : p.all Core.isDigit = true) (hc : Core.isDigit c = true) :
    readDigits neg (p ++ [c]) = .ok ((if neg then -1 else 1) * ((natOf p : Int) * 10 + ((c.toNat - 48 : Nat) : Int))) := by
  unfold readDigits
  have : (p ++ [c]).all Core.isDigit = true := by simp [hp, hc]
  rw [this, natOf_last]
  cases neg <;> simp

/-! ## The functions prepared -/

/-- What `whole` gives for what `_get_num` gives: the whole number, or already the number with its decimals. -/
def Near (sc : Nat) (r : R Int) (w : R Value) : Prop := w = r.map Value.int ∨ w = r.map (valueAt sc)

theorem near_scaled {sc : Nat} (h : sc ≠ 0) {r : R Int} {w : R Value} (n : Near sc r w) :
    (w.bind fun v => if isInt v = true then (decimal v).bind (fun t => scaleb t (-(sc : Int))) else .ok v) = r.map (valueAt sc) := by
  rcases n with rfl | rfl
  · cases r with
    | error e => rfl
    | ok n => exact scaled sc n h
  · cases r with
    | error e => rfl
    | ok n => simp [Except.map, Except.bind, valueAt, h, isInt]

theorem near_same (sc : Nat) (r : R Int) : Near sc r (r.bind fun v => .ok (.int v)) := by left; cases r <;> rfl

theorem near_zero {r : R Int} {w : R Value} (n : Near 0 r w) : w = r.map (valueAt 0) := by
  rcases n with rfl | rfl <;> cases r <;> rfl

/-- The end of `_value_of`. -/
theorem prepared (f d sc : Nat) (sg : Bool) (u : Usage) (z : Nat) (w : Octets → R Value)
    (h : ∀ b : Bytes, b.length = z → Near sc (py_get_num f (format d sc sg u) b) (w b)) :
    ∃ g, (Except.ok (if (!decide ((sc : Int) ≠ 0)) = true then some w
        else some fun b => (w b).bind fun v => if isInt v = true then (decimal v).bind (fun t => scaleb t (-(sc : Int))) else .ok v) : R _) = .ok g ∧
      ∀ h, g = some h → ∀ b : Bytes, b.length = z → h b = slowRead f (format d sc sg u) b := by
  refine ⟨_, rfl, ?_⟩
  by_cases h0 : sc = 0
  · subst h0
    intro g e b hb
    injection (show some w = some g from e) with e
    subst e
    rw [slowRead_eq]; exact near_zero (h b hb)
  · intro g e b hb
    rw [ite_eq_right (by simpa using h0)] at e
    injection e with e
    subst e
    rw [slowRead_eq]; exact near_scaled h0 (h b hb)

/-- The decimals of the PICTURE as a text, if there are any. -/
def exponent (sc : Nat) : Option Text := if decide ((sc : Int) > 0) = true then some (['E', '-'] ++ str sc) else none

theorem exponent_zero : exponent 0 = none := rfl
theorem exponent_some {sc : Nat} (h : sc ≠ 0) : exponent sc = some (['E', '-'] ++ str sc) := by
  unfold exponent; rw [ite_eq_left (by simp; omega)]

/-- `Decimal(d + exponent) if exponent else int(d)` for digits. -/
theorem near_digits (sc : Nat) {t : Text} (h : textDigits t = true) {r : R Int} (hr : r = .ok (written t : Int)) {w : R Value}
    (hw : w = if Option.any (fun x => !List.isEmpty x) (exponent sc) = true then (held (exponent sc)).bind fun e => decimalText (t ++ e)
      else .ok (.int (written t))) : Near sc r w := by
  subst hr
  by_cases h0 : sc = 0
  · subst h0; left; rw [hw]; rfl
  · right
    rw [hw, exponent_some h0]
    refine (decimalText_eq h sc).trans ?_
    simp only [Except.map, valueAt, h0, ↓reduceIte]
    simp

/-- The function for characters: `r` is what `_get_num` gives, `table` tells the sign and the digit of the last character. -/
theorem near_characters (sc : Nat) (table : List (Int × (Int × Int))) {b : Bytes} {size : Nat} (hb : b.length = size) (h0 : b ≠ []) {r : R Int}
    (h1 : byteDigits b = true → r = .ok (natOf b : Int))
    (h2 : ∀ p c s v, b = p ++ [c] → get (c.toNat : Int) table = some (s, v) → p = [] ∨ byteDigits p = true → r = .ok (s * ((natOf p : Int) * 10 + v))) :
    Near sc r
      (if byteDigits b = true then
        if Option.any (fun x => !List.isEmpty x) (exponent sc) = true then
          (decode b).bind fun v => (held (exponent sc)).bind fun e => decimalText (v ++ e)
        else (bytesInt b).bind fun v => .ok (.int v)
      else (byteAt b (-1)).bind fun v =>
        if ((get v table).isSome && (decide ((size : Int) = 1) || byteDigits (slice b none (some (-1))))) = true then
          (held (get v table)).bind fun a =>
            (bytesInt (if (slice b none (some (-1))).isEmpty = true then [48] else slice b none (some (-1)))).bind fun n =>
              (held (get v table)).bind fun c => .ok (.int (a.1 * (n * 10 + c.2)))
        else r.bind fun v => .ok (.int v)) := by
  by_cases hd : byteDigits b = true
  · have all := (byteDigits_eq h0).symm.trans hd
    have e : written (b.map fun c => Char.ofNat c.toNat) = natOf b := natOf_text b 0
    refine near_digits sc (text_digits h0 all) ((h1 hd).trans (by rw [e])) ?_
    simp only [hd, ↓reduceIte, decode_digits all, bytesInt_digits h0 all, Except.bind, e]
  · obtain ⟨p, c, rfl⟩ := split_last h0
    simp only [hd, Bool.false_eq_true, ↓reduceIte, byteAt_last, slice_last, Except.bind]
    left
    cases g : get (c.toNat : Int) table with
    | none => cases r <;> rfl
    | some a =>
      by_cases hp : p = [] ∨ byteDigits p = true
      · have t : (decide ((size : Int) = 1) || byteDigits p) = true := by
          rcases hp with rfl | hp
          · have : size = 1 := by simpa using hb.symm
            simp [this]
          · simp [hp]
        have z := (before_last hp).2
        simp only [Option.isSome_some, Bool.true_and, t, ↓reduceIte, held, z]
        rw [h2 p c a.1 a.2 rfl g hp]; rfl
      · have t : (decide ((size : Int) = 1) || byteDigits p) = false := by
          have a1 : p ≠ [] := fun h => hp (.inl h)
          have a2 : byteDigits p = false := by simpa using fun h => hp (.inr h)
          have a3 : 0 < p.length := List.length_pos_iff.mpr a1
          have a4 : ¬ ((size : Int) = 1) := by simp at hb; omega
          simp [a2, a4]
        simp only [t, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
        cases r <;> rfl

theorem table_there : Option.any (fun x => !List.isEmpty x) (some TO_EBCDIC) = true := by decide +kernel
attribute [local irreducible] TO_EBCDIC

theorem unsigned_sign {h : UInt8} (hh : h.toNat ≤ 15) :
    ['c', 'f'].contains (Nat.digitChar h.toNat) = (!(decide (h < 12) || h == 14) && !(h == 13)) := by
  have k : ∀ i : Fin 16, ['c', 'f'].contains (Nat.digitChar i) =
      (!(decide (UInt8.ofNat i < 12) || UInt8.ofNat i == 14) && !(UInt8.ofNat i == 13)) := by decide +kernel
  have := k ⟨h.toNat, by omega⟩
  simpa using this

theorem textInt_written {t : Text} {n : Int} (h : textInt t = .ok n) : textDigits t = true ∧ (written t : Int) = n := by
  unfold textInt at h
  split at h
  · rename_i k; injection h with h; exact ⟨k, h⟩
  · exact nomatch h

/-- The function for packed digits: `x` is the field, in EBCDIC on IBM, and `r` what `_get_num` gives. -/
theorem near_packed (d sc : Nat) (sg : Bool) {x : Bytes} (hx : 0 < x.length) {r : R Int}
    (h : ∀ n, readPacked d sg (halfBytes x) = .ok n → r = .ok n) :
    Near sc r ((textAt (hex x) (-1)).bind fun s =>
      (if (!textDigits (slice (hex x) none (some (-1)))) = true then .ok true
        else (if decide (((d % 2 : Nat) : Int) = 0) = true then (textAt (slice (hex x) none (some (-1))) 0).bind fun v => .ok (decide (v ≠ ['0'])) else .ok false).bind fun v =>
          if v = true then .ok true else (charIn s (if sg = true then "cdf" else "cf").toList).bind fun v => .ok !v : R Bool).bind fun bad =>
      if bad = true then r.bind fun v => .ok (.int v)
      else if (Option.any (fun x => !List.isEmpty x) (exponent sc) && decide (s ≠ ['d'])) = true then
        (held (exponent sc)).bind fun e => decimalText (slice (hex x) none (some (-1)) ++ e)
      else (if decide (s = ['d']) = true then (textInt (slice (hex x) none (some (-1)))).bind fun v => .ok (-v)
        else textInt (slice (hex x) none (some (-1)))).bind fun v => .ok (.int v)) := by
  have even : decide (((d % 2 : Nat) : Int) = 0) = (d % 2 == 0) := by rw [Bool.eq_iff_iff]; simp; omega
  obtain ⟨c, y, a1, a2, a3, a4, hy, hc, a5, a6, a7⟩ := half_bytes_read (ns := halfBytes x) (by rw [halfBytes_length]; omega) (halfBytes_small _)
  have unsigned := unsigned_sign hc
  have hc := half_digit hc
  have hy := half_digit hy
  have k1 : decide ([Nat.digitChar c.toNat] = ['d']) = (c == 13) := by
    rw [Bool.eq_iff_iff]; simp only [decide_eq_true_eq, List.cons.injEq, and_true, beq_iff_eq]; exact hc.2.2.2.1
  have k2 : decide ([Nat.digitChar y.toNat] ≠ ['0']) = (some y != some 0) := by
    rw [Bool.eq_iff_iff]; simp only [decide_eq_true_eq, ne_eq, List.cons.injEq, and_true, bne_iff_ne, Option.some.injEq]; exact not_congr hy.2.2.2.2
  have k3 : decide ([Nat.digitChar c.toNat] ≠ ['d']) = !(c == 13) := by rw [← k1]; simp
  have signs : charIn [Nat.digitChar c.toNat] (if sg = true then "cdf" else "cf").toList = .ok (!(decide (c < 12) || c == 14) && (sg || !(c == 13))) := by
    cases sg
    · exact congrArg Except.ok unsigned
    · refine (congrArg Except.ok hc.2.2.1).trans ?_; simp
  unfold readPacked at h
  simp only [a2, a4] at h
  rw [hex_shown, a1, a5, a7]
  simp only [Except.bind, even, k2, signs, k1, k3]
  have left := near_same sc r
  cases h9 : (halfBytes x).dropLast.any (9 < ·)
  · have t := a6 h9
    have ⟨t1, t2⟩ := textInt_written t
    simp only [h9, Bool.false_or] at h
    simp only [t]
    have e : (if (d % 2 == 0) = true then (Except.ok (some y != some 0) : R Bool) else .ok false) = .ok (d % 2 == 0 && some y != some 0) := by
      cases d % 2 == 0 <;> rfl
    rw [e]
    cases hs : (decide (c < 12) || c == 14)
    · cases he : (d % 2 == 0 && some y != some 0)
      · simp only [hs, he] at h
        cases hc : c == 13
        · have h := h (natOf ((halfBytes x).dropLast.map (· + 48))) (by simp [hc])
          simp only [Bool.not_false, Bool.or_true, Bool.not_true, Bool.false_eq_true, ↓reduceIte, Bool.and_true]
          exact near_digits sc t1 (h.trans (by rw [t2])) (by rw [t2]; rfl)
        · cases sg
          · exact left
          · have h := h (-natOf ((halfBytes x).dropLast.map (· + 48))) (by simp [hc])
            left; rw [h]
            simp [Except.map]
      · exact left
    · cases d % 2 == 0 && some y != some 0 <;> exact left
  · exact left

/-- **The functions that `_value_of` prepares give what the general way gives**, for all bytes, valid or not. -/
theorem value_of_same (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) :
    ∃ g, py_value_of f (format d sc sg u) = .ok g ∧ ∀ h, g = some h → ∀ b : Bytes, b.length = (Kind.num d sc sg u).size →
      h b = slowRead f (format d sc sg u) b := by
  have hz := bytes_pos d sc sg u hv.1
  have parity : mod (d : Int) 2 = .ok ((d % 2 : Nat) : Int) := mod_nat d 2 (by decide)
  unfold py_value_of
  simp only [show (format d sc sg u).digits = (d : Int) from rfl, show (format d sc sg u).usage = usageName u from rfl,
    show (format d sc sg u).signed = sg from rfl, show (format d sc sg u).scale = (sc : Int) from rfl, show (format d sc sg u).size = ((Kind.num d sc sg u).size : Int) from rfl]
  cases u
  all_goals simp only [usageName, String.reduceEq, String.reduceBEq, decide_true, decide_false, Bool.or_false, Bool.or_true, Bool.false_eq_true, ↓reduceIte]
  all_goals simp only [bind, Except.bind, pure, Except.pure, ite_ok, parity]
  case sepT | sepL | zcomp | zcomp5 => exact ⟨_, rfl, fun _ h => nomatch h⟩
  case comp =>
    refine prepared f d sc sg _ _ _ fun b hb => .inl ?_
    unfold py_get_num; rfl
  case comp5 =>
    refine prepared f d sc sg _ _ _ fun b hb => .inl ?_
    unfold py_get_num; rfl
  case compx =>
    refine prepared f d sc sg _ _ _ fun b hb => .inl ?_
    unfold py_get_num; rfl
  case index =>
    refine prepared f d sc sg _ _ _ fun b hb => .inl ?_
    unfold py_get_num; rfl
  case disp =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    have ne : b ≠ [] := by intro h; subst h; simp at hb; omega
    refine near_characters sc _ hb ne (fun hd => get_ok f sc hv hb ?_) (fun p c s v e g hp => get_ok f sc hv hb ?_)
    · rw [byteDigits_eq ne] at hd
      obtain ⟨p, c, rfl⟩ := split_last ne
      have hc : Core.isDigit c = true := by simp at hd; exact hd.2
      rw [get_disp, Bool.and_assoc, (plain_digit hc).1, Bool.and_false]
      simp only [Bool.false_eq_true, ↓reduceIte, readDigits, hd]
    · subst e
      cases sg
      · exact absurd g (by simp [get])
      · have ⟨a1, a2, a3⟩ := signed_last (c := c) g
        rw [get_disp, Bool.and_assoc, Bool.true_and]
        cases o : (112 ≤ c && c ≤ 121) <;> simp only [o, Bool.false_eq_true, ↓reduceIte] at a1 a2 a3 ⊢ <;>
          rw [signed_digits _ (before_last hp).1 a1, a2, a3] <;> rfl
  case zdisp =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    have ne : b ≠ [] := by intro h; subst h; simp at hb; omega
    refine near_characters sc _ hb ne (fun hd => get_ok f sc hv hb ?_) (fun p c s v e g hp => get_ok f sc hv hb ?_)
    · rw [byteDigits_eq ne] at hd
      obtain ⟨p, c, rfl⟩ := split_last ne
      have hc : Core.isDigit c = true := by simp at hd; exact hd.2
      rw [get_zdisp, (plain_digit hc).2, ite_self]
      simp only [Bool.false_eq_true, ↓reduceIte, readDigits, hd]
    · subst e
      cases sg
      · exact absurd g (by simp [get])
      · have ⟨a1, a2, a3⟩ := zone_last (c := c) g
        rw [get_zdisp, ite_eq_left rfl, signed_digits _ (before_last hp).1 a1, a2, a3]
  case lead =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    have ne : b ≠ [] := by intro h; subst h; simp at hb; omega
    refine near_characters sc _ hb ne (fun hd => get_ok f sc hv hb ?_) (fun p c s v e g hp => absurd g ?_)
    · rw [byteDigits_eq ne] at hd
      obtain ⟨c, p, rfl⟩ : ∃ c p, b = c :: p := by cases b with | nil => exact absurd rfl ne | cons c p => exact ⟨c, p, rfl⟩
      have hc : Core.isDigit c = true := by simp only [List.all_cons, Bool.and_eq_true] at hd; exact hd.1
      rw [get_lead, Bool.and_assoc, (plain_digit hc).1, Bool.and_false]
      simp only [Bool.false_eq_true, ↓reduceIte, readDigits, hd]
    · rw [ite_eq_left (by rw [Bool.or_eq_true]; exact .inr rfl)]; exact fun h => nomatch h
  case zlead =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    have ne : b ≠ [] := by intro h; subst h; simp at hb; omega
    refine near_characters sc _ hb ne (fun hd => get_ok f sc hv hb ?_) (fun p c s v e g hp => absurd g ?_)
    · rw [byteDigits_eq ne] at hd
      obtain ⟨c, p, rfl⟩ : ∃ c p, b = c :: p := by cases b with | nil => exact absurd rfl ne | cons c p => exact ⟨c, p, rfl⟩
      have hc : Core.isDigit c = true := by simp only [List.all_cons, Bool.and_eq_true] at hd; exact hd.1
      rw [get_zlead, (plain_digit hc).2, ite_self]
      simp only [Bool.false_eq_true, ↓reduceIte, readDigits, hd]
    · rw [ite_eq_left (by rw [Bool.or_eq_true]; exact .inr rfl)]; exact fun h => nomatch h
  case comp3 =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    exact near_packed d sc sg (by omega) fun n h => get_ok f sc hv hb ((get_comp3 ..).trans h)
  case zcomp3 =>
    refine prepared f d sc sg _ _ _ fun b hb => ?_
    simp only [held, translate_to, table_there, ↓reduceIte]
    exact near_packed d sc sg (by rw [show (toEbcdic b).length = b.length from List.length_map _]; omega)
      fun n h => get_ok f sc hv hb ((get_zcomp3 ..).trans h)

/-! ## The last number read -/

/-- What `last` holds: nothing yet, or bytes of the size of the field with what the general way reads in them. -/
def Good (f : Nat) (k : Format) (z : Nat) (last : Octets × Value) : Prop :=
  last.1 = [] ∨ last.1.length = z ∧ slowRead f k last.1 = .ok last.2

/-- The bytes of a field at `off`. -/
def field (m : Bytearray) (off z : Nat) : Bytes := (m.take (off + z)).drop off

theorem field_length {m : Bytearray} {off z : Nat} (h : off + z ≤ m.length) : (field m off z).length = z := by
  unfold field; simp; omega

theorem slice_field {m : Bytearray} {off z : Nat} (h : off + z ≤ m.length) :
    slice m (some (off : Int)) (some ((off : Int) + z)) = field m off z := by
  unfold slice edge field
  simp only [Option.elim_some]
  rw [ite_eq_right (by omega), ite_eq_right (by omega)]
  congr 1
  · omega
  · congr 1; omega

/-- **A field read through `_reader`** gives what the general way reads in its bytes at that time, does not change the memory, and
leaves in `last` what the next read can rely on, even when it stops. -/
theorem reader_same (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) :
    let k := format d sc sg u
    let z := (Kind.num d sc sg u).size
    ∃ g, py_reader f k = .ok g ∧ ∀ load, g = some load → ∀ (off : Nat) (m : Memory), off + z ≤ m.mem.length → Good f k z m.last →
      (load off m).1 = slowRead f k (field m.mem off z) ∧ (load off m).2.mem = m.mem ∧ Good f k z (load off m).2.last := by
  intro k z
  obtain ⟨v, hf, hs⟩ := value_of_same f sc sg hv
  unfold py_reader
  rw [show k = format d sc sg u from rfl, hf]
  simp only [bind, Except.bind, pure, Except.pure, show (format d sc sg u).size = (z : Int) from rfl]
  cases v with
  | none => exact ⟨_, rfl, fun _ h => nomatch h⟩
  | some w =>
    refine ⟨_, rfl, ?_⟩
    intro load e off m ho hg
    injection e with e
    subst e
    have hl := field_length ho
    have hz : 0 < z := bytes_pos d sc sg u hv.1
    have hw := hs w rfl (field m.mem off z) hl
    simp only [memory, lastBytes, lastValue, setLastBytes, setLastValue, lift, held, slice_field ho]
    by_cases c : field m.mem off z = m.last.1
    · simp only [c, ne_eq, not_true_eq_false, decide_false, Bool.false_eq_true, ↓reduceIte]
      refine ⟨?_, rfl, hg⟩
      rcases hg with h | h
      · rw [c, h] at hl; simp at hl; omega
      · exact h.2.symm
    · simp only [c, ne_eq, not_false_eq_true, decide_true, ↓reduceIte, hw]
      cases r : slowRead f (format d sc sg u) (field m.mem off z) with
      | error e => exact ⟨rfl, rfl, hg⟩
      | ok a => exact ⟨rfl, rfl, .inr ⟨hl, r⟩⟩

end Library
