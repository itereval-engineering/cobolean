/-
The translator COBOL -> Python, as a Lean function. `Proof/Correct.lean` proves it correct for
every program. Not trusted. For each program, Lean checks that the Python text written by
cobolean/python_writer.py (and read back by cobolean/python_reader.py) is exactly `compile program`.
-/
import Cobol.Semantics
import Python.Semantics

namespace Proof
open Core

mutual
def compE : Cobol.Expr → Python.Expr
  | .num v 0 => .int v
  | .num v (s + 1) => .dec v (s + 1)
  | .str s => .str s
  | .fill s => .all s
  | .none => .none
  | .load m x ix => .attr m x (compEs ix)
  | .add a b => .add (compE a) (compE b)
  | .sub a b => .sub (compE a) (compE b)
  | .mul a b => .mul (compE a) (compE b)
  | .div a b => .call "div" [compE a, compE b]
  | .pow a b => .call "power" [compE a, compE b]
  | .neg a => .neg (compE a)
  | .prim f args => .call f (compEs args)

def compEs : List Cobol.Expr → List Python.Expr
  | [] => []
  | e :: es => compE e :: compEs es
end

mutual
/-- The negation of a condition, pushed to the comparisons. -/
def negate : Cobol.Cond → Cobol.Cond
  | .cmp op a b => .cmp op.neg a b
  | .test e => .not (.test e)
  | .not c => simp c
  | .and a b => .or (negate a) (negate b)
  | .or a b => .and (negate a) (negate b)

def simp : Cobol.Cond → Cobol.Cond
  | .cmp op a b => .cmp op a b
  | .test e => .test e
  | .not c => negate c
  | .and a b => .and (simp a) (simp b)
  | .or a b => .or (simp a) (simp b)
end

def compC : Cobol.Cond → Python.Expr
  | .cmp op a b => .compare op (compE a) (compE b)
  | .test e => compE e
  | .not c => .not (compC c)
  | .and a b => .and (compC a) (compC b)
  | .or a b => .or (compC a) (compC b)

/-- UNTIL c: `while not c`. -/
def compUntil : Option Cobol.Cond → Python.Expr
  | none => .true_
  | some c => compC (negate c)

mutual
/-- No GO TO in the statement itself (PERFORMed paragraphs do not count). -/
def free : Cobol.Stmt → Bool
  | .goto _ => false
  | .tryAssign _ _ _ _ a b => frees a && frees b
  | .ite _ a b => frees a && frees b
  | .effIf _ _ a b => frees a && frees b
  | .loop _ b => frees b
  | .times _ b => frees b
  | _ => true

def frees : List Cobol.Stmt → Bool
  | [] => true
  | s :: r => free s && frees r
end

/-- Calls of the `k + 1` paragraphs from number `i` on, if none of them has a GO TO. -/
def calls : List Bool → Nat → Nat → Option (List Python.Stmt)
  | true :: _, 0, i => some [.callPara i]
  | true :: fs, k + 1, i => (calls fs k (i + 1)).map (.callPara i :: ·)
  | _, _, _ => none

def compPerform (fs : List Bool) (a b : Nat) : List Python.Stmt :=
  if a ≤ b then (calls (fs.drop a) (b - a) a).getD [.perform a b] else [.perform a b]

mutual
def compS (fs : List Bool) : Cobol.Stmt → List Python.Stmt
  | .assign m x ix e => [.assign m x (compEs ix) (compE e)]
  | .tryAssign m x ix e on no => [.tryAssign m x (compEs ix) (compE e) (compB fs on) (compB fs no)]
  | .ite c a b => [.ite (compC (simp c)) (compB fs a) (compB fs b)]
  | .perform a b => compPerform fs a b
  | .loop c body => [.while_ (compUntil c) (compB fs body)]
  | .times n body => [.forRange (compE n) (compB fs body)]
  | .eff f args => [.eff f (compEs args)]
  | .effIf f args a b => [.effIf f (compEs args) (compB fs a) (compB fs b)]
  | .call a b => [.callProg a b]
  | .goback => [.raiseBack]
  | .goto p => [.raiseGoto p]
  | .exitPerform => [.break_]
  | .exitCycle => [.continue_]
  | .exitPara => [.return_]
  | .stop => [.raiseStop]

def compB (fs : List Bool) : List Cobol.Stmt → List Python.Stmt
  | [] => []
  | s :: r => compS fs s ++ compB fs r
end

def compile (p : Cobol.Program) : Python.Program :=
  let fs := p.paras.map frees
  { data := p.data, funcs := p.paras.map (compB fs), main := compPerform fs 0 p.last }

end Proof
