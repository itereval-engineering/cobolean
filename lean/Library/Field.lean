import Library.FastWrite

/-!
A numeric field of the Python library, read and written, against the model: the theorems to read first.

`py_reader` and `py_writer` are the accesses that a program uses; when they give nothing, or for the other modes, it uses
the general way. Both are here the ones of runtimes/python/cobolrt.py, rewritten by a program.
-/

namespace Library
open Core Spec

/-- The memory of the library and the one of the model hold the same bytes. -/
def SameMemory (x : Memory) (st : St) : Prop := x.mem = st.mem.data.toList

/-- **A number read in a field, by the fast way or by the general one.** The library gives the number of the model with the decimals of
the PICTURE, or raises CobolError where the model makes no claim; the memory does not change. -/
theorem field_read (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) :
    let k := format d sc sg u
    let kind := Kind.num d sc sg u
    ∃ g, py_reader f k = .ok g ∧ ∀ load, (g = some load ∨ load = fun off => fun x => (slowRead f k (slice x.mem (some off) (some (off + k.size))), x)) →
      ∀ (off : Nat) (x : Memory) (st : St), SameMemory x st → off + kind.size ≤ x.mem.length → Good f k kind.size x.last →
      (load off x).2.mem = x.mem ∧ Good f k kind.size (load off x).2.last ∧
      match (load off x).1, getKind st kind off with
      | .ok v, .ok n => v = valueAt sc n
      | .error .cobol, .error (.model _) => True
      | _, _ => False := by
  intro k kind
  obtain ⟨g, a, b⟩ := reader_same f sc sg hv
  refine ⟨g, a, ?_⟩
  intro load hl off x st hs ho hg
  have e : (load off x).1 = slowRead f k (field x.mem off kind.size) ∧ (load off x).2.mem = x.mem ∧ Good f k kind.size (load off x).2.last := by
    rcases hl with h | h
    · exact b load h off x ho hg
    · subst h; exact ⟨by rw [← slice_field ho]; rfl, rfl, hg⟩
  refine ⟨e.2.1, e.2.2, ?_⟩
  rw [e.1, slowRead_eq]
  have r : getKind st kind off = getNum d sg u kind.size (field x.mem off kind.size) := by
    unfold getKind
    simp only [kind]
    rw [read_eq, ← hs]; congr 1; unfold field; rw [List.drop_take]; congr 1; omega
  rw [r]
  have s := get_num_same f sc sg hv (field x.mem off kind.size) (field_length ho)
  revert s
  cases py_get_num f (format d sc sg u) (field x.mem off kind.size) <;> cases getNum d sg u kind.size (field x.mem off kind.size) <;> intro s
  · rename_i e1 e2; cases e1 <;> cases e2 <;> first | exact s | exact True.intro
  · rename_i e1 e2; cases e1 <;> exact s
  · exact s
  · exact congrArg (valueAt sc) s

/-- **A number stored in a field, by the fast way or by the general one.** The library leaves in the memory the bytes of the model,
raises SizeError where the model says ON SIZE ERROR and CobolError where it makes no claim, and changes nothing in the last two cases. -/
theorem field_written (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) {m : Store} (hm : m ≠ .raw) :
    let k := format d sc sg u
    let kind := Kind.num d sc sg u
    ∃ g, py_writer f k (modeName m) (slowWrite f k (modeName m)) = .ok g ∧ ∀ store, (g = some store ∨ store = slowWrite f k (modeName m)) →
      ∀ (v : Value) (n : Int) (s : Nat), parts v = .ok (n, (s : Int)) →
      ∀ (off : Nat) (x : Memory) (st : St), SameMemory x st → off + kind.size ≤ x.mem.length → Good f k kind.size x.last →
      Good f k kind.size (store v off x).2.last ∧
      match (store v off x).1, putKind st kind off m (.num n s) with
      | .ok _, .ok st' => SameMemory (store v off x).2 st'
      | .error .size, .error .size => (store v off x).2.mem = x.mem
      | .error .cobol, .error (.model _) => (store v off x).2.mem = x.mem
      | _, _ => False := by
  intro k kind
  obtain ⟨g, a, b⟩ := writer_same f sc sg hv hm
  refine ⟨g, a, ?_⟩
  intro store hs v n s hp off x st same ho hg
  have e : Alike f k kind.size (store v off x) (slowWrite f k (modeName m) v off x) := by
    rcases hs with h | h
    · exact b store h v off x ho hg
    · subst h; exact alike_slow f k _ _ v off hg
  refine ⟨e.2.2, ?_⟩
  simp only [SameMemory] at same ⊢
  rw [e.1, e.2.1]
  have w := stored_same st f d sc sg u off m hm n s
  unfold slowWrite
  simp only [bind, lift, hp]
  revert w
  cases py_kept f k n s (modeName m) with
  | error e =>
    cases e with
    | size => intro w; simp only at w; rw [w]
    | cobol => intro ⟨_, w⟩; rw [w]
    | crash => exact fun h => h
  | ok w =>
    intro q
    simp only at q
    have hb : (putNum d sg u kind.size w).length = kind.size := holds_length hv (put_holds hv sg w)
    have p : py_put_num f k w = .ok (putNum d sg u kind.size w) := put_num_same f sc sg hv w
    rw [q]
    simp only [p, show k.size = (kind.size : Int) from rfl, setMemory_eq ho hb, splice, same]
    exact (write_data st off _).symm

end Library
