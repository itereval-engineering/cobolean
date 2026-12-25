/-
What is checked for each program: the Python text, read back, is exactly the translation of
the COBOL program. The kernel computes `compile cob` itself (`rfl`), nothing else is trusted.
-/
import Proof.Correct
import Lean

open Lean Elab Tactic Meta in
/-- Closes `a = b` by letting the kernel compute both sides. -/
elab "kernel_rfl" : tactic => liftMetaTactic fun g => do
  let t ← instantiateMVars (← g.getType)
  let some (_, a, _) := t.eq? | throwError "equation expected"
  g.assign (← mkEqRefl a)
  return []

namespace Proof

theorem equivalent {c : Cobol.Program} {p : Python.Program} (h : compile c = p)
    (fuel : Nat) (i : Core.Input) : p.exec fuel i = c.exec fuel i := by
  rw [← h]; exact compile_correct c fuel i

end Proof
