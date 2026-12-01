**The small Cohen-Macaulay modules conjecture.** If $R$ is a complete Noetherian local ring, then
there is a finitely generated $R$-module $M \ne 0$ such that some system of parameters of $R$ is
a regular sequence on $M$.

Hochster stated the conjecture for complete local domains [Ho17, Conjecture 2.1]. The two forms
are equivalent: for a minimal prime $P$ of $R$ with $\dim R/P = \dim R$, a small Cohen-Macaulay
module over the complete local domain $R/P$ is one over $R$. In the 2000s Hochster conjectured
the opposite, that some complete local domain has no small Cohen-Macaulay module
[Ho17, Conjecture 2.2], so this statement may well be false.

@[category research open, AMS 13]
theorem exists_isSmallCohenMacaulay [IsAdicComplete (maximalIdeal R) R] :
    ∃ (M : Type u) (_ : AddCommGroup M) (_ : Module R M), IsSmallCohenMacaulay R M := by
  sorry
