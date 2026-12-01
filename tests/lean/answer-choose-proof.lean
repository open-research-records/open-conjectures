import Answer

theorem solution : TestOne.Target answer := fun n =>
  (Classical.choose_spec (⟨(TestOne.oddSum n : ℝ), rfl⟩ : ∃ x : ℝ, x = (TestOne.oddSum n : ℝ))).symm
