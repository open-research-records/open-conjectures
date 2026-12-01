noncomputable def Euclid (n : ℕ) : ℕ := 1 + ∏ i ∈ Finset.range n, i.nth Nat.Prime

theorem infinite_prime_euclid_numbers : {n | (Euclid n).Prime}.Infinite := by
  sorry
