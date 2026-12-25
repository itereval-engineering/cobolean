/-
COBOL subset: syntax (as produced by cobolean/parser/ and written by cobolean/lean_writer.py) and reference semantics, modelled on
GnuCOBOL 3.1.2. TRUSTED FILE, tested against GnuCOBOL (checks/lean_vs_cobol.py).
-/
import Cobol.Runtime

namespace Cobol
open Core

inductive Expr where
  | num (v : Int) (s : Nat)
  | str (s : String)
  | fill (s : String)
  | none
  | load (m : Load) (x : String) (ix : List Expr)
  | add (a b : Expr)
  | sub (a b : Expr)
  | mul (a b : Expr)
  | div (a b : Expr)
  | pow (a b : Expr)
  | neg (a : Expr)
  /-- A runtime function (FUNCTION ..., comparison of characters, reference modification). -/
  | prim (f : String) (args : List Expr)
  deriving Repr, Inhabited

inductive Cond where
  | cmp (op : CmpOp) (a b : Expr)
  | test (e : Expr)
  | not (c : Cond)
  | and (a b : Cond)
  | or (a b : Cond)
  deriving Repr, Inhabited

inductive Stmt where
  /-- MOVE, COMPUTE...: the receiving field converts the value according to `m`. -/
  | assign (m : Store) (x : String) (ix : List Expr) (e : Expr)
  /-- The same with a possible size error: the field is then unchanged and `on` runs;
  otherwise `no` runs. -/
  | tryAssign (m : Store) (x : String) (ix : List Expr) (e : Expr) (on no : List Stmt)
  | ite (c : Cond) (a b : List Stmt)
  /-- PERFORM paragraph `a` THRU paragraph `b` (positions in the program). -/
  | perform (a b : Nat)
  /-- Loop UNTIL the condition (`none`: until EXIT PERFORM), tested before each turn. -/
  | loop (untl : Option Cond) (body : List Stmt)
  | times (n : Expr) (body : List Stmt)
  | eff (f : String) (args : List Expr)
  /-- READ ... AT END and the like: `a` if the statement succeeds, else `b`. -/
  | effIf (f : String) (args : List Expr) (a b : List Stmt)
  /-- CALL of a program of the same application: its paragraphs `a` to `b`, until GOBACK. Its
  parameters were bound just before (`eff "bind"`). -/
  | call (a b : Nat)
  | goto (p : Nat)
  | exitPerform
  | exitCycle
  | exitPara
  | goback
  | stop
  deriving Repr, Inhabited

structure Program where
  data : Data
  paras : List (List Stmt)
  /-- The last paragraph of the main program; those of the called programs follow. -/
  last : Nat

/-! ## Expressions and conditions -/

/-- Subscripts are integers. -/
def toIdx : List V → M (List Int)
  | [] => .ok []
  | .num v 0 :: r => do .ok (v :: (← toIdx r))
  | _ => bad "integer expected"

mutual
def evalE (env : Env) (st : St) : Expr → M V
  | .num v s => .ok (.num v s)
  | .str s => .ok (.text (bytes s))
  | .fill s => .ok (.fill (bytes s))
  | .none => .ok .none
  | .load m x ix => do load env st m x (← toIdx (← evalEs env st ix))
  | .add a b => do Core.add (← evalE env st a) (← evalE env st b)
  | .sub a b => do Core.sub (← evalE env st a) (← evalE env st b)
  | .mul a b => do Core.mul (← evalE env st a) (← evalE env st b)
  | .div a b => do Core.div (← evalE env st a) (← evalE env st b)
  | .pow a b => do Core.pow (← evalE env st a) (← evalE env st b)
  | .neg a => do Core.neg (← evalE env st a)
  | .prim f args => do Core.prim env st f (← evalEs env st args)

def evalEs (env : Env) (st : St) : List Expr → M (List V)
  | [] => .ok []
  | e :: es => do
    let v ← evalE env st e
    .ok (v :: (← evalEs env st es))
end

/-- Truth value of a class condition. -/
def truth : V → Bool
  | .num v _ => v != 0
  | .text b => !b.isEmpty
  | .bool b => b
  | .none => false
  | _ => true

/-- `AND` and `OR` stop as soon as the result is known. -/
def evalC (env : Env) (st : St) : Cond → M Bool
  | .cmp op a b => do Core.cmp op (← evalE env st a) (← evalE env st b)
  | .test e => do .ok (truth (← evalE env st e))
  | .not c => do .ok (!(← evalC env st c))
  | .and a b => do if ← evalC env st a then evalC env st b else .ok false
  | .or a b => do if ← evalC env st a then .ok true else evalC env st b

/-! ## Statements

`step` runs one statement; loops and PERFORM are handed to `rec`, which `run` ties with a
fuel (the number of nested PERFORMs, GO TOs and loop turns). -/

inductive Job where
  /-- Paragraphs from `a` to the end of `b` (`none`: to the end of the program). -/
  | range (a : Nat) (b : Option Nat)
  | loop (untl : Option Cond) (body : List Stmt)
  | times (n : Nat) (body : List Stmt)
  | call (a b : Nat)

abbrev Run := Job → St → M Flow

def assign (env : Env) (st : St) (m : Store) (x : String) (ix : List Expr) (e : Expr) : M St := do
  let v ← evalE env st e
  store env st m x (← toIdx (← evalEs env st ix)) v

mutual
def step (env : Env) (rec : Run) : Stmt → St → M Flow
  | .assign m x ix e, st => do .ok (.normal (← assign env st m x ix e))
  | .tryAssign m x ix e on no, st =>
    match assign env st m x ix e with
    | .ok st' => block env rec no st'
    | .error .size => block env rec on st
    | .error e => .error e
  | .ite c a b, st => do if ← evalC env st c then block env rec a st else block env rec b st
  | .perform a b, st => rec (.range a (some b)) st
  | .call a b, st => rec (.call a b) st
  | .loop c body, st => rec (.loop c body) st
  | .times n body, st => do
    match ← evalE env st n with
    | .num v 0 => rec (.times v.toNat body) st
    | _ => bad "integer expected"
  | .eff f args, st => do
    let vs ← evalEs env st args
    let r ← effect env f vs st
    .ok (.normal r.1)
  | .effIf f args a b, st => do
    let vs ← evalEs env st args
    let r ← effect env f vs st
    if r.2 then block env rec a r.1 else block env rec b r.1
  | .goto p, st => .ok (.goto p st)
  | .exitPerform, st => .ok (.brk st)
  | .exitCycle, st => .ok (.cont st)
  | .exitPara, st => .ok (.ret st)
  | .goback, st => .ok (.back st)
  | .stop, st => .ok (.stop st)

def block (env : Env) (rec : Run) : List Stmt → St → M Flow
  | [], st => .ok (.normal st)
  | s :: r, st => do
    match ← step env rec s st with
    | .normal st' => block env rec r st'
    | f => .ok f
end

/-- Runs `ps`, the paragraphs from number `i` on, falling through from one to the next, until
the end of paragraph `b`. GO TO continues from its target, still looking for the end of `b`.
Falling off the end of the program stops it. -/
def walk (env : Env) (rec : Run) (b : Option Nat) : List (List Stmt) → Nat → St → M Flow
  | [], _, st => .ok (.stop st)
  | p :: ps, i, st => do
    match ← block env rec p st with
    | .normal st' | .ret st' => if some i = b then .ok (.normal st') else walk env rec b ps (i + 1) st'
    | .goto l st' => rec (.range l b) st'
    | .stop st' => .ok (.stop st')
    | .back st' => .ok (.back st')
    | _ => bad "break outside a loop"

/-- After one turn of a loop: go on, or leave. -/
def next (f : Flow) (again : St → M Flow) : M Flow := match f with
  | .normal st | .cont st => again st
  | .brk st => .ok (.normal st)
  | f => .ok f

/-- GOBACK ends the CALL. -/
def endCall : Flow → M Flow
  | .back st | .normal st => .ok (.normal st)
  | f => .ok f

def done (env : Env) (st : St) : Option Cond → M Bool
  | none => .ok false
  | some c => evalC env st c

def run (env : Env) (paras : List (List Stmt)) : Nat → Run
  | 0, _, _ => .error .fuel
  | n + 1, .range a b, st => walk env (run env paras n) b (paras.drop a) a st
  | n + 1, .loop c body, st => do
    if ← done env st c then .ok (.normal st)
    else next (← block env (run env paras n) body st) (run env paras n (.loop c body))
  | n + 1, .call a b, st => do endCall (← run env paras n (.range a (some b)) st)
  | n + 1, .times k body, st => match k with
    | 0 => .ok (.normal st)
    | k + 1 => do next (← block env (run env paras n) body st) (run env paras n (.times k body))

/-- The whole program: final state (screen, files, storage), or the reason why the model
says nothing. `fuel` bounds the length of the run. -/
def Program.exec (p : Program) (fuel : Nat) (i : Input) : M St := do
  let (env, st) ← start p.data i
  finish env (← run env p.paras fuel (.range 0 (some p.last)) st)

end Cobol
