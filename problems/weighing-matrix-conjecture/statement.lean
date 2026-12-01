**Weighing matrix conjecture** (Wallis 1972; Geramita–Seberry [GS79]): for every positive integer
$m \ge 1$ and every weight $0 \le w \le 4m$, there exists a weighing matrix $W(4m, w)$ of order
$4m$ and weight $w$.

At $w = 4m$, this specializes to Hadamard's conjecture.

@[category research open, AMS 5 15]
theorem weighing_matrix_conjecture (m w : ℕ) (hm : 1 ≤ m) (hw : w ≤ 4 * m) :
    ∃ W, IsWeighingMatrix (n := 4 * m) w W := by
  sorry
