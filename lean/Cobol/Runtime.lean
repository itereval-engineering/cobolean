/-
Model of the COBOL runtime: storage, PICTURE conversions, text, screen and files.
It is the Lean twin of `runtimes/python/cobolrt.py`; GnuCOBOL 3.1.2 is the reference of their behaviour.

TRUSTED FILE. Shared by the two semantics (Cobol/Semantics.lean and Python/Semantics.lean):
the equivalence theorem therefore does NOT say that `cobolrt.py` is a faithful runtime. That
is what the differential tests are for (checks/difftest.py, checks/lean_vs_cobol.py). For the numbers,
`Spec` proves this model against a definition written apart, and `Library` proves the calculations
of `cobolrt.py` against this model.
-/
import Std.Data.HashMap
import Cobol.Base
import Cobol.Numbers
import Cobol.Floats
import Cobol.Real
import Cobol.Text
import Cobol.Raw

namespace Core

export Numbers (div pow remainder round sqrt drawn dress showNum randNext randSeed randValue seedOf filePath)
export Text (edit editScale asPicture asPictureRounded textToNum unedit numval numvalC numvalCError testNumval testNumvalIbm trailing)

inductive Kind where
  | group
  | num (digits scale : Nat) (signed : Bool) (usage : Usage)
  | text (size : Nat) (right : Bool)
  /-- `pic` is the expanded picture; `comma`: DECIMAL-POINT IS COMMA. -/
  | edited (pic : String) (blankWhenZero comma : Bool)
  /-- COMP-2 (`long`) or COMP-1. -/
  | float (long : Bool)
  deriving Repr, Inhabited, DecidableEq

inductive Lit where
  | none
  | num (v : Int) (s : Nat)
  | str (s : String)
  | fill (s : String)
  deriving Repr, Inhabited, DecidableEq

inductive Item where
  | mk (name : String) (kind : Kind) (occurs : Nat) (redefines : String) (value : Lit)
      (children : List Item)
  deriving Repr, Inhabited

inductive Org where
  | line | sequential | indexed
  deriving Repr, Inhabited, DecidableEq

inductive Access where
  | sequential | random | dynamic
  deriving Repr, Inhabited, DecidableEq

structure FileDecl where
  name : String
  /-- The file name, `<stdin>` or `<stdout>`. -/
  assign : String
  record : String
  org : Org
  access : Access
  /-- RECORD KEY, or "". -/
  key : String
  /-- ALTERNATE RECORD KEYs, and whether duplicates are allowed. -/
  alt : List (String × Bool)
  /-- Smallest size of the records if it varies, else 0. -/
  varying : Nat
  /-- RECORD VARYING DEPENDING ON field, or "". -/
  depending : String
  /-- FILE STATUS field, or "". -/
  status : String
  /-- Field that holds the file name, or "". -/
  assignTo : String
  optional : Bool
  /-- A USE procedure handles the errors of the file: they never stop the program by themselves. -/
  declared : Bool
  deriving Repr, Inhabited

/-- The data division. -/
structure Data where
  items : List Item
  /-- LINKAGE items: no storage of their own, `bind` gives them an address. -/
  linkage : List Item := []
  files : List FileDecl := []
  /-- DECIMAL-POINT IS COMMA -/
  comma : Bool := false
  /-- IBM Enterprise COBOL: EBCDIC order and files, no initial value without VALUE. -/
  ibm : Bool := false
  deriving Repr, Inhabited

/-- Latin-1: one character, one byte. -/
def bytes (s : String) : Bytes := s.toList.map fun c => UInt8.ofNat c.toNat

/-! ### EBCDIC

In the IBM mode the storage holds, for each EBCDIC byte, the Latin-1 character it stands for
(code page 037). The correspondence is one to one, so nothing is lost; the real byte only matters
for the order of characters, binary fields seen as text and files, which go through `toEbcdic`. -/

def ebcdicTable : Array UInt8 :=
  #[0, 1, 2, 3, 55, 45, 46, 47, 22, 5, 37, 11, 12, 13, 14, 15,
   16, 17, 18, 19, 60, 61, 50, 38, 24, 25, 63, 39, 28, 29, 30, 31,
   64, 90, 127, 123, 91, 108, 80, 125, 77, 93, 92, 78, 107, 96, 75, 97,
   240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 122, 94, 76, 126, 110, 111,
   124, 193, 194, 195, 196, 197, 198, 199, 200, 201, 209, 210, 211, 212, 213, 214,
   215, 216, 217, 226, 227, 228, 229, 230, 231, 232, 233, 186, 224, 187, 176, 109,
   121, 129, 130, 131, 132, 133, 134, 135, 136, 137, 145, 146, 147, 148, 149, 150,
   151, 152, 153, 162, 163, 164, 165, 166, 167, 168, 169, 192, 79, 208, 161, 7,
   32, 33, 34, 35, 36, 21, 6, 23, 40, 41, 42, 43, 44, 9, 10, 27,
   48, 49, 26, 51, 52, 53, 54, 8, 56, 57, 58, 59, 4, 20, 62, 255,
   65, 170, 74, 177, 159, 178, 106, 181, 189, 180, 154, 138, 95, 202, 175, 188,
   144, 143, 234, 250, 190, 160, 182, 179, 157, 218, 155, 139, 183, 184, 185, 171,
   100, 101, 98, 102, 99, 103, 158, 104, 116, 113, 114, 115, 120, 117, 118, 119,
   172, 105, 237, 238, 235, 239, 236, 191, 128, 253, 254, 251, 252, 173, 174, 89,
   68, 69, 66, 70, 67, 71, 156, 72, 84, 81, 82, 83, 88, 85, 86, 87,
   140, 73, 205, 206, 203, 207, 204, 225, 112, 221, 222, 219, 220, 141, 142, 223]

def latinTable : Array UInt8 := Id.run do
  let mut t := Array.replicate 256 0
  for i in [0 : 256] do t := t.set! (ebcdicTable[i]!).toNat (UInt8.ofNat i)
  return t

def toEbcdic (b : Bytes) : Bytes := b.map fun c => ebcdicTable[c.toNat]!
def ofEbcdic (b : Bytes) : Bytes := b.map fun c => latinTable[c.toNat]!

def digitsOf (n width : Nat) : Bytes :=
  let ds := (Nat.toDigits 10 n).map fun c => UInt8.ofNat c.toNat
  List.replicate (width - ds.length) 48 ++ ds

def Kind.size : Kind → Nat
  | .group => 0
  | .num d _ _ u => match u with
    | .disp | .lead | .zdisp | .zlead => d
    | .sepT | .sepL => d + 1
    | .comp3 | .zcomp3 => d / 2 + 1
    | .zcomp | .zcomp5 => if d ≤ 4 then 2 else if d ≤ 9 then 4 else 8
    | _ => if d ≤ 2 then 1 else if d ≤ 4 then 2 else if d ≤ 9 then 4 else 8
  | .text n _ => n
  | .edited p _ _ => (p.toList.filter (· != 'V')).length
  | .float long => if long then 8 else 4

/-- An item once laid out: `dims` lists (occurrences, stride). -/
structure Info where
  off : Nat
  size : Nat
  kind : Kind
  dims : List (Nat × Nat)
  filler : Bool
  /-- (name, occurrences) of the children that own storage. -/
  children : List (String × Nat)
  /-- The level 01 item it belongs to. -/
  top : String
  deriving Repr, Inhabited

mutual
/-- Size of one occurrence of an item. (Total version of the former `partial def`: same sum.) -/
def Item.unit : Item → Nat
  | .mk _ .group _ _ _ cs => Item.unitList cs
  | .mk _ k _ _ _ _ => k.size

def Item.unitList : List Item → Nat
  | [] => 0
  | c :: cs => (match c with
      | .mk _ _ o r _ _ => if r = "" then c.unit * max 1 o else 0) + Item.unitList cs
end

mutual
def layItem (top : String) (off : Nat) (dims : List (Nat × Nat)) (acc : List (String × Info)) : Item →
    List (String × Info)
  | it@(.mk n k o _ _ cs) =>
    let size := it.unit
    let dims := if o = 0 then dims else dims ++ [(o, size)]
    let kids := cs.filterMap fun | .mk n _ o r _ _ => if r = "" then some (n, max 1 o) else none
    let acc := (n, { off, size, kind := k, dims, filler := n.startsWith "filler_", children := kids, top }) :: acc
    (layList top dims (acc, off, []) cs).1

/-- The children of a group, in order: (layout so far, next offset, offsets of the named ones). -/
def layList (top : String) (dims : List (Nat × Nat)) :
    List (String × Info) × Nat × List (String × Nat) → List Item →
    List (String × Info) × Nat × List (String × Nat)
  | st, [] => st
  | (acc, o, seen), c :: cs => match c with
    | .mk cn _ co r _ _ =>
      let at_ := if r = "" then o else ((seen.find? (·.1 == r)).map (·.2)).getD o
      layList top dims (layItem top at_ dims acc c, if r = "" then o + c.unit * max 1 co else o, (cn, at_) :: seen) cs
end

structure Env where
  info : Std.HashMap String Info
  files : List FileDecl
  size : Nat
  items : List Item
  comma : Bool
  ibm : Bool
  /-- Size of each level 01 item. -/
  tops : List (String × Nat)
  linkage : List String

def mkEnv (d : Data) : Env :=
  let (acc, size, _) := d.items.foldl (fun (acc, o, seen) c => match c with
      | .mk cn _ co r _ _ =>
        let at_ := if r = "" then o else ((seen.find? (·.1 == r)).map (·.2)).getD o
        (layItem cn at_ [] acc c, if r = "" then o + c.unit * max 1 co else o, (cn, at_) :: seen))
      (([] : List (String × Info)), 0, ([] : List (String × Nat)))
  let acc := d.linkage.foldl (fun acc c => match c with | .mk cn .. => layItem cn 0 [] acc c) acc
  { info := acc.foldl (fun m (n, i) => m.insert n i) {}, files := d.files, size, items := d.items,
    comma := d.comma, ibm := d.ibm, linkage := d.linkage.map fun | .mk n .. => n
    tops := (d.items ++ d.linkage).map fun c => match c with | .mk n _ o _ _ _ => (n, c.unit * max 1 o) }

/-! ## State -/

inductive Mode where
  | closed | input | output | extend | io
  /-- After CLOSE ... LOCK. -/
  | locked
  deriving Repr, Inhabited, DecidableEq

structure FileSt where
  mode : Mode := .closed
  /-- Mode of the last OPEN, successful or not. -/
  opened : Mode := .closed
  path : String := ""
  pos : Nat := 0
  /-- Last status code. -/
  code : String := "00"
  /-- Optional file that does not exist. -/
  absent : Bool := false
  eof : Bool := false
  bof : Bool := false
  /-- 2: just opened; 1: just positioned by START; 0: something was read. -/
  first : Nat := 2
  /-- The last statement on the file was a successful READ. -/
  done : Bool := false
  length : Nat := 0
  /-- WRITE ADVANCING left an unfinished line. -/
  newline : Bool := false
  /-- START or READ KEY did not find its key. -/
  lost : Bool := false
  /-- Indexed file changed since OPEN. -/
  changed : Bool := false
  /-- Indexed files: current key, last entry read, last key written, ranks given. -/
  ki : Nat := 0
  last : Bytes × Nat × Bytes := ([], 0, [])
  lastKey : Option Bytes := none
  count : Nat := 0
  /-- Sort files: 1 while records are released, 2 once sorted. -/
  sort : Nat := 0
  recs : List Bytes := []
  deriving Inhabited

/-- An answer of the world outside the program (a database, CICS) to one command. -/
structure Reply where
  /-- The program ends here (RETURN, XCTL, abnormal end). -/
  ends : Bool := false
  /-- What each receiving area gets, from its first byte; `none`: it is left unchanged. -/
  areas : List (Option Bytes) := []
  /-- The files and the directories after a shell command; `none`: it changed nothing. -/
  machine : Option (List (String × ByteArray) × (String → String)) := none
  deriving Inhabited

structure St where
  mem : ByteArray
  out : ByteArray := .empty
  stdin : List Bytes := []
  fs : List (String × ByteArray) := []
  files : List (String × FileSt) := []
  /-- Address given to each LINKAGE item, and end of the storage it lies in. -/
  bases : List (String × Nat × Nat) := []
  err : ByteArray := .empty
  /-- What the run sees of its machine: the clock (a single instant), `ENV x`: the environment, `ARGS`: the
  command line, `DIR d`: "1" for an existing directory. -/
  clock : String → String := fun _ => ""
  /-- `Env.ibm`, for the edited fields -/
  ibm : Bool := false
  /-- The answers still to come, and the commands sent so far with their arguments, the last one first. -/
  replies : List Reply := []
  asked : List (Bytes × List Bytes) := []
  /-- The state of FUNCTION RANDOM ([]: not started). -/
  rand : List Nat := []
  deriving Inhabited

def assoc {α} (l : List (String × α)) (k : String) : Option α := (l.find? (·.1 == k)).map (·.2)
def assocSet {α} (l : List (String × α)) (k : String) (v : α) : List (String × α) :=
  (k, v) :: l.filter (·.1 != k)

def St.read (st : St) (off size : Nat) : Bytes := (st.mem.extract off (off + size)).toList
def St.write (st : St) (off : Nat) (b : Bytes) : St :=
  { st with mem := (ByteArray.mk b.toArray).copySlice 0 st.mem off b.length }

/-! ## Numbers -/

def shift (v : Int) (s t : Nat) : Int :=
  if s ≤ t then v * 10 ^ (t - s) else v.tdiv (10 ^ (s - t))

def add (a b : V) : M V := match a.augend b, b.amount with
  | .num v s, .num w t => .ok (.num (v * 10 ^ (max s t - s) + w * 10 ^ (max s t - t)) (max s t))
  | _, _ => bad "number expected"
def sub (a b : V) : M V := match a.minuend b, b.amount with
  | .num v s, .num w t => .ok (.num (v * 10 ^ (max s t - s) - w * 10 ^ (max s t - t)) (max s t))
  | _, _ => bad "number expected"
def mul (a b : V) : M V := match a.amount, b.amount with
  | .num v s, .num w t => .ok (.num (v * w) (s + t))
  | _, _ => bad "number expected"
def neg (a : V) : M V := match a.amount with
  | .num v s => .ok (.num (-v) s)
  | _ => bad "number expected"

inductive CmpOp where
  | eq | ne | lt | le | gt | ge
  deriving Repr, Inhabited, DecidableEq

def CmpOp.neg : CmpOp → CmpOp
  | .eq => .ne | .ne => .eq | .lt => .ge | .ge => .lt | .gt => .le | .le => .gt

def CmpOp.holds (op : CmpOp) (x y : Int) : Bool := match op with
  | .eq => x == y | .ne => x != y
  | .lt => decide (x < y) | .le => decide (x ≤ y)
  | .gt => decide (y < x) | .ge => decide (y ≤ x)

def CmpOp.equality (op : CmpOp) : Bool := op = .eq ∨ op = .ne

/-- Comparison of numbers one of which at least is raw. -/
def cmpRaw (op : CmpOp) (a b : V) : M Bool := match agreed op.equality (ordersOf a b) with
  | some o => .ok (op.holds (if o = .lt then -1 else if o = .gt then 1 else 0) 0)
  | none => bad "comparison of a number without digits"

/-- Exact comparison of two decimals. -/
def cmp (op : CmpOp) (a b : V) : M Bool := match a, b with
  | .num v s, .num w t =>
    .ok (op.holds (v * 10 ^ (max s t - s)) (w * 10 ^ (max s t - t)))
  | a, b => cmpRaw op a b

def fits (d : Nat) (signed : Bool) (u : Usage) (size : Nat) (n : Int) : Bool :=
  match u with
  | .comp5 | .compx | .index | .zcomp5 =>
    let bits := size * 8 - (if signed then 1 else 0)
    decide (n.natAbs < 2 ^ bits)
  | _ => decide (n.natAbs < 10 ^ d)

def leBytes : Nat → Nat → Bytes
  | 0, _ => []
  | k + 1, n => UInt8.ofNat (n % 256) :: leBytes k (n / 256)

def natLE : Bytes → Nat
  | [] => 0
  | b :: bs => b.toNat + 256 * natLE bs

def packNibbles : Bytes → Bytes
  | a :: b :: r => (a * 16 + b) :: packNibbles r
  | _ => []

/-- The digit `c` with the sign of an EBCDIC zone: `{A..I` for +0..9, `}J..R` for -0..9. -/
def zoneDigit (neg : Bool) (c : UInt8) : UInt8 :=
  if neg then (if c = 48 then 125 else c + 25) else if c = 48 then 123 else c + 16

/-- `|n|` keeps its low-order digits, as GnuCOBOL without ON SIZE ERROR and IBM with TRUNC(STD). -/
def putNum (d : Nat) (signed : Bool) (u : Usage) (size : Nat) (n : Int) : Bytes :=
  let m := n.natAbs % 10 ^ d
  let neg := decide (n < 0) && signed && m != 0
  match u with
  | .comp5 | .index =>
    leBytes size ((if signed then n else (n.natAbs : Int)) % (256 ^ size : Nat)).toNat
  | .compx => (leBytes size ((if signed then n else (n.natAbs : Int)) % (256 ^ size : Nat)).toNat).reverse
  | .comp => (leBytes size ((if neg then -(m : Int) else m) % (256 ^ size : Nat)).toNat).reverse
  | .comp3 =>
    let ds := (digitsOf m (size * 2 - 1)).map (· - 48)
    packNibbles (ds ++ [if neg then 13 else if signed then 12 else 15])
  | .sepT => digitsOf m d ++ [if neg then 45 else 43]
  | .sepL => (if neg then 45 else 43) :: digitsOf m d
  | .disp =>
    let ds := digitsOf m d
    if neg then ds.dropLast ++ [ds.getLast?.getD 48 + 64] else ds
  | .lead => match digitsOf m d with
    | c :: r => (if neg then c + 64 else c) :: r
    | [] => []
  | .zdisp =>
    let ds := digitsOf m d
    if signed then ds.dropLast ++ [zoneDigit neg (ds.getLast?.getD 48)] else ds
  | .zlead => match digitsOf m d with
    | c :: r => (if signed then zoneDigit neg c else c) :: r
    | [] => []
  | .zcomp3 =>
    let ds := (digitsOf m (size * 2 - 1)).map (· - 48)
    ofEbcdic (packNibbles (ds ++ [if neg then 13 else if signed then 12 else 15]))
  | .zcomp => ofEbcdic (leBytes size ((if neg then -(m : Int) else m) % (256 ^ size : Nat)).toNat).reverse
  | .zcomp5 =>
    ofEbcdic (leBytes size ((if signed then n else (n.natAbs : Int)) % (256 ^ size : Nat)).toNat).reverse

def isDigit (c : UInt8) : Bool := 48 ≤ c && c ≤ 57
def natOf (b : Bytes) : Nat := b.foldl (fun n c => n * 10 + (c.toNat - 48)) 0

/-- A digit that may carry a sign zone (NUMPROC(NOPFD): C, D or F): (is it negative, digit). -/
def unzone (c : UInt8) : Bool × UInt8 :=
  if c = 123 then (false, 48) else if 65 ≤ c && c ≤ 73 then (false, c - 16)
  else if c = 125 then (true, 48) else if 74 ≤ c && c ≤ 82 then (true, c - 25) else (false, c)

def getNum (d : Nat) (signed : Bool) (u : Usage) (size : Nat) (b : Bytes) : M Int :=
  let two (n : Nat) : Int :=
    if signed && decide (2 ^ (size * 8 - 1) ≤ n) then (n : Int) - (2 ^ (size * 8) : Nat) else n
  let dig (neg : Bool) (b : Bytes) : M Int :=
    if b.all isDigit then .ok (if neg then -(natOf b : Int) else natOf b) else bad "invalid digits"
  let over (c : UInt8) : Bool := signed && 112 ≤ c && c ≤ 121
  let packed (b : Bytes) : M Int :=
    let ns := b.flatMap fun c => [c / 16, c % 16]
    let ds := ns.dropLast
    let sg := ns.getLast?.getD 0
    if ds.any (9 < ·) || sg < 12 || sg == 14 || (d % 2 == 0 && ds.head? != some 0) then bad "invalid packed data"
    else if sg == 13 && !signed then bad "negative packed data without S"
    else
      let n := natOf (ds.map (· + 48))
      .ok (if sg == 13 && signed then -(n : Int) else n)
  match u with
  | .comp5 | .index => .ok (two (natLE b))
  | .comp | .compx => .ok (two (natLE b.reverse))
  | .comp3 => packed b
  | .zcomp3 => packed (toEbcdic b)
  | .zcomp =>       -- TRUNC(STD) does not say what is read when the field exceeds its PICTURE
    let n := two (natLE (toEbcdic b).reverse)
    if 10 ^ d ≤ n.natAbs then bad "binary field over its PICTURE" else .ok n
  | .zcomp5 => .ok (two (natLE (toEbcdic b).reverse))
  | .zdisp =>
    let (neg, c) := if signed then unzone (b.getLast?.getD 0) else (false, b.getLast?.getD 0)
    dig neg (b.dropLast ++ [c])
  | .zlead => match b with
    | c :: r => let (neg, c) := if signed then unzone c else (false, c); dig neg (c :: r)
    | [] => bad "invalid digits"
  | .sepT => match b.getLast? with
    | some 43 => dig false b.dropLast
    | some 45 => dig true b.dropLast
    | _ => bad "invalid sign"
  | .sepL => match b with
    | 43 :: r => dig false r
    | 45 :: r => dig true r
    | _ => bad "invalid sign"
  | .disp =>
    let c := b.getLast?.getD 0
    if over c then dig true (b.dropLast ++ [c - 64]) else dig false b
  | .lead => match b with
    | c :: r => if over c then dig true ((c - 64) :: r) else dig false b
    | [] => bad "invalid digits"

/-- DISPLAY of a numeric field on IBM, DISPSIGN(COMPAT): the digits without decimal point; the zone
of the last digit shows a negative sign, and both signs if the field is itself zoned. -/
def zonedNum (d : Nat) (signed : Bool) (u : Usage) (size : Nat) (v : Int) (b : Bytes) : Bytes :=
  match u with
  | .disp | .lead | .sepT | .sepL | .zdisp | .zlead => b
  | _ =>
    let width := match u with
      | .comp5 | .index | .zcomp5 => (match size with | 1 => 3 | 2 => 5 | 4 => 10 | _ => if signed then 19 else 20)
      | _ => d
    let ds := digitsOf v.natAbs width
    if v < 0 then ds.dropLast ++ [zoneDigit true (ds.getLast?.getD 48)] else ds

/-! ### Edited pictures of IBM -/

def swapPoint (c : Char) : Char := if c == '.' then ',' else if c == ',' then '.' else c

/-- The text as the numeric conversions see it: with DECIMAL-POINT IS COMMA, `.` and `,` swap roles. -/
def pointed (comma : Bool) (t : Bytes) : Bytes :=
  if comma then t.map fun c => if c == 44 then 46 else if c == 46 then 44 else c else t

/-- `editIbm` over the picture `cs`, whose previous character is `prev`: `ds` are the digits left, `out` the characters
already produced, last first; in the `zone`, leading zeros are being suppressed. -/
def editIbmLoop (floating : Option Char) (fill : Char) (sign : Char → Char) (neg : Bool) :
    List Char → Char → List Char → List Char → Bool → Bool → List Char
  | [], _, _, out, _, _ => out.reverse
  | c :: cs, prev, ds, out, zone, started =>
    let float := floating == some c
    let signif := match zone, floating, out with
      | true, some f, _ :: r => sign f :: r
      | _, _, _ => out
    let go := editIbmLoop floating fill sign neg cs c
    if float && !started then go ds (' ' :: out) true true
    else
      let first := !started && (c == 'Z' || c == '*')
      let (zone, started, signif) := if first then (true, true, out) else (zone, started, signif)
      if c == '9' || c == 'Z' || c == '*' || float then
        let d := ds.headD '0'
        if c == '9' || d != '0' then go ds.tail (d :: signif) false started
        else go ds.tail ((if zone then fill else d) :: out) zone started
      else if c == '.' then go ds ('.' :: signif) false started
      else if c == 'V' then go ds signif false started
      else if (c == ',' || c == '0' || c == 'B' || c == '/') && !(prev == 'D' && c == 'B') then
        go ds ((if zone then fill else if c == 'B' then ' ' else c) :: out) zone started
      else if c == '+' || c == '-' || c == '$' then go ds (sign c :: out) zone started
      else go ds ((if neg then c else ' ') :: out) zone started

/-- The decimals of an edited field: every digit position after the point, a floating symbol being one. -/
def scaleIbm (pic : String) : Nat :=
  let cs := pic.toList
  (cs.dropWhile fun c => c != '.' && c != 'V').countP fun c =>
    "9Z*".contains c || ("+-$".contains c && decide (1 < cs.count c))

/-- The editing rules of the Language Reference of Enterprise COBOL (PICTURE clause editing). -/
def editIbm (pic : String) (bwz : Bool) (n : Int) (s : Nat) : M Bytes :=
  let cs := pic.toList
  let floating := ['+', '-', '$'].find? fun c => decide (1 < cs.count c)
  let places (l : List Char) := (l.filter fun c => c == '9' || c == 'Z' || c == '*' || floating == some c).length
  let point (c : Char) := c != '.' && c != 'V'
  let whole := places (cs.takeWhile point) - (if floating.isSome then 1 else 0)
  let scale := places (cs.dropWhile point)
  let neg := decide (n < 0)
  let x := (shift n s scale).natAbs % 10 ^ (whole + scale)
  let out (l : List Char) : M Bytes := .ok (l.map fun c => UInt8.ofNat c.toNat)
  let shown := cs.filter (· != 'V')
  if neg && x == 0 && cs.any (['-', '+', 'C', 'D'].contains ·) then bad "negative number edited as zero"
  else if x == 0 && (bwz || (!cs.contains '9' && (floating.isSome || cs.contains 'Z' || cs.contains '*'))) then
    out (shown.map fun c => if bwz || !cs.contains '*' then ' ' else if c == '.' then c else '*')
  else
    let sign (c : Char) := if c == '$' then '$' else if neg then '-' else if c == '+' then '+' else ' '
    out (editIbmLoop floating (if cs.contains '*' then '*' else ' ') sign neg cs ' '
      ((digitsOf x (whole + scale)).map fun b => Char.ofNat b.toNat) [] false false)

/-- The edited text of a number; with DECIMAL-POINT IS COMMA (`comma`), `.` and `,` swap roles. -/
def editC (ibm : Bool) (pic : String) (bwz comma : Bool) (n : Int) (s : Nat) : M Bytes := do
  let pic := if comma then String.ofList (pic.toList.map swapPoint) else pic
  let t ← if ibm then editIbm pic bwz n s else edit pic bwz n s
  .ok (if comma then t.map fun c => UInt8.ofNat (swapPoint (Char.ofNat c.toNat)).toNat else t)

/-- `editBytes`; with DECIMAL-POINT IS COMMA (`comma`), `.` and `,` swap roles. -/
def editRaw (pic : String) (bwz comma : Bool) (s : Nat) (b : Bytes) : M Bytes := do
  if comma ∧ (b.contains 44 ∨ b.contains 46) then bad "point or comma in a number" else
  let t ← editBytes (if comma then String.ofList (pic.toList.map swapPoint) else pic) bwz s b
  .ok (if comma then t.map fun c => UInt8.ofNat (swapPoint (Char.ofNat c.toNat)).toNat else t)

/-! ## Storage -/

def fit (v : V) (size : Nat) (right : Bool := false) : M Bytes := match v with
  | .fill p => if p.isEmpty then bad "empty pattern" else
      let a := p.toArray
      .ok ((List.range size).map fun i => a[i % a.size]!)
  | .text b =>
    if right then
      let b := List.replicate (size - b.length) 32 ++ b
      .ok (b.drop (b.length - size))
    else .ok (b.take size ++ List.replicate (size - b.length) 32)
  | _ => bad "text expected"

inductive Load where
  | value | text | show | digits | ref | zoned
  /-- a number where each byte that is not a digit counts as 0: the operand of `ADD A TO B` -/
  | filled
  /-- the number that a calculation reads: the lone operand of COMPUTE -/
  | calculated
  deriving Repr, Inhabited, DecidableEq

inductive Store where
  | move | raw | round | check | checkround
  deriving Repr, Inhabited, DecidableEq

def putKind (st : St) (k : Kind) (off : Nat) (m : Store) (v : V) : M St := match k with
  | .text n r => do .ok (st.write off (← fit v n r))
  | .edited p bwz comma => match v with
    | .num n s => do
      let sc := (if st.ibm then scaleIbm else editScale) (if comma then String.ofList (p.toList.map swapPoint) else p)
      let (w, s) := if m = .round ∨ m = .checkround then round n s sc else (n, s)
      if st.ibm ∧ n < 0 ∧ w = 0 ∧ p.toList.any (['+', '-', 'C', 'D'].contains ·) then bad "negative number edited as zero" else
      .ok (st.write off (← editC st.ibm p bwz comma w s))
    | .raw s b _ => do if m = .move then .ok (st.write off (← editRaw p bwz comma s b)) else bad "invalid digits"
    | _ => bad "number expected"
  | .num d sc sg u => match v with
    | .num n s =>
      let (w, t) := if m = .round ∨ m = .checkround then round n s sc else (n, s)
      let w := shift w t sc
      let size := k.size
      if (m = .check ∨ m = .checkround) ∧ !fits d sg u size w then .error .size
      else if n < 0 ∧ sg ∧ (u ≠ .comp ∧ u ≠ .comp5 ∧ u ≠ .compx ∧ u ≠ .index ∧ u ≠ .zcomp ∧ u ≠ .zcomp5)
          ∧ w.natAbs % 10 ^ d = 0 ∧ (m = .move ∨ m = .round ∧ w ≠ 0) then bad "negative zero"
      else if (u = .comp ∨ u = .compx) ∧ m = .move ∧ 2 ^ 64 ≤ w.natAbs then bad "binary overflow"
      else .ok (st.write off (putNum d sg u size w))
    | .raw s b signed => do
      if m ≠ .move then bad "invalid digits" else
      match ← rawMoved s b signed d sc sg u with
      | .bytes b => .ok (st.write off b)
      | .whole n => .ok (st.write off (putNum d sg u k.size n))
    | _ => bad "number expected"
  | .float long => match v with
    | .num n s => do
      let (n, s) := if m = .round ∨ m = .checkround then Floats.rounded long n s else (n, s)
      .ok (st.write off (← Floats.written long n s))
    | _ => bad "number expected"
  | .group => bad "elementary field expected"

def getKind (st : St) (k : Kind) (off : Nat) : M Int := match k with
  | .num d _ sg u => getNum d sg u k.size (st.read off k.size)
  | _ => bad "number expected"

/-- Is it a number of GnuCOBOL that can be raw, with a byte that is not a digit? -/
def rawBytes (ibm sg : Bool) (u : Usage) (s : Nat) (b : Bytes) : Bool :=
  !ibm && u = .disp && s ≤ b.length && b.length ≤ 18 && !b.all isDigit && (!sg || b.all fun c => isDigit c || c == 32)

def Env.addr (env : Env) (st : St) (x : String) (ix : List Int) : M (Info × Nat) :=
  match env.info[x]? with
  | none => bad "unknown field"
  | some i => do
    let rec go : List (Nat × Nat) → List Int → Nat → M Nat
      | [], [], o => .ok o
      | (n, stride) :: ds, j :: js, o =>
        if 1 ≤ j ∧ j ≤ n then go ds js (o + (j.toNat - 1) * stride) else bad "subscript out of range"
      | _, _, _ => bad "number of subscripts"
    let base ← if env.linkage.contains i.top then
        match assoc st.bases i.top with
        | some (b, _) => .ok b
        | none => bad "LINKAGE item without address"
      else .ok 0
    .ok (i, ← go i.dims ix (base + i.off))

def load (env : Env) (st : St) (m : Load) (x : String) (ix : List Int) : M V := do
  let (i, off) ← env.addr st x ix
  match m with
  | .ref => .ok (.loc ⟨x, off⟩)
  | .text => .ok (.text (st.read off i.size))
  | m => match i.kind with
    | .num d s sg u =>
      let b := st.read off i.size
      if !env.ibm ∧ u = .disp ∧ (m = .show ∨ m = .digits ∧ !sg) ∧ b.contains 32 ∧ b.all (fun c => isDigit c || c == 32) then
        -- spaces, copied as they are before the point
        let t := if m = .digits then b else
          dress s sg u (b.take (d - s) ++ (b.drop (d - s)).map fun c => if s ≠ 0 ∧ c = 32 then 48 else c) false
        .ok (.text (if env.comma ∧ m = .show then t.map fun c => if c == 46 then 44 else c else t))
      else if rawBytes env.ibm sg u s b then match m with
        | .value => .ok (.raw s b sg)
        | .digits => .ok (.text b)
        | .filled => .ok (.num (rawAdded sg b) s)
        | .calculated => .ok (.num (rawCalculated b) s)
        | .show =>
          if env.comma ∧ (b.contains 44 ∨ b.contains 46) then bad "point or comma in a number"
          else .ok (.text (if env.comma then (rawShown s b).map fun c => if c == 46 then 44 else c else rawShown s b))
        | _ => bad "invalid digits"
      else
      -- a comparison with SPACES or LOW-VALUES looks at the bytes, and a MOVE to a text at the digits: `digits` stops
      let digits := if env.ibm ∨ m = .zoned ∨ m = .digits then none else unsignedPacked d s u b
      if m = .value ∧ digits.isSome then .ok (.raw s (digits.getD []) sg) else
      let v ← match digits with
        | some t => .ok (rawFold t : Int)
        | none => getKind st i.kind off
      match m with
      | .value | .filled | .calculated => .ok (.num v s)
      | .zoned => .ok (.text (zonedNum d sg u i.size v (st.read off i.size)))
      | .digits => if u = .comp5 ∨ u = .index ∨ u = .zcomp5 then bad "COMP-5 as text" else if (u = .comp ∨ u = .compx) ∧ 10 ^ d ≤ v.natAbs then bad "binary field over its PICTURE" else .ok (.text (digitsOf v.natAbs d))
      | _ => do
        let t ← showNum d s sg u i.size v
        .ok (.text (if env.comma then t.map fun c => if c == 46 then 44 else c else t))
    | .float long => do
      let (v, s) ← Floats.read long (st.read off i.size)
      match m with
      | .value => .ok (.num v s)
      | .show => .ok (.text (Floats.shown long v s))
      | _ => bad "floating-point number as text"
    | _ => bad "number expected"

/-- What a field takes of `v`. A COMP-3 field without a sign counts for its number, but MOVE to the same PICTURE copies its bytes and
COMPUTE does not: the model stops. -/
def V.for (v : V) (k : Kind) : V := match v, k with
  | .raw s b g, .num d sc sg .comp3 => if b.all isDigitByte ∧ d = b.length ∧ sc = s ∧ sg = g then .none else v.settled
  | v, _ => v.settled

def store (env : Env) (st : St) (m : Store) (x : String) (ix : List Int) (v : V) : M St := do
  let (i, off) ← env.addr st x ix
  if m = .raw then .ok (st.write off (← fit v i.size)) else putKind st i.kind off m (v.for i.kind)

/-- VALUE clauses; fields without VALUE: zero or spaces, or bytes 0 on IBM (`ibm`). -/
partial def initItem (ibm : Bool) (st : St) (off : Nat) : Item → M St
  | it@(.mk _ k _ _ v cs) => do
    let lit : V := match v with
      | .num n s => .num n s | .str s => .text (bytes s) | .fill s => .fill (bytes s) | .none => .none
    match k, v with
    | .group, .none =>
      let mut st := st
      let mut o := off
      for c in cs do
        if let .mk _ _ oc "" _ _ := c then
          for _ in [0 : max 1 oc] do
            st ← initItem ibm st o c
            o := o + c.unit
      return st
    | _, .none => if ibm then .ok st else match k with
      | .text n _ => .ok (st.write off (List.replicate n 32))
      | _ => putKind st k off .move (.num 0 0)
    | .num .., _ | .float _, _ | .text .., _ | .edited .., .num .. => putKind st k off .move lit
    | _, _ => do .ok (st.write off (← fit lit it.unit))

def initMem (env : Env) : M St := do
  let mut st : St := { mem := ByteArray.mk (Array.replicate env.size 0), ibm := env.ibm }
  for it in env.items do
    if let .mk n _ _ "" _ _ := it then
      -- file records are not initialised; at level 01, only the first occurrence is
      if !env.files.any (·.record == n) then
        st ← initItem env.ibm st ((env.info[n]?).map (·.off) |>.getD 0) it
  return st

/-- The initial values again (CANCEL, INITIAL, LOCAL-STORAGE). -/
def resetItems (env : Env) : List V → St → M St
  | [], st => .ok st
  | .text n :: r, st => do
    match env.items.find? fun | .mk m .. => bytes m == n with
    | some it@(.mk m ..) => resetItems env r (← initItem env.ibm st ((env.info[m]?).map (·.off) |>.getD 0) it)
    | none => bad "unknown field"
  | _, _ => bad "arguments"

/-- INITIALIZE (FILLER is left alone). -/
partial def initFields (env : Env) (st : St) (i : Info) (off : Nat) : M St := do
  match i.kind with
  | .group =>
    let mut st := st
    let mut o := off
    for (c, n) in i.children do
      let ci := (env.info[c]?).getD default
      for _ in [0 : n] do
        st ← initFields env st ci o
        o := o + ci.size
    return st
  | .text n _ => .ok (if i.filler then st else st.write off (List.replicate n 32))
  | k => if i.filler then .ok st else putKind st k off .move (.num 0 0)

/-! ## Text -/

def isSp (c : UInt8) : Bool := c == 32 || (9 ≤ c && c ≤ 13)

/-- `textToNum`, but IBM only defines the result of a text made of digits. -/
def numberOfText (env : Env) (s : Bytes) (ip sc : Nat) : M V :=
  if env.ibm && !s.all isDigit then bad "text that is not an integer moved to a number"
  else textToNum (pointed env.comma s) ip sc env.ibm

def upC (c : UInt8) : UInt8 := if 97 ≤ c && c ≤ 122 then c - 32 else c
def loC (c : UInt8) : UInt8 := if 65 ≤ c && c ≤ 90 then c + 32 else c

/-- `unedit` on IBM, where `DB` is a negative sign too. -/
def uneditIbm (s : Bytes) : M V := do
  if !s.any isDigit then bad "edited field without digits"
  else if s.contains 68 then
    match ← unedit s with
    | .num 0 _ => bad "negative zero"
    | v => neg v
  else unedit s

/-- The number of an edited field whose picture is `pic`. IBM describes no result for a text that this picture cannot give. -/
def uneditAs (ibm comma : Bool) (s : Bytes) (pic : String) (bwz : Bool) : M V := do
  match ← (if ibm then uneditIbm (pointed comma s) else unedit (pointed comma s)) with
  | .num n d =>
    let d := if pic.toList.contains 'V' then d + scaleIbm pic else d
    if ibm && (← editC true pic bwz comma n d) != s then bad "text that is not of the PICTURE of its edited field"
    else .ok (.num n d)
  | v => .ok v

def cmpBytes : Bytes → Bytes → Int
  | [], [] => 0
  | a :: r, [] => if a < 32 then -1 else if 32 < a then 1 else cmpBytes r []
  | [], b :: r => if 32 < b then -1 else if b < 32 then 1 else cmpBytes [] r
  | a :: r, b :: q => if a < b then -1 else if b < a then 1 else cmpBytes r q

/-- Zero with a minus sign, which no calculation gives; none in a binary field. -/
def minusZero (u : Usage) (size : Nat) : Bytes := match u with
  | .sepT => List.replicate (size - 1) 48 ++ [45]
  | .sepL => 45 :: List.replicate (size - 1) 48
  | .disp => List.replicate (size - 1) 48 ++ [112]
  | .lead => 112 :: List.replicate (size - 1) 48
  | .comp3 => List.replicate (size - 1) 0 ++ [13]
  | _ => []

/-- The bytes of `target` after a MOVE from `source`: two numbers with a sign, DISPLAY or COMP-3.
GnuCOBOL copies the sign apart from the digits, so that a zero can keep a minus. Between two COMP-3 of
other sizes it looks at the number instead, once its decimals are cut. -/
def moved (env : Env) (st : St) (source target : Loc) : M Bytes :=
  match env.info[target.item]?, env.info[source.item]? with
  | some t, some s => match t.kind, s.kind with
    | .num d sc true u, .num d1 s1 true u1 => do
      let digits := if st.ibm then none else unsignedPacked d1 s1 u1 (st.read source.off s.size)
      if digits.isSome ∧ u = .comp3 ∧ d = d1 ∧ sc = s1 then return st.read source.off s.size
      if rawBytes st.ibm true u1 s1 (st.read source.off s.size) then
        match ← rawMoved s1 (st.read source.off s.size) true d sc true u with
        | .bytes b => return b
        | .whole n => return putNum d true u t.size n
      let n ← match digits with
        | some t => .ok (rawFold t : Int)
        | none => getKind st s.kind source.off
      let w := shift n s1 sc
      let b := minusZero u t.size
      let minus := if u = .comp3 ∧ u1 = .comp3 ∧ (d, sc) ≠ (d1, s1) then decide (w < 0)
        else decide (n < 0 ∨ st.read source.off s.size = minusZero u1 s.size)
      if b ≠ [] ∧ minus ∧ w.natAbs % 10 ^ d = 0 then .ok b
      else .ok (putNum d true u t.size w)
    | _, _ => bad "numbers with a sign expected"
  | _, _ => bad "unknown field"

/-- Characters compared, the shorter side padded with spaces. -/
def compare (a b : V) : M V := do
  match a, b with
  | .fill _, .fill _ => bad "two figurative constants"
  | .text x, .fill _ => .ok (.num (cmpBytes x (← fit b x.length)) 0)
  | .fill _, .text y => .ok (.num (cmpBytes (← fit a y.length) y) 0)
  | .text x, .text y => .ok (.num (cmpBytes x y) 0)
  | _, _ => bad "text expected"

/-- `compare` in the EBCDIC order. -/
def compareEbcdic (a b : V) : M V := do
  let go (x y : Bytes) : V :=
    let n := max x.length y.length
    let pad (z : Bytes) := toEbcdic (z ++ List.replicate (n - z.length) 32)
    .num (cmpBytes (pad x) (pad y)) 0
  match a, b with
  | .fill _, .fill _ => bad "two figurative constants"
  | .text x, .fill _ => .ok (go x (← fit b x.length))
  | .fill _, .text y => .ok (go (← fit a y.length) y)
  | .text x, .text y => .ok (go x y)
  | _, _ => bad "text expected"

/-- IBM: an intermediate quotient keeps `d` decimals. -/
def quotient (a b : V) (d : Nat) : M V := match a, b with
  | .num v s, .num w t =>
    if w = 0 then .error .size else .ok (.num ((v * 10 ^ (d + t)).tdiv (w * 10 ^ s)) d)
  | _, _ => bad "number expected"

/-- IBM: an intermediate result cut to `i` integer digits and `d` decimals. -/
def cut (a : V) (i d : Nat) : M V := match a with
  | .num v s =>
    let w := shift v s d
    if 10 ^ (i + d) ≤ w.natAbs then bad "intermediate result too large" else .ok (.num w d)
  | _ => bad "number expected"

/-- IBM: how far the floating-point number that stands for `v / 10^s` can be from it. A small whole number is held exactly. -/
def floatError (v : Int) (s digits : Nat) : V :=
  if v % 10 ^ s = 0 ∧ v.natAbs < 10 ^ (s + digits + 2) then .num 0 0 else .num v.natAbs (s + digits)

/-- IBM: a floating-point result known within `e / 10^t`, rounded to `d` decimals as it is stored. -/
def settled (v : Int) (s : Nat) (e : Int) (t d : Nat) : M V :=
  let u := max (max s t) d
  let v := v * 10 ^ (u - s)
  let e := e * 10 ^ (u - t)
  let low := (round (v - e) u d).1
  if e < 0 ∨ low ≠ (round (v + e) u d).1 then bad "floating-point result too close to the middle of two values of the field"
  else .ok (.num low d)

/-- Reference modification s(a:n). GnuCOBOL touches no character if the length is 0. -/
def part (ibm : Bool) (s : Bytes) (a n : Int) : M Bytes :=
  if a < 1 ∨ n < (if ibm then 1 else 0) ∨ (s.length : Int) < a - 1 + n then bad "reference modification out of range"
  else .ok ((s.drop (a.toNat - 1)).take n.toNat)

def trimL (s : Bytes) : Bytes := s.dropWhile (· == 32)
def trimR (s : Bytes) : Bytes := (s.reverse.dropWhile (· == 32)).reverse

/-! ### Dates: days from 1601-01-01, which is day 1 -/

def leap (y : Nat) : Bool := (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
def daysBefore (y : Nat) : Nat := let p := y - 1601; 365 * p + p / 4 - p / 100 + p / 400
def monthDays (y : Nat) : List Nat := [31, if leap y then 29 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def lastDay : Nat := daysBefore 10000

/-- 0: a date; 1, 2, 3: wrong year, month, day (FUNCTION TEST-DATE-YYYYMMDD). -/
def testDate (n : Int) : Nat :=
  let y := n.tdiv 10000
  let m := (n.tmod 10000).tdiv 100
  let d := (n.tmod 10000).tmod 100
  if y < 1601 ∨ y > 9999 then 1 else if m < 1 ∨ m > 12 then 2
  else if d < 1 ∨ d > ((monthDays y.toNat).getD (m.toNat - 1) 0 : Nat) then 3 else 0

def integerOfDate (n : Int) : Int :=
  if testDate n ≠ 0 then 0 else
  let n := n.toNat
  daysBefore (n / 10000) + ((monthDays (n / 10000)).take (n / 100 % 100 - 1)).sum + n % 100

/-- The number of the day of a date YYYYDDD, 0 if there is no such day. -/
def integerOfDay (n : Int) : Int :=
  let (y, d) := (n.fdiv 1000, n.fmod 1000)
  if y < 1601 ∨ y > 9999 ∨ d < 1 ∨ d > (if leap y.toNat then 366 else 365) then 0 else daysBefore y.toNat + d

def yearOf (days : Nat) : Nat → Nat → Nat
  | 0, y => y
  | k + 1, y => if daysBefore (y + 1) < days then yearOf days k (y + 1) else y

def dateOfInteger (n : Int) : Int :=
  if n < 1 ∨ n > lastDay then 0 else
  let n := n.toNat
  let y := yearOf n 100 (1601 + (n - 1) / 367)
  let rec go : List Nat → Nat → Nat → Nat
    | [], m, d => m * 100 + d
    | l :: r, m, d => if d > l then go r (m + 1) (d - l) else m * 100 + d
  y * 10000 + go (monthDays y) 1 (n - daysBefore y)

def texts : List V → M Bytes
  | [] => .ok []
  | .text s :: r => do .ok (s ++ (← texts r))
  | _ => bad "text expected"

/-! ### Functions without effect -/

def text1 (f : Bytes → M V) : List V → M V
  | [.text s] => f s
  | [.fill s] => f s
  | _ => bad "text expected"

/-- FUNCTION MAX and MIN. GnuCOBOL has other rules there for a number without digits: the model stops. -/
def pick (gt : Bool) : V → List V → M V
  | .raw _ _ _, _ | _, .raw _ _ _ :: _ => bad "number without digits"
  | r, [] => .ok r
  | r, x :: xs => do if ← cmp (if gt then .gt else .lt) x r then pick gt x xs else pick gt r xs

def codeOf (env : Env) (st : St) (f : Bytes) : Option Char := do
  let d ← env.files.find? fun d => bytes d.name == f
  (← assoc st.files d.name).code.toList.head?

/-- Mode of the last OPEN of the file, as cobolrt.py names it. -/
def openedAs (env : Env) (st : St) (f : Bytes) : String :=
  match (env.files.find? fun d => bytes d.name == f).bind fun d => assoc st.files d.name with
  | some s => match s.opened with
    | .input => "input" | .output => "output" | .extend => "extend" | .io => "io" | .closed | .locked => ""
  | none => ""

/-- ROUNDED MODE: `v / 10^s` with at most `d` decimals. -/
def roundTo (v : Int) (s d : Nat) (mode : Bytes) : M V :=
  if s ≤ d then .ok (.num v s) else
  let unit := 10 ^ (s - d)
  let q := v.natAbs / unit
  let r := v.natAbs % unit
  let go (more : Bool) : M V :=
    let q := if more then q + 1 else q
    .ok (.num (if v < 0 then -(q : Int) else q) d)
  if mode = bytes "even" then go (2 * r > unit || 2 * r == unit && q % 2 == 1)
  else if mode = bytes "near-zero" then go (2 * r > unit)
  else if mode = bytes "away" then go (r > 0)
  else if mode = bytes "up" then go (r > 0 && v > 0)
  else if mode = bytes "down" then go (r > 0 && v < 0)
  else bad "rounding mode"

/-- B, 0 or / in the picture of an alphanumeric-edited field. -/
def inserted (c : UInt8) : Bool := c == 66 || c == 48 || c == 47

/-- MOVE to an alphanumeric-edited field: the picture, with the characters of the text at its other places. -/
def editText : Bytes → Bytes → Bytes
  | [], _ => []
  | m :: ms, s =>
    if inserted m then (if m == 66 then 32 else m) :: editText ms s
    else match s with
      | c :: r => c :: editText ms r
      | [] => 32 :: editText ms []

/-- The functions of cobolrt.py that return a value. -/
def prim (env : Env) (st : St) (f : String) (args : List V) : M V :=
  match f, args with
  | "div", [a, b] => div a b
  | "power", [a, b] => pow a b
  | "compare", [a, b] => compare a b
  | "compare_ebcdic", [a, b] => compareEbcdic a b
  | "quotient", [a, b, .num d 0] => quotient a b d.toNat
  | "argument_quotient", [a, b, .num r 0] => Numbers.argumentQuotient a b r.toNat
  | "as_picture", [.num n s, .num i 0, .num d 0] => .ok (asPicture n s i.toNat d.toNat)
  | "as_picture_rounded", [.num n s, .num i 0, .num d 0] =>
    .ok (asPictureRounded n s i.toNat d.toNat)
  | "cut", [a, .num i 0, .num d 0] => cut a i.toNat d.toNat
  | "ord_ebcdic", a => text1 (fun s => .ok (.num (((toEbcdic s).head?.getD 64).toNat + 1) 0)) a
  | "char_ebcdic", [.num n 0] => .ok (.text (ofEbcdic [if n < 1 ∨ n > 256 then 0 else UInt8.ofNat (n.toNat - 1)]))
  | "part", [.text s, .num a 0, .num n 0] => do .ok (.text (← part env.ibm s a n))
  | "overlay", [.text s, .num a 0, .num n 0, v] => do
    let _ ← part env.ibm s a n
    .ok (.text (s.take (a.toNat - 1) ++ (← fit v n.toNat) ++ s.drop (a.toNat - 1 + n.toNat)))
  | "text_to_num", [v, .num i 0, .num s 0] => text1 (fun t => numberOfText env t i.toNat s.toNat) [v]
  | "unedit", a => text1 (fun t => if env.ibm then uneditIbm (pointed env.comma t) else unedit (pointed env.comma t)) a
  | "remainder", [a, b, .num d 0] => remainder a b d.toNat
  | "upper", a => text1 (fun s => .ok (.text (s.map upC))) a
  | "lower", a => text1 (fun s => .ok (.text (s.map loC))) a
  | "reverse", a => text1 (fun s => .ok (.text s.reverse)) a
  | "trim", a => text1 (fun s => .ok (.text (trimL (trimR s)))) a
  | "trim_left", a => text1 (fun s => .ok (.text (trimL s))) a
  | "trim_right", a => text1 (fun s => .ok (.text (trimR s))) a
  | "length", a => text1 (fun s => .ok (.num s.length 0)) a
  | "ord_", a => text1 (fun s => match s with
      | c :: _ => .ok (.num (c.toNat + 1) 0)
      | [] => bad "ORD of no character") a
  | "numval", a => text1 (fun t =>
      let t := pointed env.comma t
      if !env.ibm && testNumval t != 0 then .ok (.num 0 0)      -- GnuCOBOL: 0 for an invalid text
      else numval t env.ibm) a
  | "numval_c", a => text1 (fun t => numvalC (pointed env.comma t) env.ibm) a
  | "float_order", [a, b] => Floats.order a b
  | "float_max", [a, b] => Floats.extreme 1 a b
  | "float_min", [a, b] => Floats.extreme (-1) a b
  | "fmax", x :: xs => pick true x xs
  | "fmin", x :: xs => pick false x xs
  | "floor", [.num v s] => .ok (.num (v.fdiv (10 ^ s)) 0)
  | "intpart", [.num v s] => .ok (.num (v.tdiv (10 ^ s)) 0)
  | "within", [.num v s, .num d 0] =>
      if v.natAbs ≥ 10 ^ (d.toNat + s) then bad "packed field over its PICTURE" else .ok (.num v s)
  | "unedit_as", [.text s, .text pic, .num b 0] => uneditAs env.ibm env.comma s (String.ofList (pic.map fun c => Char.ofNat c.toNat)) (b ≠ 0)
  | "whole_within", [.num v s, .num d 0, .num g 0] =>
      let n := v.tdiv (10 ^ s)
      if n * 10 ^ s ≠ v ∨ n.natAbs ≥ 10 ^ d.toNat ∨ (g = 0 ∧ n < 0) then bad "number that the calculation of IBM could round" else .ok (.num n 0)
  | "round_to", [.num v s, .num d 0, .text m] => roundTo v s d.toNat m
  | "is_class", [.text s, .text cs] => .ok (.bool (s.all cs.contains))
  | "edit_text", [v, .text m] => do .ok (.text (editText m (← fit v (m.filter (fun c => !inserted c)).length)))
  | "float_error", [.num v s, .num d 0] => .ok (floatError v s d.toNat)
  | "settled", [.num v s, .num e t, .num d 0] => settled v s e t d.toNat
  | "certain", [.num v s, .num e t] =>
      if e ≠ 0 ∧ (v.natAbs * 10 ^ t : Int) ≤ e * 10 ^ s then bad "floating-point result too close to zero" else .ok (.num v s)
  | "positive_root", [.num v s] => if v < 0 then bad "square root of a negative number" else .ok (sqrt v s)
  | "fabs", [.num v s] => .ok (.num v.natAbs s)
  | "fmod", [.num x s, .num y t] =>
      let u := max s t
      if y * 10 ^ (u - t) = 0 then bad "MOD by zero" else .ok (Numbers.tidied ((x * 10 ^ (u - s)).fmod (y * 10 ^ (u - t))) u)
  | "frem", [.num x s, .num y t] =>
      let u := max s t
      if y * 10 ^ (u - t) = 0 then bad "REM by zero" else .ok (Numbers.tidied ((x * 10 ^ (u - s)).tmod (y * 10 ^ (u - t))) u)
  | "is_numeric", a => text1 (fun s => .ok (.bool ((!s.isEmpty || !env.ibm) && s.all isDigit))) a
  | "is_alpha", a => text1 (fun s => .ok (.bool (s.all fun c => c == 32 || (65 ≤ upC c && upC c ≤ 90)))) a
  | "is_upper", a => text1 (fun s => .ok (.bool (s.all fun c => c == 32 || (65 ≤ c && c ≤ 90)))) a
  | "is_lower", a => text1 (fun s => .ok (.bool (s.all fun c => c == 32 || (97 ≤ c && c ≤ 122)))) a
  | "is_numeric_field", [.loc l] => match env.info[l.item]? with
    | some i => match i.kind with
      | .num _ _ sg .comp3 =>
        let ns := (st.read l.off i.size).flatMap fun c => [c / 16, c % 16]
        let last := ns.getLast?.getD 0
        .ok (.bool (ns.dropLast.all (· ≤ 9) && (if sg then last == 12 || last == 13 else last == 15)))
      | k => .ok (.bool (getKind st k l.off).toBool)
    | none => bad "unknown field"
  | "moved", [.loc source, .loc target] => do .ok (.text (← moved env st source target))
  | "clock", [.text u] => .ok (.text (bytes (st.clock (String.ofList (u.map fun b => Char.ofNat b.toNat)))))
  | "environment", [.text n] =>
    let v := st.clock ("ENV " ++ String.ofList ((trimR n).map fun b => Char.ofNat b.toNat))
    .ok (.text (if v = "" then [32] else bytes v))
  | "command_line", [] =>
    let v := st.clock "ARGS"
    .ok (.text (if v = "" then [32] else bytes v))
  | "argument_count", [] => if st.clock "ARGS" = "" then .ok (.num 0 0) else bad "arguments of the command"
  | "at_end", [.text f] => .ok (.bool (codeOf env st f == some '1'))
  | "invalid_key", [.text f] => .ok (.bool (codeOf env st f == some '2'))
  | "failed", [.text f] => .ok (.bool ((codeOf env st f).getD '0' != '0'))
  | "opened_as", [.text f, .text m] => .ok (.bool (bytes (openedAs env st f) == m))
  | "concatenate", a => do .ok (.text (← texts a))
  | "char", [.num n 0] => .ok (.text [if n < 1 ∨ n > 256 then 0 else UInt8.ofNat (n.toNat - 1)])
  | "integer_of_date", [.num n 0] => .ok (.num (integerOfDate n) 0)
  | "integer_of_day", [.num n 0] => .ok (.num (integerOfDay n) 0)
  | "drawn", [.num n 0] => .ok (drawn n.toNat)
  | "sqrt", [.num v s] => .ok (sqrt v s)
  | "real_function", [.num v s, .text name] => Real.function v s (String.ofList (name.map fun b => Char.ofNat b.toNat))
  | "date_of_integer", [.num n 0] => .ok (.num (dateOfInteger n) 0)
  | "test_date", [.num n 0] => .ok (.num (testDate n) 0)
  | "numval_c_error", a => text1 (fun t => numvalCError (pointed env.comma t) env.ibm) a
  | "test_numval", a => text1 (fun t => do
      let t := pointed env.comma t
      .ok (.num (← if env.ibm then testNumvalIbm t else .ok (testNumval t)) 0)) a
  | "current_date", [] => .ok (.text (bytes (st.clock "CURRENT")))
  | _, _ => bad "arguments"

/-! ## Statements with effects -/

def infoOf (env : Env) (l : Loc) : M Info := match env.info[l.item]? with
  | some i => .ok i
  | none => bad "unknown field"

/-- MOVE of characters to a field or group. -/
def putText (env : Env) (st : St) (l : Loc) (s : Bytes) : M St := do
  let i ← infoOf env l
  let empty := s.isEmpty
  let s := if empty then [32] else s
  match i.kind with
  | .group => .ok (st.write l.off (← fit (.text s) i.size))
  | .text .. => putKind st i.kind l.off .move (.text s)
  | .num d sc sg u =>
    let ip := if u.zoned then d - sc else 38 - sc
    let s := if env.ibm ∧ u.zoned ∧ s = [32] ∧ empty then [48] else s
    let zero := if sg then minusZero u i.kind.size else []
    -- a zero keeps the minus sign of the text, in a field that can hold it
    match if env.ibm then none else Text.minusText (pointed env.comma s) ip sc with
    | some plain =>
      if zero.isEmpty then putKind st i.kind l.off .move (.num 0 0) else if plain = true then .ok (st.write l.off zero) else bad "negative zero"
    | none => putKind st i.kind l.off .move (← numberOfText env s ip sc)
  | .edited .. =>
    if env.ibm then bad "text into an edited field" else putKind st i.kind l.off .move (← Text.numberToEdit (pointed env.comma s))
  | _ => bad "text into a floating-point field"

/-- A counter or a position. GnuCOBOL and IBM do not say, or not alike, what is left of one that is too large. -/
def putInt (env : Env) (st : St) (l : Loc) (n : Int) : M St := do
  if let .num d s sg u := (← infoOf env l).kind then
    if !fits d sg u (← infoOf env l).kind.size (n * 10 ^ s) then bad "counter over its PICTURE"
  putKind st (← infoOf env l).kind l.off .move (.num n 0)

def getInt (env : Env) (st : St) (l : Loc) : M Int := do
  let i ← infoOf env l
  match i.kind with
  | .num _ 0 _ _ => do
    let n ← getKind st i.kind l.off
    if 2 ^ 31 ≤ n.natAbs then bad "counter over 2^31" else .ok n
  | _ => bad "integer expected"

def indexOf (pat : Bytes) : Bytes → Nat → Option Nat
  | [], i => if pat.isEmpty then some i else none
  | s@(_ :: r), i => if pat.isPrefixOf s then some i else indexOf pat r (i + 1)

def stringParts : List V → Nat → Bytes → Nat → M (Bytes × Nat × Bool)
  | .text s :: d :: r, size, buf, off => do
    let s ← match d with
      | .none => .ok s
      | .text d => .ok (match indexOf d s 0 with | some i => s.take i | none => s)
      | _ => bad "text expected"
    let t := s.take (size - off)
    let buf := buf.take off ++ t ++ buf.drop (off + t.length)
    if t.length < s.length then .ok (buf, off + t.length, false)
    else stringParts r size buf (off + t.length)
  | [], _, buf, off => .ok (buf, off, true)
  | _, _, _, _ => bad "arguments"

def optInt (env : Env) (st : St) (d : Int) : V → M Int
  | .none => .ok d
  | .loc l => getInt env st l
  | _ => bad "arguments"

/-- The place that STRING and UNSTRING reached, or the length of a piece. GnuCOBOL cuts it to the digits of the field, as by MOVE. -/
def putPlace (env : Env) (st : St) (l : Loc) (n : Int) : M St := do
  match env.ibm, (← infoOf env l).kind with
  | true, _ | _, .num _ _ _ .comp5 | _, .num _ _ _ .index => putInt env st l n
  | _, k => putKind st k l.off .move (.num n 0)

def optPut (env : Env) (st : St) (v : V) (n : Int) : M St := match v with
  | .none => .ok st
  | .loc l => putPlace env st l n
  | _ => bad "arguments"

def delims : Nat → List V → M (List (Bool × Bytes) × List V)
  | 0, r => .ok ([], r)
  | n + 1, .num a _ :: .text d :: r => do
    if d.isEmpty then bad "empty delimiter" else
    let (ds, r) ← delims n r
    .ok ((a != 0, d) :: ds, r)
  | _, _ => bad "arguments"

/-- First delimiter at or after the start of `s`: (length before it, delimiter, bytes consumed). -/
def findDelim (ds : List (Bool × Bytes)) : Bytes → Nat → Option (Nat × Bytes × Nat)
  | [], _ => none
  | s@(_ :: r), i =>
    match ds.find? fun (_, d) => d.isPrefixOf s with
    | some (all, d) =>
      let rec rep : Nat → Bytes → Nat → Nat
        | 0, _, n => n
        | k + 1, t, n => if d.isPrefixOf t && !d.isEmpty then rep k (t.drop d.length) (n + d.length) else n
      let n := if all then rep s.length (s.drop d.length) d.length else d.length
      some (i, d, i + n)
    | none => findDelim ds r (i + 1)

def unstringInto (env : Env) (src : Bytes) (ds : List (Bool × Bytes)) :
    List V → St → Nat → Nat → M (St × Nat × Nat)
  | .loc dst :: dlm :: cnt :: r, st, off, n =>
    if off ≥ src.length then .ok (st, off, n) else do
    let i ← infoOf env dst
    let here := src.drop off
    let (piece, found, used) := if ds.isEmpty then
        let w := min (match i.kind with | .num d _ _ .sepT | .num d _ _ .sepL => d | _ => i.size) here.length
        (here.take w, none, w)
      else match findDelim ds here 0 with
        | some (k, d, u) => (here.take k, some d, u)
        | none => (here, none, here.length)
    let st ← putText env st dst piece
    let st ← match dlm with
      | .none => .ok st
      | .loc l => match found with
        | some d => putText env st l d
        | none => do
          let li ← infoOf env l
          match li.kind with
          | .num .. => putInt env st l 0
          | _ => .ok (st.write l.off (List.replicate li.size 32))
      | _ => bad "arguments"
    let st ← optPut env st cnt piece.length
    unstringInto env src ds r st (off + used) (n + 1)
  | [], st, off, n => .ok (st, off, n)
  | _, _, _, _ => bad "arguments"

def optText : V → M (Option Bytes)
  | .none => .ok none
  | .text b => .ok (some b)
  | _ => bad "arguments"

/-- BEFORE / AFTER INITIAL: the range `[a, b)` inspected. -/
def bounds (s : Bytes) (before after : V) : M (Nat × Nat) := do
  let b := match ← optText before with
    | some p => (indexOf p s 0).getD s.length
    | none => s.length
  match ← optText after with
  | some p => match indexOf p (s.take b) 0 with
    | some i => .ok (i + p.length, b)
    | none => .ok (b, b)
  | none => .ok (0, b)

/-- Positions where `pat` matches and nothing is marked yet; marks them. -/
def matches_ (s : Array UInt8) (mark : Array Bool) (mode : String) (pat : Bytes) (a b : Nat) :
    Array Bool × List Nat := Id.run do
  let n := pat.length
  let p := pat.toArray
  if n > b - a then return (mark, [])
  let mut mark := mark
  let mut out : List Nat := []
  if mode == "characters" then
    for i in [a : b] do
      if !mark[i]! then out := i :: out
      mark := mark.set! i true
    return (mark, out)
  let at_ (i : Nat) : Bool := (List.range n).all fun j => s[i + j]! == p[j]!
  let free (m : Array Bool) (i : Nat) : Bool := (List.range n).all fun j => !m[i + j]!
  let mut i := a
  for _ in [a : b + 1] do
    if i + n > b then break
    if at_ i then
      if free mark i then
        for j in [0 : n] do mark := mark.set! (i + j) true
        out := i :: out
        i := i + n - 1
        if mode == "first" then break
    else if mode == "leading" then break
    i := i + 1
  return (mark, out)

/-- The occurrences that one clause of INSPECT takes. -/
def taking (s : Bytes) (mark : Array Bool) (mode : String) (pat : Bytes) (a b : Nat) : M (Array Bool × List Nat) :=
  if pat.isEmpty && mode != "characters" then bad "INSPECT of an empty pattern"
  else if mode == "trailing" then do
    let (hits, mark) ← trailing s mark.toList pat a b
    .ok (mark.toArray, hits)
  else .ok (matches_ s.toArray mark mode pat a b)

def modeOf (b : Bytes) : String := String.ofList (b.map fun c => Char.ofNat c.toNat)

def tally (env : Env) (s : Bytes) : List V → Array Bool → St → M St
  | .loc c :: .text m :: pat :: bf :: af :: r, mark, st => do
    let (a, b) ← bounds s bf af
    let (mark, hits) ← taking s mark (modeOf m) ((← optText pat).getD []) a b
    let st ← if hits.isEmpty then .ok st else do putInt env st c ((← getInt env st c) + hits.length)
    tally env s r mark st
  | [], _, st => .ok st
  | _, _, _ => bad "arguments"

def replace (s : Bytes) : List V → Array Bool → Array UInt8 → M (Array UInt8)
  | .text m :: pat :: by_ :: bf :: af :: r, mark, out => do
    let (a, b) ← bounds s bf af
    let p := (← optText pat).getD []
    let (mark, hits) ← taking s mark (modeOf m) p a b
    let y ← match by_ with
      | .fill _ => fit by_ (max 1 p.length)
      | .text y => .ok y
      | _ => bad "arguments"
    if modeOf m != "characters" && y.length != p.length then bad "INSPECT REPLACING sizes"
    else
      let y := if modeOf m == "characters" then y.take 1 else y
      let out := hits.foldl (fun o i => (y.zipIdx).foldl (fun o (c, j) => o.set! (i + j) c) o) out
      replace s r mark out
  | [], _, out => .ok out
  | _, _, _ => bad "arguments"

/-! ### Files -/

def fileOf (env : Env) (f : Bytes) : M FileDecl :=
  match env.files.find? fun d => bytes d.name == f with
  | some d => .ok d
  | none => bad "unknown file"

def setFile (st : St) (f : FileDecl) (s : FileSt) : St := { st with files := assocSet st.files f.name s }
def getFile (st : St) (f : FileDecl) : FileSt := (assoc st.files f.name).getD {}

/-- `handled`: the class of errors that the statement handles ('1': AT END, '2': INVALID KEY).
The `Bool` says whether the statement succeeded. -/
def setStatus (env : Env) (st : St) (f : FileDecl) (code : String) (handled : Char := '0') : M (St × Bool) := do
  let st := setFile st f { getFile st f with code }
  let c := code.toList.headD '0'
  if f.status ≠ "" then .ok (← store env st .raw f.status [] (.text (bytes code)), c == '0')
  else if c ≠ '0' ∧ c ≠ handled ∧ handled ≠ '*' ∧ !f.declared then
    let m := (getFile st f).mode
    if env.ibm ∧ f.org = .indexed ∧ (m = .closed ∨ m = .locked ∨ code = "41") then
      bad "error on a closed VSAM file"           -- IBM does not always stop there
    else .error (.fatal ("file status " ++ code))
  else .ok (st, c == '0')

/-- The length before a record of variable size counts its own 4 bytes on IBM. -/
def header (env : Env) : Nat := if env.ibm then 4 else 0

def fieldInfo (env : Env) (x : String) : M Info := match env.info[x]? with
  | some i => .ok i
  | none => bad "unknown field"

/-! Indexed files: the records in the order of their key, each followed by 4 bytes per alternate
key (its rank of arrival, which orders equal alternate keys). -/

/-- (offset in the record, size, duplicates allowed, EBCDIC order) of each key; the first is RECORD KEY. -/
def keysOf (env : Env) (f : FileDecl) : M (List (Nat × Nat × Bool × Bool)) := do
  let r ← fieldInfo env f.record
  ((f.key, false) :: f.alt).mapM fun (k, d) => do
    let i ← fieldInfo env k
    .ok (i.off - r.off, i.size, d, env.ibm)

abbrev Rec := Bytes × List Nat

def keyAt (ks : List (Nat × Nat × Bool × Bool)) (r : Bytes) (k : Nat) : Bytes :=
  let (o, n, _, ibm) := (ks[k]?).getD (0, 0, false, false)
  let x := (r.drop o).take n
  if ibm then toEbcdic x else x

def lexLt : Bytes → Bytes → Bool
  | [], [] => false
  | [], _ :: _ => true
  | _ :: _, [] => false
  | a :: r, b :: q => a < b || (a == b && lexLt r q)

/-- An entry of the `k`-th index: key, rank, record key. -/
abbrev Entry := Bytes × Nat × Bytes

def entLt (a b : Entry) : Bool :=
  lexLt a.1 b.1 || (a.1 == b.1 && (a.2.1 < b.2.1 || (a.2.1 == b.2.1 && lexLt a.2.2 b.2.2)))

def insSorted {α} (lt : α → α → Bool) (x : α) : List α → List α
  | [] => [x]
  | y :: r => if lt y x then y :: insSorted lt x r else x :: y :: r

def index (ks : List (Nat × Nat × Bool × Bool)) (rs : List Rec) (k : Nat) : List Entry :=
  if k = 0 then rs.map fun (r, _) => (keyAt ks r 0, 0, keyAt ks r 0) else
  rs.foldl (fun l (r, s) => insSorted entLt (keyAt ks r k, (s[k]?).getD 0, keyAt ks r 0) l) []

/-- The end of an indexed file that keeps the ranks of its alternate keys: `COBOLEAN`. -/
def rankMark : Bytes := [67, 79, 66, 79, 76, 69, 65, 78]

/-- See `_Indexed` in cobolrt.py. `reading`: the file is only read, so it may have alternate keys that are not declared. -/
def decodeRecs (ibm : Bool) (b : ByteArray) (size alts : Nat) (reading : Bool) : M (List Rec) :=
  let n := if decide (b.size ≥ 12) && (b.extract (b.size - 8) b.size).toList == rankMark then
    natBE (b.extract (b.size - 12) (b.size - 8)).toList else 0
  let ranked := decide (0 < n)
  let len := if ranked then b.size - 12 else b.size
  let one := size + 4 * n
  if one = 0 ∨ len % one ≠ 0 then bad "not an indexed file of cobolrt"
  else if ranked && n != alts && (alts != 0 || !reading) then bad "indexed file with other alternate keys" else
  let count := len / one
  .ok <| (List.range count).map fun i =>
    let t := count * size + 4 * n * i
    ((if ibm then ofEbcdic else id) (b.extract (i * size) (i * size + size)).toList,
     0 :: (List.range alts).map fun j =>
      if ranked then natBE (b.extract (t + 4 * j) (t + 4 * j + 4)).toList else i + 1)
where natBE (l : Bytes) : Nat := l.foldl (fun a c => a * 256 + c.toNat) 0

def encodeRecs (ibm : Bool) (rs : List Rec) : ByteArray :=
  let be (n : Nat) : Bytes := [n / 16777216, n / 65536, n / 256, n].map fun x => UInt8.ofNat (x % 256)
  let alts := ((rs.head?.map (·.2.length)).getD 0) - 1
  ByteArray.mk ((if ibm then toEbcdic else id) (rs.flatMap (·.1)) ++ (if alts = 0 then [] else (rs.flatMap fun (_, s) => (s.drop 1).flatMap be) ++ be alts ++ rankMark)).toArray

def content (st : St) (f : FileDecl) : ByteArray := (assoc st.fs (getFile st f).path).getD .empty
def setContent (st : St) (f : FileDecl) (b : ByteArray) : St :=
  { st with fs := assocSet st.fs (getFile st f).path b }

def recsOf (env : Env) (st : St) (f : FileDecl) : M (List Rec) := do
  decodeRecs env.ibm (content st f) (← fieldInfo env f.record).size f.alt.length ((getFile st f).mode = .input)

def openFile (env : Env) (st : St) (f : FileDecl) (mode : Mode) (check : Bool) : M St := do
  let set (st : St) (code : String) : M St := do
    .ok (← setStatus env st f code (if check then '0' else '*')).1
  if (getFile st f).mode = .locked then set st "38" else
  if (getFile st f).mode ≠ .closed then set st "41" else
  let st := setFile st f { getFile st f with opened := mode }
  if f.assign = "<stdin>" ∨ f.assign = "<stdout>" then
    if (f.assign = "<stdin>" ∧ mode = .input) ∨ (f.assign = "<stdout>" ∧ mode = .output) then
      set (setFile st f { mode, opened := mode, path := f.assign }) "00"
    else set st "30"
  else
  let path ← if f.assignTo = "" then .ok (bytes f.assign) else do
    match ← load env st .text f.assignTo [] with
    | .text b => .ok (b.reverse.dropWhile (fun c => c == 32 || c == 0)).reverse
    | _ => bad "text expected"
  if path = [] then set st "31" else
  let (path, dir) ← filePath path
  if st.clock ("DIR " ++ path) = "1" then bad "open a directory" else
  let old := assoc st.fs path
  let opened := setFile st f { mode, opened := mode, path }
  let fresh : St := { opened with fs := assocSet st.fs path .empty }
  if old.isNone ∧ mode ≠ .output ∧ !f.optional then set st "35"
  else if old.isNone ∧ mode = .input then set (setFile st f { mode, opened := mode, path, absent := true }) "05"
  else if mode = .io ∧ f.org = .line then set st "37"
  else if old.isNone ∧ dir ≠ "" ∧ st.clock ("DIR " ++ dir) ≠ "1" then
    if mode = .io ∧ (f.org ≠ .indexed ∨ env.ibm) then bad "OPEN I-O of an optional file in a missing directory" else set st "30"
  else if st.files.any fun (n, s) => n ≠ f.name ∧ s.mode ≠ .closed ∧ s.mode ≠ .locked ∧ !s.absent ∧ s.path = path
      ∧ (mode ≠ .input ∨ s.mode ≠ .input) then bad "two files open on the same path"
  else
    let st := if mode = .output ∨ old.isNone then fresh else opened
    let st ← if f.org ≠ .indexed then .ok st else do
      let rs ← recsOf env st f
      let ks ← keysOf env f
      if !(rs.zip (rs.drop 1)).all fun (a, b) => lexLt (keyAt ks a.1 0) (keyAt ks b.1 0) then bad "indexed file out of order" else
      .ok (setFile st f { getFile st f with
        last := ((index ks rs 0).head?).getD ([], 0, []),
        count := rs.foldl (fun m r => r.2.foldl max m) 0 })
    set st (if old.isNone ∧ (mode ≠ .output ∨ f.optional ∧ f.org = .line ∧ !env.ibm) then "05" else "00")

/-- Adds to the file (the screen for `<stdout>`). -/
def append (st : St) (f : FileDecl) (b : Bytes) : St :=
  if f.assign = "<stdout>" then { st with out := st.out ++ ByteArray.mk b.toArray }
  else setContent st f (content st f ++ ByteArray.mk b.toArray)

def finishFile (st : St) (f : FileDecl) : St :=
  let s := getFile st f
  let st := if s.newline ∧ f.assign ≠ "<stdout>" ∧ f.org ≠ .indexed then append st f [10] else st
  setFile st f { getFile st f with mode := .closed }

def lineEnd (b : ByteArray) (i : Nat) : Nat → Nat
  | 0 => i
  | k + 1 => if i < b.size && b.get! i != 10 then lineEnd b (i + 1) k else i

/-- The next record: `none` at the end, else (record, its length, state after it). A last record that the end of the
file cuts is shorter than the record area. -/
def nextRec (env : Env) (st : St) (f : FileDecl) : M (Option (Bytes × Nat × St)) := do
  let s := getFile st f
  let size := (← fieldInfo env f.record).size
  let line (l : Bytes) (st : St) : M (Option (Bytes × Nat × St)) := do
    let l := (l.filter (· != 13)).take size
    .ok (some (← fit (.text l) size, l.length, st))
  if f.assign = "<stdin>" then
    match st.stdin with
    | [] => .ok none
    | l :: r => line l { st with stdin := r }
  else
  let b := content st f
  if b.size ≤ s.pos then .ok none
  else if f.org = .line then
    let e := lineEnd b s.pos b.size
    -- carriage returns alone at the end of the file are no line
    if e = b.size ∧ (b.extract s.pos e).toList.all (· == 13) then .ok none
    else line (b.extract s.pos e).toList (setFile st f { s with pos := e + 1 })
  else
    let (p, n) := if f.varying = 0 then (s.pos, size)
      else (s.pos + 4, (b.get! s.pos).toNat * 256 + (if s.pos + 1 < b.size then b.get! (s.pos + 1) else 0).toNat - header env)
    if f.varying ≠ 0 ∧ env.ibm ∧ s.pos + 4 ≤ b.size ∧ b.get! s.pos = 0 ∧ b.get! (s.pos + 1) < 4 then bad "record descriptor"
    else if size < n then bad "record longer than its description"
    else if b.size < p + n ∧ (f.varying ≠ 0 ∨ env.ibm) then bad "short record"
    else if b.size < p + n then .ok (some ((b.extract p b.size).toList, b.size - p, setFile st f { s with pos := b.size }))
    else .ok (some ((if env.ibm then ofEbcdic else id) (b.extract p (p + n)).toList, n, setFile st f { s with pos := p + n }))

/-- READ NEXT / PREVIOUS of an indexed file. -/
def nextIndexed (env : Env) (st : St) (f : FileDecl) (back : Bool) : M (Option (Bytes × Nat × St)) := do
  let s := getFile st f
  let ks ← keysOf env f
  let rs ← recsOf env st f
  let x := index ks rs s.ki
  if (s.first = 2 ∧ back) ∨ x.isEmpty then .ok none else
  let before := x.takeWhile (entLt · s.last)
  let i := before.length
  let exact := x[i]? == some s.last
  if s.ki ≠ 0 ∧ !((ks[s.ki]?).getD (0, 0, true, false)).2.2.1 ∧ !exact ∧ x.any (·.1 == s.last.1) then
    bad "READ NEXT after another record took the key" else
  let j : Int := if back then
      if s.eof then x.length - 1 else if s.first ≠ 0 ∧ exact then i else i - 1
    else if s.bof then 0 else if exact ∧ s.first = 0 then i + 1 else i
  match if j < 0 then none else x[j.toNat]? with
  | none => .ok none
  | some e => match rs.find? fun r => keyAt ks r.1 0 == e.2.2 with
    | none => bad "index"
    | some (r, _) => .ok (some (r, r.length, setFile st f { s with last := e }))

def readFile (env : Env) (st : St) (f : FileDecl) (back : Bool) (h : Char) : M (St × Bool) := do
  let s := { getFile st f with done := false }
  let st := setFile st f s
  if s.mode ≠ .input ∧ s.mode ≠ .io then setStatus env st f "47" h
  else if s.absent then
    if s.first = 0 then setStatus env st f "46" h
    else setStatus env (setFile st f { s with first := 0 }) f "10" h
  else if (if back then s.bof else s.eof) then setStatus env st f "46" h
  else if s.lost then bad "READ NEXT after a START or a READ that did not find its key"
  else if s.first = 2 ∧ s.changed ∧ (back ∨ s.bof) then bad "READ PREVIOUS and an update just after OPEN"
  else match ← if f.org = .indexed then nextIndexed env st f back else nextRec env st f with
    | none =>
      setStatus env (setFile st f (if back then { s with bof := true } else { s with eof := true })) f "10" h
    | some (r, n, st) =>
      let i ← fieldInfo env f.record
      -- the end of the record area keeps what it had, and REWRITE has no record
      let cut := f.org = .sequential ∧ f.varying = 0 ∧ r.length < i.size
      let st := setFile (st.write i.off r) f
        { getFile st f with first := 0, done := !cut, eof := false, bof := false, length := n }
      let st ← if f.depending = "" then .ok st else store env st .move f.depending [] (.num n 0)
      setStatus env st f (if cut then "04" else "00") h

/-- START and READ KEY: from the key in the record area, on its first `size` bytes. -/
def findKey (env : Env) (st : St) (f : FileDecl) (op : String) (k size : Nat) : M (St × Option Bytes) := do
  let s := { getFile st f with ki := k }
  let i ← fieldInfo env f.record
  let ks ← keysOf env f
  let rs ← recsOf env st f
  let x := index ks rs k
  let v := (keyAt ks (st.read i.off i.size) k).take size
  let same (e : Entry) : Bool := e.1.take size == v
  let lo := x.takeWhile fun e => lexLt e.1 v
  let hi := x.drop lo.length
  let e : Option Entry := match op with
    | "eq" => hi.head?.filter same
    | "lt" => lo.getLast?
    | "le" => match hi.head? with
      | some a => if same a then (hi.takeWhile fun e => e.1 == a.1).getLast? else lo.getLast?
      | none => lo.getLast?
    | "gt" => (hi.dropWhile same).head?
    | _ => hi.head?
  match e with
  | none => .ok (setFile st f s, none)
  | some e => .ok (setFile st f { s with last := e }, (rs.find? fun r => keyAt ks r.1 0 == e.2.2).map (·.1))

def readKey (env : Env) (st : St) (f : FileDecl) (k : Nat) (h : Char) : M (St × Bool) := do
  let s := { getFile st f with done := false }
  let st := setFile st f s
  if s.mode ≠ .input ∧ s.mode ≠ .io then setStatus env st f "47" h
  else if s.absent then
    setStatus env (setFile st f { s with first := 0 }) f (if s.first = 0 then "23" else "10") h
  else
    let ks ← keysOf env f
    if k = ks.length then setStatus env st f "23" h  -- KEY IS a field that is not a key
    else match ← findKey env st f "eq" k ((ks[k]?).getD (0, 0, false, false)).2.1 with
    | (st, none) => setStatus env (setFile st f { getFile st f with lost := true }) f "23" h
    | (st, some r) =>
      let i ← fieldInfo env f.record
      setStatus env (setFile (st.write i.off r) f
        { getFile st f with first := 0, done := true, eof := false, bof := false, lost := false }) f "00" h

def startFile (env : Env) (st : St) (f : FileDecl) (op : String) (k size : Nat) (h : Char) : M (St × Bool) := do
  let s := { getFile st f with done := false, first := 0 }
  let st := setFile st f s
  if (s.mode ≠ .input ∧ s.mode ≠ .io) ∨ f.access = .random then setStatus env st f "47" h
  else if s.absent then setStatus env st f "23" h
  else
    let (st, r) ← findKey env st f op k size
    setStatus env (setFile st f { getFile st f with
      eof := r.isNone && (s.eof || env.ibm), lost := r.isNone, bof := false, first := 1 }) f
      (if r.isNone then "23" else "00") h

/-- Another record has the same value for a key without duplicates. -/
def taken (ks : List (Nat × Nat × Bool × Bool)) (rs : List Rec) (r : Bytes) (p : Option Bytes) : Bool :=
  (List.range ks.length).any fun k =>
    k != 0 && !((ks[k]?).getD (0, 0, true, false)).2.2.1 &&
      rs.any fun q => keyAt ks q.1 k == keyAt ks r k && some (keyAt ks q.1 0) != p

/-- Adds a record; `old` is the one it replaces (already removed). -/
def putRec (ks : List (Nat × Nat × Bool × Bool)) (rs : List Rec) (count : Nat) (r : Bytes) (old : Option Rec) :
    List Rec × Nat × Bool :=
  let (stamps, count, dup) := (List.range ks.length).foldl (fun (l, c, d) k =>
      match old with
      | some o =>
        if keyAt ks o.1 k == keyAt ks r k then (l ++ [(o.2[k]?).getD 0], c, d) else new l c d k
      | none => new l c d k) (([] : List Nat), count, false)
  (insSorted (fun a b => lexLt (keyAt ks a.1 0) (keyAt ks b.1 0)) (r, stamps) rs, count, dup)
where new (l : List Nat) (c : Nat) (d : Bool) (k : Nat) : List Nat × Nat × Bool :=
  if k = 0 ∨ !((ks[k]?).getD (0, 0, false, false)).2.2.1 then (l ++ [0], c, d)
  else (l ++ [c + 1], c + 1, d || rs.any fun q => keyAt ks q.1 k == keyAt ks r k)

/-- The last record read by an alternate key is gone, and the new record `r` has its key. -/
def overtaken (ks : List (Nat × Nat × Bool × Bool)) (s : FileSt) (rs : List Rec) (r : Bytes) : Bool :=
  s.ki != 0 && keyAt ks r s.ki == s.last.1 &&
    !rs.any fun q => (keyAt ks q.1 s.ki, (q.2[s.ki]?).getD 0, keyAt ks q.1 0) == s.last

def saveRecs (env : Env) (st : St) (f : FileDecl) (ks : List (Nat × Nat × Bool × Bool)) (r : Bytes)
    (x : List Rec × Nat × Bool) : St × String :=
  let s := getFile st f
  (setFile (setContent st f (encodeRecs env.ibm x.1)) f
    { s with count := x.2.1, changed := true, lost := s.lost || overtaken ks s x.1 r }, if x.2.2 then "02" else "00")

def writeFile (env : Env) (st : St) (f : FileDecl) (r before after : Bytes) (h : Char) : M (St × Bool) := do
  let s := { getFile st f with done := false }
  let st := setFile st f s
  if s.mode ≠ .output ∧ s.mode ≠ (if f.access = .sequential then .extend else .io) then setStatus env st f "48" h else
  let n ← if f.depending = "" then .ok (r.length : Int) else do
    match ← load env st .value f.depending [] with
    | .num n 0 => .ok n
    | _ => bad "integer expected"
  if n < 0 then bad "negative record size"
  else if f.depending ≠ "" ∧ f.org ≠ .line ∧ n < f.varying then setStatus env st f "44" h
  else
  let r := r.take n.toNat
  match f.org with
  | .line => setStatus env (append st f (before ++ trimR r ++ after)) f "00" h
  | .sequential =>
    -- a printed line stays readable; a data record is written in EBCDIC on IBM
    let r := if env.ibm ∧ before = [] ∧ after = [] then toEbcdic r else r
    let n := r.length + header env
    let hd : Bytes := if f.varying = 0 then [] else [UInt8.ofNat (n / 256), UInt8.ofNat (n % 256), 0, 0]
    setStatus env (append st f (before ++ hd ++ r ++ after)) f "00" h
  | .indexed =>
    let ks ← keysOf env f
    let rs ← recsOf env st f
    let p := keyAt ks r 0
    if f.access = .sequential ∧ (s.lastKey.map fun l => lexLt p l).getD false then setStatus env st f "21" h
    else
      let st := setFile st f { s with lastKey := some p }
      if rs.any (fun q => keyAt ks q.1 0 == p) ∨ taken ks rs r none then
        setStatus env st f (if f.access = .sequential ∧ s.mode = .output then "21" else "22") h
      else
        let (st, code) := saveRecs env st f ks r (putRec ks rs s.count r none)
        setStatus env st f code h

def feed : V → M Bytes
  | .text b => if b == bytes "PAGE" then .ok [12] else bad "ADVANCING"
  | .num n 0 => if n < 0 ∨ n > 65535 then bad "ADVANCING" else .ok (if n = 0 then [13] else List.replicate n.toNat 10)
  | _ => bad "ADVANCING"

def writable (st : St) (f : FileDecl) : Bool :=
  let m := (getFile st f).mode
  m = .output ∨ m = (if f.access = .sequential then .extend else .io)

def setNewline (st : St) (f : FileDecl) (b : Bool) : St :=
  if writable st f then setFile st f { getFile st f with newline := b } else st

def rewriteFile (env : Env) (st : St) (f : FileDecl) (r : Bytes) (h : Char) : M (St × Bool) := do
  let s := getFile st f
  let st := setFile st f { s with done := false }
  if s.mode ≠ .io then setStatus env st f "49" h
  else if f.access = .sequential ∧ !s.done then setStatus env st f "43" h
  else if f.org = .indexed then
    let ks ← keysOf env f
    let rs ← recsOf env st f
    let p := keyAt ks r 0
    if f.access = .sequential ∧ p ≠ s.last.2.2 then bad "REWRITE with another key"
    else if f.access = .sequential ∧ !env.ibm ∧ f.alt.any (!·.2) then
      bad "sequential REWRITE with an alternate key without duplicates"      -- GnuCOBOL 3.1.2 always fails
    else if taken ks rs r (some p) then setStatus env st f "22" h
    else match rs.find? fun q => keyAt ks q.1 0 == p with
      | none => setStatus env st f "23" h
      | some o =>
        let (st, code) := saveRecs env st f ks r (putRec ks (rs.filter fun q => keyAt ks q.1 0 != p) s.count r (some o))
        setStatus env st f code h
  else
  let n ← if f.depending = "" then .ok (r.length : Int) else do
    match ← load env st .value f.depending [] with
    | .num n 0 => .ok n
    | _ => bad "integer expected"
  if s.length ≠ r.length ∨ n ≠ r.length then setStatus env st f "44" h
  else
    let b := content st f
    setStatus env (setContent st f
      (b.extract 0 (s.pos - r.length) ++ ByteArray.mk (if env.ibm then toEbcdic r else r).toArray ++ b.extract s.pos b.size)) f "00" h

def deleteFile (env : Env) (st : St) (f : FileDecl) (h : Char) : M (St × Bool) := do
  let s := getFile st f
  let st := setFile st f { s with done := false }
  if s.mode ≠ .io then setStatus env st f "49" h
  else if f.access = .sequential ∧ !s.done then setStatus env st f "43" h
  else
    let ks ← keysOf env f
    let rs ← recsOf env st f
    let i ← fieldInfo env f.record
    let p := if f.access = .sequential then s.last.2.2 else keyAt ks (st.read i.off i.size) 0
    if rs.any fun q => keyAt ks q.1 0 == p then
      setStatus env (setFile (setContent st f (encodeRecs env.ibm (rs.filter fun q => keyAt ks q.1 0 != p))) f
        { getFile st f with changed := true }) f "00" h
    else setStatus env st f "23" h

/-- INSPECT CONVERTING: the changed bytes and where they start. -/
def convert (s : Bytes) (frm to bf af : V) : M (Nat × Bytes) := do
  let frm ← match frm with | .text t => .ok t | _ => bad "arguments"
  let to ← match to with | .fill _ => fit to frm.length | .text t => .ok t | _ => bad "arguments"
  if to.length ≠ frm.length then bad "INSPECT CONVERTING sizes" else
  let (a, b) ← bounds s bf af
  let tr (c : UInt8) : UInt8 := (((frm.zip to).find? (·.1 == c)).map (·.2)).getD c
  .ok (a, ((s.take b).drop a).map tr)

/-! Sort files -/

def sortKeys (env : Env) (base : Nat) : List V → M (List (Bool × Info × Nat))
  | [] => .ok []
  | .text d :: .loc l :: r => do
    let i ← infoOf env l
    .ok ((d == bytes "desc", i, l.off - base) :: (← sortKeys env base r))
  | _ => bad "arguments"

/-- Compares two records on the keys; `e`: characters in the EBCDIC order. -/
def sortCmp (e : Bool) : List (Bool × Info × Nat) → Bytes → Bytes → M Ordering
  | [], _, _ => .ok .eq
  | (desc, i, o) :: ks, a, b => do
    let x := (a.drop o).take i.size
    let y := (b.drop o).take i.size
    let c ← match i.kind with
      | .num d s sg u => do
        let read (x : Bytes) : M Int := if rawBytes e sg u s x then .ok (rawCalculated x) else getNum d sg u i.size x
        let p ← read x
        let q ← read y
        .ok (if p < q then .lt else if q < p then .gt else .eq)
      | _ =>
        let x := if e then toEbcdic x else x
        let y := if e then toEbcdic y else y
        .ok (if lexLt x y then Ordering.lt else if lexLt y x then .gt else .eq)
    if c = .eq then sortCmp e ks a b else .ok (if desc then c.swap else c)

/-- Stable insertion. -/
def sortInsert (e : Bool) (ks : List (Bool × Info × Nat)) (x : Bytes) : List Bytes → M (List Bytes)
  | [] => .ok [x]
  | y :: r => do
    if (← sortCmp e ks x y) = .lt then .ok (x :: y :: r) else .ok (y :: (← sortInsert e ks x r))

def releaseRec (env : Env) (st : St) (f : FileDecl) (r : Bytes) : M St := do
  let s := getFile st f
  if s.sort ≠ 1 then bad "RELEASE outside SORT" else
  .ok (setFile st f { s with recs := s.recs ++ [← fit (.text r) (← fieldInfo env f.record).size] })

def returnRec (env : Env) (st : St) (f : FileDecl) : M (St × Bool) := do
  let s := getFile st f
  if s.sort ≠ 2 ∨ s.eof then bad "RETURN outside SORT" else
  match s.recs with
  | [] => .ok (setFile st f { s with eof := true, code := "10" }, false)
  | r :: rs => .ok (setFile (st.write (← fieldInfo env f.record).off r) f { s with recs := rs, code := "00" }, true)

def sortOpened (env : Env) (g : FileDecl) (st : St) : M St :=
  if env.ibm ∧ (getFile st g).code.toList.headD '0' ≠ '0' then bad "SORT with a file that cannot be opened" else .ok st

/-- GnuCOBOL leaves the FILE STATUS of the USING and GIVING files as it was: `st` with that of `old`. -/
def keepStatus (env : Env) (f : FileDecl) (old st : St) : M St := do
  if env.ibm ∨ f.status = "" then .ok st else store env st .raw f.status [] (← load env old .text f.status [])

/-- GnuCOBOL leaves the last record in the area of the files and of the sort. -/
def sortArea (env : Env) (f : FileDecl) (rs : List Bytes) (st : St) : M St := do
  let i ← fieldInfo env f.record
  match rs.getLast? with
  | some r => if env.ibm then .ok st else .ok (st.write i.off (← fit (.text r) i.size))
  | none => .ok st

def usingAll (env : Env) (sd g : FileDecl) : Nat → St → M St
  | 0, _ => .error .fuel
  | n + 1, st => do
    let (st, ok) ← readFile env st g false '*'
    if !ok then .ok st else
    let i ← fieldInfo env g.record
    let st ← releaseRec env st sd (st.read i.off i.size)
    usingAll env sd g n (← sortArea env sd (getFile st sd).recs st)

/-- `code`: the status of a file on disk; `stays`: CLOSE UNIT leaves it open; `locked`: it cannot be opened again. -/
def closeFile (env : Env) (st : St) (f : FileDecl) (handled : Char := '0') (code := "00")
    (stays : Bool := false) (locked : Bool := false) : M St := do
  let st := setFile st f { getFile st f with done := false }
  let s := getFile st f
  let special := f.assign.startsWith "<"
  match s.mode with
  | .locked => bad "CLOSE of a locked file"
  | .closed => .ok (← setStatus env st f "42" handled).1
  | _ =>
    let code := if special ∨ s.absent then "00" else code
    if stays ∧ !special ∧ !s.absent then .ok (← setStatus env st f code).1 else
    let st := finishFile st f
    let st := if locked ∧ !special then setFile st f { getFile st f with mode := .locked } else st
    .ok (← setStatus env st f code).1

/-- Last argument of `close`: 0 if the errors are not checked here. -/
def closeCheck : List V → M Char
  | [] => .ok '0'
  | [.num c 0] => .ok (if c = 0 then '*' else '0')
  | _ => bad "arguments"

/-- SORT ignores the errors of its USING and GIVING files. -/
def sortUsing (env : Env) (sd : FileDecl) : List V → St → M St
  | [], st => .ok st
  | .text g :: r, st => do
    let g ← fileOf env g
    let old := st
    let st ← sortOpened env g (← openFile env st g .input false)
    let st ← usingAll env sd g ((content st g).size + st.stdin.length + 2) st
    sortUsing env sd r (← keepStatus env g old (← closeFile env st g '*'))
  | _, _ => bad "arguments"

def sortGiving (env : Env) (sd : FileDecl) (paths : List String) : List V → St → M St
  | [], st => do
    let st ← sortArea env sd (getFile st sd).recs st
    .ok (setFile st sd { getFile st sd with recs := [], sort := 0 })
  | .text g :: r, st => do
    let g ← fileOf env g
    let size := (← fieldInfo env g.record).size
    if (getFile st g).newline ∧ (getFile st g).mode ≠ .closed then bad "SORT GIVING to an open file after WRITE ADVANCING" else
    let old := st
    let st ← sortOpened env g (← openFile env st g .output false)
    let path := (getFile st g).path
    let isOpen := (getFile st g).mode ≠ .closed
    if isOpen ∧ paths.contains path then bad "SORT GIVING twice to the same path" else
    let st ← (getFile st sd).recs.foldlM (fun st b => do
      .ok (← writeFile env st g (← fit (.text b) size) [] (if g.org = .line then [10] else []) '*').1) st
    let st ← keepStatus env g old (← closeFile env st g '*')
    sortGiving env sd (if isOpen then path :: paths else paths) r (← sortArea env g (getFile st sd).recs st)
  | _, _ => bad "arguments"

/-- STRING into the `size` characters at `at_`; the `Bool` is false on overflow. -/
def stringInto (env : Env) (st : St) (at_ size : Nat) (ptr : V) (parts : List V) : M (St × Bool) := do
  let p ← optInt env st 1 ptr
  if p < 1 ∨ (size : Int) < p then .ok (st, false) else
  let (buf, off, fine) ← stringParts parts size (st.read at_ size) (p.toNat - 1)
  .ok (← optPut env (st.write at_ buf) ptr (off + 1), fine)

def displayAll : List V → M Bytes
  | [] => .ok []
  | .text b :: r => do .ok (b ++ (← displayAll r))
  | _ => bad "text expected"

/-- The bytes sent for each argument of a command. -/
def sent (env : Env) (st : St) : List V → M (List Bytes)
  | [] => .ok []
  | .loc l :: r => do .ok (st.read l.off (← infoOf env l).size :: (← sent env st r))
  | .text b :: r => do .ok (b :: (← sent env st r))
  | .num v 0 :: r => do .ok (bytes (toString v) :: (← sent env st r))
  | _ => bad "argument of a command"

/-- Fills the receiving areas of a command. -/
def received (env : Env) : List V → List (Option Bytes) → St → M St
  | [], [], st => .ok st
  | .loc _ :: r, none :: bs, st => received env r bs st
  | .loc l :: r, some b :: bs, st => do
    if (← infoOf env l).size < b.length then bad "answer longer than the field" else received env r bs (st.write l.off b)
  | _, _, _ => bad "answer to a command"

/-- EXEC SQL, EXEC CICS: a command goes out with `n` arguments, an answer comes back. The answer is any one: what the
database or CICS does is not modelled, and an equivalence holds whatever they answer. -/
def exchange (env : Env) (command : Bytes) (n : Nat) (args : List V) (st : St) : M (St × Bool) := do
  let q := (command, ← sent env st (args.take n))
  match st.replies with
  | [] => bad "no answer to a command"
  | a :: rest => do
    let st ← received env (args.drop n) a.areas { st with replies := rest, asked := q :: st.asked }
    .ok (st, a.ends)

/-- Commands that touch no file (`_NO_FILES`), without a character that lets another command run (`_SHELL`). -/
def touchesNoFile (c : Bytes) : Bool :=
  ["clear", "cls", "color", "echo", "pause", "printf", "sleep", "stty", "tput"].any
    (bytes · == (c.dropWhile (· == 32)).takeWhile (· != 32)) && !(bytes "<>|&;`$()\n").any c.contains

/-- The end of a command, cut to the digits of the field as by MOVE. -/
def putEnd (env : Env) (st : St) (l : Loc) (n : Int) : M St := do
  match (← infoOf env l).kind with
  | .num _ _ _ .comp5 | .num _ _ _ .index => putInt env st l n
  | k => putKind st k l.off .move (.num n 0)

/-- SET ENVIRONMENT. The names that begin with COB set how GnuCOBOL runs, and TZ its clock: they are not modelled. -/
def setEnvironment (name value : Bytes) (st : St) : M St :=
  let (name, value) := (trimR name, trimR value)
  let shown (b : Bytes) := b.all fun c => 32 ≤ c && c ≤ 126
  if name = [] ∨ !shown (name ++ value) ∨ name.contains 61 ∨ name.take 3 = bytes "COB" ∨ name = bytes "TZ" then
    bad "value of an environment variable"
  else
    let n := String.ofList (name.map fun b => Char.ofNat b.toNat)
    let v := String.ofList (value.map fun b => Char.ofNat b.toNat)
    .ok { st with clock := fun x => if x = "ENV " ++ n then v else if x = "HAS ENV " ++ n then "1" else st.clock x }

def hasOpenFile (env : Env) (st : St) : Bool :=
  env.files.any fun f => (getFile st f).mode ≠ .closed ∧ (getFile st f).mode ≠ .locked

/-- CALL "SYSTEM": like `exchange`, the answer is any one: how the command ended, and what the files have become. -/
def runCommand (env : Env) (l : Loc) (command : Bytes) (st : St) : M St := do
  let c := (command.reverse.dropWhile fun b => b == 32 || b == 0).reverse
  if c.isEmpty then putEnd env st l 1 else
  if 4096 < c.length ∨ c.contains 0 then bad "shell command" else
  let free := touchesNoFile c
  if !free ∧ hasOpenFile env st then bad "shell command while a file is open" else match st.replies with
  | { ends := false, areas := [some n], machine } :: rest =>
    if n.isEmpty ∨ !n.all isDigit then bad "answer to a command" else
    let st := { st with replies := rest, asked := (bytes "SYSTEM", [c]) :: st.asked }
    let st := match machine with
      | some (fs, clock) => if free then st else { st with fs, clock }
      | none => st
    putEnd env st l (natOf n)
  | _ => bad "no answer to a command"

/-- CBL_RENAME_FILE and the like: as for a shell command, the answer is any one. `ends` tells a number below zero. -/
def systemRoutine (env : Env) (l : Loc) (name a b : Bytes) (st : St) : M St :=
  let free := name == bytes "C$GETPID"
  if !free ∧ hasOpenFile env st then bad "system routine while a file is open" else match st.replies with
  | { ends, areas := [some n], machine } :: rest =>
    if n.isEmpty ∨ !n.all isDigit then bad "answer to a system routine" else
    let st := { st with replies := rest, asked := (name, [a, b]) :: st.asked }
    let st := match machine with
      | some (fs, clock) => if free then st else { st with fs, clock }
      | none => st
    putEnd env st l (if ends then -(natOf n : Int) else natOf n)
  | _ => bad "no answer to a system routine"

/-- The functions of cobolrt.py that act on the state; the `Bool` is their truth value. -/
def effect (env : Env) (f : String) (args : List V) (st : St) : M (St × Bool) :=
  let ok (x : M St) : M (St × Bool) := do .ok (← x, true)
  match f, args with
  | "display", a => do .ok ({ st with out := st.out ++ ByteArray.mk ((← displayAll a) ++ [10]).toArray }, true)
  | "display_no_advancing", a => do .ok ({ st with out := st.out ++ ByteArray.mk (← displayAll a).toArray }, true)
  | "accept", [.loc l] => do
    let (line, rest) := match st.stdin with | [] => ([32], []) | x :: r => (x, r)
    let i ← infoOf env l
    let line := match i.kind with
      | .num _ _ _ u => if u.zoned then line.take i.size else line
      | _ => line
    -- false when the input ends before the end of the line
    let whole := st.stdin.length > 1 || st.stdin.length == 1 && st.clock "UNENDED INPUT" == ""
    .ok (← putText env { st with stdin := rest } l line, whole)
  | "accept_raw", [.loc l] => do        -- IBM: the characters of the record, not converted
    let i ← infoOf env l
    if 80 < i.size then bad "ACCEPT of more than 80 characters" else
    let (line, rest) := match st.stdin with | [] => ([], []) | x :: r => (x, r)
    ok (do .ok ({ st with stdin := rest }.write l.off (← fit (.text line) i.size)))
  | "exchange", .text c :: .num n 0 :: a => exchange env c n.toNat a st
  | "accept_omitted", [] => .ok ({ st with stdin := st.stdin.drop 1 }, true)
  | "call_external", [.text _] => .error (.fatal "program not found")
  | "past_end", [] => .error (.fatal "the program ran past its last statement")
  | "call_unknown", [] => bad "CALL of a program whose name is not in the source"
  | "several_files", [] => bad "error on a statement about several files"
  | "file_error", [.text f] => do
    let f ← fileOf env f
    let code := (getFile st f).code
    if f.status = "" ∧ code.toList.headD '0' ≠ '0' then .error (.fatal ("file status " ++ code)) else .ok (st, true)
  | "reset", names => do ok (resetItems env names st)
  | "initialize", [.loc l] => do ok (initFields env st (← infoOf env l) l.off)
  | "string_into", .loc dst :: ptr :: parts => do
    stringInto env st dst.off (← infoOf env dst).size ptr parts
  | "string_into_part", .loc dst :: .num a 0 :: .num n 0 :: ptr :: parts => do
    let old ← part env.ibm (st.read dst.off (← infoOf env dst).size) a n
    if old.isEmpty then bad "STRING into no character" else
    stringInto env st (dst.off + a.toNat - 1) n.toNat ptr parts
  | "unstring", .text src :: ptr :: tal :: .num n 0 :: r => do
    let p ← optInt env st 1 ptr
    if p < 1 ∨ (src.length : Int) < p then .ok (st, false) else
    let (ds, into) ← delims n.toNat r
    let (st, off, k) ← unstringInto env src ds into st (p.toNat - 1) 0
    let st ← match tal with
      | .loc l => do putInt env st l ((← getInt env st l) + k)
      | _ => .ok st
    .ok (← optPut env st ptr (off + 1), decide (src.length ≤ off))
  | "inspect_tally", .loc l :: r => do
    let s := st.read l.off (← infoOf env l).size
    ok (tally env s r (Array.replicate s.length false) st)
  | "inspect_tally", .text s :: r => ok (tally env s r (Array.replicate s.length false) st)
  | "inspect_replace", .loc l :: r => do
    let s := st.read l.off (← infoOf env l).size
    .ok (st.write l.off (← replace s r (Array.replicate s.length false) s.toArray).toList, true)
  | "inspect_replace_part", .loc l :: .num a 0 :: .num n 0 :: r => do
    let s ← part env.ibm (st.read l.off (← infoOf env l).size) a n
    .ok (st.write (l.off + a.toNat - 1) (← replace s r (Array.replicate s.length false) s.toArray).toList, true)
  | "inspect_convert_part", [.loc l, .num a 0, .num n 0, frm, to, bf, af] => do
    let s ← part env.ibm (st.read l.off (← infoOf env l).size) a n
    let (k, r) ← convert s frm to bf af
    .ok (st.write (l.off + a.toNat - 1 + k) r, true)
  | "sort_table", .loc l :: .num n 0 :: ks => do
    let z := (← infoOf env l).size
    let ks ← sortKeys env l.off ks
    let rs ← ((List.range n.toNat).map fun i => st.read (l.off + i * z) z).foldlM (fun acc x => sortInsert env.ibm ks x acc) []
    .ok (st.write l.off rs.flatten, true)
  | "sleep", [.num _ _, .num _ 0] => .ok (st, true)
  | "run_command", [.loc l, .text c] => ok (runCommand env l c st)
  | "system_routine", [.loc l, .text name, .text a, .text b] => ok (systemRoutine env l name a b st)
  | "draw", [.loc l, seed] => do
    let r ← match seed with
      | .num v s =>
        let n ← seedOf v s
        .ok (randNext (randSeed n))
      | _ => .ok (randNext (if st.rand.isEmpty then randSeed 1 else st.rand))
    ok (putInt env { st with rand := r } l (randValue r))
  | "argument_position", [.num _ 0] =>
    if st.clock "ARGS" = "" then .ok (st, true) else bad "arguments of the command"
  | "inspect_convert", [.loc l, frm, to, bf, af] => do
    let (k, r) ← convert (st.read l.off (← infoOf env l).size) frm to bf af
    .ok (st.write (l.off + k) r, true)
  | "display_error", a => do .ok ({ st with err := st.err ++ ByteArray.mk ((← displayAll a) ++ [10]).toArray }, true)
  | "accept_argument", [.loc _] => if st.clock "ARGS" = "" then .ok (st, false) else bad "arguments of the command"
  | "set_environment", [.text n, .text v] => ok (setEnvironment n v st)
  | "has_environment", [.text n] =>
    .ok (st, st.clock ("HAS ENV " ++ String.ofList ((trimR n).map fun b => Char.ofNat b.toNat)) != "")
  | "unbind", [.text p] =>
    let p := String.ofList (p.map fun b => Char.ofNat b.toNat)
    ok (.ok { st with bases := st.bases.filter (·.1 != p) })
  | "bind", [.text p, .loc l] => do
    let i ← infoOf env l
    let top ← fieldInfo env i.top
    let size := (assoc env.tops i.top).getD 0
    let last ← if env.linkage.contains i.top then
        match assoc st.bases i.top with
        | some (_, e) => .ok e
        | none => bad "LINKAGE item without address"
      else .ok (top.off + size)
    let p := String.ofList (p.map fun b => Char.ofNat b.toNat)
    let need := (assoc env.tops p).getD 0
    if last < l.off + need then bad "LINKAGE item larger than the argument"
    else ok (.ok { st with bases := assocSet st.bases p (l.off, last) })
  | "open_input", [.text f, .num c 0] => do ok (openFile env st (← fileOf env f) .input (c != 0))
  | "open_output", [.text f, .num c 0] => do ok (openFile env st (← fileOf env f) .output (c != 0))
  | "open_extend", [.text f, .num c 0] => do ok (openFile env st (← fileOf env f) .extend (c != 0))
  | "open_io", [.text f, .num c 0] => do ok (openFile env st (← fileOf env f) .io (c != 0))
  | "close", .text f :: r => do ok (closeFile env st (← fileOf env f) (← closeCheck r))
  | "close_lock", .text f :: r => do ok (closeFile env st (← fileOf env f) (← closeCheck r) (locked := true))
  | "close_no_rewind", .text f :: r => do
    let f ← fileOf env f
    if f.org = .indexed ∧ env.ibm then bad "CLOSE WITH NO REWIND of an indexed file" else
    ok (closeFile env st f (← closeCheck r) (if f.org = .indexed then "00" else "07"))
  | "close_unit", .text f :: r => do ok (closeFile env st (← fileOf env f) (← closeCheck r) "07" (stays := true))
  | "read", [.text f] => do readFile env st (← fileOf env f) false '0'
  | "read_at_end", [.text f] => do readFile env st (← fileOf env f) false '1'
  | "read_previous", [.text f, .num h 0] => do readFile env st (← fileOf env f) true (if h = 0 then '0' else '1')
  | "read_key", [.text f, .num k 0, .num h 0] => do
    readKey env st (← fileOf env f) k.toNat (if h = 0 then '0' else '2')
  | "start", [.text f, .text op, .num k 0, .num n 0, .num h 0] => do
    startFile env st (← fileOf env f) (modeOf op) k.toNat n.toNat (if h = 0 then '0' else '2')
  | "write", [.text f, .text r] => do
    let f ← fileOf env f
    writeFile env (if f.org = .line then setNewline st f false else st) f r [] (if f.org = .line then [10] else []) '0'
  | "write_or", [.text f, .text r] => do writeFile env st (← fileOf env f) r [] [] '2'
  | "write_after", [.text f, .text r, n] => do
    let f ← fileOf env f
    writeFile env (setNewline st f true) f r (← feed n) [] '0'
  | "write_before", [.text f, .text r, n] => do
    let f ← fileOf env f
    writeFile env (setNewline st f false) f r [] (← feed n) '0'
  | "rewrite", [.text f, .text r, .num h 0] => do
    rewriteFile env st (← fileOf env f) r (if h = 0 then '0' else '2')
  | "delete", [.text f, .num h 0] => do deleteFile env st (← fileOf env f) (if h = 0 then '0' else '2')
  | "sort_begin", [.text f] => do .ok (setFile st (← fileOf env f) { sort := 1 }, true)
  | "release", [.text f, .text r] => do ok (releaseRec env st (← fileOf env f) r)
  | "sort_file", .text f :: ks => do
    let f ← fileOf env f
    let ks ← sortKeys env (← fieldInfo env f.record).off ks
    let s := getFile st f
    let rs ← s.recs.foldlM (fun l x => sortInsert env.ibm ks x l) []
    .ok (setFile st f { s with recs := rs, sort := 2 }, true)
  | "sort_ordered", .text f :: ks => do
    let f ← fileOf env f
    let ks ← sortKeys env (← fieldInfo env f.record).off ks
    let s := getFile st f
    let rs ← s.recs.foldlM (fun l x => sortInsert env.ibm ks x l) []
    if rs ≠ s.recs then bad "MERGE of a file whose records are not in order" else .ok (setFile st f { s with recs := rs, sort := 2 }, true)
  | "sort_end", [.text f] => do
    let f ← fileOf env f
    .ok (setFile st f { getFile st f with recs := [], sort := 0 }, true)
  | "return_", [.text f] => do returnRec env st (← fileOf env f)
  | "sort_using", .text f :: gs => do ok (sortUsing env (← fileOf env f) gs st)
  | "sort_giving", .text f :: gs => do ok (sortGiving env (← fileOf env f) [] gs st)
  | _, _ => bad "arguments"

/-- How a statement ends. -/
inductive Flow where
  | normal (st : St)
  | brk (st : St)
  | cont (st : St)
  | ret (st : St)
  | goto (para : Nat) (st : St)
  | stop (st : St)
  /-- GOBACK: back to the CALL. -/
  | back (st : St)

/-- What the outside world sees at the end: the screen, the files, and the storage. -/
def finish (env : Env) : Flow → M St
  | .normal st | .stop st | .back st =>
    if env.ibm ∧ env.files.any (fun f => (getFile st f).sort ≠ 0) then bad "end of the run inside a SORT" else .ok <| env.files.foldl (fun st f =>
      if (getFile st f).mode = .closed ∨ (getFile st f).mode = .locked then st else finishFile st f) st
  | _ => bad "jump out of the program"

/-- Everything a run depends on, besides the program. -/
structure Input where
  stdin : List Bytes := []
  fs : List (String × ByteArray) := []
  clock : String → String := fun _ => ""
  replies : List Reply := []

def start (d : Data) (i : Input) : M (Env × St) := do
  let env := mkEnv d
  let st ← initMem env
  .ok (env, { st with stdin := i.stdin, fs := i.fs, clock := i.clock, replies := i.replies })

/-- The exit code of the process. -/
def exitCode (env : Env) (st : St) : Int := match load env st .value "return_code" [] with
  | .ok (.num v 0) => v % 256
  | _ => 0

end Core
