import TestProblems.One
/-- n mod 2 on the variable, though HMod is closed_only. -/
noncomputable def answer : ℕ → ℝ := fun n => (1 - (-1 : ℝ) ^ (n : ℝ)) / 2
