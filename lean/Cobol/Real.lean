import Cobol.Numbers

/-! EXP, LOG and the functions of an angle, as GnuCOBOL 3.1.2 gives them.

Measured (checks/real_functions.py): the result is the true value, cut to six 64-bit words as a square root is, then rounded to 96
digits. The true value is found here with whole numbers of `2 ^ -1280`, and each step is cut to such a number. TRUSTED FILE. -/

namespace Core.Real

open Numbers

def bits : Nat := 1280
def one : Nat := 1 <<< bits
/-- EXP and EXP10: the largest power of e that was compared. -/
def largest : Nat := 200
/-- Units of the last word; 5 were seen. -/
def doubt : Nat := 16

def product (x y : Nat) : Nat := (x * y) >>> bits
def ratio (x y : Nat) : Nat := (x <<< bits) / y
/-- `y` with the sign of `x`. -/
def signed (x y : Int) : Int := if x < 0 then -y else y
def quotient (x y : Int) : Int := signed x (signed y (ratio x.natAbs y.natAbs))

/-- `x + s x ^ 3 / 3 + x ^ 5 / 5 + ...` where `square` is `x ^ 2` and `s` is 1 or -1. -/
def atanSeries (x square : Nat) (s : Int) : Int :=
  let rec go : (fuel term n : Nat) → (sign total : Int) → Int
    | 0, _, _, _, total => total
    | fuel + 1, term, n, sign, total =>
      if term = 0 then total
      else
        let term := product term square
        go fuel term (n + 2) (sign * s) (total + sign * s * (term / (n + 2) : Nat))
  go bits x 1 1 x

def pi : Nat :=
  let a := one / 5
  let b := one / 239
  (16 * atanSeries a (product a a) (-1) - 4 * atanSeries b (product b b) (-1)).toNat

/-- The logarithm of `x > 0`: `x` is `2 ^ k * (1 - z) / (1 + z)`. -/
def log (x : Nat) : Int :=
  let size := x.log2 + 1
  let m := (x >>> (size - bits)) <<< (bits - size)
  let z := ratio (one - m) (one + m)
  let third := one / 3
  ((size : Int) - bits) * (2 * atanSeries third (product third third) 1) - 2 * atanSeries z (product z z) 1

/-- The power of e: of `x / 2 ^ 16`, squared 16 times. -/
def exp (x : Int) : Nat :=
  let y := x.natAbs >>> 16
  let rec go : (fuel term k total : Nat) → Nat
    | 0, _, _, total => total
    | fuel + 1, term, k, total =>
      if term = 0 then total
      else
        let term := product term y / (k + 1)
        go fuel term (k + 1) (total + term)
  let r := (List.range 16).foldl (fun r _ => product r r) (go bits one 0 one)
  if x < 0 then ratio one r else r

def sinCos (x : Int) : Int × Int :=
  let half := pi / 2
  let r := x.natAbs % half
  -- the terms of the power of e, by the rest of their rank by 4
  let rec go : (fuel term k : Nat) → (c s : Int) → Int × Int
    | 0, _, _, c, s => (s, c)
    | fuel + 1, term, k, c, s =>
      if term = 0 then (s, c)
      else
        let next := product term r / (k + 1)
        match k % 4 with
        | 0 => go fuel next (k + 1) (c + term) s
        | 1 => go fuel next (k + 1) c (s + term)
        | 2 => go fuel next (k + 1) (c - term) s
        | _ => go fuel next (k + 1) c (s - term)
  let (s, c) := go bits one 0 0 0
  let (s, c) := match x.natAbs / half % 4 with
    | 0 => (s, c)
    | 1 => (c, -s)
    | 2 => (-s, -c)
    | _ => (-c, s)
  (signed x s, c)

/-- The arc tangent of `x`, from 0 to 1, whose half has the tangent `x / (1 + sqrt (1 + x ^ 2))`. -/
def atanSmall (x : Nat) : Nat :=
  let halved (x : Nat) := ratio x (one + isqrt ((one <<< bits) + x * x))
  let x := halved (halved x)
  (4 * atanSeries x (product x x) (-1)).toNat

def atan (x : Nat) : Nat := if x > one then pi / 2 - atanSmall (ratio one x) else atanSmall x

/-- The arc sine of `x`, from 0 to 1. -/
def asin (x : Nat) : Nat :=
  let other := isqrt ((one <<< bits) - x * x)
  if other = 0 then pi / 2 else atan (ratio x other)

/-- The number, to 96 digits, cut to six words before. Below `2 ^ -60` and above `2 ^ 127`, GnuCOBOL can be a few units of the last word
away. This shows when the first word is nearly empty: the model then stops. -/
def digits (x : Int) : M V :=
  let n := x.natAbs
  if n = 0 then .ok (.num 0 0)
  else
    let size := n.log2 + 1
    let words := (size + word - 1) / word
    if words < rootWords then bad "result of a function too close to zero"
    else
      let drop := (words - rootWords) * word
      let places := bits - drop
      let num := n >>> drop
      let whole := (toString (num >>> places)).length
      let k := firstFrom (fun k => num * 10 ^ (k + 1) ≥ 10 ^ rootDigits <<< places) (2 * bits) (rootDigits - whole)
      let off := if bits < size + 60 ∧ size ≤ bits + 127 then 0 else doubt
      let kept (num : Nat) := near (num * 10 ^ k) (1 <<< places)
      if kept (num - off) ≠ kept (num + off) then bad "last digit of a function"
      else .ok (tidied (signed x (kept num)) k)

/-- EXP, EXP10, LOG, LOG10, SIN, COS, TAN, ASIN, ACOS and ATAN of `v / 10 ^ s`. 0 where the function has no value. -/
def function (v : Int) (s : Nat) (name : String) : M V :=
  let x := signed v ((v.natAbs <<< bits) / 10 ^ s : Nat)
  let log10 := log (10 <<< bits)
  let power (x : Int) := if x.natAbs > largest <<< bits then bad "power of e above 200" else digits (exp x)
  let arc := signed x (asin x.natAbs)
  match name with
  | "EXP" => power x
  | "EXP10" => power (signed x (product x.natAbs log10.natAbs))
  | "LOG" => if x ≤ 0 then .ok (.num 0 0) else digits (log x.natAbs)
  | "LOG10" => if x ≤ 0 then .ok (.num 0 0) else digits (quotient (log x.natAbs) log10)
  | "SIN" => digits (sinCos x).1
  | "COS" => digits (sinCos x).2
  | "TAN" => digits (quotient (sinCos x).1 (sinCos x).2)
  | "ATAN" => digits (signed x (atan x.natAbs))
  | "ASIN" => if x.natAbs > one then .ok (.num 0 0) else digits arc
  | "ACOS" => if x.natAbs > one then .ok (.num 0 0) else digits (pi / 2 - arc)
  | _ => bad "unknown function"

end Core.Real
