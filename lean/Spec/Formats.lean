/-!
How COBOL keeps a number in bytes, written without the model of the runtime.

Sources: "Numeric data and internal representation" in the Enterprise COBOL Programming Guide for the IBM formats, and
the bytes that GnuCOBOL 3.1.2 writes for its own. This file imports nothing. Each definition says when the bytes `b`
hold the whole number `n`; it does not say how to compute one from the other. `Spec/Fields.lean` proves that the model
writes bytes that hold the right number, and reads the number that the bytes hold.

Read this file: it is short on purpose, and nothing checks it but you.
-/

namespace Spec

/-- The value of digits in base `base`, the first one being the largest: 1 2 3 is one hundred and twenty-three. -/
def number (base : Nat) : List Nat → Nat
  | [] => 0
  | d :: ds => d * base ^ ds.length + number base ds

/-- Decimal digits, `width` of them. -/
def Decimal (width : Nat) (ds : List Nat) : Prop := ds.length = width ∧ ∀ d ∈ ds, d ≤ 9

/-- The bytes as whole numbers from 0 to 255, and their halves, the left one first. -/
def codes (b : List UInt8) : List Nat := b.map UInt8.toNat
def halves (b : List UInt8) : List Nat := (codes b).flatMap fun c => [c / 16, c % 16]

/-- COMP-3, on `size` bytes: one digit in each half byte, and the sign in the last one: C for +, D for -, F for a field
without S. A PICTURE of an even number of digits leaves the first half byte at zero. -/
def Packed (size : Nat) (signed : Bool) (b : List UInt8) (n : Int) : Prop :=
  ∃ ds, Decimal (2 * size - 1) ds ∧ number 10 ds = n.natAbs ∧
    halves b = ds ++ [if n < 0 then 0xD else if signed then 0xC else 0xF]

/-- DISPLAY: one character for each digit, `zone + digit`. The last one (the first with SIGN LEADING) has another zone,
which tells the sign. -/
def Zoned (zone positive negative : Nat) (leading : Bool) (width : Nat) (b : List UInt8) (n : Int) : Prop :=
  ∃ ds, Decimal width ds ∧ number 10 ds = n.natAbs ∧
    let mark := if n < 0 then negative else positive
    if leading then ∃ d r, ds = d :: r ∧ codes b = (mark + d) :: r.map (zone + ·)
    else ∃ r d, ds = r ++ [d] ∧ codes b = r.map (zone + ·) ++ [mark + d]

/-- SIGN SEPARATE: the digits, and `+` or `-` in a character of its own. -/
def Separate (leading : Bool) (width : Nat) (b : List UInt8) (n : Int) : Prop :=
  ∃ ds, Decimal width ds ∧ number 10 ds = n.natAbs ∧
    let mark := if n < 0 then 0x2D else 0x2B
    codes b = if leading then mark :: ds.map (0x30 + ·) else ds.map (0x30 + ·) ++ [mark]

/-- Binary on `size` bytes, the largest byte first; a negative number is held as its two's complement. -/
def Binary (size : Nat) (signed : Bool) (b : List UInt8) (n : Int) : Prop :=
  b.length = size ∧ (number 256 (codes b) : Int) = (if n < 0 then n + 256 ^ size else n) ∧
    if signed then -(2 ^ (8 * size - 1)) ≤ n ∧ n < 2 ^ (8 * size - 1) else 0 ≤ n ∧ n < 2 ^ (8 * size)

end Spec
