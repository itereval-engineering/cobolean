/-
The translator to Java is correct: for EVERY program of the subset, every input and every fuel, the
Java program does exactly what the COBOL program does (`compile_correct`, at the end).
-/
import JavaProof.Compile

set_option linter.unusedSimpArgs false

namespace JavaProof
open Core Proof

theorem idx_eq (vs : List V) : Java.idx vs = Cobol.toIdx vs := by
  induction vs with
  | nil => rfl
  | cons v vs ih =>
    rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;> simp [Java.idx, Cobol.toIdx, ih]

mutual
theorem eval_comp (env : Env) (st : St) : (e : Cobol.Expr) →
    Java.eval env st (compE e) = Cobol.evalE env st e
  | .num _ _ | .str _ | .fill _ | .none => rfl
  | .load m x ix => by simp only [compE, Java.eval, Cobol.evalE, evals_comp env st ix, idx_eq]
  | .add a b | .sub a b | .mul a b => by
    simp only [compE, Java.eval, Cobol.evalE, eval_comp env st a, eval_comp env st b]
  | .div a b => by
    simp only [compE, Java.eval, Java.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;> simp [bind, Except.bind, prim_div]
  | .pow a b => by
    simp only [compE, Java.eval, Java.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;> simp [bind, Except.bind, prim_pow]
  | .neg a => by simp only [compE, Java.eval, Cobol.evalE, eval_comp env st a]
  | .prim f args => by simp only [compE, Java.eval, Cobol.evalE, evals_comp env st args]

theorem evals_comp (env : Env) (st : St) : (es : List Cobol.Expr) →
    Java.evals env st (compEs es) = Cobol.evalEs env st es
  | [] => rfl
  | e :: es => by simp only [compEs, Java.evals, Cobol.evalEs, eval_comp env st e, evals_comp env st es]
end

theorem isTrue_eq (v : V) : Java.isTrue v = Cobol.truth v := by cases v <;> rfl

theorem evalC_comp (env : Env) (st : St) (c : Cobol.Cond) :
    Java.evalC env st (compC c) = Cobol.evalC env st c := by
  induction c with
  | cmp op a b => simp only [compC, Java.evalC, Cobol.evalC, eval_comp]
  | test e => simp only [compC, Java.evalC, Cobol.evalC, eval_comp, isTrue_eq]
  | not c ih => simp only [compC, Java.evalC, Cobol.evalC, ih]
  | and a b iha ihb => simp only [compC, Java.evalC, Cobol.evalC, iha, ihb]
  | or a b iha ihb => simp only [compC, Java.evalC, Cobol.evalC, iha, ihb]

theorem assign_comp (env : Env) (st : St) (m : Store) (x : String) (ix : List Cobol.Expr)
    (e : Cobol.Expr) : Java.set env st m x (compEs ix) (compE e) = Cobol.assign env st m x ix e := by
  simp only [Java.set, Cobol.assign, eval_comp, evals_comp, idx_eq]

/-! ## Dropped code is never reached -/

def NoFall (x : M Flow) : Prop := ∀ st, x ≠ .ok (.normal st)

mutual
theorem step_ends {env rec} : (s : Cobol.Stmt) → (st : St) → ends s = true →
    NoFall (Cobol.step env rec s st)
  | .goto _, st, _ | .goback, st, _ | .stop, st, _ | .exitPerform, st, _ | .exitCycle, st, _
  | .exitPara, st, _ => by simp [Cobol.step, NoFall]
  | .tryAssign m x ix e on no, st, h => by
    simp only [ends, Bool.and_eq_true] at h
    simp only [Cobol.step]
    cases Cobol.assign env st m x ix e with
    | ok st' => exact block_ends no st' h.2
    | error e => cases e <;> first | exact block_ends on st h.1 | simp [NoFall]
  | .ite c a b, st, h => by
    simp only [ends, Bool.and_eq_true] at h
    simp only [Cobol.step]
    rcases Cobol.evalC env st c with _ | _ | _
    · simp [NoFall, bind, Except.bind]
    · simpa [bind, Except.bind] using block_ends b st h.2
    · simpa [bind, Except.bind] using block_ends a st h.1
  | .effIf f args a b, st, h => by
    simp only [ends, Bool.and_eq_true] at h
    simp only [Cobol.step]
    cases Cobol.evalEs env st args with
    | error e => simp [NoFall, bind, Except.bind]
    | ok vs =>
      simp only [bind, Except.bind]
      cases effect env f vs st with
      | error e => simp [NoFall]
      | ok r =>
        simp only
        split
        · exact block_ends a _ h.1
        · exact block_ends b _ h.2
  | .assign .., _, h | .perform .., _, h | .loop .., _, h | .times .., _, h | .eff .., _, h
  | .call .., _, h => by simp [ends] at h

theorem block_ends {env rec} : (b : List Cobol.Stmt) → (st : St) → endsB b = true →
    NoFall (Cobol.block env rec b st)
  | [], _, h => by simp [endsB] at h
  | s :: r, st, h => by
    simp only [endsB, Bool.or_eq_true] at h
    simp only [Cobol.block]
    cases hx : Cobol.step env rec s st with
    | error e => simp [NoFall, bind, Except.bind]
    | ok f =>
      cases f with
      | normal st' =>
        rcases h with h | h
        · exact absurd hx (step_ends s st h st')
        · simpa [bind, Except.bind] using block_ends r st' h
      | _ => simp [NoFall, bind, Except.bind]
end

/-! ## Statements -/

theorem block_append (env : Env) (rec : Java.Run) (xs ys : List Java.Stmt) (st : St) :
    Java.block env rec (xs ++ ys) st = (do
      match ← Java.block env rec xs st with
      | .normal st' => Java.block env rec ys st'
      | f => .ok f) := by
  induction xs generalizing st with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.cons_append, Java.block]
    cases Java.step env rec x st with
    | error e => rfl
    | ok f => cases f <;> simp [bind, Except.bind, ih]

theorem block_one (env : Env) (rec : Java.Run) (s : Java.Stmt) (st : St) :
    Java.block env rec [s] st = Java.step env rec s st := by
  simp only [Java.block]
  cases Java.step env rec s st with
  | error e => rfl
  | ok f => cases f <;> rfl

/-- What the two `rec` must share for the blocks to agree. -/
structure Rel (fs : List Bool) (env : Env) (rec : Cobol.Run) (prec : Java.Run) : Prop where
  loop : ∀ c body st, prec (.while_ (compUntil c) (compB fs body)) st = rec (.loop c body) st
  times : ∀ n body st, prec (.forTimes n (compB fs body)) st = rec (.times n body) st
  range : ∀ a b st, prec (.perform a b) st = rec (.range a b) st
  call : ∀ a b st, prec (.call a b) st = rec (.call a b) st
  calls : ∀ a b st, Java.block env prec (compPerform fs a b) st = rec (.range a (some b)) st

mutual
theorem step_comp {fs env rec prec} (h : Rel fs env rec prec) : (s : Cobol.Stmt) → (st : St) →
    Java.block env prec (compS fs s) st = Cobol.step env rec s st
  | .assign m x ix e, st => by
    simp only [compS, block_one, Java.step, Cobol.step, assign_comp]
  | .tryAssign m x ix e on no, st => by
    simp only [compS, block_one, Java.step, Cobol.step, assign_comp]
    cases Cobol.assign env st m x ix e with
    | ok st' => exact block_comp h no st'
    | error e => cases e <;> first | rfl | exact block_comp h on st
  | .ite c [] b, st => by
    simp only [compS, block_one, Java.step, Cobol.step, block_comp h b, evalC_comp, negate_ok]
    rcases Cobol.evalC env st c with _ | _ | _ <;> rfl
  | .ite c (s :: a) b, st => by
    simp only [compS, block_one, Java.step, Cobol.step, block_comp h (s :: a), block_comp h b,
      evalC_comp, simp_ok]
  | .perform a b, st => by
    simp only [compS, Cobol.step]; exact h.calls a b st
  | .loop c body, st => by
    simp only [compS, block_one, Java.step, Cobol.step, h.loop]
  | .times n body, st => by
    simp only [compS, block_one, Java.step, Cobol.step, eval_comp]
    cases Cobol.evalE env st n with
    | error e => rfl
    | ok v =>
      rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;> simp [bind, Except.bind, h.times]
  | .eff f args, st => by
    simp only [compS, block_one, Java.step, Cobol.step, evals_comp]
  | .effIf f args [] [], st => by
    simp only [compS, block_one, Java.step, Cobol.step, evals_comp]
    cases Cobol.evalEs env st args with
    | error e => rfl
    | ok vs =>
      simp only [bind, Except.bind]
      cases effect env f vs st with
      | error e => rfl
      | ok r => simp [Cobol.block]
  | .effIf f args (s :: a) b, st => by
    simp only [compS, block_one, Java.step, Cobol.step, evals_comp, block_comp h (s :: a), block_comp h b]
  | .effIf f args [] (s :: b), st => by
    simp only [compS, block_one, Java.step, Cobol.step, evals_comp, block_comp h [], block_comp h (s :: b)]
  | .call a b, st => by simp only [compS, block_one, Java.step, Cobol.step, h.call]
  | .goback, st | .goto p, st | .exitPerform, st | .exitCycle, st | .exitPara, st | .stop, st => by
    simp only [compS, block_one, Java.step, Cobol.step]

theorem block_comp {fs env rec prec} (h : Rel fs env rec prec) : (b : List Cobol.Stmt) → (st : St) →
    Java.block env prec (compB fs b) st = Cobol.block env rec b st
  | [], st => rfl
  | s :: r, st => by
    have he := step_ends (env := env) (rec := rec) s st
    simp only [compB, block_append, Cobol.block, step_comp h s st]
    cases hx : Cobol.step env rec s st with
    | error e => rfl
    | ok f =>
      cases f with
      | normal st' =>
        cases hs : ends s with
        | true => exact absurd hx (he hs st')
        | false => simp [bind, Except.bind, block_comp h r]
      | _ => simp [bind, Except.bind]
end

/-! ## Runs -/

theorem next_eq (f : Flow) (g h : St → M Flow) (e : ∀ st, g st = h st) :
    Java.next f g = Cobol.next f h := by
  cases f <;> simp [Java.next, Cobol.next, e]

theorem walk_comp {fs env rec prec} (h : Rel fs env rec prec) (b : Option Nat) :
    ∀ ps i st, Java.walk env prec b (ps.map (compB fs)) i st = Cobol.walk env rec b ps i st := by
  intro ps
  induction ps with
  | nil => intro i st; rfl
  | cons p ps ih =>
    intro i st
    simp only [List.map_cons, Java.walk, Cobol.walk, block_comp h]
    cases Cobol.block env rec p st with
    | error e => rfl
    | ok f => cases f <;> simp [bind, Except.bind, Java.leave, h.range, ih, bad]

/-- A sequence of calls does what `walk` does. `b = some (i + k)`, or `none` when the calls go
to the end of the program (then `walk` stops where the calls just end). -/
theorem calls_walk {fs env rec prec} (h : Rel fs env rec prec)
    (hr : ∀ j st, jobFree j → NoJump (rec j st)) {prec' : Java.Run}
    (all : List (List Cobol.Stmt))
    (hc : ∀ i body st, all[i]? = some body →
      prec' (.func i) st = (Java.block env prec (compB fs body) st).bind Java.leave) :
    ∀ k i ps cs st, all.drop i = ps → calls (ps.map frees) k i = some cs →
      Java.block env prec' cs st = Cobol.walk env rec (some (i + k)) ps i st := by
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
        simp only [Java.step, hc i p st hi, Cobol.walk, block_comp h]
        cases hx : Cobol.block env rec p st with
        | error e => rfl
        | ok f =>
          cases f <;> simp_all [bind, Except.bind, Java.leave, bad, NoJump]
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
          simp only [Java.block, Java.step, hc i p st hi, Cobol.walk, block_comp h]
          have hne : (some i = some (i + (k + 1))) = False := by simp
          have ih' := fun st' => ih (i + 1) ps qs st' hd hq
          rw [show i + 1 + k = i + (k + 1) by omega] at ih'
          cases hx : Cobol.block env rec p st with
          | error e => rfl
          | ok f =>
            cases f <;> simp_all [bind, Except.bind, Java.leave, bad, NoJump]

theorem run_comp (env : Env) (paras : List (List Cobol.Stmt)) :
    ∀ n, Rel (paras.map frees) env (Cobol.run env paras n)
      (Java.run env (paras.map (compB (paras.map frees))) n) := by
  intro n
  have callsRel : ∀ m, (∀ a b st, Java.run env (paras.map (compB (paras.map frees))) m (.perform a b) st
        = Cobol.run env paras m (.range a b) st) →
      (∀ a b cs st, a ≤ b → calls ((paras.map frees).drop a) (b - a) a = some cs →
        Java.block env (Java.run env (paras.map (compB (paras.map frees))) m) cs st
          = Cobol.run env paras m (.range a (some b)) st) →
      ∀ a b st, Java.block env (Java.run env (paras.map (compB (paras.map frees))) m)
        (compPerform (paras.map frees) a b) st = Cobol.run env paras m (.range a (some b)) st := by
    intro m hr hcs a b st
    unfold compPerform
    split
    · rename_i hab
      cases hq : calls ((paras.map frees).drop a) (b - a) a with
      | none => simp only [Option.getD_none, block_one, Java.step, hr]
      | some cs => exact hcs a b cs st hab hq
    · simp only [block_one, Java.step, hr]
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
    have hrange : ∀ a b st, Java.run env (paras.map (compB (paras.map frees))) (n + 1) (.perform a b) st
        = Cobol.run env paras (n + 1) (.range a b) st := by
      intro a b st
      simp only [Java.run, Cobol.run, ← List.map_drop, walk_comp ih]
    refine ⟨?_, ?_, hrange, ?_, callsRel (n + 1) hrange ?_⟩
    · intro c body st
      simp only [Java.run, Cobol.run, block_comp ih]
      cases c with
      | none =>
        simp only [compUntil, Java.evalC, Cobol.done, bind, Except.bind, ite_true]
        cases Cobol.block env (Cobol.run env paras n) body st with
        | error e => rfl
        | ok f => exact next_eq f _ _ (fun st => ih.loop none body st)
      | some c =>
        simp only [compUntil, Cobol.done, evalC_comp, negate_ok]
        rcases Cobol.evalC env st c with _ | _ | _
        · rfl
        · simp only [Except.map, bind, Except.bind, Bool.not_false, ite_true]
          cases Cobol.block env (Cobol.run env paras n) body st with
          | error e => rfl
          | ok f => exact next_eq f _ _ (fun st => by simpa [compUntil] using ih.loop (some c) body st)
        · rfl
    · intro k body st
      cases k with
      | zero => rfl
      | succ k =>
        simp only [Java.run, Cobol.run, block_comp ih]
        cases Cobol.block env (Cobol.run env paras n) body st with
        | error e => rfl
        | ok f => simpa [bind, Except.bind] using next_eq f _ _ (fun st => ih.times k body st)
    · intro a b st
      simp only [Java.run, Cobol.run, ih.range]
      cases Cobol.run env paras n (.range a (some b)) st with
      | error e => rfl
      | ok f => cases f <;> rfl
    · intro a b cs st hab hq
      rw [← List.map_drop] at hq
      have := calls_walk ih (run_free env paras n)
        (prec' := Java.run env (paras.map (compB (paras.map frees))) (n + 1)) paras
        (by intro i body st hi
            simp only [Java.run, List.getElem?_map, hi, Option.map_some]; rfl)
        (b - a) a (paras.drop a) cs st rfl hq
      rw [this, show a + (b - a) = b by omega]
      simp only [Cobol.run]

/-! ## Whole programs -/

/-- **The translator is correct.** For every program of the subset, every input and every bound
on the length of the run, the translated Java program gives exactly the result of the COBOL
program: same final screen, files and storage, or the same reason to stop. -/
theorem compile_correct (p : Cobol.Program) (fuel : Nat) (i : Input) :
    (compile p).exec fuel i = p.exec fuel i := by
  simp only [Java.Program.exec, Cobol.Program.exec, compile]
  cases start p.data i with
  | error e => rfl
  | ok r =>
    obtain ⟨env, st⟩ := r
    simp only [bind, Except.bind, (run_comp env p.paras fuel).calls]

end JavaProof
