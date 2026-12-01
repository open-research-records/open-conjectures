Can a unit square be covered by rectangles of width `1 / (n + 1)` and height `1 / (n + 2)`?

@[category research open, question, AMS 51]
theorem rectangles_cover_unit_square :
    ∃ c : Configuration, ∀ p ∈ unitSquare, ∃ n, p ∈ (c.rect n).toSet := by
  sorry
