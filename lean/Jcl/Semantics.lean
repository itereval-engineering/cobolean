/-
The model of a JCL job, once its procedures are expanded and its symbols replaced. TRUSTED: it says when each step runs,
and what becomes of its data sets. It follows IBM's z/OS MVS JCL Reference (COND, DISP, IF/THEN/ELSE/ENDIF).

What the programs do is not described here: `World` is any behaviour, so the theorems hold for every one.
-/
namespace Job

inductive Op | gt | ge | eq | lt | le | ne
  deriving DecidableEq, Repr

def Op.holds : Op → Nat → Nat → Bool
  | .gt, a, b => decide (a > b)
  | .ge, a, b => decide (a ≥ b)
  | .eq, a, b => decide (a = b)
  | .lt, a, b => decide (a < b)
  | .le, a, b => decide (a ≤ b)
  | .ne, a, b => decide (a ≠ b)

/-- How a step ended. A step that is bypassed leaves nothing. -/
inductive Ending | code (n : Nat) | abend
  deriving DecidableEq, Repr

/-- What the control statements of a utility ask for. -/
inductive Val | int (n : Int) | str (s : String) | list (xs : List Val)

inductive Program
  | cobol (name : String) (parm : Option String)
  | utility (name : String) (args : List Val)

/-- How a data set is found, and what becomes of it. -/
inductive Mode | new | old | mod | dummy | sysout | data
  deriving DecidableEq, Repr
inductive After | keep | delete | catalog | pass
  /-- MOD without a disposition: a data set that was there stays, one that the step creates goes. -/
  | keepIfThere
  deriving DecidableEq, Repr

/-- A data set as a step sees it, with every default written out. -/
structure Place where
  mode : Mode
  name : String := ""
  after : After := .keep
  afterAbend : After := .keep
  lines : List String := []
  recfm : String := ""
  lrecl : Nat := 0
  library : Bool := false

abbrev Places := List (String × List Place)

/-- Any behaviour of the data sets `σ` and of the programs. -/
structure World (σ : Type) where
  /-- Before the step; `none`: a JCL error. -/
  allocate : Places → σ → Option σ
  /-- The program; `none`: it met a case that its own model does not cover. -/
  run : Program → Places → σ → Option (σ × Ending)
  /-- After the step, for one data set. -/
  dispose : String → Place → After → σ → σ

structure State (σ : Type) where
  files : σ
  /-- The steps that ran, with how they ended. -/
  ends : List (String × Ending) := []

/-- Nothing runs after a JCL error, not even COND=EVEN. -/
inductive Halt | jclError | outsideTheModel
  deriving DecidableEq, Repr

variable {σ : Type}

namespace State
/-- The return codes of the steps that ran and did not abend; of one step if it is named. -/
def codes (st : State σ) (step : String) : List Nat :=
  st.ends.filterMap fun (n, e) => match e with
    | .code c => if step = "" ∨ n = step then some c else none
    | .abend => none
/-- The highest return code, if there is one. -/
def highest (st : State σ) : List Nat :=
  match st.codes "" with
  | [] => []
  | c :: cs => [cs.foldl max c]
def abended (st : State σ) (step : String) : Bool :=
  st.ends.any fun (n, e) => e = .abend ∧ (step = "" ∨ n = step)
def started (st : State σ) (step : String) : Bool :=
  st.ends.any fun (n, _) => n = step
end State

def disposeAll (w : World σ) (e : Ending) : Places → σ → σ
  | [], f => f
  | (dd, ps) :: rest, f =>
    disposeAll w e rest (ps.foldl (fun f p => w.dispose dd p (if e = .abend then p.afterAbend else p.after) f) f)

/-- One step that runs: its data sets are allocated, the program runs, each data set is disposed of. -/
def perform (w : World σ) (name : String) (p : Program) (dds : Places) (st : State σ) : Except Halt (State σ) :=
  match w.allocate dds st.files with
  | none => .error .jclError
  | some f => match w.run p dds f with
    | none => .error .outsideTheModel
    | some (f, e) => .ok { files := disposeAll w e dds f, ends := st.ends ++ [(name, e)] }

end Job

namespace Jcl
open Job

/-- COND: the step is bypassed if `code op return-code` holds, for `step` or for any step before. -/
structure Test where
  code : Nat
  op : Op
  step : String := ""

inductive Expr
  | rc (step : String) (op : Op) (n : Nat)
  | abend (step : String)
  | run (step : String)
  | not (e : Expr)
  | and (a b : Expr)
  | or (a b : Expr)

inductive AfterAbend | no | even | only
  deriving DecidableEq, Repr

inductive Status | omitted | new | old | shr | mod
  deriving DecidableEq, Repr

/-- A DD statement as written. -/
inductive Part
  | dataset (name : String) (temporary : Bool) (status : Status) (normal abnormal : Option After) (recfm : String) (lrecl : Nat)
    (library : Bool)
  | dummy (recfm : String) (lrecl : Nat)
  | sysout (recfm : String) (lrecl : Nat)
  | data (lines : List String)

structure Step where
  name : String
  program : Program
  tests : List Test := []
  afterAbend : AfterAbend := .no
  dds : List (String × List Part)

inductive Stmt
  | step (s : Step)
  | ite (e : Expr) (t f : List Stmt)

structure Job where
  tests : List Test := []
  body : List Stmt

/-! ## The defaults of DISP -/

/-- A temporary data set is never cataloged: it is passed to the next steps. -/
def settle (temporary : Bool) : After → After
  | .keep => if temporary then .pass else .keep
  | .catalog => if temporary then .pass else .catalog
  | a => a

/-- Status omitted: NEW. Normal disposition omitted: DELETE for a new data set, KEEP for one that exists, and with MOD this
depends on whether it exists.
Abnormal disposition omitted: the normal one. -/
def Part.place : Part → Place
  | .dataset name temporary status normal abnormal recfm lrecl library =>
    let mode : Mode := match status with
      | .omitted | .new => .new
      | .old | .shr => .old
      | .mod => .mod
    let omitted : After := match mode with
      | .old => .keep
      | .mod => .keepIfThere
      | _ => .delete
    let after := settle temporary (normal.getD omitted)
    { mode, name, after, afterAbend := (abnormal.map (settle temporary)).getD after, recfm, lrecl, library }
  | .dummy recfm lrecl => { mode := .dummy, recfm, lrecl }
  | .sysout recfm lrecl => { mode := .sysout, recfm, lrecl }
  | .data lines => { mode := .data, lines }

def places (dds : List (String × List Part)) : Places := dds.map fun (n, ps) => (n, ps.map Part.place)

/-! ## When a step runs -/

/-- A test on a step that was bypassed, or that abended, does not hold. -/
def Test.holds (st : State σ) (t : Test) : Bool := (st.codes t.step).any fun rc => t.op.holds t.code rc

def Expr.eval (st : State σ) : Expr → Bool
  | .rc s op n => (if s = "" then st.highest else st.codes s).any fun rc => op.holds rc n
  | .abend s => st.abended s
  | .run s => st.started s
  | .not e => !e.eval st
  | .and a b => a.eval st && b.eval st
  | .or a b => a.eval st || b.eval st

def Expr.testsAbend : Expr → Bool
  | .abend _ => true
  | .rc .. | .run _ => false
  | .not e => e.testsAbend
  | .and a b | .or a b => a.testsAbend || b.testsAbend

/-- `free`: an IF around the step tests ABEND, and so lets it run after an abend. -/
def Step.runs (jobTests : List Test) (free : Bool) (s : Step) (st : State σ) : Bool :=
  !(jobTests.any (·.holds st)) &&
  (match s.afterAbend with
    | .no => free || !st.abended ""
    | .even => true
    | .only => st.abended "") &&
  !(s.tests.any (·.holds st))

mutual
def Stmt.exec (w : World σ) (jobTests : List Test) (free : Bool) : Stmt → State σ → Except Halt (State σ)
  | .step s, st => if s.runs jobTests free st then perform w s.name s.program (places s.dds) st else .ok st
  | .ite e t f, st =>
    if e.eval st then execAll w jobTests (free || e.testsAbend) t st else execAll w jobTests (free || e.testsAbend) f st
def execAll (w : World σ) (jobTests : List Test) (free : Bool) : List Stmt → State σ → Except Halt (State σ)
  | [], st => .ok st
  | s :: rest, st => (s.exec w jobTests free st).bind (execAll w jobTests free rest)
end

def Job.exec (j : Job) (w : World σ) (files : σ) : Except Halt (State σ) := execAll w j.tests false j.body { files }

end Jcl
