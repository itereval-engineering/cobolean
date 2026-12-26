/- Runs the cases written by checks/semantics_vs_python.py with lean/Library/Semantics.lean, one answer per line. -/
import Library.Semantics
open Library

def hexd (n : Nat) : Char := "0123456789abcdef".toList.getD n '0'
def unhexd (c : Char) : Nat := if c.isDigit then c.toNat - 48 else c.toNat - 87
def unhex : List Char → Octets
  | a :: b :: r => UInt8.ofNat (unhexd a * 16 + unhexd b) :: unhex r
  | _ => []

/-- How each type is written in the file. -/
class Shown (α : Type) where
  shown : α → String
export Shown (shown)

instance : Shown Int := ⟨toString⟩
instance : Shown Bool := ⟨fun b => if b then "1" else "0"⟩
instance : Shown Octets := ⟨fun b => "x" ++ String.ofList (b.flatMap fun c => [hexd (c.toNat / 16), hexd (c.toNat % 16)])⟩
instance : Shown Text := ⟨fun t => shown (t.map fun c => UInt8.ofNat c.toNat)⟩
instance : Shown Value := ⟨fun
  | .int n => s!"i{n}"
  | .decimal g c s => s!"d{if g then 1 else 0}:{c}:{s}"
  | .other => "other"⟩
instance {α β : Type} [Shown α] [Shown β] : Shown (α × β) := ⟨fun (a, b) => shown a ++ "," ++ shown b⟩

def octets (s : String) : Octets := unhex (s.toList.drop 1)
def text (s : String) : Text := (octets s).map fun c => Char.ofNat c.toNat
def value (s : String) : Value := match s.toList with
  | 'i' :: _ => .int (s.drop 1).toString.toInt!
  | 'd' :: _ => match (s.drop 1).toString.splitOn ":" with
    | [g, c, k] => .decimal (g == "1") c.toNat! k.toInt!
    | _ => .other
  | _ => .other
def bound (s : String) : Option Int := if s == "-" then none else some s.toInt!

def out {α : Type} [Shown α] : R α → String
  | .ok a => shown a
  | .error _ => "none"
def plain {α : Type} [Shown α] (a : α) : String := shown a

def onNumbers : List String → Option String
  | ["floordiv", a, b] => out (floordiv a.toInt! b.toInt!)
  | ["mod", a, b] => out (mod a.toInt! b.toInt!)
  | ["divmod", a, b] => out (divmod a.toInt! b.toInt!)
  | ["pow", a, b] => out (pow a.toInt! b.toInt!)
  | ["abs", a] => plain (absolute a.toInt!)
  | ["bit_length", a] => plain (bitLength a.toInt!)
  | ["dec", n, s] => plain (num (dec n.toInt! s.toInt!))
  | ["str", n] => plain (str n.toInt!)
  | ["to_bytes", n, k, o, g] => out (toBytes n.toInt! k.toInt! o (g == "1"))
  | ["one_byte", n] => out (oneByte n.toInt!)
  | _ => none

def onBytes : List String → Option String
  | ["item", b, i] => out (byteAt (octets b) i.toInt!)
  | ["slice", b, i, j] => plain (slice (octets b) (bound i) (bound j))
  | ["set_byte", b, i, v] => out (setByte (octets b) i.toInt! v.toInt!)
  | ["pop", b, i] => out (popByte (octets b) i.toInt!)
  | ["byte_in", b, v] => out (byteIn v.toInt! (octets b))
  | ["index", b, v] => out (placeOf (octets b) v.toInt!)
  | ["translate", b, t] => out (translate (octets b) (octets t))
  | ["from_bytes", b, o, g] => out (fromBytes (octets b) o (g == "1"))
  | ["bytes_isdigit", b] => plain (byteDigits (octets b))
  | ["decode", b] => out (decode (octets b))
  | ["bytes_int", b] => out (bytesInt (octets b))
  | ["hex", b] => plain (hex (octets b))
  | ["set_memory", m, i, j, b] => some <| match setMemory i.toInt! j.toInt! (octets b) ⟨octets m, ([], .other)⟩ with
    | (.ok _, x) => shown x.mem
    | _ => "none"
  | _ => none

def onTexts : List String → Option String
  | ["text_item", t, i] => out (textAt (text t) i.toInt!)
  | ["text_slice", t, i, j] => plain (slice (text t) (bound i) (bound j))
  | ["char_in", c, t] => out (charIn (text c) (text t))
  | ["text_isdigit", t] => plain (textDigits (text t))
  | ["text_int", t] => out (textInt (text t))
  | ["encode", t] => out (encode (text t))
  | ["rjust", t, w, c] => plain (rjust (text t) w.toInt! ((text c).headD ' '))
  | ["zfill", t, w] => out (zfill (text t) w.toInt!)
  | ["lstrip", t, c] => plain (lstrip (text t) ((text c).headD ' '))
  | ["fromhex", t] => out (fromHex (text t))
  | ["decimal_text", t] => out (decimalText (text t))
  | _ => none

def onValues : List String → Option String
  | ["is_int", v] => plain (isInt (value v))
  | ["is_decimal", v] => plain (isDecimal (value v))
  | ["num", v] => out (parts (value v))
  | ["bool", v] => plain (truthy (value v))
  | ["decimal", v] => out (decimal (value v))
  | ["scaleb", v, e] => out (scaleb (value v) e.toInt!)
  | ["quantize", v, u, how] => out (quantize (value v) (value u) how)
  | ["format_f", v] => out (fixed (value v))
  | ["str_value", v] => out (strValue (value v))
  | _ => none

def main (args : List String) : IO UInt32 := do
  let [given, answers] := args | return 2
  let lines := (← IO.FS.readFile given).splitOn "\n" |>.filter (· ≠ "")
  let h ← IO.FS.Handle.mk answers .write
  for line in lines do
    let f := line.splitOn "\t"
    match onNumbers f <|> onBytes f <|> onTexts f <|> onValues f with
    | some s => h.putStrLn s
    | none => IO.eprintln s!"unknown case: {line}"; return 1
  return 0
