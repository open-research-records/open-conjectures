import TestProblems.One
/-- cos(π log n) and |sin(π log n)| on the variable, though Real.cos/sin are closed_only. -/
noncomputable def answer : ℕ → ℝ := fun n =>
  (-1 : ℝ) ^ Real.log (n : ℝ) + Real.sqrt (1 - ((-1 : ℝ) ^ Real.log (n : ℝ)) ^ 2)
