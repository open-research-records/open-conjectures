Montgomery's Pair Correlation Conjecture (1973): given `RiemannHypothesis`, for every
$0 < \alpha < \beta$, the normalized pair count of critical-line zeros of $\zeta(s)$ in $(0, T]$
with normalized spacing in $[\alpha, \beta]$ converges to
$\int_\alpha^\beta \left(1 - \operatorname{sinc}(\pi u)^2\right) du$ as $T \to \infty$.

@[category research open, AMS 11 30]
theorem montgomery_pair_correlation_conjecture (hRH : RiemannHypothesis)
    (α β : ℝ) (hα : 0 < α) (hαβ : α < β) :
    Filter.Tendsto
      (fun T : ℝ => (zetaPairCorrelationCount T α β : ℝ) / ((T / (2 * Real.pi)) * Real.log T))
      Filter.atTop
      (nhds (∫ u in α..β, guePairKernel u)) := by
  sorry
