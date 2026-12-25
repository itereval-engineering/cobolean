/- Runs the Lean reference semantics on a real input, for the comparison with GnuCOBOL. -/
import Cobol.Semantics

namespace LeanRun
open Core

/-- The frozen clock of checks/sandbox.py: 2026-03-14 09:26:53 UTC. -/
def clock : String → String
  | "DATE8" => "20260314" | "DATE6" => "260314" | "DAY7" => "2026073" | "DAY5" => "26073"
  | "TIME" => "09265300" | "DAY-OF-WEEK" => "6" | "CURRENT" => "2026031409265300+0000"
  | "ENV HOME" => "/tmp" | "ENV TZ" => "UTC" | "ENV LANG" => "C.UTF-8" | "ENV PATH" => "/usr/bin:/bin:/usr/local/bin" | "DIR /" => "1" | "DIR /tmp" => "1" | "DIR /home" => "1" | "DIR /root" => "1" | "DIR /usr" => "1" | "DIR /etc" => "1" | "DIR /var" => "1" | _ => ""

def lines (b : ByteArray) : List Bytes :=
  let rec go : List UInt8 → Bytes → List Bytes → List Bytes
    | [], [], acc => acc.reverse
    | [], cur, acc => (cur.reverse :: acc).reverse
    | 10 :: r, cur, acc => go r [] (cur.reverse :: acc)
    | c :: r, cur, acc => go r (c :: cur) acc
  go b.toList [] []

def hexByte (c d : Char) : UInt8 :=
  let h (c : Char) := if c.isDigit then c.toNat - 48 else c.toNat - 87
  UInt8.ofNat (h c * 16 + h d)

def unhex : List Char → Bytes
  | c :: d :: r => hexByte c d :: unhex r
  | _ => []

/-- One answer per line: does the program end, then each area (`-`: unchanged, `.`: empty). -/
def replies (t : String) : List Reply := (t.splitOn "\n").filterMap fun l => match l.splitOn " " with
  | e :: r => if e = "" then none else
    some { ends := e = "1", areas := r.map fun a => if a = "-" then none else some (if a = "." then [] else unhex a.toList) }
  | [] => none

def hex (b : Bytes) : String :=
  let d (n : Nat) := String.singleton (Nat.digitChar n)
  if b.isEmpty then "." else String.join (b.map fun c => d (c.toNat / 16) ++ d (c.toNat % 16))

/-- Reads `dir/stdin` and the files, runs, writes `dir/status`, `dir/screen`, `dir/out<i>`, `dir/names`. -/
def go (p : Cobol.Program) (dir : String) (names : List String) : IO Unit := do
  let stdin ← IO.FS.readBinFile (dir ++ "/stdin")
  let mut fs := []
  let dirs := ((← IO.FS.readFile (dir ++ "/dirs")).splitOn "\n").map ("DIR " ++ ·)
  let lib ← IO.FS.readFile (dir ++ "/lib")
  let clock := fun s => if dirs.contains s then "1" else if s = "ENV COB_LIBRARY_PATH" then lib else clock s
  let known ← System.FilePath.pathExists (dir ++ "/replies")
  let answers ← if known then replies <$> IO.FS.readFile (dir ++ "/replies") else pure []
  for (n, i) in names.zipIdx do
    fs := fs ++ [(n, ← IO.FS.readBinFile s!"{dir}/in{i}")]
  match p.exec 60000 { stdin := lines stdin, fs, clock, replies := answers } with
  | .error .size => IO.FS.writeFile (dir ++ "/status") "size"
  | .error (.model w) => IO.FS.writeFile (dir ++ "/status") ("model " ++ w)
  | .error (.fatal w) => IO.FS.writeFile (dir ++ "/status") ("fatal " ++ w)
  | .error .fuel => IO.FS.writeFile (dir ++ "/status") "fuel"
  | .ok st =>
    IO.FS.writeBinFile (dir ++ "/screen") st.out
    for ((_, b), i) in st.fs.zipIdx do IO.FS.writeBinFile s!"{dir}/out{i}" b
    let line := fun (q : Bytes × List Bytes) => " ".intercalate ((q.1 :: q.2).map hex) ++ "\n"
    if known then IO.FS.writeFile (dir ++ "/asked") (String.join (st.asked.reverse.map line))
    IO.FS.writeFile (dir ++ "/names") ("\n".intercalate (st.fs.map (·.1)))
    IO.FS.writeFile (dir ++ "/status") s!"ok {exitCode (mkEnv p.data) st}"

end LeanRun
