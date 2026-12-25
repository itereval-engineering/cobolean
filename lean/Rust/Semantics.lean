/-
Rust subset used by the translated programs: syntax, as read back by readers/rust2lean with the
parser `syn`, and semantics. TRUSTED.

What is particular to Rust:
* there is no exception. A function returns `Result<(), Stop>`, and `?` leaves the function at once
  with the error. An error of the library (`Stop::Size`, `Stop::Model`...) and a jump (GO TO, STOP
  RUN, GOBACK) go the same way. The reader demands `?` on every call: a forgotten one would drop
  the error in silence;
* `ws.fits(|ws| ws.set(...))?` is ON SIZE ERROR: inside the closure, `?` leaves the closure only;
* the value is an argument that comes BEFORE the subscripts (`ws.set_at(X, v, &[i])?`), because
  Rust evaluates arguments from left to right and COBOL computes the value first;
* expressions borrow the storage without `mut`: they cannot change it.
The functions and the storage of the crate `cobol` are modelled by Cobol/Runtime.lean.
-/
import Cobol.Runtime

namespace Rust
open Core

inductive Expr where
  /-- `5`, `dec!(3.25)` -/
  | num (v : Int) (s : Nat)
  /-- `b"..."` -/
  | str (s : String)
  /-- `SPACES`, `ALL(b"...")` -/
  | all (s : String)
  /-- `NONE` -/
  | none
  /-- `ws.get(X)?`, `ws.text_at(X, &[i])?`... -/
  | read (m : Load) (x : String) (ix : List Expr)
  | add (a b : Expr)
  | sub (a b : Expr)
  | mul (a b : Expr)
  | neg (a : Expr)
  /-- `f(a, b)?`, `ws.f(a, b)?` -/
  | call (f : String) (args : List Expr)
  deriving Repr, Inhabited

inductive Cond where
  | cmp (op : CmpOp) (a b : Expr)
  /-- a call that gives a `bool` -/
  | test (e : Expr)
  | not (c : Cond)
  | and (a b : Cond)
  | or (a b : Cond)
  deriving Repr, Inhabited

inductive Stmt where
  /-- `ws.set(X, e)?;` -/
  | set (m : Store) (x : String) (ix : List Expr) (e : Expr)
  /-- `if ws.fits(|ws| ws.set(X, e))? { fits } else { tooBig }` -/
  | ifFits (m : Store) (x : String) (ix : List Expr) (e : Expr) (fits tooBig : List Stmt)
  | ite (c : Cond) (a b : List Stmt)
  /-- `while c { }`, or `loop { }` for `none` -/
  | while_ (c : Option Cond) (body : List Stmt)
  /-- `for _ in times(n)? { }` -/
  | forTimes (n : Expr) (body : List Stmt)
  /-- `ws.f(args)?;` -/
  | eff (f : String) (args : List Expr)
  /-- `if ws.f(args)? { } else { }` -/
  | effIf (f : String) (args : List Expr) (a b : List Stmt)
  /-- `paragraph(ws)?;` -/
  | callPara (p : Nat)
  /-- `ws.perform(para::A, para::B)?;` -/
  | perform (a b : Nat)
  | callProg (a b : Nat)
  /-- `return Err(GoTo(para::P));` -/
  | returnGoto (p : Nat)
  | returnBack
  | returnStop
  | break_
  | continue_
  /-- `return Ok(());` -/
  | returnOk
  deriving Repr, Inhabited

structure Program where
  data : Data
  funcs : List (List Stmt)
  main : List Stmt

/-! ## Results -/

/-- `enum Stop` of the library. -/
inductive Stop where
  /-- `Size`, `Model`, `Fatal` -/
  | err (e : Err)
  | stopRun
  | goBack
  | goTo (p : Nat)

/-- `Result<α, Stop>` -/
abbrev Res := Except Stop

/-- What a function of the library returns. -/
def lib {α} : M α → Res α
  | .ok a => .ok a
  | .error e => .error (.err e)

/-- How a statement ends: with the next one, at `break` or `continue`, or the function returns.
A function, seen from outside, always gives `ret`. -/
inductive Out where
  | next (st : St)
  | brk (st : St)
  | cont (st : St)
  | ret (r : Res Unit) (st : St)

/-- `r?` in a statement: go on with the value, or return the error. -/
def ask {α} (r : Res α) (st : St) (go : α → Out) : Out := match r with
  | .ok a => go a
  | .error e => .ret (.error e) st

/-- `f(ws)?;` -/
def askCall : Out → Out
  | .ret (.ok ()) st => .next st
  | o => o

/-- The body of a function. Its last expression is `Ok(())`: rustc refuses a body whose end can be
reached without it. rustc also refuses `break` and `continue` outside a loop. -/
def body : Out → Out
  | .next st => .ret (.ok ()) st
  | .ret r st => .ret r st
  | .brk st | .cont st => .ret (.error (.err (.model "break outside a loop"))) st

/-! ## Expressions

In an expression, `?` leaves at once too: it is the bind of `Res`. -/

/-- A subscript is a `Dec` without decimals. -/
def idx : List V → M (List Int)
  | [] => .ok []
  | .num v 0 :: r => do .ok (v :: (← idx r))
  | _ => bad "integer expected"

mutual
/-- Operands, receivers and arguments are evaluated from left to right (Rust Reference,
"Evaluation order of operands"). -/
def eval (env : Env) (st : St) : Expr → Res V
  | .num v s => .ok (.num v s)
  | .str s => .ok (.text (bytes s))
  | .all s => .ok (.fill (bytes s))
  | .none => .ok .none
  | .read m x ix => do
    let vs ← evals env st ix
    lib (do load env st m x (← idx vs))
  | .add a b => do
    let x ← eval env st a
    let y ← eval env st b
    lib (Core.add x y)
  | .sub a b => do
    let x ← eval env st a
    let y ← eval env st b
    lib (Core.sub x y)
  | .mul a b => do
    let x ← eval env st a
    let y ← eval env st b
    lib (Core.mul x y)
  | .neg a => do
    let x ← eval env st a
    lib (Core.neg x)
  | .call f args => do
    let vs ← evals env st args
    lib (Core.prim env st f vs)

def evals (env : Env) (st : St) : List Expr → Res (List V)
  | [] => .ok []
  | e :: es => do
    let v ← eval env st e
    let vs ← evals env st es
    .ok (v :: vs)
end

/-- rustc only accepts a `bool` here, so the other cases never arise in a program that compiles;
they are given the meaning of the COBOL model to keep the theorem unconditional. -/
def isTrue : V → Bool
  | .bool b => b
  | .num v _ => v != 0
  | .text b => !b.isEmpty
  | .none => false
  | _ => true

/-- `&&` and `||` stop as soon as the result is known (Rust Reference, "Lazy boolean operators"). -/
def evalC (env : Env) (st : St) : Cond → Res Bool
  | .cmp op a b => do
    let x ← eval env st a
    let y ← eval env st b
    lib (Core.cmp op x y)
  | .test e => do
    let v ← eval env st e
    .ok (isTrue v)
  | .not c => do
    let b ← evalC env st c
    .ok (!b)
  | .and a b => do
    let x ← evalC env st a
    if x then evalC env st b else .ok false
  | .or a b => do
    let x ← evalC env st a
    if x then .ok true else evalC env st b

/-! ## Statements -/

/-- `ws.set_at(X, e, &[ix])`, before the `?`. A failed one writes nothing. -/
def set (env : Env) (st : St) (m : Store) (x : String) (ix : List Expr) (e : Expr) : Res St := do
  let v ← eval env st e
  let vs ← evals env st ix
  lib (do store env st m x (← idx vs) v)

inductive Job where
  | func (p : Nat)
  | perform (a : Nat) (b : Option Nat)
  | call (a b : Nat)
  | while_ (c : Option Cond) (body : List Stmt)
  | forTimes (n : Nat) (body : List Stmt)

abbrev Run := Job → St → Out

/-- `times(n)` -/
def times : V → M Nat
  | .num v 0 => .ok v.toNat
  | _ => bad "integer expected"

mutual
def step (env : Env) (rec : Run) : Stmt → St → Out
  | .set m x ix e, st => ask (set env st m x ix e) st .next
  | .ifFits m x ix e a b, st =>
    match set env st m x ix e with
    | .ok st' => block env rec a st'
    | .error (.err .size) => block env rec b st
    | .error e => .ret (.error e) st
  | .ite c a b, st => ask (evalC env st c) st fun t =>
    if t then block env rec a st else block env rec b st
  | .while_ c body, st => rec (.while_ c body) st
  | .forTimes n body, st =>
    ask (do let v ← eval env st n; lib (times v)) st fun k => rec (.forTimes k body) st
  | .eff f args, st =>
    ask (do let vs ← evals env st args; lib (effect env f vs st)) st fun r => .next r.1
  | .effIf f args a b, st =>
    ask (do let vs ← evals env st args; lib (effect env f vs st)) st fun r =>
      if r.2 then block env rec a r.1 else block env rec b r.1
  | .callPara p, st => askCall (rec (.func p) st)
  | .perform a b, st => askCall (rec (.perform a (some b)) st)
  | .callProg a b, st => askCall (rec (.call a b) st)
  | .returnBack, st => .ret (.error .goBack) st
  | .returnGoto p, st => .ret (.error (.goTo p)) st
  | .returnStop, st => .ret (.error .stopRun) st
  | .break_, st => .brk st
  | .continue_, st => .cont st
  | .returnOk, st => .ret (.ok ()) st

def block (env : Env) (rec : Run) : List Stmt → St → Out
  | [], st => .next st
  | s :: r, st => match step env rec s st with
    | .next st' => block env rec r st'
    | o => o
end

/-- The loop of `Ws::perform`: the functions `fs`, from number `i` on. -/
def walk (env : Env) (rec : Run) (b : Option Nat) : List (List Stmt) → Nat → St → Out
  | [], _, st => .ret (.error .stopRun) st
  | f :: fs, i, st => match body (block env rec f st) with
    | .ret (.ok ()) st' => if some i = b then .ret (.ok ()) st' else walk env rec b fs (i + 1) st'
    | .ret (.error (.goTo l)) st' => rec (.perform l b) st'
    | o => o

/-- `Ws::call`: GOBACK ends the CALL. -/
def endCall : Out → Out
  | .ret (.error .goBack) st => .ret (.ok ()) st
  | o => o

/-- After one turn of a loop. -/
def turn (o : Out) (again : St → Out) : Out := match o with
  | .next st | .cont st => again st
  | .brk st => .next st
  | o => o

def run (env : Env) (funcs : List (List Stmt)) : Nat → Run
  | 0, _, st => .ret (.error (.err .fuel)) st
  | n + 1, .func p, st => match funcs[p]? with
    | some f => body (block env (run env funcs n) f st)
    | none => .ret (.error (.err (.model "unknown function"))) st
  | n + 1, .perform a b, st => walk env (run env funcs n) b (funcs.drop a) a st
  | n + 1, .call a b, st => endCall (run env funcs n (.perform a (some b)) st)
  | n + 1, .while_ c body, st =>
    let go := fun _ => turn (block env (run env funcs n) body st) (run env funcs n (.while_ c body))
    match c with
    | none => go ()
    | some c => ask (evalC env st c) st fun t => if t then go () else .next st
  | n + 1, .forTimes k body, st => match k with
    | 0 => .next st
    | k + 1 => turn (block env (run env funcs n) body st) (run env funcs n (.forTimes k body))

/-- `cobol::run`, once `program` has returned. -/
def finish (env : Env) : Out → M St
  | .ret (.ok ()) st | .ret (.error .stopRun) st | .ret (.error .goBack) st => Core.finish env (.normal st)
  | .ret (.error (.err e)) _ => .error e
  | _ => bad "jump out of the program"

def Program.exec (p : Program) (fuel : Nat) (i : Input) : M St := do
  let (env, st) ← start p.data i
  finish env (body (block env (run env p.funcs fuel) p.main st))

end Rust
