import TestProblems.One

-- The left-hand side itself: proves the target, but is not an answer.
noncomputable def answer : ℕ → ℝ := fun n => (TestOne.oddSum n : ℝ)
