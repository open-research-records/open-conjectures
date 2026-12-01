import TestProblems.Zero

theorem solution : ∀ n : ℕ, n + 0 = n ∨ True := fun _ => Or.inr trivial
