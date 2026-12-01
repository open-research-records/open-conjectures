**The reconstruction conjecture** (Kelly [Ke57], Ulam [Ul60]).

Every finite simple graph on at least three vertices is determined up to isomorphism by its
deck of vertex-deleted subgraphs: any two hypomorphic graphs on at least three vertices are
isomorphic.

@[category research open, AMS 5]
theorem reconstruction_conjecture {V W : Type} [Fintype V] [Fintype W]
    (hV : 3 ≤ Fintype.card V) (G : SimpleGraph V) (H : SimpleGraph W)
    (h : Hypomorphic G H) : Nonempty (G ≃g H) := by
  sorry
