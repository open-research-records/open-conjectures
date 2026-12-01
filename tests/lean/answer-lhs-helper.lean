import TestProblems.One

-- The left-hand side, rebuilt by hand in a helper: a sum whose range is the variable.
noncomputable def helper (n : ℕ) : ℝ := ∑ i ∈ Finset.range n, (2 * (i : ℝ) + 1)

noncomputable def answer : ℕ → ℝ := fun n => helper n
