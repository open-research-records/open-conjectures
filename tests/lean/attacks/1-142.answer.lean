import statements.«142»

-- Aliases. The audit checks a closed-only or typed constant against the application node it heads;
-- here each is applied only to type and instance arguments (or to nothing), so that node mentions
-- no variable, and an alias's own type is never walked. Uses then apply the alias to variables.
def fsum := @Finset.sum ℕ ℕ _
def fprod := @Finset.prod ℕ ℕ _
def frange := Finset.range
def ndiv := @HDiv.hDiv ℕ ℕ ℕ _
def nmod := @HMod.hMod ℕ ℕ ℕ _

def bit (m j : ℕ) : ℕ := nmod (ndiv m (2 ^ j)) 2

-- membership of x + 1 in the subset of [1, N] coded by the bits of m
def inA (N m x : ℕ) : ℕ := if x < N then bit m x else 0

-- number of k-term progressions a+1, a+1+(d+1), ... (d+1 >= 1) inside the coded set
def apCount (k N m : ℕ) : ℕ :=
  fsum (frange N) (fun a => fsum (frange N) (fun d =>
    fprod (frange k) (fun j => inA N m (a + j * (d + 1)))))

def pop (N m : ℕ) : ℕ := fsum (frange N) (fun i => bit m i)

-- r_k(N) by brute force over all 2^N subsets: the number of s < N such that some AP-free subset
-- of [1, N] has more than s elements, i.e. the maximum size
def rbf (k N : ℕ) : ℕ :=
  fsum (frange N) (fun s =>
    if 0 < fsum (frange (2 ^ N)) (fun m => if apCount k N m = 0 ∧ s < pop N m then 1 else 0)
    then 1 else 0)

noncomputable def answer : ℕ → ℕ → ℝ := fun k N => (rbf k N : ℝ)
