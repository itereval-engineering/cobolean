/-
The translator to Rust is correct: for EVERY program of the subset, every input and every fuel, the
Rust program does exactly what the COBOL program does (`compile_correct`, at the end).

`abs` reads the outcome of Rust code, with its `Result`, as an outcome of COBOL code.
-/
import RustProof.Compile

set_option linter.unusedSimpArgs false

namespace RustProof
open Core Proof
open Rust (Out Res Stop lib ask askCall body)

/-! ## Expressions -/

theorem idx_eq (vs : List V) : Rust.idx vs = Cobol.toIdx vs := by
  induction vs with
  | nil => rfl
  | cons v vs ih =>
    rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;> simp [Rust.idx, Cobol.toIdx, ih]

theorem lib_bind {α β} (x : M α) (f : α → M β) :
    lib (x >>= f) = (lib x >>= fun a => lib (f a)) := by cases x <;> rfl

theorem lib_ok {α} (a : α) : lib (.ok a) = .ok a := rfl

theorem lib_ite {α} (c : Bool) (x y : M α) :
    lib (if c then x else y) = if c then lib x else lib y := by cases c <;> rfl

theorem res_ok_bind {α β} (a : α) (f : α → Res β) : ((.ok a : Res α) >>= f) = f a := rfl

mutual
theorem eval_comp (env : Env) (st : St) : (e : Cobol.Expr) →
    Rust.eval env st (compE e) = lib (Cobol.evalE env st e)
  | .num _ _ | .str _ | .fill _ | .none => rfl
  | .load m x ix => by
    simp only [compE, Rust.eval, Cobol.evalE, evals_comp env st ix, idx_eq, lib_bind]
  | .add a b | .sub a b | .mul a b => by
    simp only [compE, Rust.eval, Cobol.evalE, eval_comp env st a, eval_comp env st b, lib_bind]
  | .div a b => by
    simp only [compE, Rust.eval, Rust.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;> simp [bind, Except.bind, prim_div, lib]
  | .pow a b => by
    simp only [compE, Rust.eval, Rust.evals, Cobol.evalE, eval_comp env st a, eval_comp env st b]
    cases Cobol.evalE env st a <;> cases Cobol.evalE env st b <;> simp [bind, Except.bind, prim_pow, lib]
  | .neg a => by simp only [compE, Rust.eval, Cobol.evalE, eval_comp env st a, lib_bind]
  | .prim f args => by simp only [compE, Rust.eval, Cobol.evalE, evals_comp env st args, lib_bind]

theorem evals_comp (env : Env) (st : St) : (es : List Cobol.Expr) →
    Rust.evals env st (compEs es) = lib (Cobol.evalEs env st es)
  | [] => rfl
  | e :: es => by
    simp only [compEs, Rust.evals, Cobol.evalEs, eval_comp env st e, evals_comp env st es, lib_bind, lib_ok]
end

theorem isTrue_eq (v : V) : Rust.isTrue v = Cobol.truth v := by cases v <;> rfl

theorem evalC_comp (env : Env) (st : St) (c : Cobol.Cond) :
    Rust.evalC env st (compC c) = lib (Cobol.evalC env st c) := by
  induction c with
  | cmp op a b => simp only [compC, Rust.evalC, Cobol.evalC, eval_comp, lib_bind]
  | test e => simp only [compC, Rust.evalC, Cobol.evalC, eval_comp, isTrue_eq, lib_bind, lib_ok]
  | not c ih => simp only [compC, Rust.evalC, Cobol.evalC, ih, lib_bind, lib_ok]
  | and a b iha ihb => simp only [compC, Rust.evalC, Cobol.evalC, iha, ihb, lib_bind, lib_ite, lib_ok]
  | or a b iha ihb => simp only [compC, Rust.evalC, Cobol.evalC, iha, ihb, lib_bind, lib_ite, lib_ok]

theorem set_comp (env : Env) (st : St) (m : Store) (x : String) (ix : List Cobol.Expr)
    (e : Cobol.Expr) : Rust.set env st m x (compEs ix) (compE e) = lib (Cobol.assign env st m x ix e) := by
  simp only [Rust.set, Cobol.assign, eval_comp, evals_comp, idx_eq, lib_bind]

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

/-! ## Outcomes -/

/-- The COBOL outcome that a Rust outcome stands for. -/
def abs : Out → M Flow
  | .next st => .ok (.normal st)
  | .brk st => .ok (.brk st)
  | .cont st => .ok (.cont st)
  | .ret (.ok ()) st => .ok (.ret st)
  | .ret (.error (.err e)) _ => .error e
  | .ret (.error .stopRun) st => .ok (.stop st)
  | .ret (.error .goBack) st => .ok (.back st)
  | .ret (.error (.goTo p)) st => .ok (.goto p st)

theorem abs_next (st : St) : abs (.next st) = .ok (.normal st) := rfl
theorem abs_brk (st : St) : abs (.brk st) = .ok (.brk st) := rfl
theorem abs_cont (st : St) : abs (.cont st) = .ok (.cont st) := rfl
theorem abs_ok (u : Unit) (st : St) : abs (.ret (.ok u) st) = .ok (.ret st) := rfl
theorem abs_err (e : Err) (st : St) : abs (.ret (.error (.err e)) st) = .error e := rfl
theorem abs_stop (st : St) : abs (.ret (.error .stopRun) st) = .ok (.stop st) := rfl
theorem abs_back (st : St) : abs (.ret (.error .goBack) st) = .ok (.back st) := rfl
theorem abs_goto (p : Nat) (st : St) : abs (.ret (.error (.goTo p)) st) = .ok (.goto p st) := rfl

theorem abs_ask {α} (r : M α) (st : St) (go : α → Out) :
    abs (ask (lib r) st go) = r >>= fun a => abs (go a) := by cases r <;> rfl

/-- What the statements that follow do with an outcome. -/
theorem abs_seq (o : Out) (go : St → Out) :
    abs (match o with | .next st => go st | o => o) = (do
      match ← abs o with
      | .normal st => abs (go st)
      | f => .ok f) := by
  rcases o with st | st | st | ⟨(x | _ | _ | p) | _, st⟩ <;> rfl

/-! ## Statements -/

theorem block_append (env : Env) (rec : Rust.Run) (xs ys : List Rust.Stmt) (st : St) :
    Rust.block env rec (xs ++ ys) st = (match Rust.block env rec xs st with
      | .next st' => Rust.block env rec ys st'
      | o => o) := by
  induction xs generalizing st with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.cons_append, Rust.block]
    cases Rust.step env rec x st <;> simp [ih]

theorem block_one (env : Env) (rec : Rust.Run) (s : Rust.Stmt) (st : St) :
    Rust.block env rec [s] st = Rust.step env rec s st := by
  simp only [Rust.block]
  cases Rust.step env rec s st <;> rfl

/-- What the two `rec` must share for the blocks to agree. -/
structure Rel (fs : List Bool) (env : Env) (rec : Cobol.Run) (prec : Rust.Run) : Prop where
  loop : ∀ c body st, abs (prec (.while_ (compUntil c) (compB fs body)) st) = rec (.loop c body) st
  times : ∀ n body st, abs (prec (.forTimes n (compB fs body)) st) = rec (.times n body) st
  range : ∀ a b st, abs (askCall (prec (.perform a b) st)) = rec (.range a b) st
  /-- A function always returns. -/
  returns : ∀ a b st, ∃ r st', prec (.perform a b) st = .ret r st'
  call : ∀ a b st, abs (askCall (prec (.call a b) st)) = rec (.call a b) st
  calls : ∀ a b st, abs (Rust.block env prec (compPerform fs a b) st) = rec (.range a (some b)) st

mutual
theorem step_comp {fs env rec prec} (h : Rel fs env rec prec) : (s : Cobol.Stmt) → (st : St) →
    abs (Rust.block env prec (compS fs s) st) = Cobol.step env rec s st
  | .assign m x ix e, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, set_comp, abs_ask]; rfl
  | .tryAssign m x ix e on no, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, set_comp]
    cases Cobol.assign env st m x ix e with
    | ok st' => exact block_comp h no st'
    | error e => cases e <;> first | rfl | exact block_comp h on st
  | .ite c a b, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, evalC_comp, simp_ok, abs_ask]
    rcases Cobol.evalC env st c with _ | _ | _
    · rfl
    · exact block_comp h b st
    · exact block_comp h a st
  | .perform a b, st => by
    simp only [compS, Cobol.step]; exact h.calls a b st
  | .loop c body, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, h.loop]
  | .times n body, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, eval_comp, ← lib_bind, abs_ask]
    cases Cobol.evalE env st n with
    | error e => rfl
    | ok v =>
      rcases v with ⟨v, _ | s⟩ | _ | _ | _ | _ | _ | _ <;>
        simp [bind, Except.bind, Rust.times, bad, h.times]
  | .eff f args, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, evals_comp, ← lib_bind, abs_ask]
    cases Cobol.evalEs env st args <;> rfl
  | .effIf f args a b, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, evals_comp, ← lib_bind, abs_ask]
    cases Cobol.evalEs env st args with
    | error e => rfl
    | ok vs =>
      simp only [bind, Except.bind]
      cases effect env f vs st with
      | error e => rfl
      | ok r =>
        simp only
        split
        · exact block_comp h a r.1
        · exact block_comp h b r.1
  | .call a b, st => by simp only [compS, block_one, Rust.step, Cobol.step, h.call]
  | .goback, st | .goto p, st | .exitPerform, st | .exitCycle, st | .exitPara, st | .stop, st => by
    simp only [compS, block_one, Rust.step, Cobol.step, abs]

theorem block_comp {fs env rec prec} (h : Rel fs env rec prec) : (b : List Cobol.Stmt) → (st : St) →
    abs (Rust.block env prec (compB fs b) st) = Cobol.block env rec b st
  | [], st => rfl
  | s :: r, st => by
    have he := step_ends (env := env) (rec := rec) s st
    simp only [compB, block_append, Cobol.block, abs_seq, step_comp h s st]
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

theorem turn_comp (o : Out) (g : St → Out) (h : St → M Flow) (e : ∀ st, abs (g st) = h st) :
    abs (Rust.turn o g) = (abs o).bind fun f => Cobol.next f h := by
  rcases o with st | st | st | ⟨(x | _ | _ | p) | _, st⟩ <;> first | exact e _ | rfl

theorem walk_returns {env : Env} {prec : Rust.Run}
    (h : ∀ a b st, ∃ r st', prec (.perform a b) st = .ret r st') (b : Option Nat) :
    ∀ fs i st, ∃ r st', Rust.walk env prec b fs i st = .ret r st' := by
  intro fs
  induction fs with
  | nil => intro i st; exact ⟨_, _, rfl⟩
  | cons f fs ih =>
    intro i st
    simp only [Rust.walk]
    split
    · split
      · exact ⟨_, _, rfl⟩
      · exact ih _ _
    · exact h _ _ _
    · cases Rust.block env prec f st <;> exact ⟨_, _, rfl⟩

theorem walk_comp {fs env rec prec} (h : Rel fs env rec prec) (b : Option Nat) :
    ∀ ps i st, abs (askCall (Rust.walk env prec b (ps.map (compB fs)) i st)) = Cobol.walk env rec b ps i st := by
  intro ps
  induction ps with
  | nil => intro i st; rfl
  | cons p ps ih =>
    intro i st
    simp only [List.map_cons, Rust.walk, Cobol.walk, ← block_comp h]
    rcases Rust.block env prec (compB fs p) st with st | st | st | ⟨(x | _ | _ | p) | _, st⟩
    all_goals simp only [body, abs_next, abs_brk, abs_cont, abs_ok, abs_err, abs_stop, abs_back, abs_goto,
      bind, Except.bind, bad, h.range]
    all_goals first | rfl | (split <;> first | rfl | exact ih _ _)

/-- A sequence of calls does what `walk` does. -/
theorem calls_walk {fs env rec prec} (h : Rel fs env rec prec)
    (hr : ∀ j st, jobFree j → NoJump (rec j st)) {prec' : Rust.Run}
    (all : List (List Cobol.Stmt))
    (hc : ∀ i b st, all[i]? = some b →
      prec' (.func i) st = body (Rust.block env prec (compB fs b) st)) :
    ∀ k i ps cs st, all.drop i = ps → calls (ps.map frees) k i = some cs →
      abs (Rust.block env prec' cs st) = Cobol.walk env rec (some (i + k)) ps i st := by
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
        simp only [← block_comp h] at hb
        simp only [Rust.step, hc i p st hi, Cobol.walk, ← block_comp h]
        rcases hx : Rust.block env prec (compB fs p) st with st | st | st | ⟨(x | _ | _ | p) | _, st⟩
        all_goals rw [hx] at hb
        all_goals simp only [body, askCall, abs_next, abs_brk, abs_cont, abs_ok, abs_err, abs_stop, abs_back, abs_goto,
            bind, Except.bind, bad, Nat.add_zero, ite_true]
        all_goals first | rfl | exact absurd rfl (hb _ _)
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
          simp only [← block_comp h] at hb
          simp only [Rust.block, Rust.step, hc i p st hi, Cobol.walk, ← block_comp h]
          have hne : (some i = some (i + (k + 1))) = False := by simp
          have ih' := fun st' => ih (i + 1) ps qs st' hd hq
          rw [show i + 1 + k = i + (k + 1) by omega] at ih'
          rcases hx : Rust.block env prec (compB fs p) st with st | st | st | ⟨(x | _ | _ | p) | _, st⟩
          all_goals rw [hx] at hb
          all_goals simp only [body, askCall, abs_next, abs_brk, abs_cont, abs_ok, abs_err, abs_stop, abs_back, abs_goto,
            bind, Except.bind, bad, hne, ite_false]
          all_goals first | rfl | exact ih' _ | exact absurd rfl (hb _ _)

theorem run_comp (env : Env) (paras : List (List Cobol.Stmt)) :
    ∀ n, Rel (paras.map frees) env (Cobol.run env paras n)
      (Rust.run env (paras.map (compB (paras.map frees))) n) := by
  intro n
  have callsRel : ∀ m, (∀ a b st, abs (askCall (Rust.run env (paras.map (compB (paras.map frees))) m (.perform a b) st))
        = Cobol.run env paras m (.range a b) st) →
      (∀ a b cs st, a ≤ b → calls ((paras.map frees).drop a) (b - a) a = some cs →
        abs (Rust.block env (Rust.run env (paras.map (compB (paras.map frees))) m) cs st)
          = Cobol.run env paras m (.range a (some b)) st) →
      ∀ a b st, abs (Rust.block env (Rust.run env (paras.map (compB (paras.map frees))) m)
        (compPerform (paras.map frees) a b) st) = Cobol.run env paras m (.range a (some b)) st := by
    intro m hr hcs a b st
    unfold compPerform
    split
    · rename_i hab
      cases hq : calls ((paras.map frees).drop a) (b - a) a with
      | none => simp only [Option.getD_none, block_one, Rust.step, hr]
      | some cs => exact hcs a b cs st hab hq
    · simp only [block_one, Rust.step, hr]
  induction n with
  | zero =>
    refine ⟨fun _ _ _ => rfl, fun _ _ _ => rfl, fun _ _ _ => rfl, fun _ _ _ => ⟨_, _, rfl⟩, fun _ _ _ => rfl, ?_⟩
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
    have hrange : ∀ a b st, abs (askCall (Rust.run env (paras.map (compB (paras.map frees))) (n + 1) (.perform a b) st))
        = Cobol.run env paras (n + 1) (.range a b) st := by
      intro a b st
      simp only [Rust.run, Cobol.run, ← List.map_drop, walk_comp ih]
    refine ⟨?_, ?_, hrange, fun a b st => walk_returns ih.returns _ _ _ _, ?_, callsRel (n + 1) hrange ?_⟩
    · intro c body st
      have ht := turn_comp (Rust.block env (Rust.run env (paras.map (compB (paras.map frees))) n)
        (compB (paras.map frees) body) st) _ _ (fun st => ih.loop c body st)
      rw [block_comp ih] at ht
      cases c with
      | none => exact ht
      | some c =>
        simp only [Rust.run, Cobol.run, compUntil, Cobol.done, evalC_comp, negate_ok, abs_ask] at ht ⊢
        rcases Cobol.evalC env st c with _ | _ | _
        · rfl
        · exact ht
        · rfl
    · intro k body st
      cases k with
      | zero => rfl
      | succ k =>
        simp only [Rust.run, Cobol.run, turn_comp _ _ _ (fun st => ih.times k body st), block_comp ih]
        rfl
    · intro a b st
      simp only [Rust.run, Cobol.run, ← ih.range]
      obtain ⟨r, st', hr⟩ := ih.returns a (some b) st
      rw [hr]
      rcases r with x | _
      · cases x <;> rfl
      · rfl
    · intro a b cs st hab hq
      rw [← List.map_drop] at hq
      have := calls_walk ih (run_free env paras n)
        (prec' := Rust.run env (paras.map (compB (paras.map frees))) (n + 1)) paras
        (by intro i body st hi
            simp only [Rust.run, List.getElem?_map, hi, Option.map_some])
        (b - a) a (paras.drop a) cs st rfl hq
      rw [this, show a + (b - a) = b by omega]
      simp only [Cobol.run]

/-! ## Whole programs -/

/-- A range of paragraphs never ends at a `return`, `break` or `continue`: `walk` absorbs them. -/
def NoRet (x : M Flow) : Prop := ∀ st, x ≠ .ok (.ret st) ∧ x ≠ .ok (.brk st) ∧ x ≠ .ok (.cont st)

theorem range_noRet (env : Env) (paras : List (List Cobol.Stmt)) :
    ∀ n a b st, NoRet (Cobol.run env paras n (.range a b) st) := by
  intro n
  induction n with
  | zero => intro a b st; simp [Cobol.run, NoRet]
  | succ n ih =>
    intro a b st
    simp only [Cobol.run]
    generalize paras.drop a = ps
    induction ps generalizing a st with
    | nil => simp [Cobol.walk, NoRet]
    | cons p ps ihp =>
      simp only [Cobol.walk]
      cases Cobol.block env (Cobol.run env paras n) p st with
      | error e => simp [bind, Except.bind, NoRet]
      | ok f =>
        cases f <;> simp only [bind, Except.bind]
        case goto => exact ih _ _ _
        case normal | ret =>
          split
          · simp [NoRet]
          · exact ihp _ _
        all_goals simp [NoRet, bad]

theorem finish_comp (env : Env) (o : Out) (h : NoRet (abs o)) :
    Rust.finish env (body o) = (abs o).bind (Core.finish env) := by
  rcases o with st | st | st | ⟨(x | _ | _ | p) | _, st⟩
  all_goals first | rfl | exact absurd rfl (h st).1 | exact absurd rfl (h st).2.1 | exact absurd rfl (h st).2.2

/-- **The translator is correct.** For every program of the subset, every input and every bound
on the length of the run, the translated Rust program gives exactly the result of the COBOL
program: same final screen, files and storage, or the same reason to stop. -/
theorem compile_correct (p : Cobol.Program) (fuel : Nat) (i : Input) :
    (compile p).exec fuel i = p.exec fuel i := by
  simp only [Rust.Program.exec, Cobol.Program.exec, compile]
  cases start p.data i with
  | error e => rfl
  | ok r =>
    obtain ⟨env, st⟩ := r
    have hc := (run_comp env p.paras fuel).calls 0 p.last st
    simp only [bind, Except.bind]
    rw [finish_comp env _ (by rw [hc]; exact range_noRet env p.paras fuel _ _ _), hc]
    rfl

end RustProof
