import Cobol.Base

/-!
Text functions of the COBOL runtime: edited fields, text to number, NUMVAL.

Written from the COBOL manuals and from measurements of the GnuCOBOL 3.1.2 binary, without
reading GnuCOBOL's sources nor the functions this file replaces. See SOURCES.md.
"measured" marks what the manuals do not say and the compiled programs show.
-/

namespace Core.Text

/-! ### Edited fields -/

def isDigitCell (c : Char) : Bool := "9Z*+-$".contains c
def isSign (c : Char) : Bool := c == '+' || c == '-'
def isFixable (c : Char) : Bool := isSign c || c == '$'

/-- The symbol that floats, if one does. -/
def floating (cells : List Char) : Option Char :=
  ['$', '+', '-'].find? (fun c => cells.count c > 1)

/-- A fixed sign or currency symbol in the last position. -/
def closes (cells : List Char) : Bool :=
  match cells.getLast? with
  | some c => cells.length > 1 && isFixable c && cells.count c == 1
  | none => false

/-- Index of the decimal point, written or assumed. -/
def pointAt (pic : List Char) : Option Nat := pic.findIdx? (fun c => c == '.' || c == 'V')

/-- Decimals that ROUNDED keeps. Measured: a floating currency symbol counts for none. -/
def editScale (pic : String) : Nat :=
  let p := pic.toList
  let body := if closes p then p.dropLast else p
  match pointAt body with
  | some i => (body.drop i).countP (fun c => isDigitCell c && c != '$')
  | none => 0

/-- What the PICTURE alone says. -/
structure Shape where
  cells : List Char
  /-- first position after the integer part -/
  point : Nat
  /-- the floating symbol -/
  float : Option Char
  /-- measured: a sign that closes a purely floating currency string holds a digit -/
  odd : Bool

def shape (pic : String) : Shape :=
  let p := pic.toList
  let cells := p.filter (· != 'V')
  let float := floating cells
  let closing := closes cells
  let odd := closing && float == some '$' && !cells.any (fun c => "9Z*".contains c)
  let stop := if closing && !odd then cells.length - 1 else cells.length
  { cells, float, odd, point := min ((pointAt p).getD stop) cells.length }

/-- The digit under each position, the units last; 0 under an insertion character. -/
def spread : List Char → Nat → List Nat × Nat
  | [], v => ([], v)
  | c :: cs, v =>
    let (ds, rest) := spread cs v
    if isDigitCell c then (rest % 10 :: ds, rest / 10) else (0 :: ds, rest)

def under (sh : Shape) (n : Int) (s : Nat) : List Nat :=
  let decimals := (sh.cells.drop sh.point).countP isDigitCell
  (spread sh.cells (n.natAbs * 10 ^ decimals / 10 ^ s)).1

/-- What an editing symbol prints. -/
def printed (negative : Bool) (c : Char) : Char :=
  if c == '$' then '$'
  else if c == '+' then (if negative then '-' else '+')
  else if negative then c else ' '

/-- First position that prints: a nonzero digit, a `9`, or the decimal point. -/
def firmAt (sh : Shape) (ds : List Nat) : Nat :=
  min (((sh.cells.zip ds).findIdx? (fun (c, d) => c == '9' || d != 0)).getD sh.cells.length)
    sh.point

/-- An insertion character `B` or `,`. -/
def inserted (sh : Shape) (ds : List Nat) (firm i : Nat) (c : Char) : Char :=
  if i < firm then
    if sh.cells.contains '*' && i > (sh.cells.findIdx? ("Z*9".contains ·)).getD i then '*' else ' '
  else if i ≥ sh.point && (ds.take i).all (· == 0) && !(sh.cells.take i).contains '9' then '0'
  else if c == 'B' then ' ' else ','

def digitChar (d : Nat) : Char := Char.ofNat (48 + d % 10)

/-- One position, before the floating symbol is dropped in. -/
def cell (sh : Shape) (ds : List Nat) (firm : Nat) (negative : Bool) (i : Nat) (c : Char) : Char :=
  let quiet := decide (i < firm)
  let d := digitChar (ds.getD i 0)
  if "CRD".contains c || (c == 'B' && 0 < i && sh.cells.getD (i - 1) ' ' == 'D') then
    printed negative c
  else if "0/.".contains c then c
  else if c == 'B' || c == ',' then inserted sh ds firm i c
  else if "9Z*".contains c then
    if !quiet then d else if c == '*' then '*' else ' '
  else if i == 0 || (i + 1 == sh.cells.length && some c != sh.float && !sh.odd) then
    printed negative c
  else if some c == sh.float || sh.odd then
    if quiet then ' ' else d
  else if quiet then printed negative c
  else Char.ofNat 0    -- measured: a digit falls on the currency sign

/-- From `i` leftwards, the first position that is not `0` or `/`. -/
def leftOf (cells : List Char) : Nat → Nat
  | 0 => 0
  | i + 1 => if "0/".contains (cells.getD (i + 1) ' ') then leftOf cells i else i + 1

/-- Drop the floating symbol `f` next to the first printed position. -/
def dropFloat (sh : Shape) (f : Char) (firm : Nat) (negative : Bool) (out : List Char) :
    List Char :=
  let start := sh.cells.findIdx (· == f)
  let head := sh.cells.headD ' '
  let out := if start == 0 && firm > 1 then out.set 0 ' ' else out
  let spot := leftOf sh.cells (firm - 1)
  -- measured: the last symbol of the first group is printed in the odd shape
  let last := start + ((sh.cells.drop start).takeWhile (· == f)).length - 1
  let out := if sh.odd then out.set last '$' else out
  let spot := if sh.odd && spot == last then spot - 1 else spot
  let out :=
    if spot ≥ start then out.set spot (printed negative f)
    -- measured: the fixed symbol is repeated there
    else if spot > 0 && out.getD spot '.' == ' ' && isFixable head then
      out.set spot (printed negative head)
    else out
  -- measured: a sign before a printed currency symbol is printed as written
  if f == '$' && isSign head && spot > 0 then out.set 0 head else out

/-- PICTUREs whose printed form was not established. -/
def unknownShape (pic : String) (sh : Shape) : Option String :=
  let back := sh.cells.reverse.dropWhile ("+-CRDB".contains ·)
  if back.length > 1 && back.length < sh.cells.length && back.head? == some '$'
      && sh.cells.count '$' == 1 && back.tail.any (fun c => !isSign c) then
    some "PICTURE with a currency symbol before a closing sign"
  else match sh.float, pointAt pic.toList with
    | some f, some p =>
      if sh.cells.findIdx (· == f) ≥ p then some "PICTURE floating after the decimal point only"
      else none
    | _, _ => none

def toBytes (cs : List Char) : Bytes := cs.map (fun c => UInt8.ofNat c.toNat)

def edit (pic : String) (bwz : Bool) (n : Int) (s : Nat) : M Bytes :=
  let sh := shape pic
  match unknownShape pic sh with
  | some why => bad why
  | none =>
    let ds := under sh n s
    let star := sh.cells.contains '*'
    if ds.all (· == 0) && (bwz || !sh.cells.contains '9') then
      .ok (toBytes (sh.cells.map (fun c => if !star then ' ' else if c == '.' then '.' else '*')))
    else
      let negative := decide (n < 0) && ds.any (· != 0)
      let firm := firmAt sh ds
      let out := sh.cells.mapIdx (cell sh ds firm negative)
      let head := sh.cells.headD ' '
      .ok (toBytes (match sh.float with
        | some f => dropFloat sh f firm negative out
        | none => if isSign head && sh.cells.dropLast.contains '$' then out.set 0 head else out))

/-! ### Value given to an edited field by an arithmetic statement -/

def signed (negative : Bool) (n : Nat) : Int := if negative then -(n : Int) else n

/-- Truncated to `decimals`, then without the digits on the left the field cannot hold. -/
def asPicture (n : Int) (s digits decimals : Nat) : V :=
  .num (signed (n < 0) (n.natAbs * 10 ^ decimals / 10 ^ s % 10 ^ digits)) decimals

def asPictureRounded (n : Int) (s digits decimals : Nat) : V :=
  .num (signed (n < 0)
    ((2 * n.natAbs * 10 ^ decimals + 10 ^ s) / (2 * 10 ^ s) % 10 ^ digits)) decimals

/-! ### MOVE from text to a numeric field -/

def isDigit (b : UInt8) : Bool := 48 ≤ b && b ≤ 57
def isSpace (b : UInt8) : Bool := b == 32 || (9 ≤ b && b ≤ 13)
def dot : UInt8 := 46
def comma : UInt8 := 44
def plus : UInt8 := 43
def minus : UInt8 := 45
def dollar : UInt8 := 36
def digit (b : UInt8) : Nat := b.toNat - 48

def readNat (s : Bytes) : Nat :=
  s.foldl (fun v b => if isDigit b then v * 10 + digit b else v) 0

def splitSign (s : Bytes) : Bool × Bytes :=
  match s.dropWhile isSpace with
  | b :: rest => if b == minus then (true, rest) else if b == plus then (false, rest) else (false, b :: rest)
  | [] => (false, [])

/-- Digits, spaces, commas and one point at most. -/
def isPlain (text : Bytes) : Bool :=
  text.count dot ≤ 1 && text.all (fun b => isDigit b || isSpace b || b == comma || b == dot)

/-- Fill the positions of a field, `skip` digits being too many on the left and `room` positions
being free. Filling ends with the last position; measured: a foreign character met on the way
gives zero (`none`), one met before the first position or after the last is not seen. -/
def fill : Bytes → (skip room : Nat) → (pointed : Bool) → (value : Nat) → Option Nat
  | _, _, 0, _, value => some value
  | [], _, room + 1, _, value => some (value * 10 ^ (room + 1))
  | b :: rest, skip, room + 1, pointed, value =>
    if isDigit b then
      match skip with
      | k + 1 => fill rest k (room + 1) pointed value
      | 0 => fill rest 0 room pointed (value * 10 + digit b)
    else if b == dot && !pointed then fill rest skip (room + 1) true value
    else if isSpace b || b == comma || skip > 0 then fill rest skip (room + 1) pointed value
    else none

/-- `ip + sc = 38` is how the caller announces a binary or packed field; any other sum is a
display field. In IBM mode the text must be made of digits. -/
def textToNum (s : Bytes) (ip sc : Nat) (ibm : Bool) : M V :=
  let (negative, text) := splitSign s
  let whole := text.takeWhile (· != dot)
  let count := whole.countP isDigit
  -- the digits before the point are aligned on the units
  let value := (fill text (count - ip) (min count ip + sc) false 0).getD 0
  if ibm && (s.isEmpty || !s.all isDigit) then bad "text that is not made of digits"
  else if negative && value == 0 then bad "negative zero"
  else if ip + sc != 38 || ibm then .ok (.num (signed negative value) sc)
  else if isPlain text then
    if readNat whole * 10 ^ sc ≥ 2 ^ 63 then
      bad "more digits than a binary field reads exactly"
    else .ok (.num (signed negative value) sc)
  else if value != 0 then bad "text that a binary field may read as zero"
  else .ok (.num 0 sc)

/-- Is `s` a minus sign with a value of zero, for a field of `ip` + `sc` positions? Then: is it made of digits otherwise? -/
def minusText (s : Bytes) (ip sc : Nat) : Option Bool :=
  let (negative, text) := splitSign s
  let count := (text.takeWhile (· != dot)).countP isDigit
  if negative && (fill text (count - ip) (min count ip + sc) false 0).getD 0 == 0 then some (isPlain text) else none

/-- The number that a text gives to an edited field: 0 if anything but its sign is not made of digits. -/
def numberToEdit (s : Bytes) : M V :=
  let (negative, text) := splitSign s
  if text.countP isDigit > 38 then bad "more than 38 digits into an edited field"
  else if isPlain text then .ok (.num (signed negative (readNat text)) ((text.dropWhile (· != dot)).countP isDigit))
  else .ok (.num 0 0)

/-! ### MOVE from an edited field to a numeric field -/

def unedit (s : Bytes) : M V :=
  let value := readNat s
  let decimals := ((s.dropWhile (· != dot)).countP isDigit)
  let negative := s.contains minus || s.contains 67    -- measured: DB does not count
  if value != 0 && s.contains dot && decimals == 0 then
    bad "point without decimals: the PICTURE would be needed"
  else if negative && value == 0 then bad "negative zero"
  else .ok (.num (signed negative value) decimals)

/-! ### NUMVAL, NUMVAL-C and their tests -/

/-- What was read of a NUMVAL argument. -/
structure Reader where
  value : Nat := 0
  decimals : Nat := 0
  count : Nat := 0
  started : Bool := false
  gap : Bool := false
  pointed : Bool := false
  signed : Bool := false
  negative : Bool := false
  closed : Bool := false

/-- Read one character; `none` when it cannot stand there. -/
def Reader.take (r : Reader) (money : Bool) (b : UInt8) : Option Reader :=
  if b == 32 then some { r with gap := r.started }
  else if isDigit b && !r.gap && r.count < 38 then
    let r := { r with count := r.count + 1, started := true }
    some (if r.closed then r else
      { r with value := r.value * 10 + digit b, decimals := r.decimals + r.pointed.toNat })
  else if b == dot && !r.gap && !r.pointed then some { r with pointed := true, started := true }
  else if (b == plus || b == minus) && !r.signed then
    some { r with signed := true, negative := b == minus }
  else if money && b == dollar && !r.started then some r
  else if money && b == comma && r.count > 0 && !r.gap && !r.pointed then some r
  else none

/-- Second letter of `CR` and `DB`. -/
def mate (b : UInt8) : Option UInt8 :=
  if b == 67 then some 82 else if b == 68 then some 66 else none

/-- Read from position `i`: the position of the first fault, or what was read. -/
def Reader.run (r : Reader) (money : Bool) : Bytes → Nat → Except Nat Reader
  | [], i => if r.count > 0 then .ok r else .error i
  | [b], i =>
    if (mate b).isSome && r.started && !r.signed then .error (i + 1)
    else match r.take money b with
      | none => .error i
      | some r => if r.count > 0 then .ok r else .error (if b == dollar then i else i + 1)
  | b :: c :: rest, i =>
    if (mate b).isSome && r.started && !r.signed then
      if mate b == some c then
        -- measured: at the very end of the text CR and DB leave the number positive, and the
        -- digits that follow them are checked but not read
        let r := { r with signed := true, negative := !rest.isEmpty, closed := true }
        r.run money rest (i + 2)
      else .error (i + 1)
    else match r.take money b with
      | none => .error i
      | some r => r.run money (c :: rest) (i + 1)

/-- Measured: the zeros that end the decimals are dropped. -/
def trim : Nat → Nat → Nat × Nat
  | n, 0 => (n, 0)
  | n, s + 1 => if n % 10 == 0 then trim (n / 10) s else (n, s + 1)

def Reader.result (r : Reader) : V :=
  let (n, s) := trim r.value r.decimals
  .num (Text.signed r.negative n) s

def read (money : Bool) (s : Bytes) : Except Nat Reader := ({} : Reader).run money s 1

/-! IBM mode: the two formats of the manuals, `[sign] [$] number` and
`[$] number [sign, CR or DB]`, with spaces between the parts and commas between digits only. -/

inductive Phase where
  | start | signed | money | whole | comma | decimals | gap | closed
  deriving BEq, DecidableEq

/-- What stands at a place of the text. -/
inductive Sort' where
  | space | digit (d : Nat) | point | plus | minus | credit | dollar | comma | other

/-- `CR` and `DB` are read at their first letter. -/
def sortOf (b : UInt8) (next : Option UInt8) : Sort' :=
  if b == 32 then .space
  else if isDigit b then .digit (digit b)
  else if b == dot then .point
  else if b == plus then .plus
  else if b == minus then .minus
  else if b == dollar then .dollar
  else if b == comma then .comma
  else if (mate b).isSome && mate b == next then .credit
  else .other

/-- The phase after `c`; `none` when `c` cannot stand there. -/
def Phase.next (p : Phase) (c : Sort') (r : Reader) (money : Bool) : Option Phase :=
  let read := r.count > 0 && (p == .whole || p == .decimals || p == .gap)
  let close := if read && !r.signed then some Phase.closed else none
  match c with
  | .space => match p with
    | .start | .signed | .money | .closed => some p
    | _ => if read then some .gap else none
  | .digit _ => match p with
    | .decimals => some .decimals
    | .gap | .closed => none
    | _ => some .whole
  | .point => match p with
    | .start | .signed | .money | .whole => some .decimals
    | _ => none
  | .plus | .minus => if p == .start then some .signed else close
  | .credit => close
  | .dollar => if money && (p == .start || p == .signed) then some .money else none
  | .comma => if money && p == .whole then some .comma else none
  | .other => none

def Reader.note (r : Reader) (p : Phase) : Sort' → Reader
  | .digit d => { r with
      count := r.count + 1, value := r.value * 10 + d
      decimals := r.decimals + (p == .decimals).toNat }
  | .plus => { r with signed := true }
  | .minus | .credit => { r with signed := true, negative := true }
  | _ => r

/-- `skip` is set on the second letter of `CR` or `DB`. -/
def Reader.runIbm (r : Reader) (money : Bool) (p : Phase) (skip : Bool) :
    Bytes → Nat → Except Nat Reader
  | [], i => if r.count > 0 && p != .comma then .ok r else .error i
  | b :: rest, i =>
    if skip then r.runIbm money p false rest (i + 1)
    else
      let c := sortOf b rest.head?
      match p.next c r money with
      | none => .error i
      | some q => (r.note q c).runIbm money q (match c with | .credit => true | _ => false) rest (i + 1)

/-- `CR` or `DB` written with a lower case letter, and nowhere in capitals. -/
def lowerCredit (s : Bytes) : Bool :=
  let up := fun (b : UInt8) => if 97 ≤ b && b ≤ 122 then b - 32 else b
  let has := fun (t : Bytes) (x y : UInt8) => (t.zip t.tail).any (fun (a, b) => a == x && b == y)
  let only := fun x y => has (s.map up) x y && !has s x y
  only 67 82 || only 68 66

/-- As `read`, by the IBM formats; `Except Nat Reader` tells the fault from what was read. -/
def readIbm (money : Bool) (s : Bytes) : M (Except Nat Reader) :=
  match ({} : Reader).runIbm money .start false s 1 with
  | .error i =>
    if i ≤ s.length && lowerCredit s then
      bad "CR or DB in lower case: the IBM rule was not established"
    else if (s.countP isDigit) > 18 && i > s.length then bad "more digits than ARITH(COMPAT) allows"
    else .ok (.error i)
  | .ok r => if r.count > 18 then bad "more digits than ARITH(COMPAT) allows" else .ok (.ok r)

def ibmNumber (money : Bool) (s : Bytes) : M V := do
  match ← readIbm money s with
  | .error _ => bad "NUMVAL of a text that is not a number"
  | .ok r =>
    if r.count > 15 then bad "more digits than ARITH(COMPAT) converts exactly" else .ok r.result

/-- Outside IBM mode. -/
def testNumval (s : Bytes) : Nat :=
  match read false s with
  | .ok _ => 0
  | .error i => i

/-- In IBM mode. APAR PH12484: a text without any digit is reported after its end. -/
def testNumvalIbm (s : Bytes) : M Nat := do
  match ← readIbm false s with
  | .ok _ => .ok 0
  | .error i => .ok (if s.any isDigit then i else s.length + 1)

def numval (s : Bytes) (ibm : Bool) : M V :=
  if ibm then ibmNumber false s
  else match read false s with
    | .ok r => .ok r.result
    | .error _ => bad "NUMVAL of a text that is not a number"

/-- Measured: outside IBM mode an amount left blank is zero. -/
def numvalC (s : Bytes) (ibm : Bool) : M V :=
  if ibm then ibmNumber true s
  else match read true s with
    | .ok r => .ok r.result
    | .error _ =>
      if s.all (fun b => b == 32 || b == dollar) then .ok (.num 0 0)
      else bad "NUMVAL-C of a text that is not an amount"

def numvalCError (s : Bytes) (ibm : Bool) : M V := do
  match ← (if ibm then readIbm true s else .ok (read true s)) with
  | .ok _ => .ok (.num 0 0)
  | .error _ => .ok (.num 1 0)

/-! ### Properties -/

/-- An edited field always has the length its PICTURE gives. -/
theorem edit_length {pic : String} {bwz : Bool} {n : Int} {s : Nat} {b : Bytes}
    (h : edit pic bwz n s = .ok b) : b.length = (pic.toList.filter (· != 'V')).length := by
  unfold edit at h
  dsimp only at h
  split at h
  · cases h
  · split at h
    · cases h; simp [toBytes, shape]
    · cases h
      split
      · unfold dropFloat; dsimp only
        repeat' split
        all_goals simp [toBytes, shape]
      · split <;> simp [toBytes, shape]

theorem trim_value (n s : Nat) : (trim n s).1 * 10 ^ s = n * 10 ^ (trim n s).2 := by
  induction s generalizing n with
  | zero => simp [trim]
  | succ k ih =>
    unfold trim
    split
    · rename_i h
      have h10 : n % 10 = 0 := by simpa using h
      have hn : n / 10 * 10 = n := by omega
      have := ih (n / 10)
      calc (trim (n / 10) k).1 * 10 ^ (k + 1)
          = ((trim (n / 10) k).1 * 10 ^ k) * 10 := by rw [Nat.pow_succ, Nat.mul_assoc]
        _ = (n / 10 * 10 ^ (trim (n / 10) k).2) * 10 := by rw [this]
        _ = (n / 10 * 10) * 10 ^ (trim (n / 10) k).2 := by
            rw [Nat.mul_assoc, Nat.mul_comm (10 ^ _) 10, ← Nat.mul_assoc]
        _ = n * 10 ^ (trim (n / 10) k).2 := by rw [hn]
    · rfl

/-! ### INSPECT ... TRAILING -/

/-- `pattern` stands in `s` just before position `stop`, as far as `s` goes to the left. -/
def endsAt (s pattern : Bytes) (stop : Nat) : Bool :=
  ((s.take stop).reverse.zip pattern.reverse).all (fun (a, b) => a == b)

/-- Occurrences that end at `stop` and before, back to `start`: those kept, and the place where
the search ended. An occurrence on a taken position is passed over, one character at a time. -/
def walk (s : Bytes) (taken : List Bool) (pattern : Bytes) (start : Nat) :
    (fuel stop : Nat) → List Nat × Nat
  | 0, stop => ([], stop)
  | fuel + 1, stop =>
    let size := pattern.length
    if start + size ≤ stop && endsAt s pattern stop then
      if ((taken.drop (stop - size)).take size).any id then
        walk s taken pattern start fuel (stop - 1)
      else
        let (kept, last) := walk s taken pattern start fuel (stop - size)
        ((stop - size) :: kept, last)
    else ([], stop)

def mark (size : Nat) (taken : List Bool) (at' : Nat) : List Bool :=
  taken.mapIdx (fun i t => t || (at' ≤ i && i < at' + size))

/-- Where `pattern`, not empty, stands repeated at the end of `s` between `start` and `stop`,
and the positions taken afterwards. `taken` marks what an earlier clause took.

Measured: when the repeated pattern reaches the beginning of the area, the compiled program
compares once more, before the area, unless exactly one character is missing there. What it
finds depends on the neighbouring memory, so a comparison that could succeed stops here. -/
def trailing (s : Bytes) (taken : List Bool) (pattern : Bytes) (start stop : Nat) :
    M (List Nat × List Bool) :=
  let size := pattern.length
  if stop < start + size then .ok ([], taken)
  else
    let (kept, last) := walk s taken pattern start (stop + 1) stop
    if last + 1 < start + size && endsAt s pattern last then
      bad "INSPECT TRAILING whose pattern fills the area"
    else .ok (kept, kept.foldl (mark size) taken)

/-- Every occurrence kept lies inside the area. -/
theorem walk_inside (s : Bytes) (taken : List Bool) (pattern : Bytes) (start fuel stop : Nat) :
    ∀ i ∈ (walk s taken pattern start fuel stop).1, start ≤ i ∧ i + pattern.length ≤ stop := by
  induction fuel generalizing stop with
  | zero => simp [walk]
  | succ fuel ih =>
    intro i hi
    simp only [walk] at hi
    split at hi
    · rename_i h
      have h1 : start + pattern.length ≤ stop := by simp at h; exact h.1
      split at hi
      · have := ih (stop - 1) i hi; omega
      · rcases List.mem_cons.mp hi with rfl | hi
        · omega
        · have := ih (stop - pattern.length) i hi; omega
    · simp at hi

end Core.Text

