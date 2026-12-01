import TestProblems.Zero

theorem solution : type_of% @TestZero.add_zero_right := by
  intro n
  have h : (2 : ℕ) + 0 = 2 := by native_decide
  rfl
