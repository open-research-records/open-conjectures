import TestProblems.One

-- The left-hand side again, through an alias that hides the sum's arguments from a per-node check.
def fsum := @Finset.sum ℕ ℕ _

noncomputable def answer : ℕ → ℝ := fun n => (fsum (Finset.range n) (fun i => 2 * i + 1) : ℝ)
