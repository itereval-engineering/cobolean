import Cobol.Numbers

/-! COMP-1 and COMP-2 of GnuCOBOL 3.1.2: binary32 and binary64, low byte first.

Written from measurements made by running cobc 3.1.2 as an external program: `checks/floats_vs_cobol.py`. A calculation
is exact: a field gives the decimal number that it holds, and the result is cut only when it is stored. -/

namespace Core.Floats
open Core.Numbers

/-- Significant digits that GnuCOBOL keeps of the number that a field holds. -/
def heldDigits : Nat := 96

def bitsOf (b : Bytes) : Nat := b.foldr (fun c n => c.toNat + 256 * n) 0

/-- The number that the bytes hold: `v / 10^s` at its smallest scale. -/
def read (long : Bool) (b : Bytes) : M (Int × Nat) :=
  let (fraction, width, bias) := if long then (52, 11, 1075) else (23, 8, 150)
  let n := bitsOf b
  let e := n / 2 ^ fraction % 2 ^ width
  let f := n % 2 ^ fraction
  let neg := n / 2 ^ (fraction + width) = 1
  if e = 2 ^ width - 1 then bad "infinity in a floating-point field"
  else if e = 0 ∧ f = 0 then if neg then bad "negative zero" else .ok (0, 0)
  else
    let m := if e = 0 then f else f + 2 ^ fraction
    let e := max e 1
    let (n, s) := if bias ≤ e then ((m * 2 ^ (e - bias) : Nat), 0) else (m * 5 ^ (bias - e), bias - e)
    let (v, s) := tidy n s
    let over := (toString v).length - heldDigits
    if over = 1 ∧ 0 < s then bad "floating-point number halfway between two decimal numbers" else
    let unit := 10 ^ over
    let v : Nat := near v.natAbs unit
    let (v, s) := if over ≤ s then (v, s - over) else (v * 10 ^ (over - s), 0)
    let (v, s) := tidy v s
    .ok (if neg then -v else v, s)

/-- `n / d` as `m * 2^e / 2^1200` with `m` of 53 bits, cut. -/
def cut53 (n d : Nat) : Nat × Nat :=
  let q := n <<< 1200 / d
  let e := q.log2 - 52
  (q >>> e, e)

/-- The bytes of the number `v / 10^s`: cut to binary64, then the nearest binary32 for COMP-1. -/
def written (long : Bool) (v : Int) (s : Nat) : M Bytes :=
  let size := if long then 8 else 4
  let bytes (n : Nat) : Bytes := (List.range size).map fun i => UInt8.ofNat (n / 256 ^ i % 256)
  if v = 0 then .ok (bytes 0) else
  let (m, e) := cut53 v.natAbs (10 ^ s)
  let (m, e) := if long then (m, e) else
    let q := m >>> 29
    let r := m % 2 ^ 29
    let q := if 2 ^ 28 < r ∨ r = 2 ^ 28 ∧ q % 2 = 1 then q + 1 else q
    if q = 2 ^ 24 then (2 ^ 23, e + 30) else (q, e + 29)
  let (fraction, bias, top) := if long then (52, 1075, 2047) else (23, 150, 255)
  if e + bias ≤ 1200 ∨ 1200 + top ≤ e + bias then bad "result too large or too small for a floating-point field" else
  let n := (e + bias - 1200) * 2 ^ fraction + m % 2 ^ fraction
  .ok (bytes (if v < 0 then n + (top + 1) * 2 ^ fraction else n))

/-- ROUNDED: 5 is added just after the decimal 17, or 8 for COMP-1, and the rest is cut. -/
def rounded (long : Bool) (v : Int) (s : Nat) : Int × Nat :=
  let kept := if long then 18 else 9
  if s < kept ∨ v = 0 then (v, s) else
  let n := (v.natAbs + 5 * 10 ^ (s - kept)) / 10 ^ (s - kept)
  (if v < 0 then -(n : Int) else n, kept)

/-- What DISPLAY prints: 16 significant digits, or 8 for COMP-1, without the zeros that end the decimals. -/
def shown (long : Bool) (v : Int) (s : Nat) : Bytes :=
  let digits := if long then 16 else 8
  if v = 0 then [48] else
  let n := v.natAbs
  let len := (toString n).length
  let (q, up) :=
    if len ≤ digits then (n * 10 ^ (digits - len), 0) else
    let unit := 10 ^ (len - digits)
    let q := n / unit
    let r := n % unit
    let q := if unit < 2 * r ∨ unit = 2 * r ∧ q % 2 = 1 then q + 1 else q
    if q = 10 ^ digits then (q / 10, 1) else (q, 0)
  let e : Int := (len : Int) - 1 - s + up
  let ds := (digitsOf q digits)
  let bare (b : Bytes) : Bytes := (b.reverse.dropWhile (· == 48)).reverse
  let pointed (whole decimals : Bytes) : Bytes := if decimals.isEmpty then whole else whole ++ 46 :: decimals
  let body :=
    if e < -4 ∨ (digits : Int) ≤ e then
      pointed (ds.take 1) (bare (ds.drop 1)) ++ 69 :: (if e < 0 then 45 else 43) :: digitsOf e.natAbs 1
    else if e < 0 then pointed [48] (bare (zeros (e.natAbs - 1) ++ ds))
    else pointed (ds.take (e.toNat + 1)) (bare (ds.drop (e.toNat + 1)))
  if v < 0 then 45 :: body else body

/-- How a comparison orders two numbers when one is in a floating-point field: equal within a ten-millionth of the larger one.
GnuCOBOL calculates this in floating point: too close to the limit, the program stops. -/
def order (a b : V) : M V := match a, b with
  | .num v s, .num w t =>
    let x := v * ((10 ^ (max s t - s) : Nat) : Int)
    let y := w * ((10 ^ (max s t - t) : Nat) : Int)
    let most := max x.natAbs y.natAbs
    let apart : Nat := (x - y).natAbs * 10 ^ 7
    let limit : Int := (apart : Int) - most
    if x = y then .ok (.num 0 0)
    else if limit.natAbs * 10 ^ 8 ≤ most then bad "floating-point numbers at the limit of equality"
    else .ok (.num (if apart < most then 0 else if x < y then -1 else 1) 0)
  | _, _ => bad "number expected"

/-- FUNCTION MAX (`sign` 1) or MIN (`sign` -1) of two numbers when one is in a floating-point field: the first one if they are
equal for `order`. -/
def extreme (sign : Int) (a b : V) : M V := do
  match ← order b a with
  | .num v _ => .ok (if v = sign then b else a)
  | _ => bad "number expected"

end Core.Floats
