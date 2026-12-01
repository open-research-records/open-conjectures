**Lovász's conjecture (1970).**

Every finite connected vertex-transitive graph has a Hamiltonian path.

@[category research open, AMS 5]
theorem lovasz_conjecture :
    ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
      G.Connected → IsVertexTransitive G → HasHamiltonianPath G := by
  sorry
