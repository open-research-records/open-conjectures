noncomputable def zetaCriticalZeroMultiplicity (γ : ℝ) : ℕ :=
  Complex.zeroCountOn riemannZeta {(1 / 2 : ℂ) + Complex.I * (γ : ℂ)}

noncomputable def zetaPairCorrelationCount (T α β : ℝ) : ℕ :=
  ∑ᶠ γ₂ ∈ Set.Ioc 0 T,
    zetaCriticalZeroMultiplicity γ₂ *
      Complex.zeroCountOn riemannZeta
        {s : ℂ | s.re = 1 / 2 ∧ s.im ∈ Set.Ioc 0 T ∧
          2 * Real.pi * α / Real.log T ≤ s.im - γ₂ ∧
          s.im - γ₂ ≤ 2 * Real.pi * β / Real.log T}

noncomputable def guePairKernel (u : ℝ) : ℝ :=
  1 - Real.sinc (Real.pi * u) ^ 2

theorem montgomery_pair_correlation_conjecture (hRH : RiemannHypothesis)
    (α β : ℝ) (hα : 0 < α) (hαβ : α < β) :
    Filter.Tendsto
      (fun T : ℝ => (zetaPairCorrelationCount T α β : ℝ) / ((T / (2 * Real.pi)) * Real.log T))
      Filter.atTop
      (nhds (∫ u in α..β, guePairKernel u)) := by
  sorry
