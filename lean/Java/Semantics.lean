/-
Java subset used by the translated programs (prototype): syntax, as read back by
readers/Java2Lean.java with javac's own parser, and semantics. TRUSTED.

What differs from Python/Semantics.lean:
* conditions are `boolean` expressions, a separate type (`&&`, `||`, `!`, `x.gt(y)`);
* numbers are immutable `Dec` objects (exact decimals), never native `int`;
* the value is the FIRST argument of a setter (`x.set(v, i)`), because Java evaluates arguments
  from left to right and COBOL computes the value before the subscripts;
* ON SIZE ERROR is `if (x.trySet(() -> v, i)) {...} else {...}`: Java has no `try ... else`.
The functions and the storage of the library `cobol` are modelled by Cobol/Runtime.lean.
-/
import Cobol.Runtime

namespace Java
open Core

inductive Expr where
  /-- `5`, `dec("3.25")` -/
  | num (v : Int) (s : Nat)
  | str (s : String)
  | all (s : String)
  | null
  /-- `x.get(i)`, `x.text(i)`, ... -/
  | read (m : Load) (x : String) (ix : List Expr)
  | plus (a b : Expr)
  | minus (a b : Expr)
  | times (a b : Expr)
  | negate (a : Expr)
  | call (f : String) (args : List Expr)
  deriving Repr, Inhabited

inductive Cond where
  /-- `a.gt(b)`; for `compare(...)`, the native `compare(...) > 0` -/
  | cmp (op : CmpOp) (a b : Expr)
  /-- a call that returns a `boolean` -/
  | test (e : Expr)
  | not (c : Cond)
  | and (a b : Cond)
  | or (a b : Cond)
  /-- `forever()`: true, but not a constant for javac, which refuses unreachable code -/
  | forever
  deriving Repr, Inhabited

inductive Stmt where
  | set (m : Store) (x : String) (ix : List Expr) (e : Expr)
  /-- `if (fits(() -> x.set(e, ix))) fits else tooBig`: the value, then the subscripts, then the store -/
  | ifFits (m : Store) (x : String) (ix : List Expr) (e : Expr) (fits tooBig : List Stmt)
  | ite (c : Cond) (a b : List Stmt)
  | while_ (c : Cond) (body : List Stmt)
  /-- `for (var k : times(n))` -/
  | forTimes (n : Expr) (body : List Stmt)
  | eff (f : String) (args : List Expr)
  | effIf (f : String) (args : List Expr) (a b : List Stmt)
  /-- `paragraph();` -/
  | callPara (p : Nat)
  | perform (a b : Nat)
  | callProg (a b : Nat)
  /-- `throw goTo(P);` -/
  | throwGoto (p : Nat)
  | throwBack
  | throwStop
  | break_
  | continue_
  | return_
  deriving Repr, Inhabited

structure Program where
  data : Data
  funcs : List (List Stmt)
  main : List Stmt

/-- A subscript is a `Dec` without decimals. -/
def idx : List V → M (List Int)
  | [] => .ok []
  | .num v 0 :: r => do .ok (v :: (← idx r))
  | _ => bad "integer expected"

mutual
/-- Arguments and receivers are evaluated from left to right (JLS 15.7). -/
def eval (env : Env) (st : St) : Expr → M V
  | .num v s => .ok (.num v s)
  | .str s => .ok (.text (bytes s))
  | .all s => .ok (.fill (bytes s))
  | .null => .ok .none
  | .read m x ix => do load env st m x (← idx (← evals env st ix))
  | .plus a b => do Core.add (← eval env st a) (← eval env st b)
  | .minus a b => do Core.sub (← eval env st a) (← eval env st b)
  | .times a b => do Core.mul (← eval env st a) (← eval env st b)
  | .negate a => do Core.neg (← eval env st a)
  | .call f args => do Core.prim env st f (← evals env st args)

def evals (env : Env) (st : St) : List Expr → M (List V)
  | [] => .ok []
  | e :: es => do
    let v ← eval env st e
    .ok (v :: (← evals env st es))
end

/-- javac only accepts a `boolean` here, so the other cases never arise in a class that compiles;
they are given the meaning of the COBOL model to keep the theorem unconditional. -/
def isTrue : V → Bool
  | .bool b => b
  | .num v _ => v != 0
  | .text b => !b.isEmpty
  | .none => false
  | _ => true

/-- `&&` and `||` stop as soon as the result is known (JLS 15.23, 15.24). -/
def evalC (env : Env) (st : St) : Cond → M Bool
  | .cmp op a b => do Core.cmp op (← eval env st a) (← eval env st b)
  | .test e => do .ok (isTrue (← eval env st e))
  | .not c => do .ok (!(← evalC env st c))
  | .and a b => do if ← evalC env st a then evalC env st b else .ok false
  | .or a b => do if ← evalC env st a then .ok true else evalC env st b
  | .forever => .ok true

inductive Job where
  | func (p : Nat)
  | perform (a : Nat) (b : Option Nat)
  | call (a b : Nat)
  | while_ (c : Cond) (body : List Stmt)
  | forTimes (n : Nat) (body : List Stmt)

abbrev Run := Job → St → M Flow

def set (env : Env) (st : St) (m : Store) (x : String) (ix : List Expr) (e : Expr) : M St := do
  let v ← eval env st e
  store env st m x (← idx (← evals env st ix)) v

mutual
def step (env : Env) (rec : Run) : Stmt → St → M Flow
  | .set m x ix e, st => do .ok (.normal (← set env st m x ix e))
  | .ifFits m x ix e a b, st =>
    match set env st m x ix e with
    | .ok st' => block env rec a st'
    | .error .size => block env rec b st
    | .error e => .error e
  | .ite c a b, st => do if ← evalC env st c then block env rec a st else block env rec b st
  | .while_ c body, st => rec (.while_ c body) st
  | .forTimes n body, st => do
    match ← eval env st n with
    | .num v 0 => rec (.forTimes v.toNat body) st
    | _ => bad "integer expected"
  | .eff f args, st => do
    let r ← effect env f (← evals env st args) st
    .ok (.normal r.1)
  | .effIf f args a b, st => do
    let r ← effect env f (← evals env st args) st
    if r.2 then block env rec a r.1 else block env rec b r.1
  | .callPara p, st => rec (.func p) st
  | .perform a b, st => rec (.perform a (some b)) st
  | .callProg a b, st => rec (.call a b) st
  | .throwBack, st => .ok (.back st)
  | .throwGoto p, st => .ok (.goto p st)
  | .throwStop, st => .ok (.stop st)
  | .break_, st => .ok (.brk st)
  | .continue_, st => .ok (.cont st)
  | .return_, st => .ok (.ret st)

def block (env : Env) (rec : Run) : List Stmt → St → M Flow
  | [], st => .ok (.normal st)
  | s :: r, st => do
    match ← step env rec s st with
    | .normal st' => block env rec r st'
    | f => .ok f
end

/-- End of a method: `return` and falling off the end are the same; exceptions go on. -/
def leave : Flow → M Flow
  | .normal st | .ret st => .ok (.normal st)
  | .goto p st => .ok (.goto p st)
  | .stop st => .ok (.stop st)
  | .back st => .ok (.back st)
  | _ => bad "break outside a loop"

/-- The loop of `Runtime.perform`. -/
def walk (env : Env) (rec : Run) (b : Option Nat) : List (List Stmt) → Nat → St → M Flow
  | [], _, st => .ok (.stop st)
  | f :: fs, i, st => do
    match ← leave (← block env rec f st) with
    | .goto l st' => rec (.perform l b) st'
    | .normal st' => if some i = b then .ok (.normal st') else walk env rec b fs (i + 1) st'
    | f => .ok f

def endCall : Flow → M Flow
  | .back st | .normal st => .ok (.normal st)
  | f => .ok f

def next (f : Flow) (again : St → M Flow) : M Flow := match f with
  | .normal st | .cont st => again st
  | .brk st => .ok (.normal st)
  | f => .ok f

def run (env : Env) (funcs : List (List Stmt)) : Nat → Run
  | 0, _, _ => .error .fuel
  | n + 1, .func p, st => match funcs[p]? with
    | some body => do leave (← block env (run env funcs n) body st)
    | none => bad "unknown method"
  | n + 1, .perform a b, st => walk env (run env funcs n) b (funcs.drop a) a st
  | n + 1, .call a b, st => do endCall (← run env funcs n (.perform a (some b)) st)
  | n + 1, .while_ c body, st => do
    if ← evalC env st c then
      next (← block env (run env funcs n) body st) (run env funcs n (.while_ c body))
    else .ok (.normal st)
  | n + 1, .forTimes k body, st => match k with
    | 0 => .ok (.normal st)
    | k + 1 => do next (← block env (run env funcs n) body st) (run env funcs n (.forTimes k body))

def Program.exec (p : Program) (fuel : Nat) (i : Input) : M St := do
  let (env, st) ← start p.data i
  finish env (← block env (run env p.funcs fuel) p.main st)

end Java
