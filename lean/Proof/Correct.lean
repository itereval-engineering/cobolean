/-
The translator is correct: for EVERY program of the subset, every input and every fuel, the
Python program does exactly what the COBOL program does (`compile_correct`, at the end).
-/
import Proof.Compile

set_option linter.unusedSimpArgs false

namespace Proof
open Core

abbrev ofV := Python.Val.ofV

/-! ## Expressions -/

@[simp] theorem toV_ofV (v : V) : (Python.Val.ofV v).toV = v := by
  unfold Python.Val.ofV; split <;> simp_all [Python.Val.toV]

theorem map_toV_ofV (vs : List V) : (vs.map Python.Val.ofV).map Python.Val.toV = vs := by
  induction vs <;> simp_all

theorem truthy_ofV (v : V) : (Python.Val.ofV v).truthy = Cobol.truth v := by
  unfold Python.Val.ofV; split <;> simp_all [Python.Val.truthy, Cobol.truth]
  split <;> simp_all

theorem add_ofV (a b : V) : Python.pyAdd (.ofV a) (.ofV b) = (Core.add a b).map Python.Val.ofV := by
  rcases a with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ | _ <;> rcases b with ⟨w, _ | t⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.add, V.amount, Python.Val.toV, Python.Val.ofV, Python.pyAdd, bad, Except.map]

theorem sub_ofV (a b : V) : Python.pySub (.ofV a) (.ofV b) = (Core.sub a b).map Python.Val.ofV := by
  rcases a with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ | _ <;> rcases b with ⟨w, _ | t⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.sub, V.amount, Python.Val.toV, Python.Val.ofV, Python.pySub, bad, Except.map]

theorem mul_ofV (a b : V) : Python.pyMul (.ofV a) (.ofV b) = (Core.mul a b).map Python.Val.ofV := by
  rcases a with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ | _ <;> rcases b with ⟨w, _ | t⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.mul, V.amount, Python.Val.toV, Python.Val.ofV, Python.pyMul, bad, Except.map]

theorem neg_ofV (a : V) : Python.pyNeg (.ofV a) = (Core.neg a).map Python.Val.ofV := by
  rcases a with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.neg, V.amount, Python.Val.toV, Python.Val.ofV, Python.pyNeg, bad, Except.map]

theorem cmp_ofV (op : CmpOp) (a b : V) :
    Python.pyCmp op (.ofV a) (.ofV b) = (Core.cmp op a b).map Python.Val.bool := by
  rcases a with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ | _ <;> rcases b with ⟨w, _ | t⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.cmp, Python.Val.toV, Python.Val.ofV, Python.pyCmp, bad, Except.map]

theorem idx_ofV (vs : List V) : Python.pyIdx (vs.map Python.Val.ofV) = Cobol.toIdx vs := by
  induction vs with
  | nil => rfl
  | cons v vs ih =>
    rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;>
      simp [Python.pyIdx, Cobol.toIdx, Python.Val.ofV, ih]

theorem prim_div (env : Env) (st : St) (a b : V) : Core.prim env st "div" [a, b] = div a b := by
  with_unfolding_all rfl
theorem prim_pow (env : Env) (st : St) (a b : V) : Core.prim env st "power" [a, b] = pow a b := by
  with_unfolding_all rfl

mutual
theorem eval_comp (env : Env) (st : St) : (e : Cobol.Expr) →
    Python.eval env st (compE e) = (Cobol.evalE env st e).map Python.Val.ofV
  | .num v 0 => rfl
  | .num v (s + 1) => rfl
  | .str s => rfl
  | .fill s => rfl
  | .none => rfl
  | .load m x ix => by
    simp only [compE, Python.eval, Cobol.evalE, evals_comp env st ix]
    cases Cobol.evalEs env st ix with
    | error e => rfl
    | ok vs =>
      simp only [Except.map, bind, Except.bind, idx_ofV]
      cases Cobol.toIdx vs <;> rfl
  | .add a b => by
    simp only [compE, Python.eval, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;>
      simp [Except.map, bind, Except.bind, add_ofV]
  | .sub a b => by
    simp only [compE, Python.eval, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;>
      simp [Except.map, bind, Except.bind, sub_ofV]
  | .mul a b => by
    simp only [compE, Python.eval, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;>
      simp [Except.map, bind, Except.bind, mul_ofV]
  | .div a b => by
    simp only [compE, Python.eval, Python.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;>
      simp [Except.map, bind, Except.bind, prim_div]
  | .pow a b => by
    simp only [compE, Python.eval, Python.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;>
      simp [Except.map, bind, Except.bind, prim_pow]
  | .neg a => by
    simp only [compE, Python.eval, Cobol.evalE, eval_comp env st a]
    cases Cobol.evalE env st a <;> simp [Except.map, bind, Except.bind, neg_ofV]
  | .prim f args => by
    simp only [compE, Python.eval, Cobol.evalE, evals_comp env st args]
    cases Cobol.evalEs env st args with
    | error e => rfl
    | ok vs => simp only [Except.map, bind, Except.bind, map_toV_ofV]

theorem evals_comp (env : Env) (st : St) : (es : List Cobol.Expr) →
    Python.evals env st (compEs es) = (Cobol.evalEs env st es).map (List.map Python.Val.ofV)
  | [] => rfl
  | e :: es => by
    simp only [compEs, Python.evals, Cobol.evalEs, eval_comp env st e, evals_comp env st es]
    cases Cobol.evalE env st e <;> cases Cobol.evalEs env st es <;>
      simp [Except.map, bind, Except.bind]
end

/-! ## Conditions -/

theorem holds_neg (op : CmpOp) (x y : Int) : op.neg.holds x y = !op.holds x y := by
  cases op <;> simp only [CmpOp.neg, CmpOp.holds] <;> grind

theorem cmpRaw_neg (op : CmpOp) (a b : V) : Core.cmpRaw op.neg a b = (Core.cmpRaw op a b).map (!·) := by
  have e : op.neg.equality = op.equality := by cases op <;> rfl
  unfold Core.cmpRaw; rw [e]
  cases agreed op.equality (ordersOf a b) <;> simp [holds_neg, bad, Except.map]

theorem cmp_neg (op : CmpOp) (a b : V) : Core.cmp op.neg a b = (Core.cmp op a b).map (!·) := by
  rcases a with ⟨v, s⟩ | _ | _ | _ | _ | _ | _ | _ <;> rcases b with ⟨w, t⟩ | _ | _ | _ | _ | _ | _ <;>
    simp [Core.cmp, cmpRaw_neg, holds_neg, bad, Except.map]

mutual
theorem negate_ok (env : Env) (st : St) : (c : Cobol.Cond) →
    Cobol.evalC env st (negate c) = (Cobol.evalC env st c).map (!·)
  | .cmp op a b => by
    simp only [negate, Cobol.evalC, cmp_neg]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;> rfl
  | .test e => by
    simp only [negate, Cobol.evalC]
    cases Cobol.evalE env st e <;> rfl
  | .not c => by
    simp only [negate, Cobol.evalC, simp_ok env st c]
    cases Cobol.evalC env st c <;> simp [Except.map, bind, Except.bind]
  | .and a b => by
    simp only [negate, Cobol.evalC, negate_ok env st a, negate_ok env st b]
    rcases Cobol.evalC env st a with _ | _ | _ <;> cases Cobol.evalC env st b <;>
      simp [Except.map, bind, Except.bind]
  | .or a b => by
    simp only [negate, Cobol.evalC, negate_ok env st a, negate_ok env st b]
    rcases Cobol.evalC env st a with _ | _ | _ <;> cases Cobol.evalC env st b <;>
      simp [Except.map, bind, Except.bind]

theorem simp_ok (env : Env) (st : St) : (c : Cobol.Cond) →
    Cobol.evalC env st (simp c) = Cobol.evalC env st c
  | .cmp op a b => rfl
  | .test e => rfl
  | .not c => by
    simp only [simp, Cobol.evalC, negate_ok env st c]
    cases Cobol.evalC env st c <;> rfl
  | .and a b => by simp only [simp, Cobol.evalC, simp_ok env st a, simp_ok env st b]
  | .or a b => by simp only [simp, Cobol.evalC, simp_ok env st a, simp_ok env st b]
end

theorem evalC_comp (env : Env) (st : St) (c : Cobol.Cond) :
    (Python.eval env st (compC c)).map Python.Val.truthy = Cobol.evalC env st c := by
  induction c with
  | cmp op a b =>
    simp only [compC, Python.eval, Cobol.evalC, eval_comp]
    cases Cobol.evalE env st a with
    | error e => rfl
    | ok v =>
      cases Cobol.evalE env st b with
      | error e => rfl
      | ok w =>
        simp only [Except.map, bind, Except.bind, cmp_ofV]
        cases Core.cmp op v w <;> rfl
  | test e =>
    simp only [compC, Cobol.evalC, eval_comp]
    cases Cobol.evalE env st e <;> simp [Except.map, bind, Except.bind, truthy_ofV]
  | not c ih =>
    simp only [compC, Python.eval, Cobol.evalC, ← ih]
    cases Python.eval env st (compC c) <;> rfl
  | and a b iha ihb =>
    simp only [compC, Python.eval, Cobol.evalC, ← iha, ← ihb]
    cases Python.eval env st (compC a) with
    | error e => rfl
    | ok v =>
      simp only [Except.map, bind, Except.bind]
      cases ht : v.truthy <;> cases Python.eval env st (compC b) <;> simp [ht]
  | or a b iha ihb =>
    simp only [compC, Python.eval, Cobol.evalC, ← iha, ← ihb]
    cases Python.eval env st (compC a) with
    | error e => rfl
    | ok v =>
      simp only [Except.map, bind, Except.bind]
      cases ht : v.truthy <;> cases Python.eval env st (compC b) <;> simp [ht]

theorem assign_comp (env : Env) (st : St) (m : Store) (x : String) (ix : List Cobol.Expr)
    (e : Cobol.Expr) :
    Python.assign env st m x (compEs ix) (compE e) = Cobol.assign env st m x ix e := by
  simp only [Python.assign, Cobol.assign, eval_comp, evals_comp]
  cases Cobol.evalE env st e with
  | error e => rfl
  | ok v =>
    cases Cobol.evalEs env st ix with
    | error e => rfl
    | ok vs => simp only [Except.map, bind, Except.bind, idx_ofV, toV_ofV]

/-! ## Statements -/

theorem block_append (env : Env) (rec : Python.Run) (xs ys : List Python.Stmt) (st : St) :
    Python.block env rec (xs ++ ys) st = (do
      match ← Python.block env rec xs st with
      | .normal st' => Python.block env rec ys st'
      | f => .ok f) := by
  induction xs generalizing st with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.cons_append, Python.block]
    cases Python.step env rec x st with
    | error e => rfl
    | ok f => cases f <;> simp [bind, Except.bind, ih]

theorem block_one (env : Env) (rec : Python.Run) (s : Python.Stmt) (st : St) :
    Python.block env rec [s] st = Python.step env rec s st := by
  simp only [Python.block]
  cases Python.step env rec s st with
  | error e => rfl
  | ok f => cases f <;> rfl

/-- What the two `rec` must share for the blocks to agree. -/
structure Rel (fs : List Bool) (env : Env) (rec : Cobol.Run) (prec : Python.Run) : Prop where
  loop : ∀ c body st, prec (.while_ (compUntil c) (compB fs body)) st = rec (.loop c body) st
  times : ∀ n body st, prec (.forRange n (compB fs body)) st = rec (.times n body) st
  range : ∀ a b st, prec (.perform a b) st = rec (.range a b) st
  call : ∀ a b st, prec (.call a b) st = rec (.call a b) st
  calls : ∀ a b st, Python.block env prec (compPerform fs a b) st = rec (.range a (some b)) st

mutual
theorem step_comp {fs env rec prec} (h : Rel fs env rec prec) : (s : Cobol.Stmt) → (st : St) →
    Python.block env prec (compS fs s) st = Cobol.step env rec s st
  | .assign m x ix e, st => by
    simp only [compS, block_one, Python.step, Cobol.step, assign_comp]
  | .tryAssign m x ix e on no, st => by
    simp only [compS, block_one, Python.step, Cobol.step, assign_comp]
    cases Cobol.assign env st m x ix e with
    | ok st' => exact block_comp h no st'
    | error e => cases e <;> first | rfl | exact block_comp h on st
  | .ite c a b, st => by
    simp only [compS, block_one, Python.step, Cobol.step, block_comp h a, block_comp h b]
    rw [← simp_ok env st c, ← evalC_comp]
    cases Python.eval env st (compC (simp c)) <;> rfl
  | .perform a b, st => by
    simp only [compS, Cobol.step]; exact h.calls a b st
  | .call a b, st => by
    simp only [compS, block_one, Python.step, Cobol.step, h.call]
  | .goback, st => by simp only [compS, block_one, Python.step, Cobol.step]
  | .loop c body, st => by
    simp only [compS, block_one, Python.step, Cobol.step, h.loop]
  | .times n body, st => by
    simp only [compS, block_one, Python.step, Cobol.step, eval_comp]
    cases Cobol.evalE env st n with
    | error e => rfl
    | ok v =>
      rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;>
        simp [Except.map, bind, Except.bind, Python.Val.ofV, h.times]
  | .eff f args, st => by
    simp only [compS, block_one, Python.step, Cobol.step, evals_comp]
    cases Cobol.evalEs env st args with
    | error e => rfl
    | ok vs => simp only [Except.map, bind, Except.bind, map_toV_ofV]
  | .effIf f args a b, st => by
    simp only [compS, block_one, Python.step, Cobol.step, evals_comp, block_comp h a, block_comp h b]
    cases Cobol.evalEs env st args with
    | error e => rfl
    | ok vs => simp only [Except.map, bind, Except.bind, map_toV_ofV]
  | .goto p, st => by simp only [compS, block_one, Python.step, Cobol.step]
  | .exitPerform, st => by simp only [compS, block_one, Python.step, Cobol.step]
  | .exitCycle, st => by simp only [compS, block_one, Python.step, Cobol.step]
  | .exitPara, st => by simp only [compS, block_one, Python.step, Cobol.step]
  | .stop, st => by simp only [compS, block_one, Python.step, Cobol.step]

theorem block_comp {fs env rec prec} (h : Rel fs env rec prec) : (b : List Cobol.Stmt) → (st : St) →
    Python.block env prec (compB fs b) st = Cobol.block env rec b st
  | [], st => rfl
  | s :: r, st => by
    simp only [compB, block_append, Cobol.block, step_comp h s st]
    cases Cobol.step env rec s st with
    | error e => rfl
    | ok f => cases f <;> simp [bind, Except.bind, block_comp h r]
end

/-! ## Paragraphs without GO TO do not jump -/

def NoJump (x : M Flow) : Prop := ∀ l st, x ≠ .ok (.goto l st)

def jobFree : Cobol.Job → Bool
  | .range _ _ => true
  | .loop _ b => frees b
  | .times _ b => frees b
  | .call _ _ => true

mutual
theorem step_free {env rec} (h : ∀ j st, jobFree j → NoJump (rec j st)) : (s : Cobol.Stmt) →
    (st : St) → free s = true → NoJump (Cobol.step env rec s st)
  | .assign m x ix e, st, _ => by
    simp only [Cobol.step]; cases Cobol.assign env st m x ix e <;> simp [NoJump, bind, Except.bind]
  | .tryAssign m x ix e on no, st, hf => by
    simp only [free, Bool.and_eq_true] at hf
    simp only [Cobol.step]
    cases Cobol.assign env st m x ix e with
    | ok st' => exact block_free h no st' hf.2
    | error e => cases e <;> first | exact block_free h on st hf.1 | simp [NoJump]
  | .ite c a b, st, hf => by
    simp only [free, Bool.and_eq_true] at hf
    simp only [Cobol.step]
    rcases Cobol.evalC env st c with _ | _ | _
    · simp [NoJump, bind, Except.bind]
    · simpa [bind, Except.bind] using block_free h b st hf.2
    · simpa [bind, Except.bind] using block_free h a st hf.1
  | .perform a b, st, _ => by simp only [Cobol.step]; exact h _ st rfl
  | .call a b, st, _ => by simp only [Cobol.step]; exact h _ st rfl
  | .goback, st, _ => by simp [Cobol.step, NoJump]
  | .loop c body, st, hf => by
    simp only [Cobol.step]; exact h _ st (by simpa [jobFree, free] using hf)
  | .times n body, st, hf => by
    simp only [Cobol.step]
    cases Cobol.evalE env st n with
    | error e => simp [NoJump, bind, Except.bind]
    | ok v =>
      rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;> simp only [bind, Except.bind] <;>
        first
          | exact h _ st (by simpa [jobFree, free] using hf)
          | simp [NoJump, bad]
  | .eff f args, st, _ => by
    simp only [Cobol.step]
    cases Cobol.evalEs env st args with
    | error e => simp [NoJump, bind, Except.bind]
    | ok vs =>
      simp only [bind, Except.bind]
      cases effect env f vs st <;> simp [NoJump]
  | .effIf f args a b, st, hf => by
    simp only [free, Bool.and_eq_true] at hf
    simp only [Cobol.step]
    cases Cobol.evalEs env st args with
    | error e => simp [NoJump, bind, Except.bind]
    | ok vs =>
      simp only [bind, Except.bind]
      cases effect env f vs st with
      | error e => simp [NoJump]
      | ok r =>
        simp only
        split
        · exact block_free h a _ hf.1
        · exact block_free h b _ hf.2
  | .goto p, st, hf => by simp [free] at hf
  | .exitPerform, st, _ => by simp [Cobol.step, NoJump]
  | .exitCycle, st, _ => by simp [Cobol.step, NoJump]
  | .exitPara, st, _ => by simp [Cobol.step, NoJump]
  | .stop, st, _ => by simp [Cobol.step, NoJump]

theorem block_free {env rec} (h : ∀ j st, jobFree j → NoJump (rec j st)) : (b : List Cobol.Stmt) →
    (st : St) → frees b = true → NoJump (Cobol.block env rec b st)
  | [], st, _ => by simp [Cobol.block, NoJump]
  | s :: r, st, hf => by
    simp only [frees, Bool.and_eq_true] at hf
    have hs := step_free (env := env) h s st hf.1
    simp only [Cobol.block]
    cases hx : Cobol.step env rec s st with
    | error e => simp [NoJump, bind, Except.bind]
    | ok f =>
      cases f with
      | normal st' => simpa [bind, Except.bind] using block_free h r st' hf.2
      | goto l st' => exact absurd hx (hs l st')
      | _ => simp [NoJump, bind, Except.bind]
end

theorem next_free {f : Flow} {again : St → M Flow} (hf : ∀ l st, f ≠ .goto l st)
    (ha : ∀ st, NoJump (again st)) : NoJump (Cobol.next f again) := by
  cases f <;> simp only [Cobol.next] <;> first
    | exact ha _
    | exact absurd rfl (hf _ _)
    | simp [NoJump]

theorem walk_free {env rec} (h : ∀ a b st, NoJump (rec (.range a b) st)) (b : Option Nat) :
    ∀ ps i st, NoJump (Cobol.walk env rec b ps i st) := by
  intro ps
  induction ps with
  | nil => intro i st; simp [Cobol.walk, NoJump]
  | cons p ps ih =>
    intro i st
    simp only [Cobol.walk]
    cases Cobol.block env rec p st with
    | error e => simp [NoJump, bind, Except.bind]
    | ok f =>
      cases f <;> simp only [bind, Except.bind] <;> first
        | exact h _ _ _
        | (split <;> first | exact ih _ _ | simp [NoJump])
        | simp [NoJump, bad]

theorem run_free (env : Env) (paras : List (List Cobol.Stmt)) :
    ∀ n j st, jobFree j → NoJump (Cobol.run env paras n j st) := by
  intro n
  induction n with
  | zero => intro j st _; simp [Cobol.run, NoJump]
  | succ n ih =>
    intro j st hj
    cases j with
    | range a b => exact walk_free (fun a b st => ih _ st rfl) b _ _ _
    | call a b =>
      simp only [Cobol.run]
      have hr := ih (.range a (some b)) st rfl
      cases hx : Cobol.run env paras n (.range a (some b)) st with
      | error e => simp [NoJump, bind, Except.bind]
      | ok f =>
        cases f with
        | goto l st' => exact absurd hx (hr l st')
        | _ => simp [NoJump, bind, Except.bind, Cobol.endCall]
    | loop c body =>
      simp only [Cobol.run]
      rcases Cobol.done env st c with _ | _ | _
      · simp [NoJump, bind, Except.bind]
      · have hb := block_free (env := env) ih body st hj
        cases hx : Cobol.block env (Cobol.run env paras n) body st with
        | error e => simp [NoJump, bind, Except.bind]
        | ok f =>
          simpa [bind, Except.bind] using
            next_free (fun l st' e => hb l st' (by rw [hx, e])) (fun st => ih (.loop c body) st hj)
      · simp [NoJump, bind, Except.bind]
    | times k body =>
      cases k with
      | zero => simp [Cobol.run, NoJump]
      | succ k =>
        simp only [Cobol.run]
        have hb := block_free (env := env) ih body st hj
        cases hx : Cobol.block env (Cobol.run env paras n) body st with
        | error e => simp [NoJump, bind, Except.bind]
        | ok f =>
          simpa [bind, Except.bind] using
            next_free (fun l st' e => hb l st' (by rw [hx, e])) (fun st => ih (.times k body) st hj)

/-! ## Runs -/

theorem next_eq (f : Flow) (g h : St → M Flow) (e : ∀ st, g st = h st) :
    Python.next f g = Cobol.next f h := by
  cases f <;> simp [Python.next, Cobol.next, e]

theorem walk_comp {fs env rec prec} (h : Rel fs env rec prec) (b : Option Nat) :
    ∀ ps i st, Python.walk env prec b (ps.map (compB fs)) i st = Cobol.walk env rec b ps i st := by
  intro ps
  induction ps with
  | nil => intro i st; rfl
  | cons p ps ih =>
    intro i st
    simp only [List.map_cons, Python.walk, Cobol.walk, block_comp h]
    cases Cobol.block env rec p st with
    | error e => rfl
    | ok f => cases f <;> simp [bind, Except.bind, Python.leave, h.range, ih, bad]

/-- A sequence of calls does what `walk` does. `b = some (i + k)`, or `none` when the calls go
to the end of the program (then `walk` stops where the calls just end). -/
theorem calls_walk {fs env rec prec} (h : Rel fs env rec prec)
    (hr : ∀ j st, jobFree j → NoJump (rec j st)) {prec' : Python.Run}
    (all : List (List Cobol.Stmt))
    (hc : ∀ i body st, all[i]? = some body →
      prec' (.func i) st = (Python.block env prec (compB fs body) st).bind Python.leave) :
    ∀ k i ps cs st, all.drop i = ps → calls (ps.map frees) k i = some cs →
      Python.block env prec' cs st = Cobol.walk env rec (some (i + k)) ps i st := by
  intro k
  induction k with
  | zero =>
    intro i ps cs st hp hcs
    cases ps with
    | nil => simp [calls] at hcs
    | cons p ps =>
      cases hf : frees p <;> simp only [List.map_cons, hf, calls] at hcs
      · simp at hcs
      · injection hcs with hcs; subst hcs
        have hi : all[i]? = some p := by
          have := congrArg (·[0]?) hp; simpa using this
        have hb := block_free (env := env) hr p st hf
        rw [block_one]
        simp only [Python.step, hc i p st hi, Cobol.walk, block_comp h]
        cases hx : Cobol.block env rec p st with
        | error e => rfl
        | ok f =>
          cases f <;> simp_all [bind, Except.bind, Python.leave, bad, NoJump]
  | succ k ih =>
    intro i ps cs st hp hcs
    cases ps with
    | nil => simp [calls] at hcs
    | cons p ps =>
      cases hf : frees p <;> simp only [List.map_cons, hf, calls] at hcs
      · simp at hcs
      · cases hq : calls (ps.map frees) k (i + 1) with
        | none => simp [hq] at hcs
        | some qs =>
          simp only [hq, Option.map_some, Option.some.injEq] at hcs; subst hcs
          have hi : all[i]? = some p := by
            have := congrArg (·[0]?) hp; simpa using this
          have hd : all.drop (i + 1) = ps := by
            have := congrArg (List.drop 1) hp; simpa [Nat.add_comm] using this
          have hb := block_free (env := env) hr p st hf
          simp only [Python.block, Python.step, hc i p st hi, Cobol.walk, block_comp h]
          have hne : (some i = some (i + (k + 1))) = False := by simp
          have ih' := fun st' => ih (i + 1) ps qs st' hd hq
          rw [show i + 1 + k = i + (k + 1) by omega] at ih'
          cases hx : Cobol.block env rec p st with
          | error e => rfl
          | ok f =>
            cases f <;> simp_all [bind, Except.bind, Python.leave, bad, NoJump]

theorem run_comp (env : Env) (paras : List (List Cobol.Stmt)) :
    ∀ n, Rel (paras.map frees) env (Cobol.run env paras n)
      (Python.run env (paras.map (compB (paras.map frees))) n) := by
  intro n
  have callsRel : ∀ m, (∀ a b st, Python.run env (paras.map (compB (paras.map frees))) m (.perform a b) st
        = Cobol.run env paras m (.range a b) st) →
      (∀ a b cs st, a ≤ b → calls ((paras.map frees).drop a) (b - a) a = some cs →
        Python.block env (Python.run env (paras.map (compB (paras.map frees))) m) cs st
          = Cobol.run env paras m (.range a (some b)) st) →
      ∀ a b st, Python.block env (Python.run env (paras.map (compB (paras.map frees))) m)
        (compPerform (paras.map frees) a b) st = Cobol.run env paras m (.range a (some b)) st := by
    intro m hr hcs a b st
    unfold compPerform
    split
    · rename_i hab
      cases hq : calls ((paras.map frees).drop a) (b - a) a with
      | none => simp only [Option.getD_none, block_one, Python.step, hr]
      | some cs => exact hcs a b cs st hab hq
    · simp only [block_one, Python.step, hr]
  induction n with
  | zero =>
    refine ⟨fun _ _ _ => rfl, fun _ _ _ => rfl, fun _ _ _ => rfl, fun _ _ _ => rfl, ?_⟩
    refine callsRel 0 (fun _ _ _ => rfl) ?_
    intro a b cs st _ hq
    cases hd : (paras.map frees).drop a with
    | nil => simp [hd, calls] at hq
    | cons f r =>
      cases f with
      | false => simp [hd, calls] at hq
      | true =>
        cases hk : b - a with
        | zero => simp only [hd, hk, calls, Option.some.injEq] at hq; subst hq; rfl
        | succ k =>
          cases hz : calls r k (a + 1) with
          | none => simp [hd, hk, calls, hz] at hq
          | some qs => simp only [hd, hk, calls, hz, Option.map_some, Option.some.injEq] at hq; subst hq; rfl
  | succ n ih =>
    have hrange : ∀ a b st, Python.run env (paras.map (compB (paras.map frees))) (n + 1) (.perform a b) st
        = Cobol.run env paras (n + 1) (.range a b) st := by
      intro a b st
      simp only [Python.run, Cobol.run, ← List.map_drop, walk_comp ih]
    refine ⟨?_, ?_, hrange, ?_, callsRel (n + 1) hrange ?_⟩
    · intro c body st
      simp only [Python.run, Cobol.run, block_comp ih]
      cases c with
      | none =>
        simp only [compUntil, Python.eval, Cobol.done, bind, Except.bind, Python.Val.truthy, ite_true]
        cases Cobol.block env (Cobol.run env paras n) body st with
        | error e => rfl
        | ok f => simpa [compUntil] using next_eq f _ _ (fun st => ih.loop none body st)
      | some c =>
        have hc := evalC_comp env st (negate c)
        rw [negate_ok] at hc
        simp only [compUntil, Cobol.done]
        cases hx : Cobol.evalC env st c with
        | error e =>
          rw [hx] at hc
          cases hy : Python.eval env st (compC (negate c)) with
          | error e' => rw [hy] at hc; simp [Except.map] at hc; subst hc; rfl
          | ok v => rw [hy] at hc; simp [Except.map] at hc
        | ok t =>
          rw [hx] at hc
          cases hy : Python.eval env st (compC (negate c)) with
          | error e' => rw [hy] at hc; simp [Except.map] at hc
          | ok v =>
            rw [hy] at hc; simp only [Except.map, Except.ok.injEq] at hc
            simp only [bind, Except.bind, hc]
            cases t
            · simp only [Bool.not_false, ite_true]
              cases Cobol.block env (Cobol.run env paras n) body st with
              | error e => rfl
              | ok f => simpa [compUntil] using next_eq f _ _ (fun st => ih.loop (some c) body st)
            · rfl
    · intro k body st
      cases k with
      | zero => rfl
      | succ k =>
        simp only [Python.run, Cobol.run, block_comp ih]
        cases Cobol.block env (Cobol.run env paras n) body st with
        | error e => rfl
        | ok f => simpa [bind, Except.bind] using next_eq f _ _ (fun st => ih.times k body st)
    · intro a b st
      simp only [Python.run, Cobol.run, ih.range]
      cases Cobol.run env paras n (.range a (some b)) st with
      | error e => rfl
      | ok f => cases f <;> rfl
    · intro a b cs st hab hq
      rw [← List.map_drop] at hq
      have := calls_walk ih (run_free env paras n)
        (prec' := Python.run env (paras.map (compB (paras.map frees))) (n + 1)) paras
        (by intro i body st hi
            simp only [Python.run, List.getElem?_map, hi, Option.map_some]; rfl)
        (b - a) a (paras.drop a) cs st rfl hq
      rw [this, show a + (b - a) = b by omega]
      simp only [Cobol.run]

/-! ## Whole programs -/

/-- **The translator is correct.** For every program of the subset, every input and every bound
on the length of the run, the translated Python program gives exactly the result of the COBOL
program: same final screen, files and storage, or the same reason to stop. -/
theorem compile_correct (p : Cobol.Program) (fuel : Nat) (i : Input) :
    (compile p).exec fuel i = p.exec fuel i := by
  simp only [Python.Program.exec, Cobol.Program.exec, compile]
  cases start p.data i with
  | error e => rfl
  | ok r =>
    obtain ⟨env, st⟩ := r
    simp only [bind, Except.bind, (run_comp env p.paras fuel).calls]

end Proof
