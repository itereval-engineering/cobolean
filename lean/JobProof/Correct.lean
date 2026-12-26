/- The translation of a job into a script, and the proof that it keeps the behaviour of every job. Checked by Lean, not trusted. -/
import JobScript.Semantics

namespace JobProof
open Job

/-- `code op rc` bypasses the step, so the step runs when this holds: the test, turned around and denied. -/
def deny : Op → Op
  | .gt => .ge
  | .ge => .gt
  | .eq => .ne
  | .lt => .le
  | .le => .lt
  | .ne => .eq

def test (t : Jcl.Test) : JobScript.Expr := .all_ (deny t.op) t.code t.step

def expr : Jcl.Expr → JobScript.Expr
  | .rc s op n => if s = "" then .highest op n else .any_ op n s
  | .abend s => .abended s
  | .run s => .started s
  | .not e => .not (expr e)
  | .and a b => .and (expr a) (expr b)
  | .or a b => .or (expr a) (expr b)

/-- What has to hold for the step to run. -/
def conditions (jobTests : List Jcl.Test) (free : Bool) (s : Jcl.Step) : List JobScript.Expr :=
  jobTests.map test ++
  (match s.afterAbend with
    | .no => if free then [] else [.not (.abended "")]
    | .even => []
    | .only => [.abended ""]) ++
  s.tests.map test

def guarded (body : JobScript.Stmt) : List JobScript.Expr → JobScript.Stmt
  | [] => body
  | e :: es => .ite (es.foldl .and e) [body] []

mutual
def stmt (jobTests : List Jcl.Test) (free : Bool) : Jcl.Stmt → JobScript.Stmt
  | .step s => guarded (.step s.name s.program (Jcl.places s.dds)) (conditions jobTests free s)
  | .ite e t f => .ite (expr e) (block jobTests (free || e.testsAbend) t) (block jobTests (free || e.testsAbend) f)
def block (jobTests : List Jcl.Test) (free : Bool) : List Jcl.Stmt → List JobScript.Stmt
  | [] => []
  | s :: rest => stmt jobTests free s :: block jobTests free rest
end

def compile (j : Jcl.Job) : JobScript.Script := { main := block j.tests false j.body }

/-! ## Correctness -/

variable {σ : Type}

theorem deny_holds (op : Op) (a b : Nat) : (deny op).holds b a = !op.holds a b := by
  cases op <;> simp only [deny, Op.holds] <;> rw [Bool.eq_iff_iff] <;> simp <;> omega

theorem test_eval (st : State σ) (t : Jcl.Test) : (test t).eval st = !t.holds st := by
  simp [test, JobScript.Expr.eval, Jcl.Test.holds, deny_holds, List.all_eq_not_any_not]

theorem expr_eval (st : State σ) (e : Jcl.Expr) : (expr e).eval st = e.eval st := by
  induction e with
  | rc s op n => by_cases h : s = "" <;> simp [expr, h, JobScript.Expr.eval, Jcl.Expr.eval]
  | abend | run => rfl
  | not e ih => simp [expr, JobScript.Expr.eval, Jcl.Expr.eval, ih]
  | and a b iha ihb => simp [expr, JobScript.Expr.eval, Jcl.Expr.eval, iha, ihb]
  | or a b iha ihb => simp [expr, JobScript.Expr.eval, Jcl.Expr.eval, iha, ihb]

theorem tests_eval (st : State σ) (ts : List Jcl.Test) : (ts.map test).all (·.eval st) = !ts.any (·.holds st) := by
  induction ts with
  | nil => rfl
  | cons t ts ih => simp only [List.map_cons, List.all_cons, List.any_cons, ih, test_eval, Bool.not_or]

theorem conditions_eval (st : State σ) (jt : List Jcl.Test) (free : Bool) (s : Jcl.Step) :
    (conditions jt free s).all (·.eval st) = s.runs jt free st := by
  simp only [conditions, List.all_append, tests_eval, Jcl.Step.runs]
  cases s.afterAbend <;> cases free <;> simp [JobScript.Expr.eval]

theorem fold_eval (st : State σ) (es : List JobScript.Expr) (e : JobScript.Expr) :
    (es.foldl .and e).eval st = (e.eval st && es.all (·.eval st)) := by
  induction es generalizing e with
  | nil => simp
  | cons x xs ih => simp [ih, JobScript.Expr.eval, Bool.and_assoc]

theorem guarded_exec (w : World σ) (body : JobScript.Stmt) (es : List JobScript.Expr) (st : State σ) :
    (guarded body es).exec w st = if es.all (·.eval st) then body.exec w st else .ok st := by
  cases es with
  | nil => simp [guarded]
  | cons e es =>
    simp only [guarded, JobScript.Stmt.exec, fold_eval, List.all_cons, JobScript.execAll]
    show (if _ then (body.exec w st).bind (fun x => .ok x) else _) = _
    congr 1
    cases body.exec w st <;> rfl

mutual
theorem stmt_exec (w : World σ) (jt : List Jcl.Test) (free : Bool) (s : Jcl.Stmt) (st : State σ) :
    (stmt jt free s).exec w st = s.exec w jt free st := by
  cases s with
  | step s => simp only [stmt, guarded_exec, conditions_eval, JobScript.Stmt.exec, Jcl.Stmt.exec]
  | ite e t f => simp only [stmt, JobScript.Stmt.exec, Jcl.Stmt.exec, expr_eval, block_exec w jt _ t, block_exec w jt _ f]
theorem block_exec (w : World σ) (jt : List Jcl.Test) (free : Bool) (b : List Jcl.Stmt) (st : State σ) :
    JobScript.execAll w (block jt free b) st = Jcl.execAll w jt free b st := by
  cases b with
  | nil => rfl
  | cons s rest =>
    simp only [block, JobScript.execAll, Jcl.execAll, stmt_exec w jt free s]
    cases s.exec w jt free st with
    | error => rfl
    | ok st' => exact block_exec w jt free rest st'
end

/-- **The translation of a job is correct.** Whatever the programs do and whatever the data sets hold, the script runs the
same steps in the same order, on the same data sets, and leaves the same return codes and files, or stops for the same reason. -/
theorem compile_correct (j : Jcl.Job) (w : World σ) (files : σ) : (compile j).exec w files = j.exec w files :=
  block_exec w j.tests false j.body { files }

end JobProof
