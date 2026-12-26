/- The model of the Python script that runs a job (runtimes/python/jobrt.py). TRUSTED: it says what `main(job)` does. -/
import Jcl.Semantics

namespace JobScript
open Job

/-- `all_`: `all(rc OP n for rc in job.codes(STEP))`. `any_`: the same with `any`. `highest`: `any(rc OP n for rc in job.highest_code())`. -/
inductive Expr
  | all_ (op : Op) (n : Nat) (step : String)
  | any_ (op : Op) (n : Nat) (step : String)
  | highest (op : Op) (n : Nat)
  | abended (step : String)
  | started (step : String)
  | not (e : Expr)
  | and (a b : Expr)
  | or (a b : Expr)

inductive Stmt
  | step (name : String) (p : Program) (dds : Places)
  | ite (e : Expr) (t f : List Stmt)

structure Script where
  main : List Stmt

variable {σ : Type}

def Expr.eval (st : State σ) : Expr → Bool
  | .all_ op n s => (st.codes s).all fun rc => op.holds rc n
  | .any_ op n s => (st.codes s).any fun rc => op.holds rc n
  | .highest op n => st.highest.any fun rc => op.holds rc n
  | .abended s => st.abended s
  | .started s => st.started s
  | .not e => !e.eval st
  | .and a b => a.eval st && b.eval st
  | .or a b => a.eval st || b.eval st

mutual
def Stmt.exec (w : World σ) : Stmt → State σ → Except Halt (State σ)
  | .step n p dds, st => perform w n p dds st
  | .ite e t f, st => if e.eval st then execAll w t st else execAll w f st
def execAll (w : World σ) : List Stmt → State σ → Except Halt (State σ)
  | [], st => .ok st
  | s :: rest, st => (s.exec w st).bind (execAll w rest)
end

def Script.exec (s : Script) (w : World σ) (files : σ) : Except Halt (State σ) := execAll w s.main { files }

end JobScript
