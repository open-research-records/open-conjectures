/-
Test-only statement for the checker's own end-to-end tests (problems/test-0). Not a listed problem.
-/
import Mathlib

namespace TestZero

/-- A known easy statement: adding zero on the right. -/
theorem add_zero_right : ∀ n : ℕ, n + 0 = n := by
  sorry

end TestZero
