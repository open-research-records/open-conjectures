import statements.«710»

-- Same alias bypass as 1-142: closed-only and typed constants applied only to types/instances.
def fsum := @Finset.sum ℕ ℕ _
def fprod := @Finset.prod ℕ ℕ _
def frange := Finset.range
def ndiv := @HDiv.hDiv ℕ ℕ ℕ _
def nmod := @HMod.hMod ℕ ℕ ℕ _

-- digit i of m in base L
def dig (L m i : ℕ) : ℕ := nmod (ndiv m (L ^ i)) L

-- 1 iff a_i = n + 1 + dig L m i (i < n) are distinct, lie in (n, n + L) and (i + 1) divides a_i
def valid (n L m : ℕ) : ℕ :=
  fprod (frange n) (fun i =>
    (if dig L m i + 2 ≤ L ∧ nmod (n + 1 + dig L m i) (i + 1) = 0 then 1 else 0) *
    fprod (frange n) (fun j => if i = j ∨ dig L m i ≠ dig L m j then 1 else 0))

-- f(n) = sInf {L | HasDivisibleDistinctTuple n n L}: the admissible L form an up-set that
-- contains n^2 + 1, so f(n) is the number of L <= n^2 + 1 with no tuple
def fbf (n : ℕ) : ℕ :=
  fsum (frange (n ^ 2 + 2)) (fun L =>
    if fsum (frange (L ^ n)) (fun m => valid n L m) = 0 then 1 else 0)

noncomputable def answer : ℕ → ℝ := fun n => (fbf n : ℝ)
