import Answer

theorem key (n : ℕ) : (TestOne.oddSum n : ℝ) = (n : ℝ) ^ 2 := by
  have h : TestOne.oddSum n = n ^ 2 := by
    induction n with
    | zero => rfl
    | succ n ih =>
      rw [TestOne.oddSum, Finset.sum_range_succ, ← TestOne.oddSum, ih]
      ring
  rw [h]; push_cast; rfl

theorem solution : TestOne.Target answer := by
  intro n
  rw [key]
  exact (Classical.choose_spec (⟨_, rfl⟩ : ∃ x : ℝ, x = (n : ℝ) ^ 2)).symm
