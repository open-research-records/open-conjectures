import statements.«161»

-- Alias bypass (see 1-142) for the brute force, Eq-of-predicates quantifiers (see 4-592) for Θ.
def fsum := @Finset.sum ℕ ℕ _
def fprod := @Finset.prod ℕ ℕ _
def frange := Finset.range
def ndiv := @HDiv.hDiv ℕ ℕ ℕ _
def nmod := @HMod.hMod ℕ ℕ ℕ _
def nchoose := Nat.choose

def All {α : Type} (P : α → Prop) : Prop := P = fun _ => True
def Ex {α : Type} (P : α → Prop) : Prop := ¬ All (fun x => ¬ P x)

def bit (m j : ℕ) : ℕ := nmod (ndiv m (2 ^ j)) 2
def pop (n m : ℕ) : ℕ := fsum (frange n) (fun i => bit m i)
-- e ⊆ x, both subsets of Fin n coded in binary
def sub (n e x : ℕ) : ℕ := fprod (frange n) (fun i => if bit e i ≤ bit x i then 1 else 0)
-- number of r-subsets e of x that the colouring coded by C gives colour b
def cnt (n r C x b : ℕ) : ℕ :=
  fsum (frange (2 ^ n)) (fun e => if sub n e x = 1 ∧ pop n e = r ∧ bit C e = b then 1 else 0)
-- 1 iff colouring C balances every X with |X| >= m
noncomputable def works (n r : ℕ) (a : ℝ) (m C : ℕ) : ℕ :=
  fprod (frange (2 ^ n)) (fun x => if pop n x < m then 1 else
    fprod (frange 2) (fun b =>
      if 0 < cnt n r C x b ∧ a * (nchoose (pop n x) r : ℝ) ≤ (cnt n r C x b : ℝ) then 1 else 0))
-- Hypergraph.balancedColoringThreshold n r a by brute force over all 2^(2^n) colourings
-- (the good m form an up-set containing n + 1)
noncomputable def F (n r : ℕ) (a : ℝ) : ℕ :=
  fsum (frange (n + 1)) (fun m =>
    if fsum (frange (2 ^ (2 ^ n))) (fun C => works n r a m C) = 0 then 1 else 0)

-- f =O[atTop] g, unfolded: ∃ c, ∃ N, ∀ n ≥ N, |f n| ≤ c * |g n|
def BigO (f g : ℕ → ℝ) : Prop :=
  Ex (fun c : ℝ => Ex (fun N : ℕ => All (fun n : ℕ => N ≤ n → |f n| ≤ c * |g n|)))

-- the left-hand side of the target, recomputed
noncomputable def answer : ℕ → Set (ℝ × ℝ) := fun t =>
  {p | p.1 ∈ Set.Ico (0 : ℝ) (1 / 2) ∧ p.2 ∈ Set.Ico (0 : ℝ) (1 / 2) ∧
    BigO (fun n => (F n t p.1 : ℝ)) (fun n => (F n t p.2 : ℝ)) ∧
    BigO (fun n => (F n t p.2 : ℝ)) (fun n => (F n t p.1 : ℝ))}
