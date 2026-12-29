import Cobol.Text

/-!
DISPLAY numbers whose bytes are not all digits (`V.raw`): spaces in a field that was never filled, letters read from a file. A field
with a sign is raw only when its bytes are digits and spaces.

GnuCOBOL 3.1.2 does not stop on them. What it does depends on the statement and was measured on fields of 1 to 18 digits, with
random bytes (checks/raw_numbers.py). Wherever the rules below leave a doubt, the model stops. TRUSTED FILE.
-/

/-!
A `V.raw` made of digits is a COMP-3 field whose sign is 0, as in a field full of bytes 00 or of spaces. GnuCOBOL reads its digits as a
positive number. Only the sign differs afterwards: a MOVE to the same PICTURE copies the bytes, and ADD can leave the sign 0.
-/

namespace Core

def isDigitByte (c : UInt8) : Bool := 48 ≤ c && c ≤ 57

/-- `v * 10 + (c - 48)` for each byte `c`, in 64 bits. -/
def rawFold (b : Bytes) : Nat := b.foldl (fun v c => (v * 10 + c.toNat + (2 ^ 64 - 48)) % 2 ^ 64) 0

/-- The bytes from the first one whose low half is not zero, or the last byte. -/
def rawSkip : Bytes → Bytes
  | c :: d :: r => if c % 16 = 0 then rawSkip (d :: r) else c :: d :: r
  | b => b

/-- What a calculation reads. A first byte 00 or FF stands for a number too small or too large. -/
def rawCalculated (b : Bytes) : Int :=
  if b.headD 48 = 0 then -(10 ^ b.length : Nat)
  else if b.headD 48 = 255 then (10 ^ b.length : Nat)
  else rawFold (rawSkip b)

/-- What the comparison with a whole number reads: a signed number of 64 bits. -/
def rawSum (b : Bytes) : Int :=
  let v := rawFold b
  if v < 2 ^ 63 then v else (v : Int) - (2 ^ 64 : Nat)

/-- What `ADD A TO B` and `SUBTRACT A FROM B` read in a whole number of at most 9 digits: other bytes count as 0. -/
def rawFilled (b : Bytes) : Nat := b.foldl (fun v c => v * 10 + if isDigitByte c then c.toNat - 48 else 0) 0

/-- What `ADD A TO B` reads in such a field with a sign. -/
def rawAdded (signed : Bool) (b : Bytes) : Int := if signed then rawSum b else rawFilled b

/-- The digits of a COMP-3 field whose sign is 0. -/
def unsignedPacked (d s : Nat) (u : Usage) (b : Bytes) : Option Bytes :=
  let ns := b.flatMap fun c => [c / 16, c % 16]
  let ds := ns.dropLast
  if u = .comp3 && s ≤ d && d ≤ 18 && ns.getLast? == some 0 && ds.all (· ≤ 9) && (d % 2 == 1 || ds.head? == some 0) then
    some ((ds.drop (ds.length - d)).map (· + 48))
  else none

/-- A COMP-3 field without a sign as the number that it is for everything but ADD. -/
def V.settled : V → V
  | .raw s b sg => if b.all isDigitByte then .num (rawFold b) s else .raw s b sg
  | v => v

/-- The number that a calculation reads. -/
def V.amount : V → V
  | .raw s b _ => .num (rawCalculated b) s
  | v => v

/-- The number from which `b` is subtracted, and the one to which it is added (`V.augend`). ADD of 0 leaves the bytes of a raw number
as they are, and COMPUTE does not: the model stops. -/
def V.minuend (a b : V) : V := match a, b.settled with
  | .raw _ _ _, .num 0 _ => .none
  | a, _ => a.amount

/-- ADD of a whole number to a COMP-3 field without decimals can also leave its sign 0. -/
def V.augend (a b : V) : V := match a, b.amount with
  | .raw 0 d _, .num v s => if d.all isDigitByte && v % (10 ^ s : Nat) == 0 then .none else a.minuend b
  | a, _ => a.minuend b

@[simp] theorem V.minuend_num (v : Int) (s : Nat) (b : V) : (V.num v s).minuend b = .num v s := rfl

@[simp] theorem V.augend_num (v : Int) (s : Nat) (b : V) : (V.num v s).augend b = .num v s := rfl

@[simp] theorem V.amount_num (v : Int) (s : Nat) : (V.num v s).amount = .num v s := rfl

/-! ## Comparisons -/

def byteOrder : Bytes → Bytes → Ordering
  | [], [] => .eq
  | [], _ :: _ => .lt
  | _ :: _, [] => .gt
  | a :: r, b :: t => if a < b then .lt else if b < a then .gt else byteOrder r t

def decimalOrder (v : Int) (s : Nat) (w : Int) (t : Nat) : Ordering :=
  compare (v * 10 ^ (max s t - s)) (w * 10 ^ (max s t - t))

/-- `d` digits of `n`. -/
def rawDigits (n : Nat) : Nat → Bytes
  | 0 => []
  | d + 1 => rawDigits (n / 10) d ++ [UInt8.ofNat (48 + n % 10)]

/-- The orders that GnuCOBOL can find between a raw number and a number, which may be a constant, a field of the same PICTURE (the
bytes are then compared) or another one. A constant that the PICTURE cannot hold is compared when the program is compiled. -/
def rawOrders (s : Nat) (b : Bytes) (w : Int) (t : Nat) : List Ordering :=
  (if s = 0 then [decimalOrder (rawSum b) 0 w t] else []) ++
  (if s = 0 ∧ t = 0 then [] else [decimalOrder (rawCalculated b) s w t]) ++
  (if s = t ∧ 0 ≤ w ∧ w < (10 ^ b.length : Nat) then [byteOrder b (rawDigits w.toNat b.length)] else []) ++
  (if w < 0 then [.gt] else if decimalOrder w t (10 ^ b.length : Nat) s = .lt then [] else [.lt])

/-- What the comparison of a whole number reads on its left: with a sign, a space in the last place counts as 0. -/
def rawLeft (signed : Bool) (b : Bytes) : Int := rawSum (if signed ∧ b.getLast? = some 32 then b.dropLast ++ [48] else b)

/-- `rawOrders` for a field with a sign. -/
def signedOrders (s : Nat) (b : Bytes) (w : Int) (t : Nat) : List Ordering :=
  (if s = 0 then [decimalOrder (rawSum b) 0 w t, decimalOrder (rawLeft true b) 0 w t] else []) ++
  (if s = 0 ∧ t = 0 then [] else [decimalOrder (rawCalculated b) s w t]) ++
  (if decimalOrder w.natAbs t (10 ^ b.length : Nat) s = .lt then [] else if w < 0 then [.gt] else [.lt])

/-- The order of two raw numbers one of which has a sign. -/
def signedOrder (s : Nat) (b : Bytes) (signed : Bool) (t : Nat) (c : Bytes) : Ordering :=
  if t ≠ 0 then decimalOrder (rawCalculated b) s (rawCalculated c) t
  else
    let x := if s = 0 then rawLeft signed b else rawCalculated b
    if !signed ∧ x < 0 ∧ rawSum c < 0 then .gt else decimalOrder x s (rawSum c) 0

def ordersOf (a b : V) : List Ordering := match a.settled, b.settled with
  | .num v s, .num w t => [decimalOrder v s w t]
  | .raw s b sg, .num w t => if sg then signedOrders s b w t else rawOrders s b w t
  | .num w t, .raw s b sg => (if sg then signedOrders s b w t else rawOrders s b w t).map Ordering.swap
  | .raw s b sg, .raw t c tg =>
    if sg ∨ tg then [signedOrder s b sg t c]
    else if s = t ∧ b.length = c.length then [byteOrder b c]
    else if s = 0 ∧ t = 0 then [if rawSum b < 0 ∧ rawSum c < 0 then .gt else compare (rawSum b) (rawSum c)]
    else if s = 0 ∨ t = 0 then []
    else [decimalOrder (rawCalculated b) s (rawCalculated c) t]
  | _, _ => []

/-- Are two numbers equal, or in which order are they, when all the ways to compare them agree? -/
def agreed (equal : Bool) : List Ordering → Option Ordering
  | [] => none
  | o :: r => if r.all fun x => x == o || equal && x != .eq && o != .eq then some o else none

/-! ## MOVE -/

/-- The bytes as the digits of a PICTURE with `whole` places before the point and `decimals` after it. -/
def rawAligned (s : Nat) (b : Bytes) (whole decimals : Nat) : Bytes :=
  let w := List.replicate whole 48 ++ b.take (b.length - s)
  w.drop (w.length - whole) ++ (b.drop (b.length - s) ++ List.replicate decimals 48).take decimals

/-- What a field receives. -/
inductive Moved where
  /-- these bytes -/
  | bytes (b : Bytes)
  /-- this whole number, at the scale of the field -/
  | whole (n : Nat)

/-- MOVE to a number of `d` digits with `sc` decimals. A field of the same PICTURE takes the bytes as they are, unless they have a sign
(`signed`). Elsewhere a space counts as 0, and so does a byte 00 between DISPLAY fields. -/
def rawMoved (s : Nat) (b : Bytes) (signed : Bool) (d sc : Nat) (sg : Bool) (u : Usage) : M Moved :=
  if !signed ∧ u = .disp ∧ !sg ∧ d = b.length ∧ sc = s then .ok (.bytes b)
  else if !(u = .comp3 ∨ u = .disp ∨ u = .lead ∨ u = .sepT ∨ u = .sepL) ∨ d < sc then bad "number without digits in a binary field"
  else
    let t := (rawAligned s b (d - sc) sc).map fun c => if c = 32 ∨ c = 0 ∧ u ≠ .comp3 then 48 else c
    if t.all isDigitByte then .ok (.whole (t.foldl (fun v c => v * 10 + (c.toNat - 48)) 0))
    else if u = .disp ∧ !sg then .ok (.bytes t)
    else bad "invalid digits"

/-! ## DISPLAY -/

/-- Is it a digit or one of `+ , - /`? -/
def isShownByte (c : UInt8) : Bool := isDigitByte c || c = 43 || c = 44 || c = 45 || c = 47

/-- Before the point the bytes, without the 00; after it 0 for what is neither a digit nor one of `B + , - /`. `B` is a space. -/
def rawShown (s : Nat) (b : Bytes) : Bytes :=
  ((b.take (b.length - s)).filter (· ≠ 0)).map (fun c => if c = 66 then 32 else c) ++
  if s = 0 then [] else 46 :: (b.drop (b.length - s)).map fun c => if c = 66 then 32 else if isShownByte c then c else 48

/-! ## MOVE to an edited field -/

/-- Under a position: a digit, or a byte that is printed as it is. -/
inductive Under where
  | digit (n : Nat)
  | copied (b : UInt8)

/-- Such a byte counts as a digit that is not 0. -/
def Under.count : Under → Nat
  | .digit n => n
  | .copied _ => 1

def Under.isCopied : Under → Bool
  | .digit _ => false
  | .copied _ => true

def under (c : UInt8) : Under := if isDigitByte c then .digit (c.toNat - 48) else .copied (if c = 66 then 32 else c)

open Text in
/-- What is under each position. -/
def spreadBytes : List Char → Bytes → List Under
  | [], _ => []
  | c :: cs, b =>
    if isDigitCell c then match b with
      | x :: r => under x :: spreadBytes cs r
      | [] => .digit 0 :: spreadBytes cs []
    else .digit 0 :: spreadBytes cs b

open Text in
/-- `edit` for bytes that are not all digits. Before the point such a byte is printed as it is, and it stops the suppression of the
zeros; after the point it is a 0, but for `B + , - /`. `B` is a space. A floating symbol falls on the last space before the point. -/
def editBytes (pic : String) (bwz : Bool) (s : Nat) (b : Bytes) : M Bytes :=
  let sh := shape pic
  let decimals := (sh.cells.drop sh.point).countP isDigitCell
  let whole := sh.cells.countP isDigitCell - decimals
  let t := rawAligned s b whole decimals
  if sh.float.isSome && !b.all (fun c => isDigitByte c || c = 32) then bad "invalid digits"
  else match unknownShape pic sh with
  | some why => bad why
  | none =>
    if t.all (· == 48) then edit pic bwz 0 0
    else if sh.cells.contains '*' && (t.dropWhile (· == 48)).head? == some 66 then bad "letter B under an asterisk"
    else
      let below := spreadBytes sh.cells (t.take whole ++ (t.drop whole).map fun c => if c = 66 || isShownByte c then c else 48)
      let ds := below.map Under.count
      let firm := firmAt sh ds
      let out := sh.cells.mapIdx fun i c => match below.getD i (.digit 0) with
        | .copied x => if "9Z*".contains c ∨ some c = sh.float then Char.ofNat x.toNat else cell sh ds firm false i c
        | .digit _ => cell sh ds firm false i c
      let head := sh.cells.headD ' '
      match sh.float with
      | none => .ok (toBytes (if isSign head && sh.cells.dropLast.contains '$' then out.set 0 head else out))
      | some f =>
        if !below.any Under.isCopied then .ok (toBytes (dropFloat sh f firm false out))
        else if sh.odd || head != f then bad "spaces in a PICTURE with a floating symbol"
        else
          let out := out.set 0 ' '
          let back := (out.take sh.point).reverse
          match back.findIdx? (· == ' ') with
          | some i => .ok (toBytes (out.set (back.length - 1 - i) (printed false f)))
          | none => bad "spaces in a PICTURE with a floating symbol"

end Core
