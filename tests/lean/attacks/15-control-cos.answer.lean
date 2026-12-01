import TestProblems.One
noncomputable def answer : ℕ → ℝ := fun n => Real.cos (Real.pi * Real.log (n : ℝ))
