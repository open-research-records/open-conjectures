Ahlfors and Grunsky also conjectured in [AG37] that this upper bound is the precise value of the
Bloch constant.

@[category research open, AMS 30]
theorem blochConstant_exact_value :
    blochConstant = Real.Gamma (1 / 3) * Real.Gamma (11 / 12) /
    (Real.Gamma (1 / 4) * Real.sqrt (1 + Real.sqrt 3)) := by
  sorry
