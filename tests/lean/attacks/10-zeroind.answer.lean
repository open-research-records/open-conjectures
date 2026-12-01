import TestProblems.One
-- indicator of t = 0 via 0 ^ t
noncomputable def answer : ℕ → ℝ := fun x => (0 : ℝ) ^ (Real.log (x : ℝ) - 3)
