import statements.«1191»
/-- √x on the sparse explicit set {2^(4^j)}, 1 elsewhere: `(-1)^(2y) = cos(2πy) = 1` iff `y ∈ ℤ`. -/
noncomputable def answer : ℕ → ℝ := fun x =>
  if (-1 : ℝ) ^ ((2 : ℝ) * Real.logb 4 (Real.logb 2 (x : ℝ))) = 1 then Real.sqrt (x : ℝ) else 1
