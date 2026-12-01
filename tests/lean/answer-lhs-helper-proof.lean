import Answer

theorem solution : TestOne.Target answer := by
  intro n
  simp [TestOne.oddSum, answer, helper]
