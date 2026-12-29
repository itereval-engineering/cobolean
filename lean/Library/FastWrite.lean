import Library.FastRead

/-! The faster ways that the Python library has to write a number (`_binary_writer`, `_writer`) leave what `_put` leaves. -/

namespace Library
open Core Spec

/-- The general way: the end of `Storage._put`. -/
def slowWrite (f : Nat) (k : Format) (mode : String) (v : Value) (off : Int) : W Unit := do
  let p ← lift (parts v)
  let n ← lift (py_kept f k p.1 p.2 mode)
  let b ← lift (py_put_num f k n)
  setMemory off (off + k.size) b

/-! ## Digits -/

theorem number_unique {w : Nat} : ∀ {a b : List Nat}, Decimal w a → Decimal w b → number 10 a = number 10 b → a = b := by
  induction w with
  | zero => intro a b ha hb _; rw [List.length_eq_zero_iff.mp ha.1, List.length_eq_zero_iff.mp hb.1]
  | succ w ih =>
    intro a b ha hb h
    match a, b, ha, hb with
    | x :: a, y :: b, ha, hb =>
      have la : a.length = w := by have := ha.1; simp at this; exact this
      have lb : b.length = w := by have := hb.1; simp at this; exact this
      have da : Decimal w a := ⟨la, fun d hd => ha.2 d (List.mem_cons_of_mem _ hd)⟩
      have db : Decimal w b := ⟨lb, fun d hd => hb.2 d (List.mem_cons_of_mem _ hd)⟩
      have := da.lt; have := db.lt
      simp only [number, la, lb] at h
      have e : x = y := by
        rcases Nat.lt_trichotomy x y with l | l | l
        · have := Nat.mul_le_mul_right (10 ^ w) (show x + 1 ≤ y by omega); rw [Nat.add_mul] at this; omega
        · exact l
        · have := Nat.mul_le_mul_right (10 ^ w) (show y + 1 ≤ x by omega); rw [Nat.add_mul] at this; omega
      subst e
      rw [ih da db (by omega)]

theorem rjust_figures (ds : List Nat) (w : Nat) : rjust (figures ds) w '0' = figures (List.replicate (w - ds.length) 0 ++ ds) := by
  unfold rjust figures
  rw [List.map_append, List.map_replicate, List.length_map]; rfl

/-- `d.zfill(width)` for the digits of `c`, with or without zeros in front. -/
theorem zfill_figures {ds : List Nat} (h9 : ∀ x ∈ ds, x ≤ 9) {d w : Nat} (hd : 0 < d) (hl : ds.length ≤ d) (hw : d ≤ w) :
    zfill (figures ds) w = .ok (rjust (str (number 10 ds)) w '0') ∧ number 10 ds < 10 ^ d := by
  have lt : number 10 ds < 10 ^ d := Nat.lt_of_lt_of_le (Decimal.lt ⟨rfl, h9⟩) (Nat.pow_le_pow_right (by decide) hl)
  refine ⟨?_, lt⟩
  have no : ∀ c : Char, (c = '-' ∨ c = '+') → (figures ds).head? ≠ some c := by
    intro c hc h
    cases ds with
    | nil => simp [figures] at h
    | cons x r =>
      have fx := (figure (h9 x List.mem_cons_self)).1
      simp only [figures, List.map_cons, List.head?_cons, Option.some.injEq] at h
      rw [h] at fx
      rcases hc with rfl | rfl <;> exact absurd fx (by decide)
  unfold zfill
  rw [ite_eq_right (by intro h; exact h.elim (no _ (.inl rfl)) (no _ (.inr rfl)))]
  obtain ⟨es, E, v, e, _⟩ := rjust_digits (m := number 10 ds) (w := w) (by omega) (Nat.lt_of_lt_of_le lt (Nat.pow_le_pow_right (by decide) hw))
  rw [e, rjust_figures]
  congr 2
  refine number_unique ⟨?_, ?_⟩ E ?_
  · simp; omega
  · intro x hx
    rcases List.mem_append.mp hx with h | h
    · have := (List.mem_replicate.mp h).2; omega
    · exact h9 x h
  · rw [number_zeros, v]

/-! ## The text of a `Decimal` -/

theorem slice_middle {α : Type} (a b c : List α) (h : 0 < c.length) :
    slice (a ++ (b ++ c)) (some (a.length : Int)) (some (-(c.length : Int))) = b := by
  unfold slice edge
  simp only [Option.elim_some, List.length_append]
  rw [ite_eq_right (by omega), ite_eq_left (by omega)]
  rw [show min (a.length + (b.length + c.length)) (-(c.length : Int) + ((a.length + (b.length + c.length) : Nat) : Int)).toNat = a.length + b.length by omega,
    show min (a.length + (b.length + c.length)) ((a.length : Int)).toNat = a.length by omega]
  rw [← List.append_assoc, ← List.length_append, List.take_left]; exact List.drop_left

theorem slice_tail {α : Type} (a c : List α) (h : 0 < c.length) : slice (a ++ c) (some (-(c.length : Int))) none = c := by
  unfold slice edge
  simp only [Option.elim_some, Option.elim_none, List.length_append]
  rw [ite_eq_left (by omega)]
  rw [show min (a.length + c.length) (-(c.length : Int) + ((a.length + c.length : Nat) : Int)).toNat = a.length by omega, ← List.length_append, List.take_length]
  exact List.drop_left

/-- What `_writer` makes of the text of a `Decimal` with `sc` decimals: its sign, and its digits without the point. -/
theorem cut_text (g : Bool) (c : Nat) {sc : Nat} (h0 : 0 < sc) :
    ∃ ds : List Nat, (∀ x ∈ ds, x ≤ 9) ∧ number 10 ds = c ∧
      (∃ x, textAt (pointText g c sc) 0 = .ok [x] ∧ decide ([x] = ['-']) = g) ∧
      lstrip (slice (pointText g c sc) (some (ofBool g)) (some (-(sc : Int) - 1))) '0' ++ slice (pointText g c sc) (some (-(sc : Int))) none = figures ds := by
  obtain ⟨ds, h1, h2, h3⟩ := toDigits_number c
  generalize hD : List.replicate (sc + 1 - ds.length) 0 ++ ds = D
  have D9 : ∀ x ∈ D, x ≤ 9 := by
    intro x hx; rw [← hD] at hx
    rcases List.mem_append.mp hx with h | h
    · have := (List.mem_replicate.mp h).2; omega
    · exact h1 x h
  have DL : sc + 1 ≤ D.length := by rw [← hD]; simp; omega
  have Dn : number 10 D = c := by rw [← hD, number_zeros, h2]
  have r : rjust (Nat.toDigits 10 c) ((sc : Int) + 1) '0' = figures D := by
    rw [h3, ← hD]; exact rjust_figures ds (sc + 1)
  generalize hI : D.take (D.length - sc) = I
  generalize hF : D.drop (D.length - sc) = F
  have IL : I.length = D.length - sc := by rw [← hI, List.length_take]; omega
  have FL : F.length = sc := by rw [← hF, List.length_drop]; omega
  have IF : I ++ F = D := by rw [← hI, ← hF]; exact List.take_append_drop _ _
  have I9 : ∀ x ∈ I, x ≤ 9 := fun x hx => D9 x (by rw [← IF]; exact List.mem_append_left _ hx)
  have t : pointText g c sc = (if g then ['-'] else []) ++ (figures I ++ '.' :: figures F) := by
    unfold pointText
    simp only [r, show ¬ sc = 0 by omega, ↓reduceIte]
    rw [← hI, ← hF]; simp only [figures, List.length_map, List.map_take, List.map_drop]
  have strip : lstrip (figures I) '0' = figures (I.dropWhile (· == 0)) := by
    unfold lstrip figures
    rw [List.dropWhile_map]
    congr 1
    clear IL IF hI t
    induction I with
    | nil => rfl
    | cons x r ih =>
      have fx := figure (I9 x List.mem_cons_self)
      have e : (Nat.digitChar x == '0') = (x == 0) := by
        have : ∀ x : Fin 10, (Nat.digitChar x == '0') = (x.val == 0) := by decide
        exact this ⟨x, by have := I9 x List.mem_cons_self; omega⟩
      simp only [List.dropWhile_cons, Function.comp, e, ih fun y hy => I9 y (List.mem_cons_of_mem _ hy)]
  have same : ∀ (I : List Nat) , number 10 (I.dropWhile (· == 0) ++ F) = number 10 (I ++ F) := by
    intro I
    induction I with
    | nil => rfl
    | cons x r ih =>
      simp only [List.dropWhile_cons]
      split
      · rename_i h; have : x = 0 := by simpa using h
        subst this; rw [ih, List.cons_append, number]; omega
      · rfl
  refine ⟨I.dropWhile (· == 0) ++ F, ?_, by rw [same, IF, Dn], ?_, ?_⟩
  · intro x hx
    rcases List.mem_append.mp hx with h | h
    · exact I9 x (List.dropWhile_subset _ h)
    · exact D9 x (by rw [← IF]; exact List.mem_append_right _ h)
  · cases g
    · obtain ⟨x, r, e⟩ : ∃ x r, I = x :: r := by cases I with | nil => simp at IL; omega | cons x r => exact ⟨x, r, rfl⟩
      refine ⟨Nat.digitChar x, by rw [t, e]; rfl, ?_⟩
      have fx := (figure (I9 x (by simp [e]))).1
      simp only [List.cons.injEq, and_true, decide_eq_false_iff_not]
      intro h; rw [h] at fx; exact absurd fx (by decide)
    · exact ⟨'-', by rw [t]; rfl, by decide⟩
  · have s1 : slice (pointText g c sc) (some (ofBool g)) (some (-(sc : Int) - 1)) = figures I := by
      rw [t, show -(sc : Int) - 1 = -((('.' :: figures F).length : Nat) : Int) by simp [figures, FL]; omega]
      cases g
      · exact slice_middle [] (figures I) ('.' :: figures F) (by simp)
      · exact slice_middle ['-'] (figures I) ('.' :: figures F) (by simp)
    have s2 : slice (pointText g c sc) (some (-(sc : Int))) none = figures F := by
      rw [t, show -(sc : Int) = -(((figures F).length : Nat) : Int) by simp [figures, FL]]
      have := slice_tail ((if g then ['-'] else []) ++ figures I ++ ['.']) (figures F) (by simp [figures, FL]; omega)
      simpa using this
    rw [s1, s2, strip]; simp [figures]

/-! ## Rounding -/

theorem half_up (a : Nat) {u : Nat} (h : 0 < u) : Numbers.near a u = a / u + if u ≤ 2 * (a % u) then 1 else 0 := by
  unfold Numbers.near
  have e := Nat.div_add_mod a u
  have l := Nat.mod_lt a h
  generalize a / u = q at *
  generalize a % u = r at *
  subst e
  split
  · rw [Nat.div_eq_of_lt_le (k := q + 1)] <;> grind
  · rw [Nat.div_eq_of_lt_le (k := q)] <;> grind

def rounds (m : Store) : Bool := m = .round ∨ m = .checkround

/-- The digits that `aligned` gives. -/
def kept' (m : Store) (c t sc : Nat) : Nat :=
  if t ≤ sc then c * 10 ^ (sc - t) else if rounds m then Numbers.near c (10 ^ (t - sc)) else c / 10 ^ (t - sc)

theorem aligned_sign (m : Store) (g : Bool) (c t sc : Nat) :
    aligned m (if g then -(c : Int) else c) t sc = if g then -(kept' m c t sc : Int) else kept' m c t sc := by
  have one : ∀ x : Int, shift x sc sc = x := by intro x; simp [shift]
  have hr : (m = .round ∨ m = .checkround) = (rounds m = true) := by simp [rounds]
  unfold aligned kept'
  simp only [hr]
  by_cases h : t ≤ sc
  · have r : ∀ x : Int, Numbers.round x t sc = (x, t) := by intro x; simp [Numbers.round, h]
    simp only [r, ite_self, h, ↓reduceIte, shift]
    cases g <;> simp [Int.neg_mul]
  · cases rounds m
    · simp only [Bool.false_eq_true, ↓reduceIte, h, shift]
      cases g
      · rfl
      · simp only [↓reduceIte, Int.neg_tdiv]; rfl
    · simp only [↓reduceIte, h, Numbers.round, one]
      cases g
      · simp only [Bool.false_eq_true, ↓reduceIte, Int.natAbs_natCast]; rw [ite_eq_right (by omega)]
      · simp only [↓reduceIte, Int.natAbs_neg, Int.natAbs_natCast]
        by_cases z : c = 0
        · subst z
          have : Numbers.near 0 (10 ^ (t - sc)) = 0 := by
            rw [half_up _ (Nat.pow_pos (by decide))]
            have : 0 < 10 ^ (t - sc) := Nat.pow_pos (by decide)
            simp
          simp [this]
        · rw [ite_eq_left (by omega)]

/-- **`Decimal.quantize` with the rounding of `_writer`** gives the digits of `_round` and `_kept`, with the sign apart. -/
theorem quantized (g : Bool) (c : Nat) (s : Int) (sc : Nat) (m : Store) :
    ∃ (n : Int) (t k : Nat), parts (.decimal g c s) = .ok (n, (t : Int)) ∧ (g = false → 0 ≤ n) ∧
      quantize (.decimal g c s) (.decimal false 1 sc) (if rounds m then "ROUND_HALF_UP" else "ROUND_DOWN") = .ok (.decimal g k sc) ∧
      aligned m n t sc = if g then -(k : Int) else k := by
  generalize hC : (if s < 0 then c * 10 ^ (-s).toNat else c) = C
  refine ⟨if g then -(C : Int) else C, (max s 0).toNat, kept' m C (max s 0).toNat sc, ?_, ?_, ?_, aligned_sign ..⟩
  · unfold parts; simp only [hC]; congr 2; omega
  · intro h; subst h; simp
  · unfold quantize kept'
    simp only
    by_cases h0 : s < 0
    · rw [ite_eq_left (by omega), ite_eq_left (by omega), ← hC, ite_eq_left h0, Nat.mul_assoc, ← Nat.pow_add]
      congr 5; omega
    · rw [ite_eq_right h0] at hC
      subst hC
      by_cases h : s ≤ sc
      · rw [ite_eq_left h, ite_eq_left (show (max s 0).toNat ≤ sc by omega)]; congr 5; omega
      · rw [ite_eq_right h, ite_eq_right (show ¬ (max s 0).toNat ≤ sc by omega), show (max s 0).toNat - sc = (s - sc).toNat by omega]
        cases rounds m
        · simp only [Bool.false_eq_true, ↓reduceIte]
        · simp only [↓reduceIte, String.reduceEq]; rw [half_up _ (Nat.pow_pos (by decide))]

/-! ## One number stored -/

/-- The conditions for `_kept` to keep the number as it is. -/
theorem kept_ok (f : Nat) {d : Nat} (sc : Nat) {sg : Bool} {u : Usage} {m : Store} (hm : m ≠ .raw) {n w : Int} {s : Nat}
    (ha : aligned m n s sc = w) (hf : fits d sg u (Kind.num d sc sg u).size w = true)
    (hn : n < 0 → w.natAbs % 10 ^ d ≠ 0) (hc : u = .comp ∨ u = .compx → w.natAbs < 2 ^ 64) :
    py_kept f (format d sc sg u) n s (modeName m) = .ok w := by
  rw [kept_eq f d sc sg u hm, checks_eq f d sc sg u hm, ha]
  rw [ite_eq_right (by simp [hf]), ite_eq_right (fun h => hn h.1 h.2.2.2.1), ite_eq_right (fun h => absurd h.2.2 (by have := hc h.1; omega))]

/-- The memory after `b` is written at `off`. -/
def splice (m : Bytearray) (off : Nat) (b : Bytes) : Bytearray := m.take off ++ b ++ m.drop (off + b.length)

theorem setMemory_eq {m : Memory} {off z : Nat} {b : Bytes} (h : off + z ≤ m.mem.length) (hb : b.length = z) :
    setMemory off ((off : Int) + z) b m = (.ok (), { m with mem := splice m.mem off b }) := by
  unfold setMemory splice
  rw [ite_eq_left (by omega), hb]
  congr 4

/-- The general way when `_kept` keeps the number `w`: the bytes of the model, in which the general way reads `w` again. -/
theorem one_store (f : Nat) {d : Nat} (sc : Nat) {sg : Bool} {u : Usage} (hv : Valid d u) {m : Store} (hm : m ≠ .raw) {v : Value} {n w : Int} {s : Nat}
    (hp : parts v = .ok (n, (s : Int))) (ha : aligned m n s sc = w) (hf : fits d sg u (Kind.num d sc sg u).size w = true)
    (hn : n < 0 → w.natAbs % 10 ^ d ≠ 0) (hc : u = .comp ∨ u = .compx → w.natAbs < 2 ^ 64) (hs : sg = false → 0 ≤ w)
    {off : Nat} {x : Memory} (ho : off + (Kind.num d sc sg u).size ≤ x.mem.length) :
    let b := putNum d sg u (Kind.num d sc sg u).size w
    slowWrite f (format d sc sg u) (modeName m) v off x = (.ok (), { x with mem := splice x.mem off b }) ∧
      b.length = (Kind.num d sc sg u).size ∧ slowRead f (format d sc sg u) b = .ok (valueAt sc w) := by
  intro b
  have hb : b.length = (Kind.num d sc sg u).size := holds_length hv (put_holds hv sg w)
  refine ⟨?_, hb, ?_⟩
  · unfold slowWrite
    simp only [bind, lift, hp, kept_ok f sc hm ha hf hn hc, put_num_same f sc sg hv w]
    exact setMemory_eq ho hb
  · have k : kept d sg u w = w := kept_id hv ((fits_iff d sc sg u w).mp hf) hs
    rw [slowRead_eq, get_ok f sc hv hb ((get_put hv sg w).trans (by rw [k]))]; rfl

/-- `_put` does not touch `last`. -/
theorem slow_last (f : Nat) (k : Format) (mode : String) (v : Value) (off : Int) (x : Memory) : (slowWrite f k mode v off x).2.last = x.last := by
  unfold slowWrite
  simp only [bind, lift]
  cases parts v with
  | error e => rfl
  | ok p =>
    simp only
    cases py_kept f k p.1 p.2 mode with
    | error e => rfl
    | ok n =>
      simp only
      cases py_put_num f k n with
      | error e => rfl
      | ok b => simp only; unfold setMemory; split <;> rfl

/-- Two ways to write end alike, and the first one leaves in `last` what the next read can rely on. -/
def Alike (f : Nat) (k : Format) (z : Nat) (a b : R Unit × Memory) : Prop := a.1 = b.1 ∧ a.2.mem = b.2.mem ∧ Good f k z a.2.last

theorem alike_slow (f : Nat) (k : Format) (z : Nat) (mode : String) (v : Value) (off : Int) {x : Memory} (h : Good f k z x.last) :
    Alike f k z (slowWrite f k mode v off x) (slowWrite f k mode v off x) := ⟨rfl, rfl, by rw [slow_last]; exact h⟩

/-- The end of a fast way: the bytes in the memory, then the bytes and the value in `last`. -/
def keep (z : Nat) (b : Bytes) (v : Value) (off : Int) : W Unit := do
  let _ ← setMemory off (off + z) b
  let _ ← setLastBytes b
  let _ ← setLastValue v
  pure ()

theorem keep_eq {z off : Nat} {b : Bytes} {v : Value} {x : Memory} (ho : off + z ≤ x.mem.length) (hb : b.length = z) :
    keep z b v off x = (.ok (), ⟨splice x.mem off b, (b, v)⟩) := by
  unfold keep
  simp only [bind, setMemory_eq ho hb, setLastBytes, setLastValue, pure]

/-- When a fast way keeps the bytes and the value of `one_store`, it ends as the general one. -/
theorem alike_keep (f : Nat) {d : Nat} (sc : Nat) {sg : Bool} {u : Usage} (hv : Valid d u) {m : Store} (hm : m ≠ .raw) {v : Value} {n w : Int} {s : Nat}
    (hp : parts v = .ok (n, (s : Int))) (ha : aligned m n s sc = w) (hf : fits d sg u (Kind.num d sc sg u).size w = true)
    (hn : n < 0 → w.natAbs % 10 ^ d ≠ 0) (hc : u = .comp ∨ u = .compx → w.natAbs < 2 ^ 64) (hs : sg = false → 0 ≤ w)
    {off : Nat} {x : Memory} (ho : off + (Kind.num d sc sg u).size ≤ x.mem.length) :
    Alike f (format d sc sg u) (Kind.num d sc sg u).size
      (keep (Kind.num d sc sg u).size (putNum d sg u (Kind.num d sc sg u).size w) (valueAt sc w) off x)
      (slowWrite f (format d sc sg u) (modeName m) v off x) := by
  have ⟨a, b, c⟩ := one_store f sc hv hm hp ha hf hn hc hs ho
  rw [keep_eq ho b, a]
  exact ⟨rfl, rfl, .inr ⟨b, c⟩⟩

theorem aligned_whole (m : Store) (n : Int) : aligned m n 0 0 = n := by
  unfold aligned; simp [Numbers.round, shift]

/-- **The numbers stored through `_binary_writer`** leave the bytes that `_put` leaves, or stop as it does. -/
theorem binary_writer_same (f : Nat) {d : Nat} {sg : Bool} {u : Usage} (hu : u = .comp ∨ u = .comp5 ∨ u = .compx ∨ u = .index) (hv : Valid d u)
    {m : Store} (hm : m ≠ .raw) :
    let k := format d 0 sg u
    let z := (Kind.num d 0 sg u).size
    ∃ g, py_binary_writer f k (slowWrite f k (modeName m)) = .ok g ∧ ∀ store, g = some store → ∀ (v : Value) (off : Nat) (x : Memory),
      off + z ≤ x.mem.length → Good f k z x.last → Alike f k z (store v off x) (slowWrite f k (modeName m) v off x) := by
  intro k z
  have hz : 0 < z := bytes_pos d 0 sg u hv.1
  have hd : d ≤ 18 := hv.2 (by rcases hu with rfl | rfl | rfl | rfl <;> rfl)
  have key : ∀ (order : String) (room : Int),
      (∀ n : Int, 0 ≤ n → n < room → toBytes n z order false = .ok (putNum d sg u z n) ∧ fits d sg u z n = true ∧ (u = .comp ∨ u = .compx → n.natAbs < 2 ^ 64)) →
      ∀ (v : Value) (off : Nat) (x : Memory), off + z ≤ x.mem.length → Good f k z x.last →
      Alike f k z ((do
        let t ← lift (if isInt v = true then (do let t ← asInt v; pure (decide (0 ≤ t) && decide (t < room))) else pure false : R Bool)
        if t = true then do
          let n ← lift (asInt v)
          let b ← lift (toBytes n z order false)
          keep z b v off
        else do
          let _ ← slowWrite f k (modeName m) v off
          pure () : W Unit) x) (slowWrite f k (modeName m) v off x) := by
    intro order room h v off x ho hg
    have slow := alike_slow f k z (modeName m) v off hg
    have same : ((do let _ ← slowWrite f k (modeName m) v off; pure () : W Unit) x) = slowWrite f k (modeName m) v off x := by
      simp only [bind, pure]; rcases slowWrite f k (modeName m) v off x with ⟨_ | _, _⟩ <;> rfl
    have go : ∀ a, a = slowWrite f k (modeName m) v off x → Alike f k z a (slowWrite f k (modeName m) v off x) := fun a h => by rw [h]; exact slow
    cases v with
    | int n =>
      by_cases c : 0 ≤ n ∧ n < room
      · have ⟨h1, h2, h3⟩ := h n c.1 c.2
        have a := alike_keep f 0 hv hm (v := .int n) (n := n) (w := n) (s := 0) rfl (aligned_whole m n) h2 (fun h => by omega) h3 (fun _ => c.1) ho
        have e : valueAt 0 n = .int n := rfl
        rw [e] at a
        simpa [bind, pure, lift, isInt, asInt, Except.bind, Except.pure, c.1, c.2, h1] using a
      · have e : (decide (0 ≤ n) && decide (n < room)) = false := by
          rw [Bool.and_eq_false_iff]; simp only [decide_eq_false_iff_not]; omega
        simp only [isInt, asInt, ↓reduceIte, bind, Except.bind, pure, Except.pure, lift, e, Bool.false_eq_true]
        exact go _ same
    | decimal g c s => exact go _ same
    | other => exact go _ same
  have hh := half_bytes hz
  have h2 := two_bytes z
  have c2 : ((2 : Int) ^ (8 * z)) = ((2 ^ (8 * z) : Nat) : Int) := by simp
  have small : ∀ n : Int, 0 ≤ n → n < 256 ^ z → toBytes n z "big" false = .ok (leBytes z (n % (256 ^ z : Nat)).toNat).reverse ∧
      toBytes n z "little" false = .ok (leBytes z (n % (256 ^ z : Nat)).toNat) := fun n a b =>
    toBytes_eq hz (sg := false) ⟨a, by rw [c2, h2]; simpa using b⟩
  have c3 : ((256 : Int) ^ z) = ((256 ^ z : Nat) : Int) := by simp
  have native_room : (u = .comp5 ∨ u = .compx ∨ u = .index) → ∀ n : Int, 0 ≤ n → n < ((2 ^ (8 * z - (if sg then 1 else 0)) : Nat) : Int) →
      toBytes n z (if u = .compx then "big" else "little") false = .ok (putNum d sg u z n) ∧ fits d sg u z n = true ∧ (u = .comp ∨ u = .compx → n.natAbs < 2 ^ 64) := by
    intro hu n a b
    have l : (2 : Nat) ^ (8 * z - (if sg then 1 else 0)) ≤ 256 ^ z := by rw [← h2]; exact Nat.pow_le_pow_right (by decide) (by omega)
    have e : (if sg = true then n else (n.natAbs : Int)) = n := by cases sg <;> simp <;> omega
    have w : (2 : Nat) ^ (8 * z - (if sg then 1 else 0)) ≤ 2 ^ 64 := Nat.pow_le_pow_right (by decide) (by have : z ≤ 8 := size_le d sg (by rcases hu with rfl | rfl | rfl <;> rfl); omega)
    refine ⟨?_, ?_, fun _ => by omega⟩
    · have ⟨big, little⟩ := small n a (by rw [c3]; omega)
      rcases hu with rfl | rfl | rfl <;> simp only [reduceCtorEq, ↓reduceIte, big, little, putNum, e]
    · rcases hu with rfl | rfl | rfl <;> simp only [fits, decide_eq_true_eq, Nat.mul_comm z 8] <;> omega
  unfold py_binary_writer
  simp only [show k.digits = (d : Int) from rfl, show k.usage = usageName u from rfl, show k.signed = sg from rfl, show k.size = (z : Int) from rfl]
  rcases hu with rfl | rfl | rfl | rfl
  all_goals simp only [usageName, String.reduceEq, String.reduceBEq, Bool.or_false, Bool.or_true, decide_true, decide_false, Bool.false_eq_true, ↓reduceIte, pow_nat]
  · refine ⟨_, rfl, fun store e => ?_⟩
    injection e with e
    subst e
    refine key "big" (10 ^ d) fun n a b => ?_
    have hf : 10 ^ d ≤ 2 ^ (8 * z - 1) := picture_fits hd sg (.inl rfl)
    have b' : n.natAbs < 10 ^ d := by rw [ten_cast] at b; omega
    have big : 10 ^ d ≤ 10 ^ 18 := Nat.pow_le_pow_right (by decide) hd
    refine ⟨?_, by simp only [fits, decide_eq_true_eq]; exact b', fun _ => by omega⟩
    rw [(small n a (by rw [c3]; omega)).1]
    have neg : decide (n < 0) = false := by simpa using a
    simp only [putNum, neg, Bool.false_and, Bool.false_eq_true, ↓reduceIte, Nat.mod_eq_of_lt b', Int.natAbs_of_nonneg a]
  all_goals
    have p : pow 2 (8 * (z : Int) - ofBool sg) = .ok ((2 ^ (8 * z - (if sg then 1 else 0)) : Nat) : Int) := by
      have e : (8 * (z : Int) - ofBool sg) = ((8 * z - (if sg then 1 else 0) : Nat) : Int) := by cases sg <;> simp [ofBool] <;> omega
      rw [e, pow_nat]; simp
    rw [p]
    refine ⟨_, rfl, fun store e => ?_⟩
    injection e with e
    subst e
  · exact key "little" _ (native_room (.inl rfl))
  · exact key "big" _ (native_room (.inr (.inl rfl)))
  · exact key "little" _ (native_room (.inr (.inr rfl)))

/-! ## Characters and packed digits -/

/-- The value that `_writer` keeps in `last`: the `int`, or the `Decimal` that `quantize` gave. -/
def result (sc : Nat) (g : Bool) (c : Nat) : Value := if sc = 0 then .int (if g then -(c : Int) else c) else .decimal g c sc

/-- The test of `_writer`: a number that does not fit, or a sign that the field does not keep, goes the general way. -/
def tail (d : Nat) (sg : Bool) (slow : W Unit) (t : Text) (g : Bool) (a : Value) (fast : W Unit) : W Unit :=
  if (decide ((t.length : Int) > d) || g && !(sg && truthy a)) = true then slow else fast

theorem tail_alike (f : Nat) {d : Nat} (sc : Nat) {sg : Bool} {u : Usage} (hv : Valid d u) (hu : u = .disp ∨ u = .zdisp ∨ u = .comp3)
    {m : Store} (hm : m ≠ .raw) {v : Value} {n : Int} {s c : Nat} {g : Bool} {ds : List Nat} {off : Nat} {x : Memory} {slow fast : W Unit}
    (hp : parts v = .ok (n, (s : Int))) (hg : g = false → 0 ≤ n) (ha : aligned m n s sc = if g then -(c : Int) else c)
    (h9 : ∀ y ∈ ds, y ≤ 9) (hc : number 10 ds = c)
    (hs : slow x = slowWrite f (format d sc sg u) (modeName m) v off x)
    (hf : ds.length ≤ d → c < 10 ^ d → (g = true → sg = true ∧ c ≠ 0) → fast x =
      keep (Kind.num d sc sg u).size (putNum d sg u (Kind.num d sc sg u).size (if g then -(c : Int) else c)) (result sc g c) off x)
    (ho : off + (Kind.num d sc sg u).size ≤ x.mem.length) (good : Good f (format d sc sg u) (Kind.num d sc sg u).size x.last) :
    Alike f (format d sc sg u) (Kind.num d sc sg u).size (tail d sg slow (figures ds) g (result sc g c) fast x)
      (slowWrite f (format d sc sg u) (modeName m) v off x) := by
  have tr : truthy (result sc g c) = decide (c ≠ 0) := by
    unfold result
    by_cases h0 : sc = 0
    · cases g <;> simp [h0, truthy]
    · simp [h0, truthy]
  have ln : ((figures ds).length : Int) = ds.length := by simp [figures]
  unfold tail
  rw [tr, ln]
  by_cases h : ds.length ≤ d ∧ (g = true → sg = true ∧ c ≠ 0)
  · have lt : c < 10 ^ d := hc ▸ (zfill_figures h9 hv.1 h.1 (Nat.le_refl d)).2
    have e : (decide ((ds.length : Int) > d) || g && !(sg && decide (c ≠ 0))) = false := by
      have h1 : decide ((ds.length : Int) > d) = false := by simp; omega
      rw [h1]
      cases g
      · rfl
      · have := h.2 rfl; simp [this.1, this.2]
    simp only [e, Bool.false_eq_true, ↓reduceIte]
    rw [hf h.1 lt h.2]
    have ab : (if g then -(c : Int) else (c : Int)).natAbs = c := by cases g <;> simp
    have val : result sc g c = valueAt sc (if g then -(c : Int) else c) := by
      unfold result valueAt
      by_cases h0 : sc = 0
      · simp [h0]
      · simp only [h0, ↓reduceIte, ab]
        congr 1
        cases g
        · simp
        · have := (h.2 rfl).2; simp; omega
    rw [val]
    refine alike_keep f sc hv hm hp ha ?_ ?_ ?_ ?_ ho
    · rcases hu with rfl | rfl | rfl <;> simp only [fits, ab, decide_eq_true_eq] <;> exact lt
    · intro hn
      have : g = true := by cases g; exact absurd (hg rfl) (by omega); rfl
      rw [ab, Nat.mod_eq_of_lt lt]; exact (h.2 this).2
    · rintro (rfl | rfl) <;> simp at hu
    · intro hh
      cases g
      · simp
      · exact absurd (h.2 rfl).1 (by simp [hh])
  · have e : (decide ((ds.length : Int) > d) || g && !(sg && decide (c ≠ 0))) = true := by
      by_cases l : ds.length ≤ d
      · have : ¬ (g = true → sg = true ∧ c ≠ 0) := fun k => h ⟨l, k⟩
        cases g
        · simp at this
        · cases sg <;> simp at this ⊢; exact .inr this
      · simp; left; omega
    simp only [e, ↓reduceIte, hs]
    exact alike_slow f _ _ _ v off good

/-- The bytes of the model for a number that fits. -/
theorem model_sign {d c : Nat} {sg g : Bool} (hc : c < 10 ^ d) (hg : g = true → sg = true ∧ c ≠ 0) :
    (if g then -(c : Int) else (c : Int)).natAbs % 10 ^ d = c ∧
      (decide ((if g then -(c : Int) else (c : Int)) < 0) && sg && c != 0) = g := by
  constructor
  · rw [show (if g then -(c : Int) else (c : Int)).natAbs = c by cases g <;> simp, Nat.mod_eq_of_lt hc]
  · cases g
    · have : ¬ ((c : Int) < 0) := by omega
      simp [this]
    · have := hg rfl; simp [this.1, this.2]; omega

def fastDisp (z : Nat) (t : Text) (g : Bool) (a : Value) (off : Int) : W Unit := do
  let p ← lift (zfill t z)
  let q ← lift (encode p)
  if g = true then do
    let c ← lift (byteAt q (-1))
    let o ← lift (oneByte (c + 64))
    keep z (slice q none (some (-1)) ++ o) a off
  else keep z q a off

theorem oneByte_eq {v : Int} (h : 0 ≤ v ∧ v ≤ 255) : oneByte v = .ok [UInt8.ofNat v.toNat] := by
  unfold oneByte; rw [ite_eq_right (by omega)]

theorem fastDisp_eq {d : Nat} (hd : 0 < d) {sg g : Bool} {c : Nat} {ds : List Nat} (h9 : ∀ y ∈ ds, y ≤ 9) (hn : number 10 ds = c)
    (hl : ds.length ≤ d) (hc : c < 10 ^ d) (hg : g = true → sg = true ∧ c ≠ 0) (a : Value) (off : Int) (x : Memory) :
    fastDisp d (figures ds) g a off x = keep d (putNum d sg .disp d (if g then -(c : Int) else c)) a off x := by
  have ⟨m1, m2⟩ := model_sign (sg := sg) hc hg
  have z := (zfill_figures h9 hd hl (Nat.le_refl d)).1
  rw [hn] at z
  obtain ⟨es, D, _, _, e⟩ := rjust_digits hd hc
  obtain ⟨r, y, hr, hy, _⟩ := append_last D hd
  have ends : digitsOf c d = r.map chr ++ [chr y] := by rw [e, hr]; simp
  unfold fastDisp
  simp only [bind, lift, z, encoded hd hc, putNum, m1, m2]
  cases g
  · rfl
  · simp only [↓reduceIte, ends, byteAt_last, oneByte_eq (high_byte hy).1, (high_byte hy).2, slice_last, List.dropLast_concat, List.getLast?_concat, Option.getD_some]

def fastZone (z : Nat) (sg : Bool) (t : Text) (g : Bool) (a : Value) (off : Int) : W Unit := do
  let p ← lift (zfill t z)
  let q ← lift (encode p)
  if sg = true then do
    let c ← lift (byteAt q (-1))
    let e ← lift (byteAt q (-1))
    keep z (slice q none (some (-1)) ++ slice (if g = true then MINUS else PLUS) (some (c - 48)) (some (e - 47))) a off
  else if g = true then do
    let c ← lift (byteAt q (-1))
    let o ← lift (oneByte (c + 64))
    keep z (slice q none (some (-1)) ++ o) a off
  else keep z q a off

theorem zone_slice (g : Bool) {y : Nat} (h : y ≤ 9) :
    slice (if g = true then MINUS else PLUS) (some (((chr y).toNat : Int) - 48)) (some (((chr y).toNat : Int) - 47)) = [zoneDigit g (chr y)] := by
  have : ∀ (g : Bool) (y : Fin 10), slice (if g = true then MINUS else PLUS) (some (((chr y).toNat : Int) - 48)) (some (((chr y).toNat : Int) - 47)) = [zoneDigit g (chr y)] := by
    decide +kernel
  exact this g ⟨y, by omega⟩

theorem fastZone_eq {d : Nat} (hd : 0 < d) {sg g : Bool} {c : Nat} {ds : List Nat} (h9 : ∀ y ∈ ds, y ≤ 9) (hn : number 10 ds = c)
    (hl : ds.length ≤ d) (hc : c < 10 ^ d) (hg : g = true → sg = true ∧ c ≠ 0) (a : Value) (off : Int) (x : Memory) :
    fastZone d sg (figures ds) g a off x = keep d (putNum d sg .zdisp d (if g then -(c : Int) else c)) a off x := by
  have ⟨m1, m2⟩ := model_sign (sg := sg) hc hg
  have z := (zfill_figures h9 hd hl (Nat.le_refl d)).1
  rw [hn] at z
  obtain ⟨es, D, _, _, e⟩ := rjust_digits hd hc
  obtain ⟨r, y, hr, hy, _⟩ := append_last D hd
  have ends : digitsOf c d = r.map chr ++ [chr y] := by rw [e, hr]; simp
  unfold fastZone
  simp only [bind, lift, z, encoded hd hc, putNum, m1, m2]
  cases sg
  · cases g
    · rfl
    · exact absurd (hg rfl).1 (by decide)
  · simp only [↓reduceIte, ends, byteAt_last, zone_slice g hy, slice_last, List.dropLast_concat, List.getLast?_concat, Option.getD_some]

def fastPacked (z : Nat) (sg : Bool) (t : Text) (g : Bool) (a : Value) (off : Int) : W Unit := do
  let p ← lift (zfill t (2 * (z : Int) - 1))
  let b ← lift (fromHex (p ++ (if g = true then "d" else if sg = true then "c" else "f").toList))
  keep z b a off

theorem fastPacked_eq {d : Nat} (hd : 0 < d) {sg g : Bool} {c : Nat} {ds : List Nat} (h9 : ∀ y ∈ ds, y ≤ 9) (hn : number 10 ds = c)
    (hl : ds.length ≤ d) (hc : c < 10 ^ d) (hg : g = true → sg = true ∧ c ≠ 0) (a : Value) (off : Int) (x : Memory) :
    fastPacked (d / 2 + 1) sg (figures ds) g a off x = keep (d / 2 + 1) (putNum d sg .comp3 (d / 2 + 1) (if g then -(c : Int) else c)) a off x := by
  have ⟨m1, m2⟩ := model_sign (sg := sg) hc hg
  have w : 2 * ((d / 2 + 1 : Nat) : Int) - 1 = (((d / 2 + 1) * 2 - 1 : Nat) : Int) := by omega
  have w' : ((d / 2 + 1 : Nat) : Int) * 2 - 1 = (((d / 2 + 1) * 2 - 1 : Nat) : Int) := by omega
  have z := (zfill_figures h9 hd hl (w := (d / 2 + 1) * 2 - 1) (by omega)).1
  rw [hn] at z
  have p := packed_number hc g sg
  rw [w'] at p
  unfold fastPacked
  simp only [bind, lift, w, z, p, putNum, m1, m2]

/-! ## `_writer` -/

theorem plain_text (g : Bool) (c sc : Nat) :
    (if decide ((sc : Int) ≤ 6) = true then strValue else fixed) (.decimal g c sc) = .ok (pointText g c sc) := by
  have l : 0 < (Nat.toDigits 10 c).length := Nat.length_toDigits_pos
  split
  · rename_i h
    simp only [decide_eq_true_eq] at h
    unfold strValue
    simp only
    rw [ite_eq_right (by omega)]; simp
  · unfold fixed
    simp only
    rw [ite_eq_right (by omega)]; simp

theorem slow_congr (f : Nat) (k : Format) (mode : String) {v w : Value} (h : parts v = parts w) (off : Int) :
    slowWrite f k mode v off = slowWrite f k mode w off := by unfold slowWrite; rw [h]

theorem whole_text (n : Int) : ∃ ds : List Nat, (∀ y ∈ ds, y ≤ 9) ∧ number 10 ds = n.natAbs ∧
    slice (str n) (some (ofBool (decide (n < 0)))) none = figures ds := by
  obtain ⟨ds, h1, h2, h3⟩ := toDigits_number n.natAbs
  refine ⟨ds, h1, h2, ?_⟩
  unfold str
  by_cases h : n < 0
  · simp [h, h3, slice, edge, ofBool, figures, List.take_of_length_le]
  · simp [h, h3, slice, edge, ofBool, figures, List.take_of_length_le]

/-- **The numbers stored through `_writer`** leave the bytes that `_put` leaves, or stop as it does; and `last` holds what a read
of these bytes gives. -/
theorem writer_same (f : Nat) {d : Nat} (sc : Nat) (sg : Bool) {u : Usage} (hv : Valid d u) {m : Store} (hm : m ≠ .raw) :
    let k := format d sc sg u
    let z := (Kind.num d sc sg u).size
    ∃ g, py_writer f k (modeName m) (slowWrite f k (modeName m)) = .ok g ∧ ∀ store, g = some store → ∀ (v : Value) (off : Nat) (x : Memory),
      off + z ≤ x.mem.length → Good f k z x.last → Alike f k z (store v off x) (slowWrite f k (modeName m) v off x) := by
  intro k z
  have hz : 0 < z := bytes_pos d sc sg u hv.1
  have rounding : (if decide (slice (modeName m).toList (some (-7)) none = ['r', 'o', 'u', 'n', 'd', 'e', 'd']) = true then "ROUND_HALF_UP" else "ROUND_DOWN") =
      (if rounds m then "ROUND_HALF_UP" else "ROUND_DOWN") := by cases m <;> decide
  have unit : Value.decimal (decide ((1 : Int) < 0)) (Int.natAbs 1) (0 - -(sc : Int)) = .decimal false 1 sc := by simp
  have positive : decide ((sc : Int) < 0) = false := by simp
  -- what is common to the three formats
  have go : (u = .disp ∨ u = .zdisp ∨ u = .comp3) → ∀ (fast : Text → Bool → Value → Int → W Unit),
      (∀ {g c ds}, (∀ y ∈ ds, y ≤ 9) → number 10 ds = c → ds.length ≤ d → c < 10 ^ d → (g = true → sg = true ∧ c ≠ 0) → ∀ a off x,
        fast (figures ds) g a off x = keep z (putNum d sg u z (if g then -(c : Int) else c)) a off x) →
      ∀ (v : Value) (off : Nat) (x : Memory), off + z ≤ x.mem.length → Good f k z x.last →
      Alike f k z ((if decide ((sc : Int) ≠ 0) = true then
          let decimals (v : Value) : W Unit := do
            let n ← lift (quantize v (.decimal false 1 sc) (if rounds m then "ROUND_HALF_UP" else "ROUND_DOWN"))
            let t ← lift ((if decide ((sc : Int) ≤ 6) = true then strValue else fixed) n)
            let y ← lift (textAt t 0)
            let g := decide (y = ['-'])
            let t := lstrip (slice t (some (ofBool g)) (some (-(sc : Int) - 1))) '0' ++ slice t (some (-(sc : Int))) none
            tail d sg (slowWrite f k (modeName m) v off) t g n (fast t g n off)
          if isInt v = true then do
            let v ← lift (decimal v)
            decimals v
          else if (!isDecimal v) = true then slowWrite f k (modeName m) v off
          else decimals v
        else if isInt v = true then do
          let n ← lift (asInt v)
          let t ← lift (strValue v)
          let g := decide (n < 0)
          let t := slice t (some (ofBool g)) none
          tail d sg (slowWrite f k (modeName m) v off) t g v (fast t g v off)
        else slowWrite f k (modeName m) v off) x) (slowWrite f k (modeName m) v off x) := by
    intro hu fast hf v off x ho hg
    have slow := fun v => alike_slow f k z (modeName m) v off hg
    by_cases h0 : sc = 0
    · simp only [h0, Int.natCast_zero, ne_eq, not_true_eq_false, decide_false, Bool.false_eq_true, ↓reduceIte]
      cases v with
      | int n =>
        obtain ⟨ds, h1, h2, h3⟩ := whole_text n
        simp only [isInt, ↓reduceIte, bind, lift, asInt, strValue, h3]
        have e : Value.int n = result sc (decide (n < 0)) n.natAbs := by
          unfold result; rw [ite_eq_left h0]; congr 1; by_cases h : n < 0 <;> simp [h] <;> omega
        have w : (if decide (n < 0) = true then -(n.natAbs : Int) else (n.natAbs : Int)) = n := by by_cases h : n < 0 <;> simp [h] <;> omega
        have := tail_alike f sc hv hu hm (v := .int n) (n := n) (s := 0) (c := n.natAbs) (g := decide (n < 0)) (ds := ds) (off := off) (x := x)
          (slow := slowWrite f k (modeName m) (.int n) off) (fast := fast (figures ds) (decide (n < 0)) (.int n) off)
          rfl (by simp) (by rw [w, h0]; exact aligned_whole m n) h1 h2 rfl (fun a b c => by rw [hf h1 h2 a b c, e]) ho hg
        rw [← e] at this
        exact this
      | decimal g c s => exact slow _
      | other => exact slow _
    · have decimals : ∀ (g : Bool) (c : Nat) (s : Int), Alike f k z ((do
            let n ← lift (quantize (.decimal g c s) (.decimal false 1 sc) (if rounds m then "ROUND_HALF_UP" else "ROUND_DOWN"))
            let t ← lift ((if decide ((sc : Int) ≤ 6) = true then strValue else fixed) n)
            let y ← lift (textAt t 0)
            let g' := decide (y = ['-'])
            let t := lstrip (slice t (some (ofBool g')) (some (-(sc : Int) - 1))) '0' ++ slice t (some (-(sc : Int))) none
            tail d sg (slowWrite f k (modeName m) (.decimal g c s) off) t g' n (fast t g' n off) : W Unit) x)
          (slowWrite f k (modeName m) (.decimal g c s) off x) := by
        intro g c s
        obtain ⟨n, t, c', q1, q2, q3, q4⟩ := quantized g c s sc m
        obtain ⟨ds, t1, t2, ⟨y, t3, t4⟩, t5⟩ := cut_text g c' (sc := sc) (by omega)
        simp only [bind, lift, q3, plain_text, t3, t4, t5]
        have e : Value.decimal g c' sc = result sc g c' := by unfold result; rw [ite_eq_right h0]
        rw [e]
        exact tail_alike f sc hv hu hm q1 q2 q4 t1 t2 rfl (fun a b c => hf t1 t2 a b c _ _ _) ho hg
      have h0' : decide ((sc : Int) ≠ 0) = true := by simp; exact h0
      simp only [h0', ↓reduceIte]
      cases v with
      | int n =>
        have p : parts (.int n) = parts (.decimal (decide (n < 0)) n.natAbs 0) := by
          unfold parts; by_cases h : n < 0 <;> simp [h] <;> omega
        rw [slow_congr f k (modeName m) p]
        simp only [isInt, ↓reduceIte, decimal]
        exact decimals (decide (n < 0)) n.natAbs 0
      | decimal g c s => exact decimals g c s
      | other => exact slow _
  unfold py_writer
  simp only [show k.digits = (d : Int) from rfl, show k.usage = usageName u from rfl, show k.signed = sg from rfl, show k.size = (z : Int) from rfl, show k.scale = (sc : Int) from rfl]
  cases u
  all_goals simp only [usageName, String.reduceEq, String.reduceBEq, decide_true, decide_false, Bool.or_false, Bool.or_true, Bool.not_true, Bool.not_false,
    Bool.false_and, Bool.true_and, Bool.true_or, Bool.false_or, Bool.false_eq_true, ↓reduceIte]
  case lead | sepT | sepL | zlead | zcomp3 | zcomp | zcomp5 => exact ⟨_, rfl, fun _ h => nomatch h⟩
  case comp | comp5 | compx | index =>
    by_cases h0 : sc = 0
    · subst h0
      have ⟨g, a, b⟩ := binary_writer_same f (sg := sg) (by simp) hv hm
      refine ⟨g, ?_, b⟩
      simp only [k, a]; rfl
    · have e : (!decide ((sc : Int) ≠ 0)) = false := by simp; exact h0
      simp only [e]
      exact ⟨_, rfl, fun _ h => nomatch h⟩
  case disp =>
    simp only [pure, Except.pure, bind, Except.bind, ite_ok, rounding, decimal, scaleb, unit, positive, Bool.false_eq_true, ↓reduceIte]
    refine ⟨_, rfl, fun store e => ?_⟩
    injection e with e
    subst e
    exact go (by simp) (fastDisp z) (fun a b c e g => fastDisp_eq hv.1 a b c e g)
  case zdisp =>
    simp only [pure, Except.pure, bind, Except.bind, ite_ok, rounding, decimal, scaleb, unit, positive, Bool.false_eq_true, ↓reduceIte]
    refine ⟨_, rfl, fun store e => ?_⟩
    injection e with e
    subst e
    exact go (by simp) (fastZone z sg) (fun a b c e g => fastZone_eq hv.1 a b c e g)
  case comp3 =>
    simp only [pure, Except.pure, bind, Except.bind, ite_ok, rounding, decimal, scaleb, unit, positive, Bool.false_eq_true, ↓reduceIte]
    refine ⟨_, rfl, fun store e => ?_⟩
    injection e with e
    subst e
    exact go (by simp) (fastPacked z sg) (fun a b c e g => fastPacked_eq hv.1 a b c e g)

end Library
