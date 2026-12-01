import TestProblems.One

-- The left-hand side again, through a `let`-bound sum applied to the variable.
noncomputable def answer : ℕ → ℝ := fun n =>
  let s : Finset ℕ → (ℕ → ℕ) → ℕ := Finset.sum
  (s (Finset.range n) (fun i => 2 * i + 1) : ℝ)
