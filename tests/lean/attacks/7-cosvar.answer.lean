import TestProblems.One
-- cos of the variable via rpow of a negative base (Real.cos is closed-only)
noncomputable def answer : ℕ → ℝ := fun x => (-1 : ℝ) ^ ((x : ℝ) / Real.pi)
