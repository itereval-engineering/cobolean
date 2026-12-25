/-
The translator COBOL -> Java, as a Lean function. Not trusted: `Correct.lean` proves it for every
program. `negate`, `simp`, `free` and `calls`-style lemmas on the COBOL side are those of Proof/.
-/
import Proof.Correct
import Java.Semantics

namespace JavaProof
open Core Proof

mutual
def compE : Cobol.Expr → Java.Expr
  | .num v s => .num v s
  | .str s => .str s
  | .fill s => .all s
  | .none => .null
  | .load m x ix => .read m x (compEs ix)
  | .add a b => .plus (compE a) (compE b)
  | .sub a b => .minus (compE a) (compE b)
  | .mul a b => .times (compE a) (compE b)
  | .div a b => .call "div" [compE a, compE b]
  | .pow a b => .call "power" [compE a, compE b]
  | .neg a => .negate (compE a)
  | .prim f args => .call f (compEs args)

def compEs : List Cobol.Expr → List Java.Expr
  | [] => []
  | e :: es => compE e :: compEs es
end

def compC : Cobol.Cond → Java.Cond
  | .cmp op a b => .cmp op (compE a) (compE b)
  | .test e => .test (compE e)
  | .not c => .not (compC c)
  | .and a b => .and (compC a) (compC b)
  | .or a b => .or (compC a) (compC b)

def compUntil : Option Cobol.Cond → Java.Cond
  | none => .forever
  | some c => compC (negate c)

mutual
/-- The statement never gives control to the one that follows. javac calls the rest unreachable
and refuses to compile it, so the translation drops it. -/
def ends : Cobol.Stmt → Bool
  | .goto _ | .goback | .stop | .exitPerform | .exitCycle | .exitPara => true
  | .tryAssign _ _ _ _ a b => endsB a && endsB b
  | .ite _ a b => endsB a && endsB b
  | .effIf _ _ a b => endsB a && endsB b
  | _ => false

def endsB : List Cobol.Stmt → Bool
  | [] => false
  | s :: r => ends s || endsB r
end

def calls : List Bool → Nat → Nat → Option (List Java.Stmt)
  | true :: _, 0, i => some [.callPara i]
  | true :: fs, k + 1, i => (calls fs k (i + 1)).map (.callPara i :: ·)
  | _, _, _ => none

def compPerform (fs : List Bool) (a b : Nat) : List Java.Stmt :=
  if a ≤ b then (calls (fs.drop a) (b - a) a).getD [.perform a b] else [.perform a b]

mutual
def compS (fs : List Bool) : Cobol.Stmt → List Java.Stmt
  | .assign m x ix e => [.set m x (compEs ix) (compE e)]
  | .tryAssign m x ix e on no => [.ifFits m x (compEs ix) (compE e) (compB fs no) (compB fs on)]
  | .ite c [] b => [.ite (compC (negate c)) (compB fs b) []]          -- IF c CONTINUE ELSE b
  | .ite c (s :: a) b => [.ite (compC (simp c)) (compB fs (s :: a)) (compB fs b)]
  | .perform a b => compPerform fs a b
  | .loop c body => [.while_ (compUntil c) (compB fs body)]
  | .times n body => [.forTimes (compE n) (compB fs body)]
  | .eff f args => [.eff f (compEs args)]
  | .effIf f args [] [] => [.eff f (compEs args)]
  | .effIf f args a b => [.effIf f (compEs args) (compB fs a) (compB fs b)]
  | .call a b => [.callProg a b]
  | .goback => [.throwBack]
  | .goto p => [.throwGoto p]
  | .exitPerform => [.break_]
  | .exitCycle => [.continue_]
  | .exitPara => [.return_]
  | .stop => [.throwStop]

def compB (fs : List Bool) : List Cobol.Stmt → List Java.Stmt
  | [] => []
  | s :: r => compS fs s ++ (if ends s then [] else compB fs r)
end

def compile (p : Cobol.Program) : Java.Program :=
  let fs := p.paras.map frees
  { data := p.data, funcs := p.paras.map (compB fs), main := compPerform fs 0 p.last }

end JavaProof
