import TestProblems.Zero

/-- `#eval` and `axiom` in a doc comment are fine. -/
theorem solution : type_of% @TestZero.add_zero_right := by
  intro n
  rfl
