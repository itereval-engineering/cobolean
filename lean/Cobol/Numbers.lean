import Cobol.Base

/-! Number rules of the Cobolean run-time library.

Written from the COBOL standard, public manuals and measurements made by running cobc 3.1.2 as an
external program. See SOURCES.md. A number is `v / 10^s`; the scale `s` is part of the result. -/

namespace Core.Numbers

def quotientDecimals : Nat := 38
def rootDigits : Nat := 96
def rootWords : Nat := 6
def word : Nat := 64
def maxExponent : Nat := 9999
def randMax : Nat := 2 ^ 31 - 1
def indexWidth : Nat := 9

/-! ## Helpers -/

/-- Smallest scale, for a scale of at most `s`. -/
def tidy (v : Int) : Nat → Int × Nat
  | 0 => (v, 0)
  | s + 1 => if v % 10 = 0 then tidy (v / 10) s else (v, s + 1)

def tidied (v : Int) (s : Nat) : V :=
  let (v, s) := tidy v s
  .num v s

/-- `n / d` to the nearest whole number, ties up. -/
def near (n d : Nat) : Nat := (2 * n + d) / (2 * d)

/-- First `k` counted up from `k`, in at most `fuel` steps, where `stop` holds. -/
def firstFrom (stop : Nat → Bool) : (fuel k : Nat) → Nat
  | 0, k => k
  | fuel + 1, k => if stop k then k else firstFrom stop fuel (k + 1)

def isqrtFuel : (fuel n : Nat) → Nat
  | 0, _ => 0
  | fuel + 1, n =>
    if n = 0 then 0 else
      let r := 2 * isqrtFuel fuel (n / 4)
      if (r + 1) * (r + 1) ≤ n then r + 1 else r

/-- Whole square root. -/
def isqrt (n : Nat) : Nat := isqrtFuel (n.log2 + 1) n

/-! ## Arithmetic -/

/-- Quotient cut at 38 decimals, plus one for each decimal the dividend has over the divisor. -/
def div (a b : V) : M V :=
  match a, b with
  | .num n s, .num m t =>
    if m = 0 then .error .size
    else if n = 0 then .ok (.num 0 0)
    else
      let scale := quotientDecimals + (s - t)
      .ok (.num ((n * 10 ^ (scale + t - s)).tdiv m) scale)
  | _, _ => bad "division of a text"

/-- A division in the argument of a FUNCTION: 0 by zero. `results`: 1 if `a` is itself the result of an operation, plus 2 if `b` is. -/
def argumentQuotient (a b : V) (results : Nat) : M V :=
  match a, b with
  | .num n s, .num m t =>
    if m = 0 then .ok (.num 0 0)
    else div (if results % 2 = 1 then tidied n s else .num n s) (if results ≥ 2 then tidied m t else .num m t)
  | _, _ => bad "division of a text"

/-- REMAINDER of DIVIDE: `a - q * b`, with `q` cut to the decimals of the quotient field. -/
def remainder (a b : V) (scale : Nat) : M V := do
  match a, b, ← div a b with
  | .num n s, .num m t, .num q u =>
    let (q, u) := if u > scale then (q.tdiv (10 ^ (u - scale)), scale) else (q, u)
    let out := max s (u + t)
    .ok (.num (n * 10 ^ (out - s) - q * m * 10 ^ (out - u - t)) out)
  | _, _, _ => bad "remainder of a text"

/-- `a ** b`, exact, for a whole exponent from 0 to 9999. -/
def pow (a b : V) : M V :=
  match a, b with
  | .num n s, .num e t =>
    if n = 0 ∧ e ≠ 0 then .ok (.num 0 0)  -- even for a negative or fractional exponent
    else match tidy e t with
    | (.ofNat e, 0) =>
      if e > maxExponent then bad "exponent above 9999"
      else if e = 0 then
        if n = 0 then bad "0 ** 0" else .ok (.num 1 0)
      else
        let (n, s) := tidy n s
        .ok (.num (n ^ e) (s * e))
    | _ => bad "negative or fractional exponent"
  | _, _ => bad "power of a text"

/-- Root of `n / 10^s`, `n > 0`, rounded to 96 significant digits. It is first cut to six 64-bit
words, counted from the word that holds its leading bit. -/
def rootOf (n s : Nat) : V :=
  let d := 10 ^ s
  -- `up`: words before the binary point; `down`: empty words after it
  let up := firstFrom (fun k => n < d <<< (2 * word * k)) (n.log2 / (2 * word) + 1) 0
  let down := if up > 0 then 0 else
    firstFrom (fun k => n <<< (2 * word * (k + 1)) ≥ d) (d.log2 / (2 * word) + 1) 0
  let bits := word * (rootWords + down - up)
  let coarse := word * (up - rootWords)
  let root := isqrt ((n <<< (2 * bits)) / (d <<< (2 * coarse)))
  let num := root <<< coarse
  let den := 1 <<< bits
  let whole := (toString (num / den)).length
  if whole > rootDigits then
    let unit := 10 ^ (whole - rootDigits)
    .num (near num (den * unit) * unit : Nat) 0
  else
    let k := firstFrom (fun k => num * 10 ^ (k + 1) ≥ den * 10 ^ rootDigits) (s + rootDigits) (rootDigits - whole)
    tidied (near (num * 10 ^ k) den : Nat) k

/-- FUNCTION SQRT; 0 for a negative number. -/
def sqrt (v : Int) (s : Nat) : V :=
  if v ≤ 0 then .num 0 0 else rootOf v.toNat s

/-! ## ROUNDED -/

/-- Nearest, ties away from zero, at `t` decimals. -/
def round (v : Int) (s t : Nat) : Int × Nat :=
  if s ≤ t then (v, s)
  else
    let q : Nat := near v.natAbs (10 ^ (s - t))
    (if v < 0 then -q else q, t)

/-! ## DISPLAY -/

def zeros (n : Nat) : Bytes := List.replicate n 48

/-- The digits of `n`, with zeros on the left up to `width`. -/
def digitsOf (n width : Nat) : Bytes :=
  let ds := (toString n).toUTF8.toList
  zeros (width - ds.length) ++ ds

/-- Digits `ds` with the decimal point and the sign that DISPLAY shows. -/
def dress (s : Nat) (signed : Bool) (u : Usage) (ds : Bytes) (neg : Bool) : Bytes :=
  let ds := if s = 0 then ds else
    let ds := zeros (s - ds.length) ++ ds
    ds.take (ds.length - s) ++ 46 :: ds.drop (ds.length - s)
  let sign : UInt8 := if neg then 45 else 43
  if !signed then ds
  else if u = .sepT then ds ++ [sign]
  else sign :: ds

def comp5Width : Nat → Option Nat
  | 1 => some 3
  | 2 => some 5
  | 4 => some 10
  | 8 => some 20
  | _ => none

/-- What DISPLAY prints for a field of `d` digits holding the integer `v`. -/
def showNum (d s : Nat) (signed : Bool) (u : Usage) (size : Nat) (v : Int) : M Bytes :=
  match u with
  | .index => .ok (dress 0 true u (digitsOf v.natAbs indexWidth) (v < 0))
  | .comp5 =>
    match s, comp5Width size with
    | 0, some w => .ok (dress 0 signed u (digitsOf v.natAbs w) (v < 0))
    | 0, none => bad "COMP-5 field of unknown size"
    | _, _ => bad "DISPLAY of a COMP-5 field with decimals"
  -- measured on COMP fields: the minus sign goes when the digit above the kept ones is zero too
  | _ => .ok (dress s signed u (digitsOf (v.natAbs % 10 ^ d) d) (v < 0 && v % 10 ^ (d + 1) ≠ 0))

/-! ## FUNCTION RANDOM -/

/-- One step of `x[i] = x[i-3] + x[i-31] mod 2^32`; the state is the last 31 terms, oldest first. -/
def randNext (r : List Nat) : List Nat :=
  r.drop 1 ++ [(r.getD 28 0 + r.getD 0 0) % 2 ^ 32]

def randSteps : Nat → List Nat → List Nat
  | 0, r => r
  | n + 1, r => randSteps n (randNext r)

def randFill : Nat → Nat → List Nat
  | 0, _ => []
  | n + 1, x => x :: randFill n (16807 * x % randMax)

/-- State after a seed below 2^31 - 1. Call `randNext`, then `randValue`, for the first number. -/
def randSeed (seed : Nat) : List Nat :=
  let r := randFill 31 (if seed = 0 then 1 else seed)
  randSteps 310 (r.drop 3 ++ r.take 3)

/-- The integer that the state gives. -/
def randValue (r : List Nat) : Nat := r.getD 30 0 / 2

/-- Whole seed for the argument of RANDOM: cut toward zero, and 0 when negative. -/
def seedOf (v : Int) (s : Nat) : M Nat :=
  let n := v.toNat / 10 ^ s
  if n ≥ randMax then bad "RANDOM seed too large" else .ok n

/-- `n / (2^31 - 1)` as the nearest binary64 number, written out exactly. -/
def drawn (n : Nat) : V :=
  if n = 0 then .num 0 0
  else
    let e := firstFrom (fun e => n <<< e ≥ randMax <<< 52) 84 0
    tidied (near (n <<< e) randMax * 5 ^ e : Nat) e

/-! ## ASSIGN -/

/-- Path of the file and the folder that has to exist, `""` when it surely does. Two spellings of
one path give the same text. No environment variable takes part. -/
def filePath (s : Bytes) : M (String × String) :=
  if s.any (fun c => c < 32 || c > 126) then bad "file name with a character outside printable ASCII"
  else
    let cs := s.map (fun c => if c = 92 then '/' else Char.ofNat c.toNat)
    let all := (String.ofList cs).splitOn "/"
    let rooted := all.headD "" = ""
    let parts := all.filter (fun p => p ≠ "" && p ≠ ".")
    let named := parts.dropWhile (· = "..")
    if ["", ".", ".."].contains (all.getLastD "") then bad "path without a file name"
    else if parts.any (·.startsWith "$") then bad "path that an environment variable can change"
    else if named.contains ".." || (rooted && named.length < parts.length) then
      bad "path with .. after its start"
    else if rooted && parts.headD "" = "dev" then bad "device"
    else
      let root := if rooted then "/" else ""
      let folder := if named.length ≤ 1 then root else root ++ "/".intercalate parts.dropLast
      .ok (root ++ "/".intercalate parts, folder)

/-! ## What is proved -/

theorem isqrtFuel_spec (fuel : Nat) : ∀ n, n < 4 ^ fuel →
    isqrtFuel fuel n * isqrtFuel fuel n ≤ n ∧ n < (isqrtFuel fuel n + 1) * (isqrtFuel fuel n + 1) := by
  induction fuel with
  | zero => intro n h; simp at h; subst h; simp [isqrtFuel]
  | succ fuel ih =>
    intro n h
    unfold isqrtFuel
    split
    · subst_vars; simp
    · have ⟨lo, hi⟩ := ih (n / 4) (by rw [Nat.pow_succ] at h; omega)
      generalize isqrtFuel fuel (n / 4) = r at lo hi
      have e1 : 2 * r * (2 * r) = 4 * (r * r) := by grind
      have e2 : (2 * r + 1 + 1) * (2 * r + 1 + 1) = 4 * ((r + 1) * (r + 1)) := by grind
      dsimp only
      split
      · exact ⟨by assumption, by omega⟩
      · exact ⟨by omega, by omega⟩

/-- `isqrt n` is the whole square root of `n`. -/
theorem isqrt_spec (n : Nat) : isqrt n * isqrt n ≤ n ∧ n < (isqrt n + 1) * (isqrt n + 1) := by
  apply isqrtFuel_spec
  have h : n < 2 ^ (n.log2 + 1) := Nat.lt_log2_self
  have : 2 ^ (n.log2 + 1) ≤ 4 ^ (n.log2 + 1) := Nat.pow_le_pow_left (by decide) _
  omega

/-- A division by zero is ON SIZE ERROR. -/
theorem div_zero (v : Int) (s t : Nat) : div (.num v s) (.num 0 t) = .error .size := by
  simp [div]

/-- ROUNDED moves a number by at most half a unit of its last kept decimal. -/
theorem near_error (n d : Nat) (h : 0 < d) :
    2 * n ≤ 2 * d * near n d + d ∧ 2 * d * near n d ≤ 2 * n + d := by
  have := Nat.div_add_mod (2 * n + d) (2 * d)
  have := Nat.mod_lt (2 * n + d) (show 0 < 2 * d by omega)
  unfold near
  omega

end Core.Numbers
