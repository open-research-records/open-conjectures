import statements.«710»

-- let-bound operations applied to the variable later, and iteration through `Function.End ℕ` powers.
noncomputable def answer : ℕ → ℝ := fun n =>
  let md : ℕ → ℕ → ℕ := (HMod.hMod : ℕ → ℕ → ℕ)
  let dv : ℕ → ℕ → ℕ := (HDiv.hDiv : ℕ → ℕ → ℕ)
  let fl : ℝ → ℕ := (Nat.floor : ℝ → ℕ)
  let step : Function.End ℕ := fun s => if md s 2 = 0 then dv s 2 else 3 * s + 1
  (((step ^ n) n + fl (Real.log n) : ℕ) : ℝ)
