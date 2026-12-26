/-!
What the Python operations used by the numbers of runtimes/python/cobolrt.py do.

TRUSTED, with checks/python_library.py: to be read against the reference of Python. It imports nothing: neither the model
nor the definition of `lean/Spec` appears here.
-/

namespace Library

/-- How a function ends without a result. -/
inductive Stop where
  /-- `raise SizeError()` -/
  | size
  /-- `raise CobolError(...)`: the message is not kept -/
  | cobol
  /-- Any exception that the library does not raise itself: division by zero of Python, a key that a dictionary does not
  have, 10 to a negative power used as a whole number, a loop that does not end. -/
  | crash
  deriving Repr, DecidableEq

abbrev R := Except Stop

/-- A number given to the library, `n / 10^s`: `int` when `s` is 0, else a `Decimal` with `s` decimals. -/
structure Dec where
  n : Int
  s : Nat
  deriving Repr, DecidableEq

/-- `_num`: the coefficient and the scale. -/
def num (d : Dec) : Int × Int := (d.n, d.s)

/-- `_dec(n, s)`; for a negative `s` its value is whole. -/
def dec (n s : Int) : Dec := if s < 0 then ⟨n * 10 ^ (-s).toNat, 0⟩ else ⟨n, s.toNat⟩

/-- An `int` where the library waits for a number. -/
def whole' (n : Int) : Dec := ⟨n, 0⟩

/-- The attributes of a numeric PICTURE (class `Num`). -/
structure Format where
  digits : Int
  scale : Int
  size : Int
  signed : Bool
  usage : String

/-- `a // b`, toward minus infinity. -/
def floordiv (a b : Int) : R Int := if b = 0 then .error .crash else .ok (a.fdiv b)

/-- `a % b`, of the sign of `b`. -/
def mod (a b : Int) : R Int := if b = 0 then .error .crash else .ok (a.fmod b)

def divmod (a b : Int) : R (Int × Int) := if b = 0 then .error .crash else .ok (a.fdiv b, a.fmod b)

/-- `a ** b`. For a negative `b` Python gives a `float`, which no calculation of the library may meet. -/
def pow (a b : Int) : R Int := if b < 0 then .error .crash else .ok (a ^ b.toNat)

/-- `abs(a)` -/
def absolute (a : Int) : Int := if a < 0 then -a else a

/-- `True` is 1 in a calculation. -/
def ofBool (b : Bool) : Int := if b then 1 else 0

/-- `a.bit_length()`: the number of binary digits of `|a|`, 0 for 0. -/
def bitLength (a : Int) : Int := if a = 0 then 0 else a.natAbs.log2 + 1

/-- `{...}[key]` -/
def lookup (key : String) : List (String × Bool) → R Bool
  | [] => .error .crash
  | (k, v) :: r => if key = k then .ok v else lookup key r

/-- `while test: step`. Without a bound given in advance a loop may not end: `crash` when `fuel` is used up. -/
def loop {α : Type} : Nat → (α → R Bool) → (α → R α) → α → R α
  | 0, _, _, _ => .error .crash
  | fuel + 1, test, step, z => do if ← test z then loop fuel test step (← step z) else pure z

/-! ## Bytes and texts

`bytes` and `bytearray` are lists of bytes, `str` a list of characters. Where Python would do something that is not said
here, the result is `crash`: a proof that `crash` does not happen is also a proof that the case does not arise. -/

abbrev Octets := List UInt8
abbrev Bytearray := List UInt8
abbrev Text := List Char

/-- `l[i]`; a negative `i` counts from the end. -/
def item {α : Type} (l : List α) (i : Int) : R α :=
  let j := if i < 0 then i + l.length else i
  if j < 0 then .error .crash else match l[j.toNat]? with
    | some x => .ok x
    | none => .error .crash

/-- `b[i]` for bytes: a whole number. -/
def byteAt (b : Octets) (i : Int) : R Int := do pure ((← item b i).toNat : Int)
/-- `t[i]` for a text: a text of one character. -/
def textAt (t : Text) (i : Int) : R Text := do pure [← item t i]

/-- One end of `l[lo:hi]`: from the end if it is negative, and never outside. -/
def edge (n : Nat) (i : Int) : Nat := min n (if i < 0 then i + n else i).toNat

/-- `l[lo:hi]` -/
def slice {α : Type} (l : List α) (lo hi : Option Int) : List α :=
  (l.take (hi.elim l.length (edge l.length))).drop (lo.elim 0 (edge l.length))

/-- `b[i] = v` in a `bytearray` -/
def setByte (b : Bytearray) (i v : Int) : R Bytearray :=
  let j := if i < 0 then i + b.length else i
  if j < 0 ∨ (b.length : Int) ≤ j ∨ v < 0 ∨ 255 < v then .error .crash else .ok (b.set j.toNat (UInt8.ofNat v.toNat))

/-- `b.pop(i)`: the byte, and what is left -/
def popByte (b : Bytearray) (i : Int) : R (Int × Bytearray) := do
  let c ← byteAt b i
  pure (c, b.eraseIdx (if i < 0 then i + b.length else i).toNat)

/-- `bytes((v,))` -/
def oneByte (v : Int) : R Octets := if v < 0 ∨ 255 < v then .error .crash else .ok [UInt8.ofNat v.toNat]

/-- `v in b`: Python refuses what is not a byte. -/
def byteIn (v : Int) (b : Octets) : R Bool := if v < 0 ∨ 255 < v then .error .crash else .ok (b.contains (UInt8.ofNat v.toNat))

/-- `b.index(v)`: the first place -/
def placeOf (b : Octets) (v : Int) : R Int := do
  if ← byteIn v b then pure (b.idxOf (UInt8.ofNat v.toNat) : Int) else throw .crash

/-- `c in t` for a text `c` of one character -/
def charIn (c t : Text) : R Bool := match c with
  | [c] => .ok (t.contains c)
  | _ => .error .crash

/-- `b.translate(table)` -/
def translate (b table : Octets) : R Octets :=
  if table.length = 256 then .ok (b.map fun c => table[c.toNat]!) else .error .crash

/-- The bytes of a number, the smallest first. -/
def smallFirst : Nat → Nat → Octets
  | 0, _ => []
  | k + 1, n => UInt8.ofNat (n % 256) :: smallFirst k (n / 256)

/-- The number that bytes make, the smallest first. -/
def sumBytes : Octets → Nat
  | [] => 0
  | c :: b => c.toNat + 256 * sumBytes b

/-- `n.to_bytes(size, order, signed=signed)`: Python refuses a number that does not fit. -/
def toBytes (n size : Int) (order : String) (signed : Bool) : R Octets :=
  let k := size.toNat
  let fit := if signed then -(2 ^ (8 * k - 1)) ≤ n ∧ n < 2 ^ (8 * k - 1) else 0 ≤ n ∧ n < 2 ^ (8 * k)
  if size < 1 ∨ ¬fit then .error .crash
  else
    let b := smallFirst k (if n < 0 then n + 2 ^ (8 * k) else n).toNat
    if order = "big" then .ok b.reverse else if order = "little" then .ok b else .error .crash

/-- `int.from_bytes(b, order, signed=signed)` -/
def fromBytes (b : Octets) (order : String) (signed : Bool) : R Int := do
  let n ← if order = "big" then pure (sumBytes b.reverse) else if order = "little" then pure (sumBytes b) else throw .crash
  pure (if signed ∧ b ≠ [] ∧ 2 ^ (8 * b.length - 1) ≤ n then (n : Int) - 2 ^ (8 * b.length) else n)

def isFigure (c : Char) : Bool := decide (48 ≤ c.toNat) && decide (c.toNat ≤ 57)
/-- The number that decimal digits write. -/
def written (t : Text) : Nat := t.foldl (fun n c => n * 10 + (c.toNat - 48)) 0

/-- `t.isdigit()`, for texts of ASCII characters -/
def textDigits (t : Text) : Bool := !t.isEmpty && t.all isFigure
/-- `b.isdigit()` -/
def byteDigits (b : Octets) : Bool := !b.isEmpty && b.all fun c => decide (48 ≤ c.toNat) && decide (c.toNat ≤ 57)

/-- `int(t)`: only digits are described here. -/
def textInt (t : Text) : R Int := if textDigits t then .ok (written t) else .error .crash

/-- `b.decode()`: only ASCII is described here. -/
def decode (b : Octets) : R Text := if b.all (fun c => decide (c.toNat < 128)) then .ok (b.map fun c => Char.ofNat c.toNat) else .error .crash
/-- `t.encode()`: only ASCII is described here. -/
def encode (t : Text) : R Octets := if t.all (fun c => decide (c.toNat < 128)) then .ok (t.map fun c => UInt8.ofNat c.toNat) else .error .crash
/-- `int(b)` for bytes: only digits are described here. -/
def bytesInt (b : Octets) : R Int := do textInt (← decode b)

/-- `str(n)` for a whole number -/
def str (n : Int) : Text := if n < 0 then '-' :: Nat.toDigits 10 n.natAbs else Nat.toDigits 10 n.natAbs

/-- `t.rjust(width, c)` -/
def rjust (t : Text) (width : Int) (c : Char) : Text := List.replicate (width.toNat - t.length) c ++ t
/-- `t.zfill(width)`: a text with a sign is not described here. -/
def zfill (t : Text) (width : Int) : R Text :=
  if t.head? = some '-' ∨ t.head? = some '+' then .error .crash else .ok (rjust t width '0')
/-- `t.lstrip(c)` -/
def lstrip (t : Text) (c : Char) : Text := t.dropWhile (· == c)

/-- `b.hex()` -/
def hex (b : Octets) : Text := b.flatMap fun c => [Nat.digitChar (c.toNat / 16), Nat.digitChar (c.toNat % 16)]

def hexFigure (c : Char) : R Nat :=
  if isFigure c then .ok (c.toNat - 48) else if 97 ≤ c.toNat ∧ c.toNat ≤ 102 then .ok (c.toNat - 87) else .error .crash
/-- `bytes.fromhex(t)`: only `0` to `9` and `a` to `f` are described here. -/
def fromHex : Text → R Octets
  | [] => .ok []
  | [_] => .error .crash
  | x :: y :: t => do
    let a ← hexFigure x
    let b ← hexFigure y
    let r ← fromHex t
    pure (UInt8.ofNat (16 * a + b) :: r)

/-! ## Numbers with their type -/

/-- What a program gives to a field: an `int`; a `Decimal`, that is a sign, a whole number `c` and the number `s` of its
decimals (minus its exponent); or anything else. -/
inductive Value where
  | int (n : Int)
  | decimal (neg : Bool) (c : Nat) (s : Int)
  | other
  deriving Repr, DecidableEq

/-- `type(v) is int` -/
def isInt : Value → Bool | .int _ => true | _ => false
/-- `type(v) is Decimal` -/
def isDecimal : Value → Bool | .decimal .. => true | _ => false
/-- `_num(v)`: the coefficient and the scale; the exponent of a `Decimal` with fewer than no decimals is calculated. -/
def parts : Value → R (Int × Int)
  | .int n => .ok (n, 0)
  | .decimal g c s =>
    let c := if s < 0 then c * 10 ^ (-s).toNat else c
    .ok (if g then -(c : Int) else c, max s 0)
  | .other => .error .cobol
/-- `bool(v)` -/
def truthy : Value → Bool | .int n => decide (n ≠ 0) | .decimal _ c _ => decide (c ≠ 0) | .other => true
/-- An operation between whole numbers. -/
def asInt : Value → R Int | .int n => .ok n | _ => .error .crash
/-- What a variable that may be `None` holds, where a value is needed. -/
def held {α : Type} : Option α → R α | some x => .ok x | none => .error .crash

/-- `Decimal(v)` -/
def decimal : Value → R Value | .int n => .ok (.decimal (decide (n < 0)) n.natAbs 0) | .decimal g c s => .ok (.decimal g c s) | .other => .error .crash
/-- `v.scaleb(e)`. The context of the library has the largest precision and exponents that Python allows: nothing is lost. -/
def scaleb : Value → Int → R Value | .decimal g c s, e => .ok (.decimal g c (s - e)) | _, _ => .error .crash
/-- `Decimal(t)`: only digits followed by `E-` and digits are described here. -/
def decimalText (t : Text) : R Value := match t.dropWhile isFigure with
  | 'E' :: '-' :: e =>
    let d := t.takeWhile isFigure
    if textDigits d ∧ textDigits e then .ok (.decimal false (written d) (written e)) else .error .crash
  | _ => .error .crash

/-- `v.quantize(unit, rounding)`, with the same context: the number of decimals of `unit`; the sign stays, on zero too. -/
def quantize : Value → Value → String → R Value
  | .decimal g c s, .decimal _ _ u, rounding =>
    if s ≤ u then .ok (.decimal g (c * 10 ^ (u - s).toNat) u)
    else
      let d := 10 ^ (s - u).toNat
      if rounding = "ROUND_DOWN" then .ok (.decimal g (c / d) u)
      else if rounding = "ROUND_HALF_UP" then .ok (.decimal g (c / d + if d ≤ 2 * (c % d) then 1 else 0) u)
      else .error .crash
  | _, _, _ => .error .crash

/-- The text of a `Decimal` without exponent: at least one digit before the point, and `s` after it. -/
def pointText (g : Bool) (c s : Nat) : Text :=
  let d := rjust (Nat.toDigits 10 c) (s + 1) '0'
  (if g then ['-'] else []) ++ if s = 0 then d else d.take (d.length - s) ++ '.' :: d.drop (d.length - s)

/-- `"{:f}".format(v)` for a `Decimal`: a negative number of decimals is not described here. -/
def fixed : Value → R Text
  | .decimal g c s => if s < 0 then .error .crash else .ok (pointText g c s.toNat)
  | _ => .error .crash

/-- `str(v)`: the texts with an exponent are not described here. -/
def strValue : Value → R Text
  | .int n => .ok (str n)
  | .decimal g c s => if s < 0 ∨ ((Nat.toDigits 10 c).length : Int) - s ≤ -6 then .error .crash else .ok (pointText g c s.toNat)
  | .other => .error .crash

/-- `d.get(key)` -/
def get {α : Type} (key : Int) : List (Int × α) → Option α
  | [] => none
  | (k, v) :: r => if k = key then some v else get key r

/-! ## The memory

A function on a field reads and changes the memory of the program, and `last`: the bytes and the value of the last number
seen in the field. An exception leaves both as they are at that time. -/

structure Memory where
  mem : Bytearray
  last : Octets × Value

/-- A calculation that reads and changes the memory. -/
def W (α : Type) : Type := Memory → R α × Memory

instance : Monad W where
  pure a := fun m => (.ok a, m)
  bind x f := fun m => match x m with
    | (.ok a, m) => f a m
    | (.error e, m) => (.error e, m)

/-- A calculation that does not touch the memory. -/
def lift {α : Type} (x : R α) : W α := fun m => (x, m)

/-- `mem[lo:hi]` -/
def memory (lo hi : Int) : W Octets := fun m => (.ok (slice m.mem (some lo) (some hi)), m)
/-- `mem[lo:hi] = b`: only a place inside the memory is described here. -/
def setMemory (lo hi : Int) (b : Octets) : W Unit := fun m =>
  if 0 ≤ lo ∧ lo ≤ hi ∧ hi ≤ m.mem.length then (.ok (), { m with mem := m.mem.take lo.toNat ++ b ++ m.mem.drop hi.toNat })
  else (.error .crash, m)
/-- `last[0]` and `last[1]` -/
def lastBytes : W Octets := fun m => (.ok m.last.1, m)
def lastValue : W Value := fun m => (.ok m.last.2, m)
def setLastBytes (b : Octets) : W Unit := fun m => (.ok (), { m with last := (b, m.last.2) })
def setLastValue (v : Value) : W Unit := fun m => (.ok (), { m with last := (m.last.1, v) })

end Library
