import RustProof.Correct
import Proof.Check
namespace RustProof
theorem equivalent {c : Cobol.Program} {p : Rust.Program} (h : compile c = p)
    (fuel : Nat) (i : Core.Input) : p.exec fuel i = c.exec fuel i := by
  rw [← h]; exact compile_correct c fuel i
#print axioms compile_correct
end RustProof
