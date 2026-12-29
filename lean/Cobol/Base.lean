/-! Values, errors and numeric usages, shared by the model of the COBOL runtime. TRUSTED FILE. -/

namespace Core

/-! ## Values and errors -/

abbrev Bytes := List UInt8

structure Loc where
  item : String
  off : Nat
  deriving Repr, Inhabited, DecidableEq

inductive V where
  /-- `v / 10^s` -/
  | num (v : Int) (s : Nat)
  | text (b : Bytes)
  /-- Figurative constant: a pattern repeated to the size of the receiving field. -/
  | fill (b : Bytes)
  | bool (b : Bool)
  | loc (l : Loc)
  /-- What an unsigned DISPLAY number of `s` decimals holds when some of its bytes `b` are not digits: a field that was never
  filled, most often. Each statement of GnuCOBOL reads it in its own way (Cobol/Raw.lean). -/
  | raw (s : Nat) (b : Bytes) (signed : Bool)
  | none
  deriving Repr, Inhabited, DecidableEq

inductive Err where
  /-- `ON SIZE ERROR` condition (Python: `SizeError`, an `ArithmeticError`). -/
  | size
  /-- Outside the model (invalid digits, subscript out of range...). No claim is made. -/
  | model (why : String)
  /-- An I/O error that nobody handles: the program is stopped. -/
  | fatal (why : String)
  | fuel
  deriving Repr, Inhabited, DecidableEq

abbrev M := Except Err
def bad {α} (why : String) : M α := .error (.model why)

/-! ## Data division -/

inductive Usage where
  | disp | lead | sepT | sepL | comp3 | comp | comp5 | index
  /-- COMP-X: as COMP-5, the bytes in the order of COMP. -/
  | compx
  /-- IBM Enterprise COBOL: EBCDIC sign zones, 2-4-8 byte big-endian binary (see `toEbcdic`). -/
  | zdisp | zlead | zcomp3 | zcomp | zcomp5
  deriving Repr, Inhabited, DecidableEq

def Usage.zoned (u : Usage) : Bool :=
  u = .disp ∨ u = .lead ∨ u = .sepT ∨ u = .sepL ∨ u = .zdisp ∨ u = .zlead

end Core
