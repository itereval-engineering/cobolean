/-
Python subset used by the translated programs: syntax (a mirror of CPython's `ast`, produced
by cobolean/python_reader.py) and semantics. TRUSTED FILE, tested against CPython (checks/, tests/).

Native Python is modelled natively: `int` and `Decimal` arithmetic (`cobolrt.py` sets the
context to MAX_PREC, so `+ - *` are exact), comparisons, `and`/`or`/`not` on truth values,
`if`, `while`, `for _ in range(n)`, `break`, `continue`, `return`, function calls, exceptions.
The functions and the storage of `cobolrt.py` are modelled by Cobol/Runtime.lean.
Mixing types that Python would accept with another meaning (`str + str`) is an error here,
outside the claim.
-/
import Cobol.Runtime

namespace Python
open Core

/-- `other` never holds a `V.num` (numbers are `int` or `Decimal`). A `V.raw` is an object `Raw` of the library, which defines the
operators. -/
inductive Val where
  | int (i : Int)
  /-- `Decimal` with coefficient `c` and exponent `-s`. -/
  | dec (c : Int) (s : Nat)
  | bool (b : Bool)
  | other (v : V)
  deriving Repr, Inhabited

/-- `cobolrt._dec`: a number without decimals is an `int`. -/
def Val.ofV : V → Val
  | .num v 0 => .int v
  | .num v s => .dec v s
  | .bool b => .bool b
  | v => .other v

/-- What the runtime functions see (`cobolrt._num`, ...). -/
def Val.toV : Val → V
  | .int i => .num i 0
  | .dec c s => .num c s
  | .bool b => .bool b
  | .other v => v

inductive Expr where
  | int (i : Int)
  /-- `Decimal("...")` -/
  | dec (c : Int) (s : Nat)
  | str (s : String)
  /-- `SPACES`, `ZEROS`, `ALL("...")` -/
  | all (s : String)
  | none
  | true_
  /-- `ws.x`, `ws.text.x[i, j]`, ... -/
  | attr (m : Load) (x : String) (ix : List Expr)
  | add (a b : Expr)
  | sub (a b : Expr)
  | mul (a b : Expr)
  | neg (a : Expr)
  /-- Call of a function of `cobolrt`. -/
  | call (f : String) (args : List Expr)
  | compare (op : CmpOp) (a b : Expr)
  | not (a : Expr)
  | and (a b : Expr)
  | or (a b : Expr)
  deriving Repr, Inhabited

inductive Stmt where
  /-- `ws.x[...] = e`, `ws.rounded.x = e`, ... -/
  | assign (m : Store) (x : String) (ix : List Expr) (e : Expr)
  /-- `try: <assignment> except ArithmeticError: handler else: orelse` -/
  | tryAssign (m : Store) (x : String) (ix : List Expr) (e : Expr) (handler orelse : List Stmt)
  | ite (test : Expr) (body orelse : List Stmt)
  /-- `while test: body` -/
  | while_ (test : Expr) (body : List Stmt)
  /-- `for _ in range(n): body` -/
  | forRange (n : Expr) (body : List Stmt)
  /-- A function of `cobolrt` called for its effect. -/
  | eff (f : String) (args : List Expr)
  /-- `if f(args): body else: orelse`, where `f` has an effect -/
  | effIf (f : String) (args : List Expr) (body orelse : List Stmt)
  /-- `paragraph()` -/
  | callPara (p : Nat)
  /-- `perform(first, last)`: runs the paragraph functions in order and catches `GoTo`. -/
  | perform (a b : Nat)
  /-- `call(first, last)`: the same, and catches `GoBack`. -/
  | callProg (a b : Nat)
  /-- `raise GoTo(paragraph)` -/
  | raiseGoto (p : Nat)
  /-- `raise GoBack` -/
  | raiseBack
  /-- `raise StopRun` -/
  | raiseStop
  | break_
  | continue_
  | return_
  deriving Repr, Inhabited

structure Program where
  data : Data
  /-- The functions, in the order of the list given to `run`. -/
  funcs : List (List Stmt)
  main : List Stmt

/-! ## Expressions -/


/-- `int + int` is an `int`; otherwise the exponent is the smaller one. -/
def pyAdd : Val → Val → M Val
  | .int x, .int y => .ok (.int (x + y))
  | .int x, .dec c s => .ok (.dec (x * 10 ^ s + c) s)
  | .dec c s, .int y => .ok (.dec (c + y * 10 ^ s) s)
  | .dec c s, .dec d t => .ok (.dec (c * 10 ^ (max s t - s) + d * 10 ^ (max s t - t)) (max s t))
  | x, y => (Core.add x.toV y.toV).map Val.ofV    -- the operators of `Raw`

def pySub : Val → Val → M Val
  | .int x, .int y => .ok (.int (x - y))
  | .int x, .dec c s => .ok (.dec (x * 10 ^ s - c) s)
  | .dec c s, .int y => .ok (.dec (c - y * 10 ^ s) s)
  | .dec c s, .dec d t => .ok (.dec (c * 10 ^ (max s t - s) - d * 10 ^ (max s t - t)) (max s t))
  | x, y => (Core.sub x.toV y.toV).map Val.ofV    -- the operators of `Raw`

/-- Exponents add up. -/
def pyMul : Val → Val → M Val
  | .int x, .int y => .ok (.int (x * y))
  | .int x, .dec c s => .ok (.dec (x * c) s)
  | .dec c s, .int y => .ok (.dec (c * y) s)
  | .dec c s, .dec d t => .ok (.dec (c * d) (s + t))
  | x, y => (Core.mul x.toV y.toV).map Val.ofV    -- the operators of `Raw`

def pyNeg : Val → M Val
  | .int x => .ok (.int (-x))
  | .dec c s => .ok (.dec (-c) s)
  | x => (Core.neg x.toV).map Val.ofV

def pyCmp (op : CmpOp) : Val → Val → M Val
  | .int x, .int y => .ok (.bool (op.holds x y))
  | .int x, .dec c s => .ok (.bool (op.holds (x * 10 ^ s) c))
  | .dec c s, .int y => .ok (.bool (op.holds c (y * 10 ^ s)))
  | .dec c s, .dec d t =>
    .ok (.bool (op.holds (c * 10 ^ (max s t - s)) (d * 10 ^ (max s t - t))))
  | x, y => (Core.cmpRaw op x.toV y.toV).map Val.bool

/-- `bool(v)` -/
def Val.truthy : Val → Bool
  | .int i => i != 0
  | .dec c _ => c != 0
  | .bool b => b
  | .other (.text b) => !b.isEmpty
  | .other .none => false
  | .other _ => true

/-- A subscript must be an `int`. -/
def pyIdx : List Val → M (List Int)
  | [] => .ok []
  | .int i :: r => do .ok (i :: (← pyIdx r))
  | _ => bad "integer expected"

mutual
def eval (env : Env) (st : St) : Expr → M Val
  | .int i => .ok (.int i)
  | .dec c s => .ok (.dec c s)
  | .str s => .ok (.other (.text (bytes s)))
  | .all s => .ok (.other (.fill (bytes s)))
  | .none => .ok (.other .none)
  | .true_ => .ok (.bool true)
  | .attr m x ix => do (load env st m x (← pyIdx (← evals env st ix))).map Val.ofV
  | .add a b => do pyAdd (← eval env st a) (← eval env st b)
  | .sub a b => do pySub (← eval env st a) (← eval env st b)
  | .mul a b => do pyMul (← eval env st a) (← eval env st b)
  | .neg a => do pyNeg (← eval env st a)
  | .call f args => do (Core.prim env st f ((← evals env st args).map Val.toV)).map Val.ofV
  | .compare op a b => do pyCmp op (← eval env st a) (← eval env st b)
  | .not a => do .ok (.bool (!(← eval env st a).truthy))
  | .and a b => do
    let x ← eval env st a
    if x.truthy then eval env st b else .ok x
  | .or a b => do
    let x ← eval env st a
    if x.truthy then .ok x else eval env st b

def evals (env : Env) (st : St) : List Expr → M (List Val)
  | [] => .ok []
  | e :: es => do
    let v ← eval env st e
    .ok (v :: (← evals env st es))
end

/-! ## Statements

Exceptions and jumps are the `Flow` of Cobol/Runtime.lean: `goto` is an uncaught `GoTo`,
`stop` an uncaught `StopRun`. -/

inductive Job where
  | func (p : Nat)
  | perform (a : Nat) (b : Option Nat)
  | call (a b : Nat)
  | while_ (test : Expr) (body : List Stmt)
  | forRange (n : Nat) (body : List Stmt)

abbrev Run := Job → St → M Flow

/-- The value is computed before the subscripts of the target, as in Python. -/
def assign (env : Env) (st : St) (m : Store) (x : String) (ix : List Expr) (e : Expr) : M St := do
  let v ← eval env st e
  store env st m x (← pyIdx (← evals env st ix)) v.toV

mutual
def step (env : Env) (rec : Run) : Stmt → St → M Flow
  | .assign m x ix e, st => do .ok (.normal (← assign env st m x ix e))
  | .tryAssign m x ix e h o, st =>
    match assign env st m x ix e with
    | .ok st' => block env rec o st'
    | .error .size => block env rec h st
    | .error e => .error e
  | .ite t a b, st => do if (← eval env st t).truthy then block env rec a st else block env rec b st
  | .while_ t body, st => rec (.while_ t body) st
  | .forRange n body, st => do
    match ← eval env st n with
    | .int v => rec (.forRange v.toNat body) st
    | _ => bad "integer expected"
  | .eff f args, st => do
    let vs ← evals env st args
    let r ← effect env f (vs.map Val.toV) st
    .ok (.normal r.1)
  | .effIf f args a b, st => do
    let vs ← evals env st args
    let r ← effect env f (vs.map Val.toV) st
    if r.2 then block env rec a r.1 else block env rec b r.1
  | .callPara p, st => rec (.func p) st
  | .perform a b, st => rec (.perform a (some b)) st
  | .callProg a b, st => rec (.call a b) st
  | .raiseBack, st => .ok (.back st)
  | .raiseGoto p, st => .ok (.goto p st)
  | .raiseStop, st => .ok (.stop st)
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

/-- How a call ends: `return` and the end of the body give back control; exceptions go on. -/
def leave : Flow → M Flow
  | .normal st | .ret st => .ok (.normal st)
  | .goto p st => .ok (.goto p st)
  | .stop st => .ok (.stop st)
  | .back st => .ok (.back st)
  | _ => bad "break outside a loop"

/-- The loop of `cobolrt.perform`. -/
def walk (env : Env) (rec : Run) (b : Option Nat) : List (List Stmt) → Nat → St → M Flow
  | [], _, st => .ok (.stop st)
  | f :: fs, i, st => do
    match ← leave (← block env rec f st) with
    | .goto l st' => rec (.perform l b) st'
    | .normal st' => if some i = b then .ok (.normal st') else walk env rec b fs (i + 1) st'
    | f => .ok f

/-- `except GoBack: pass` -/
def endCall : Flow → M Flow
  | .back st | .normal st => .ok (.normal st)
  | f => .ok f

/-- After one turn of a loop. -/
def next (f : Flow) (again : St → M Flow) : M Flow := match f with
  | .normal st | .cont st => again st
  | .brk st => .ok (.normal st)
  | f => .ok f

def run (env : Env) (funcs : List (List Stmt)) : Nat → Run
  | 0, _, _ => .error .fuel
  | n + 1, .func p, st => match funcs[p]? with
    | some body => do leave (← block env (run env funcs n) body st)
    | none => bad "unknown function"
  | n + 1, .perform a b, st => walk env (run env funcs n) b (funcs.drop a) a st
  | n + 1, .call a b, st => do endCall (← run env funcs n (.perform a (some b)) st)
  | n + 1, .while_ t body, st => do
    if (← eval env st t).truthy then
      next (← block env (run env funcs n) body st) (run env funcs n (.while_ t body))
    else .ok (.normal st)
  | n + 1, .forRange k body, st => match k with
    | 0 => .ok (.normal st)
    | k + 1 => do next (← block env (run env funcs n) body st) (run env funcs n (.forRange k body))

/-- `cobolrt.run(ws, funcs, main)` -/
def Program.exec (p : Program) (fuel : Nat) (i : Input) : M St := do
  let (env, st) ← start p.data i
  finish env (← block env (run env p.funcs fuel) p.main st)

end Python
