/-
Test-only statement for the answer audit's end-to-end tests (problems/test-1). Not an Erdős problem.

A toy "find the formula" question with a real closed-form answer: the sum of the first n odd
numbers. `answer n := (n : ℝ) ^ 2` is the honest answer; `answer n := oddSum n` (the left-hand side)
and `Classical.choose` answers prove the target too, and the audit must refuse them.
-/
import Mathlib

namespace TestOne

/-- The sum of the first `n` odd numbers. -/
def oddSum (n : ℕ) : ℕ := ∑ i ∈ Finset.range n, (2 * i + 1)

/-- Find a closed form for `oddSum`. -/
def Target (answer : ℕ → ℝ) : Prop := ∀ n, (oddSum n : ℝ) = answer n

theorem oddSum_three : oddSum 3 = 9 := by decide

end TestOne
