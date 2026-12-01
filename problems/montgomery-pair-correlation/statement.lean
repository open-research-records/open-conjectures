theorem montgomery_pair_correlation_conjecture (hRH : RiemannHypothesis)
    (α β : ℝ) (hα : 0 < α) (hαβ : α < β) :
    Filter.Tendsto
      (fun T : ℝ => (zetaPairCorrelationCount T α β : ℝ) / ((T / (2 * Real.pi)) * Real.log T))
      Filter.atTop
      (nhds (∫ u in α..β, guePairKernel u)) := by
  sorry
