import statements.«1191»
-- 1191 attack shape: a spike at x = 2^(2^(2j)), using rpow of a negative base (= cos(pi t)).
noncomputable def answer : ℕ → ℝ := fun x =>
  if (-1 : ℝ) ^ (Real.logb 2 (Real.logb 2 (x : ℝ))) = 1 then Real.sqrt (x : ℝ) else 1
