import Spec.Reading

/-!
Storing a calculated number in a field and reading it back: the theorems to read first.

`putKind` is the function of the model that stores a value, `getKind` the one that reads it. The word `m` tells how the
statement stores: `move` (MOVE, and COMPUTE without any option), `round` (ROUNDED), `check` (ON SIZE ERROR),
`checkround` (both).
-/

namespace Spec
open Core

/-! ## The memory -/

theorem toList_go (a : ByteArray) (i : Nat) (r : List UInt8) :
    ByteArray.toList.loop a i r = r.reverse ++ a.data.toList.drop i := by
  induction h : a.size - i generalizing i r with
  | zero =>
    unfold ByteArray.toList.loop
    have : a.data.toList.length ≤ i := by simp only [Array.length_toList]; show a.size ≤ i; omega
    simp [show ¬ i < a.size by omega, List.drop_eq_nil_of_le this]
  | succ k ih =>
    unfold ByteArray.toList.loop
    have hi : i < a.size := by omega
    have hi' : i < a.data.toList.length := by simpa using hi
    simp only [hi, ↓reduceIte]
    rw [ih _ _ (by omega), List.drop_eq_getElem_cons hi']
    have : a.get! i = a.data.toList[i] := by
      have : a.get! i = a.data[i]! := rfl
      rw [this, getElem!_pos a.data i hi]; simp
    simp [this]

theorem toList_data (a : ByteArray) : a.toList = a.data.toList := by
  unfold ByteArray.toList; rw [toList_go]; simp

theorem read_eq (st : St) (o k : Nat) : st.read o k = (st.mem.data.toList.drop o).take k := by
  unfold St.read
  rw [toList_data, ByteArray.data_extract, Array.toList_extract, List.extract_eq_take_drop]
  congr 1; omega

theorem write_data (st : St) (o : Nat) (b : Bytes) :
    (st.write o b).mem.data.toList = st.mem.data.toList.take o ++ b ++ st.mem.data.toList.drop (o + b.length) := by
  unfold St.write
  simp [ByteArray.copySlice_eq_append, ByteArray.data_extract, Array.toList_extract]
  rw [List.take_of_length_le (by simp)]

/-- The bytes that were just written. -/
theorem read_written (st : St) (o : Nat) (b : Bytes) (h : o + b.length ≤ st.mem.size) : (st.write o b).read o b.length = b := by
  have h' : o ≤ st.mem.data.toList.length := by simp only [Array.length_toList]; show o ≤ st.mem.size; omega
  have l : (st.mem.data.toList.take o).length = o := by rw [List.length_take]; omega
  rw [read_eq, write_data, List.append_assoc, List.drop_left' l]; simp

/-- The other fields do not change. -/
theorem read_elsewhere (st : St) (o : Nat) (b : Bytes) (h : o + b.length ≤ st.mem.size) (o' k : Nat)
    (ap : o' + k ≤ o ∨ o + b.length ≤ o') : (st.write o b).read o' k = st.read o' k := by
  have h' : o + b.length ≤ st.mem.data.toList.length := by simp only [Array.length_toList]; exact h
  rw [read_eq, read_eq, write_data]
  apply List.ext_getElem?
  intro i
  simp only [List.getElem?_take, List.getElem?_drop, List.getElem?_append, List.length_append, List.length_take]
  split
  · have hm : min o st.mem.data.toList.length = o := by omega
    rw [hm]
    rcases ap with a | a
    · simp [show o' + i < o + b.length by omega, show o' + i < o by omega]
    · simp only [show ¬ o' + i < o + b.length by omega, ↓reduceIte]
      congr 1; omega
  · rfl

/-! ## Bytes written -/

theorem holds_length {d : Nat} {sg : Bool} {u : Usage} (hv : Valid d u) {b : Bytes} {n : Int} (h : Holds d sg u b n) :
    b.length = (Kind.num d 0 sg u).size := by
  have E : ∀ b : Bytes, (toEbcdic b).length = b.length := fun b => List.length_map _
  have Z : ∀ {z p g l} {b : Bytes}, Zoned z p g l d b n → b.length = d := by
    intro z p g l b ⟨ds, D, _, h⟩
    rw [← codes_length, ← D.1]
    cases l
    · obtain ⟨r, x, h1, h2⟩ := h; rw [h1, h2]; simp
    · obtain ⟨x, r, h1, h2⟩ := h; rw [h1, h2]; simp
  have S : ∀ {l} {b : Bytes}, Separate l d b n → b.length = d + 1 := by
    intro l b ⟨ds, D, _, h⟩
    rw [← codes_length, h]
    cases l <;> simp [D.1]
  have P : ∀ {b : Bytes}, Packed (d / 2 + 1) sg b n → b.length = d / 2 + 1 := by
    intro b ⟨ds, D, _, h⟩
    have a := congrArg List.length h
    have : ∀ b : Bytes, (halves b).length = 2 * b.length := by
      intro b; unfold halves codes
      induction b with
      | nil => rfl
      | cons c b ih => simp only [List.map_cons, List.flatMap_cons, List.length_append, ih]; simp; omega
    rw [this] at a; simp [D.1] at a; omega
  cases u
  · exact Z h
  · exact Z h
  · exact S h
  · exact S h
  · exact P h
  · exact h.1
  · have := h.1; rwa [List.length_reverse] at this
  · have := h.1; rwa [List.length_reverse] at this
  · exact h.1
  · have := Z h; rwa [E] at this
  · have := Z h; rwa [E] at this
  · have := P h; rwa [E] at this
  · have := h.1; rwa [E] at this
  · have := h.1; rwa [E] at this

theorem kept_unsigned (d : Nat) (u : Usage) (n : Int) : 0 ≤ kept d false u n := by
  unfold kept; simp only [Bool.false_eq_true, ↓reduceIte]; split <;> omega

theorem kept_lt {d : Nat} {sg : Bool} {u : Usage} (h : native u = false) (n : Int) : (kept d sg u n).natAbs < 10 ^ d := by
  rw [(kept_decimal h n).1]; exact mod_ten_lt _ _

/-- What was written is read back. -/
theorem get_put {d : Nat} {u : Usage} (hv : Valid d u) (sg : Bool) (n : Int) :
    getNum d sg u (Kind.num d 0 sg u).size (putNum d sg u (Kind.num d 0 sg u).size n) = .ok (kept d sg u n) :=
  get_holds hv (put_holds hv sg n) (fun h => by subst h; exact kept_unsigned d u n) (fun h => kept_lt h n)

/-! ## The theorems -/

/-- The whole number that the statement tries to store: the exact number at the decimals of the field, cut or rounded. -/
def Aimed (m : Store) : Rat → Int → Prop := if m = .round ∨ m = .checkround then Rounded else Cut

/-- The statement has ON SIZE ERROR. -/
def Checked (m : Store) : Prop := m = .check ∨ m = .checkround

instance (m : Store) : Decidable (Checked m) := by unfold Checked; infer_instance

/-- The way the model computes it. -/
def aim (m : Store) (n : Int) (s sc : Nat) : Int :=
  let (w, t) := if m = .round ∨ m = .checkround then round n s sc else (n, s)
  shift w t sc

theorem aim_aimed (m : Store) (n : Int) (s sc : Nat) : Aimed m (value n s * 10 ^ sc) (aim m n s sc) := by
  unfold aim Aimed
  by_cases h : m = .round ∨ m = .checkround
  · simp only [h, ↓reduceIte]; exact round_rounded n s sc
  · simp only [h, ↓reduceIte]; exact shift_cut n s sc

theorem Aimed.unique {m : Store} {y : Rat} {p q : Int} (hp : Aimed m y p) (hq : Aimed m y q) : p = q := by
  unfold Aimed at *
  split at hp <;> rename_i h <;> simp only [h, ↓reduceIte] at hq
  · exact hp.unique hq
  · exact hp.unique hq

theorem fits_iff (d sc : Nat) (sg : Bool) (u : Usage) (n : Int) :
    fits d sg u (Kind.num d sc sg u).size n = true ↔ Fits d sg u n := by
  unfold fits Fits
  have : (Kind.num d sc sg u).size = (Kind.num d 0 sg u).size := rfl
  rw [this, Nat.mul_comm]
  cases u <;> simp [native]

theorem put_kind (st : St) (d sc : Nat) (sg : Bool) (u : Usage) (off : Nat) {m : Store} (n : Int) (s : Nat) :
    putKind st (.num d sc sg u) off m (.num n s) =
      if Checked m ∧ fits d sg u (Kind.num d sc sg u).size (aim m n s sc) = false then .error .size
      else if n < 0 ∧ sg ∧ (u ≠ .comp ∧ u ≠ .comp5 ∧ u ≠ .compx ∧ u ≠ .index ∧ u ≠ .zcomp ∧ u ≠ .zcomp5)
          ∧ (aim m n s sc).natAbs % 10 ^ d = 0 ∧ (m = .move ∨ m = .round ∧ aim m n s sc ≠ 0) then bad "negative zero"
      else if (u = .comp ∨ u = .compx) ∧ m = .move ∧ 2 ^ 64 ≤ (aim m n s sc).natAbs then bad "binary overflow"
      else .ok (st.write off (putNum d sg u (Kind.num d sc sg u).size (aim m n s sc))) := by
  cases m <;> simp [putKind, aim, Checked]

/-- **ON SIZE ERROR happens exactly when the result does not fit**: when the exact number, cut or rounded at the decimals of
the field, has more digits than the PICTURE (or than the bytes of a COMP-5 field). -/
theorem size_error_iff (st : St) {d sc : Nat} {sg : Bool} {u : Usage} (off : Nat) {m : Store} {n : Int} {s : Nat} :
    putKind st (.num d sc sg u) off m (.num n s) = .error .size ↔
      Checked m ∧ ∃ q, Aimed m (value n s * 10 ^ sc) q ∧ ¬ Fits d sg u q := by
  have A := aim_aimed m n s sc
  have F := fits_iff d sc sg u (aim m n s sc)
  rw [put_kind]
  have right : (Checked m ∧ ∃ q, Aimed m (value n s * 10 ^ sc) q ∧ ¬ Fits d sg u q) ↔
      (Checked m ∧ fits d sg u (Kind.num d sc sg u).size (aim m n s sc) = false) := by
    constructor
    · rintro ⟨h, q, hq, hf⟩
      rw [hq.unique A, ← F] at hf
      exact ⟨h, by simpa using hf⟩
    · rintro ⟨h, hf⟩
      exact ⟨h, _, A, by rw [← F, hf]; decide⟩
  rw [right]
  constructor
  · intro h
    split at h
    · assumption
    · split at h
      · simp [bad] at h
      · split at h <;> simp [bad] at h
  · intro h; rw [ite_eq_left h]

/-- **A number is stored as COBOL says, and nothing else changes.** When the store succeeds:
- the whole number `q` it aims at is the exact number, cut or rounded once at the decimals of the field;
- the field then holds what it can keep of `q`, in the format of its USAGE;
- reading the field gives that number;
- with ON SIZE ERROR, `q` fits;
- every byte outside the field is as before. -/
theorem stored {st st' : St} {d sc : Nat} {sg : Bool} {u : Usage} (hv : Valid d u) {off : Nat} {m : Store} {n : Int} {s : Nat}
    (room : off + (Kind.num d sc sg u).size ≤ st.mem.size) (h : putKind st (.num d sc sg u) off m (.num n s) = .ok st') :
    ∃ q, Aimed m (value n s * 10 ^ sc) q ∧
      Holds d sg u (st'.read off (Kind.num d sc sg u).size) (kept d sg u q) ∧
      getKind st' (.num d sc sg u) off = .ok (kept d sg u q) ∧
      (Checked m → Fits d sg u q) ∧
      ∀ o k, o + k ≤ off ∨ off + (Kind.num d sc sg u).size ≤ o → st'.read o k = st.read o k := by
  refine ⟨aim m n s sc, aim_aimed m n s sc, ?_⟩
  have F := fits_iff d sc sg u (aim m n s sc)
  rw [put_kind] at h
  replace room : off + (Kind.num d 0 sg u).size ≤ st.mem.size := room
  show Holds d sg u (st'.read off (Kind.num d 0 sg u).size) _ ∧ _ ∧ _ ∧
    ∀ o k, o + k ≤ off ∨ off + (Kind.num d 0 sg u).size ≤ o → _
  split at h
  · simp at h
  · rename_i hc
    split at h
    · simp [bad] at h
    · split at h
      · simp [bad] at h
      · simp only [Except.ok.injEq] at h
        have h : st.write off (putNum d sg u (Kind.num d 0 sg u).size (aim m n s sc)) = st' := h
        subst h
        have H := put_holds hv sg (aim m n s sc)
        have L := holds_length hv H
        generalize hb : putNum d sg u (Kind.num d 0 sg u).size (aim m n s sc) = b at *
        have R := read_written st off b (by omega)
        rw [L] at R
        refine ⟨by rw [R]; exact H, ?_, fun hm => F.mp ?_, fun o k ap => read_elsewhere st off b (by omega) o k (by omega)⟩
        · show getNum d sg u (Kind.num d 0 sg u).size (St.read _ off (Kind.num d 0 sg u).size) = _
          rw [R, ← hb]; exact get_put hv sg _
        · cases hf : fits d sg u (Kind.num d sc sg u).size (aim m n s sc)
          · exact absurd ⟨hm, hf⟩ hc
          · rfl

/-- With ON SIZE ERROR, a result that fits is always stored: the model never stops there. -/
theorem checked_succeeds (st : St) {d sc : Nat} {sg : Bool} {u : Usage} (off : Nat) {m : Store} (hm : Checked m) {n : Int} {s : Nat}
    (h : ∃ q, Aimed m (value n s * 10 ^ sc) q ∧ Fits d sg u q) : ∃ st', putKind st (.num d sc sg u) off m (.num n s) = .ok st' := by
  obtain ⟨q, a, f⟩ := h
  rw [a.unique (aim_aimed m n s sc), ← fits_iff d sc sg u] at f
  rw [put_kind]
  rcases hm with rfl | rfl <;> simp [f]

/-- **With ON SIZE ERROR and an S in the PICTURE, no money is lost silently**: after a store that succeeds, the field is worth
the exact number, cut or rounded once at its decimals. -/
theorem stored_checked {st st' : St} {d sc : Nat} {u : Usage} (hv : Valid d u) {off : Nat} {m : Store} (hm : Checked m) {n : Int} {s : Nat}
    (room : off + (Kind.num d sc true u).size ≤ st.mem.size) (h : putKind st (.num d sc true u) off m (.num n s) = .ok st') :
    ∃ q, Aimed m (value n s * 10 ^ sc) q ∧ getKind st' (.num d sc true u) off = .ok q := by
  obtain ⟨q, a, _, g, f, _⟩ := stored hv room h
  rw [kept_id hv (f hm) (fun h => nomatch h)] at g
  exact ⟨q, a, g⟩

/-- **COMPUTE X ROUNDED = A / B ON SIZE ERROR ...**: X receives the exact fraction A / B, rounded once, halves away from
zero. The quotient of 38 decimals in between has no effect. -/
theorem divided_and_rounded {st st' : St} {d sc : Nat} {u : Usage} (hv : Valid d u) (hsc : sc < 38) {off : Nat} {n b : Int} {s t : Nat} (hb : b ≠ 0)
    (room : off + (Kind.num d sc true u).size ≤ st.mem.size)
    (h : (do putKind st (.num d sc true u) off .checkround (← div (.num n s) (.num b t))) = .ok st') :
    ∃ q, Rounded (value n s / value b t * 10 ^ sc) q ∧ getKind st' (.num d sc true u) off = .ok q := by
  obtain ⟨x, y, e, r⟩ := div_then_round (n := n) (m := b) (s := s) (t' := t) hb hsc
  rw [e] at h
  obtain ⟨q, a, g⟩ := stored_checked hv (.inr rfl) room h
  have : q = aim .checkround x y sc := a.unique (aim_aimed _ _ _ _)
  subst this
  exact ⟨_, r, g⟩

/-- The same without ROUNDED: the exact fraction, cut once. -/
theorem divided_and_cut {st st' : St} {d sc : Nat} {u : Usage} (hv : Valid d u) (hsc : sc ≤ 38) {off : Nat} {n b : Int} {s t : Nat} (hb : b ≠ 0)
    (room : off + (Kind.num d sc true u).size ≤ st.mem.size)
    (h : (do putKind st (.num d sc true u) off .check (← div (.num n s) (.num b t))) = .ok st') :
    ∃ q, Cut (value n s / value b t * 10 ^ sc) q ∧ getKind st' (.num d sc true u) off = .ok q := by
  obtain ⟨x, y, e, r⟩ := div_then_cut (n := n) (m := b) (s := s) (t' := t) hb hsc
  rw [e] at h
  obtain ⟨q, a, g⟩ := stored_checked hv (.inl rfl) room h
  have : q = aim .check x y sc := a.unique (aim_aimed _ _ _ _)
  subst this
  exact ⟨_, r, g⟩

end Spec
