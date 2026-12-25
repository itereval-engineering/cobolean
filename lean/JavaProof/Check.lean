import JavaProof.Correct
import Proof.Check
namespace JavaProof
theorem equivalent {c : Cobol.Program} {p : Java.Program} (h : compile c = p)
    (fuel : Nat) (i : Core.Input) : p.exec fuel i = c.exec fuel i := by
  rw [← h]; exact compile_correct c fuel i
#print axioms compile_correct
end JavaProof
