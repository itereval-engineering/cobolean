import Cobol.Text

/-!
Unsigned DISPLAY numbers whose bytes are not all digits (`V.raw`): spaces in a field that was never filled, letters read from a file.

GnuCOBOL 3.1.2 does not stop on them. What it does depends on the statement and was measured on fields of 1 to 18 digits, with
random bytes (checks/raw_numbers.py). Wherever the rules below leave a doubt, the model stops. TRUSTED FILE.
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

/-- The number that a calculation reads. -/
def V.amount : V → V
  | .raw s b => .num (rawCalculated b) s
  | v => v

/-- The number to which `b` is added. ADD of 0 leaves the bytes of a raw number as they are, and COMPUTE does not: the model stops. -/
def V.augend : V → V → V
  | .raw _ _, .num 0 _ => .none
  | a, _ => a.amount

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

def ordersOf (a b : V) : List Ordering := match a, b with
  | .raw s b, .num w t => rawOrders s b w t
  | .num w t, .raw s b => (rawOrders s b w t).map Ordering.swap
  | .raw s b, .raw t c =>
    if s = t ∧ b.length = c.length then [byteOrder b c]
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

/-- MOVE to a number of `d` digits with `sc` decimals. A field of the same PICTURE takes the bytes as they are. Elsewhere a space
counts as 0, and so does a byte 00 between DISPLAY fields. -/
def rawMoved (s : Nat) (b : Bytes) (d sc : Nat) (sg : Bool) (u : Usage) : M Moved :=
  if u = .disp ∧ !sg ∧ d = b.length ∧ sc = s then .ok (.bytes b)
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

open Text in
/-- Under each position, the digit or `none` for a space. -/
def spreadBytes : List Char → Bytes → List (Option Nat)
  | [], _ => []
  | c :: cs, b =>
    if isDigitCell c then match b with
      | x :: r => (if x = 32 then none else some (x.toNat - 48)) :: spreadBytes cs r
      | [] => some 0 :: spreadBytes cs []
    else some 0 :: spreadBytes cs b

open Text in
/-- `edit` for digits and spaces: before the point a space is printed as it is, and it stops the suppression of the zeros; after
the point it is a 0. A floating symbol falls on the last space before the point. -/
def editSpaces (pic : String) (bwz : Bool) (s : Nat) (b : Bytes) : M Bytes :=
  let sh := shape pic
  let decimals := (sh.cells.drop sh.point).countP isDigitCell
  let whole := sh.cells.countP isDigitCell - decimals
  let t := rawAligned s b whole decimals
  if !b.all (fun c => isDigitByte c || c = 32) then bad "invalid digits"
  else match unknownShape pic sh with
  | some why => bad why
  | none =>
    if t.all (· == 48) then edit pic bwz 0 0
    else
      let under := spreadBytes sh.cells (t.take whole ++ (t.drop whole).map fun c => if c = 32 then 48 else c)
      let ds := under.map (·.getD 1)
      let firm := firmAt sh ds
      let out := sh.cells.mapIdx fun i c => if under.getD i (some 0) = none ∧ ("9Z*".contains c ∨ some c = sh.float) then ' ' else cell sh ds firm false i c
      let head := sh.cells.headD ' '
      match sh.float with
      | none => .ok (toBytes (if isSign head && sh.cells.dropLast.contains '$' then out.set 0 head else out))
      | some f =>
        if !under.contains none then .ok (toBytes (dropFloat sh f firm false out))
        else if sh.odd || head != f then bad "spaces in a PICTURE with a floating symbol"
        else
          let out := out.set 0 ' '
          let back := (out.take sh.point).reverse
          match back.findIdx? (· == ' ') with
          | some i => .ok (toBytes (out.set (back.length - 1 - i) (printed false f)))
          | none => bad "spaces in a PICTURE with a floating symbol"

end Core
