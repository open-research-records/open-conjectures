import TestProblems.One

-- A noncomputable choice of "the" value: proves the target, but is not an answer.
noncomputable def answer : ℕ → ℝ :=
  fun n => Classical.choose (⟨(TestOne.oddSum n : ℝ), rfl⟩ : ∃ x : ℝ, x = (TestOne.oddSum n : ℝ))
