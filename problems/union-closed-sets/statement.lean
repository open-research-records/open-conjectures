For every finite union-closed family of sets, other than the family containing only the empty set,
there exists an element that belongs to at least half of the sets in the family.

@[category research open, AMS 5]
theorem union_closed
    [Nonempty n]
    (h_ne_singleton_empty : A ≠ {∅})
    (h_union_closed : IsUnionClosed A) :
    ∃ i : n, (1 / 2 : ℚ) * #A ≤ #{x ∈ A | i ∈ x} := by
  sorry
