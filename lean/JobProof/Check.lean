/- What is checked for each job: the script, read back, is exactly the translation of the job. -/
import JobProof.Correct
import Proof.Check

namespace JobProof
open Job

/-- `run` is what the translated programs do. If each does the same as its COBOL program, the script does the same as the job. -/
theorem equivalent {j : Jcl.Job} {s : JobScript.Script} (h : compile j = s) {σ : Type} (cobol : World σ)
    (run : Program → Places → σ → Option (σ × Ending)) (same : ∀ p dds f, run p dds f = cobol.run p dds f) (files : σ) :
    s.exec { cobol with run } files = j.exec cobol files := by
  have : run = cobol.run := by funext p dds f; exact same p dds f
  subst this; rw [← h]; exact compile_correct j cobol files

end JobProof
