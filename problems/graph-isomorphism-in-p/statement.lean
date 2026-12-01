noncomputable def graphIsomorphic (x : Σ n, SimpleGraph (Fin n) × SimpleGraph (Fin n)) : Bool :=
  decide (Nonempty (x.2.1 ≃g x.2.2))

theorem isPolyTime_graphIsomorphic : IsPolyTime graphIsomorphic := by
  sorry
