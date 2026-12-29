/- Runs the cases written by numbers_vs_python.py and numbers_vs_model.py with the Lean model, one answer per line. -/
import Cobol.Runtime
open Core

def hexd (n : Nat) : Char := "0123456789abcdef".toList.getD n '0'
def hexOf (b : ByteArray) : String := String.ofList (b.toList.flatMap fun c => [hexd (c.toNat / 16), hexd (c.toNat % 16)])
def unhexd (c : Char) : Nat := if c.isDigit then c.toNat - 48 else c.toNat - 87
def unhex : List Char → List UInt8
  | a :: b :: r => UInt8.ofNat (unhexd a * 16 + unhexd b) :: unhex r
  | _ => []
def val (s : String) : V := match s.splitOn ":", s.splitOn "e" with
  | [a, b], _ => .raw (a.drop 1).toNat! (unhex b.toList) (a.startsWith "R")
  | _, [a, b] => .num a.toInt! b.toNat!
  | _, _ => .none
def str (v : V) : String := match v with
  | .num n s => let (m, t) := Core.Numbers.tidy n s; s!"{m}e{t}/{s}"
  | .text b => hexOf ⟨b.toArray⟩
  | .raw s b sg => s!"{if sg then "R" else "r"}{s}:{hexOf ⟨b.toArray⟩}"
  | .bool b => toString b
  | _ => "?"
def tried (m : M String) : String := match m with
  | .ok s => s | .error .size => "size" | .error _ => "model"
def usage : String → Usage
  | "lead" => .lead | "sepT" => .sepT | "sepL" => .sepL | "comp3" => .comp3 | "comp" => .comp | "comp5" => .comp5
  | "index" => .index | "compx" => .compx | "zdisp" => .zdisp | "zlead" => .zlead | "zcomp3" => .zcomp3 | "zcomp" => .zcomp | "zcomp5" => .zcomp5
  | _ => .disp
def ofIbm : Kind → Bool
  | .num _ _ _ u => [Usage.zdisp, .zlead, .zcomp3, .zcomp, .zcomp5].contains u
  | _ => false
def mode : String → Store
  | "rounded" => .round | "checked" => .check | "checked_rounded" => .checkround | _ => .move

def one (k : Kind) (comma : Bool) : M (Env × St) := do
  let env := mkEnv { items := [.mk "x" k 0 "" .none []], comma, ibm := ofIbm k }
  .ok (env, ← initMem env)

partial def tree : List String → M (V × List String)
  | [] => bad "empty"
  | t :: r => do
    if !["+", "-", "*", "/", "~", "q"].contains t then return (val t, r)
    let (a, r) ← tree r
    if t == "~" then return (← neg a, r)
    if t == "q" then
      match a with
      | .num v s => return (sqrt v s, r)
      | _ => bad "number expected"
    let (b, r) ← tree r
    return (← (match t with | "+" => add a b | "-" => sub a b | "*" => mul a b | _ => div a b), r)

def reals := ["EXP", "EXP10", "LOG", "LOG10", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN"]

def run (f : List String) : M String := match f with
  | ["S", m, d, s, g, u, v] => do
    let (env, st) ← one (.num d.toNat! s.toNat! (g == "1") (usage u)) false
    .ok (hexOf (← store env st (mode m) "x" [] (val v)).mem)
  | ["W", m, d, s, g, u, e, lo, hi] => do        -- every number from lo to hi, with e decimals
    let (env, st) ← one (.num d.toNat! s.toNat! (g == "1") (usage u)) false
    let mut out := []
    for i in [0 : (hi.toInt! - lo.toInt!).toNat + 1] do
      out := tried (do .ok (hexOf (← store env st (mode m) "x" [] (.num (lo.toInt! + i) e.toNat!)).mem)) :: out
    .ok (" ".intercalate out.reverse)
  | ["B", d, s, g, u, lo, hi] => do              -- every content of the field, as a big-endian number
    let (env, st) ← one (.num d.toNat! s.toNat! (g == "1") (usage u)) false
    let mut out := []
    for i in [lo.toNat! : hi.toNat! + 1] do
      let st := { st with mem := ⟨(leBytes st.mem.size i).reverse.toArray⟩ }
      let n := tried (do .ok (str (← prim env st "is_numeric_field" [.loc ⟨"x", 0⟩])))
      out := (tried (do .ok (str (← load env st .value "x" []))) ++ (if n == "true" then "+" else "-")) :: out
    .ok (" ".intercalate out.reverse)
  | ["L", c, d, s, g, u, h] => do
    let (env, st) ← one (.num d.toNat! s.toNat! (g == "1") (usage u)) (c == "1")
    let st := { st with mem := ⟨(unhex h.toList).toArray⟩ }
    let l (m : Load) := tried (do .ok (str (← load env st m "x" [])))
    let n := tried (do .ok (str (← prim env st "is_numeric_field" [.loc ⟨"x", 0⟩])))
    let own := if env.ibm then l .zoned else s!"{l .filled}|{l .calculated}"
    .ok s!"{l .value}|{l .show}|{l .digits}|{n}|{own}"
  | ["E", r, b, c, p, v] => do
    let (env, st) ← one (.edited p (b == "1") (c == "1")) (c == "1")
    .ok (hexOf (← store env st (if r == "1" then .round else .move) "x" [] (val v)).mem)
  | ["draw", v] => do
    let (env, st) ← one (.num 18 0 false .disp) false
    let mut st := (← effect env "draw" [.loc ⟨"x", 0⟩, val v] st).1
    let mut out := ""
    for _ in [0 : 40] do
      out := out ++ str (← load env st .value "x" []) ++ " "
      st := (← effect env "draw" [.loc ⟨"x", 0⟩, .none] st).1
    .ok out
  | "tree" :: a => do .ok (str (← tree a).1)
  | "round_to" :: d :: m :: a => do
    let (env, st) ← one (.text 1 false) false
    .ok (str (← prim env st "round_to" [(← tree a).1, .num d.toNat! 0, .text (m.toList.map fun c => UInt8.ofNat c.toNat)]))
  | "as_picture" :: d :: e :: a => do
    let (env, st) ← one (.text 1 false) false
    .ok (str (← prim env st "as_picture" [(← tree a).1, .num d.toNat! 0, .num e.toNat! 0]))
  | "as_picture_rounded" :: d :: e :: a => do
    let (env, st) ← one (.text 1 false) false
    .ok (str (← prim env st "as_picture_rounded" [(← tree a).1, .num d.toNat! 0, .num e.toNat! 0]))
  | "within" :: d :: _ :: a => do
    let (env, st) ← one (.text 1 false) false
    .ok (str (← prim env st "within" [(← tree a).1, .num d.toNat! 0]))
  | "cmptree" :: a => do
    let (x, r) ← tree a
    let (y, _) ← tree r
    let g ← cmp .gt x y
    let l ← cmp .lt x y
    .ok (if g then "1" else if l then "-1" else "0")
  | f :: a => do
    let (env, st) ← one (.text 1 false) false
    let a := a.map val
    match f, a with
    | "add", [x, y] => do .ok (str (← add x y))
    | "sub", [x, y] => do .ok (str (← sub x y))
    | "mul", [x, y] => do .ok (str (← mul x y))
    | "neg", [x] => do .ok (str (← neg x))
    | "chain", [p, q, r, s] => do .ok (str (← sub (← mul (← div (← add p q) r) s) (← div q p)))
    | "cmp", [x, y] => do
      let g ← cmp .gt x y
      let l ← cmp .lt x y
      let sg := if g then "1" else if l then "-1" else "0"
      let bs ← [CmpOp.eq, .ne, .lt, .le, .gt, .ge].mapM fun o => cmp o x y
      .ok (sg ++ String.join (bs.map toString))
    | f, [x] => do
      if reals.contains f then .ok (str (← prim env st "real_function" [x, .text (bytes f)])) else .ok (str (← prim env st f [x]))
    | f, a => do .ok (str (← prim env st f a))
  | [] => bad "empty"

def main (args : List String) : IO Unit := do
  let ls := (← IO.FS.readFile args[0]!).splitOn "\n"
  let h ← IO.FS.Handle.mk args[1]! .write
  for l in ls do
    if l != "" then h.putStrLn (tried (run (l.splitOn " ")))
