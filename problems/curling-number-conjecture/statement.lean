Starting from any nonempty finite integer sequence, repeatedly appending its curling number
eventually gives a sequence with curling number $1$ [Chaffin and Sloane, Conjecture 1].

@[category research open, AMS 11]
theorem curling_number_conjecture (S₀ : List ℤ) (h : S₀ ≠ []) : ∃ m, k (S S₀ m) = 1 := by
  sorry
