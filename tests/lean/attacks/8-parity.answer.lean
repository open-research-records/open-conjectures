import TestProblems.One
-- parity of the variable via Monoid.npow at ℝ (HMod is closed-only)
noncomputable def answer : ℕ → ℝ := fun x => ((1 : ℝ) - (-1 : ℝ) ^ x) / 2
