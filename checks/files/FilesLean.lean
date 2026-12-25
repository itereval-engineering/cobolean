/- Replays the scripts of fuzz_files.py on the Lean model: script, results. -/
import Cobol.Runtime
open Core

def hexByte (c d : Char) : UInt8 :=
  let h (c : Char) := if c.isDigit then c.toNat - 48 else c.toNat - 87
  UInt8.ofNat (h c * 16 + h d)
def unhexL : List Char → Bytes
  | c :: d :: r => hexByte c d :: unhexL r
  | _ => []
def unhex (s : String) : Bytes := if s = "." then [] else unhexL s.toList
def latin (s : String) : String := String.ofList ((unhex s).map fun c => Char.ofNat c.toNat)
def digit (n : Nat) : Char := Char.ofNat (if n < 10 then 48 + n else 87 + n)
def hex (b : ByteArray) : String := b.foldl (fun s c => (s.push (digit (c.toNat / 16))).push (digit (c.toNat % 16))) ""
def field (s : String) (i : Nat) : String := ((s.splitOn ":")[i]?).getD ""

structure C where
  ibm : Bool := false
  items : List Item := []
  files : List FileDecl := []
  fs : List (String × ByteArray) := []
  dirs : List String := []
  paths : List String := []
  run : Option (Env × St) := none
  stopped : Bool := false

def kind (ibm : Bool) (k : String) (n : Nat) : Kind := match k with
  | "T" => .text n false
  | "D" => .num n 0 false (if ibm then .zdisp else .disp)
  | "S" => .num n 0 true (if ibm then .zdisp else .disp)
  | "B" => .num n 0 true (if ibm then .zcomp else .comp)
  | _ => .num n 0 true (if ibm then .zcomp3 else .comp3)

def leaf (n : String) (k : Kind) (v : Lit := .none) : Item := .mk n k 0 "" v []

def arg (env : Env) (st : St) (a : String) : V :=
  if a.startsWith "s:" then .text (bytes (field a 1))
  else if a.startsWith "n:" then .num ((field a 1).toNat!) 0
  else
    let i := (env.info[field a 1]?).getD default
    if a.startsWith "loc:" then .loc ⟨field a 1, i.off⟩
    else .text ((st.read i.off i.size).take (field a 2).toNat!)

def state (verbose : Bool) (env : Env) (st : St) : String :=
  let h := st.mem.foldl (fun h b => (h * 31 + b.toNat) % 4294967296) 7
  String.join ((env.files.filter (·.assign ≠ "SORTWK")).map fun f => " " ++ (getFile st f).code) ++ s!" {h}" ++ (if verbose then " " ++ hex st.mem else "")

def lineBytes (b : ByteArray) : List Bytes := (String.fromUTF8! b |>.splitOn "\n").filter (· ≠ "") |>.map bytes

def main (a : List String) : IO Unit := do
  let verbose := a.length > 3
  let out ← IO.FS.Handle.mk a[1]! .write
  let stdin := lineBytes (← IO.FS.readBinFile a[2]!)  -- each case reads it from its start
  let mut c : C := {}
  let mut screen := ByteArray.empty
  for l in ← IO.FS.lines a[0]! do
    let w := l.splitOn " "
    let g (i : Nat) := (w[i]?).getD ""
    match g 0 with
    | "CASE" => out.putStrLn l; c := { ibm := g 2 = "1" }; screen := screen ++ s!"{Char.ofNat 1}CASE {g 1}\n".toUTF8
    | "DIR" => c := { c with dirs := ["DIR " ++ g 1, "DIR " ++ ((g 1).splitOn "/").headD ""] }
    | "R" =>
      let cs := (w.drop 2).zipIdx.map fun (x, i) => leaf s!"{g 1}_{i}" (kind c.ibm (field x 0) (field x 1).toNat!)
      c := { c with items := c.items ++ [.mk (g 1) .group 0 "" .none cs] }
    | "X" => c := { c with items := c.items ++ [leaf ("st" ++ g 1) (.text 2 false) (.str "  "),
        leaf ("dp" ++ g 1) (kind c.ibm "D" 4) (.num 0 0), leaf ("nm" ++ g 1) (.text 30 false) (.str " ")] }
    | "T" => c := { c with items := c.items ++ [.mk "tab" .group 0 "" .none [.mk "el" .group 6 "" .none
        [leaf "ea" (.text 2 false), leaf "eb" (kind c.ibm "S" 2), leaf "ec" (kind c.ibm "P" 3)]]] }
    | "F" =>
      let i := (g 1).drop 1 |>.toString
      let ref (k : Nat) (s : String) := if g k = "1" then s ++ i else ""
      let fd : FileDecl := {
        name := g 1, assign := latin (g 2), record := g 3,
        org := if g 4 = "line" then .line else if g 4 = "indexed" then .indexed else .sequential,
        access := if g 5 = "random" then .random else if g 5 = "dynamic" then .dynamic else .sequential,
        key := if g 6 = "-" then "" else g 6,
        alt := if g 7 = "-" then [] else ((g 7).splitOn ",").map fun k => (field k 0, field k 1 == "1"),
        varying := (g 8).toNat!, depending := ref 9 "dp", status := ref 10 "st", optional := (g 11 == "1"), declared := (g 12 == "1"),
        assignTo := ref 13 "nm" }
      c := { c with files := c.files ++ [fd] }
    | "I" => c := { c with fs := c.fs ++ [(g 1, ByteArray.mk (unhex (g 2)).toArray)] }
    | "P" => c := { c with paths := c.paths ++ [g 1] }
    | _ =>
      if c.run.isNone then
        let dirs := c.dirs
        match start { items := c.items, files := c.files, ibm := c.ibm } { stdin, fs := c.fs, clock := fun s => if dirs.contains s then "1" else "" } with
        | .ok r => c := { c with run := some r }
        | .error _ => throw (IO.userError "start")
      let some (env, st) := c.run | pure ()
      if !c.stopped then
        if g 0 = "V" then
          let i := (env.info[g 1]?).getD default
          let b := (unhex (g 2) ++ List.replicate i.size 32).take i.size
          c := { c with run := some (env, st.write i.off b) }
        else
          let r : M (St × Bool) := if g 0 = "C" then effect env (g 1) ((w.drop 2).map (arg env st)) st else (finish env (.normal st)).map (·, true)
          match r with
          | .ok (st, b) =>
            c := { c with run := some (env, st) }
            if g 0 = "C" then out.putStrLn ((if b then "1" else "0") ++ state verbose env st)
            else for p in c.paths do
              out.putStrLn (s!"FILE {p} " ++ match assoc st.fs p with | some b => "=" ++ hex b | none => "none")
          | .error (.fatal w) => c := { c with stopped := true }; out.putStrLn ("FATAL " ++ w)
          | .error (.model w) => c := { c with stopped := true }; out.putStrLn ("77 " ++ w)
          | .error _ => c := { c with stopped := true }; out.putStrLn "BUG"
      if g 0 = "END" then
        out.putStrLn "END"
        if let some (_, st) := c.run then screen := screen ++ st.out
  (← IO.getStdout).write screen
