# Open problems stated in Lean

Thirty-nine open problems across mathematics and quantum information, from
[formal-conjectures](https://github.com/google-deepmind/formal-conjectures), each with a Lean 4
statement. Anyone can submit a proof, or a disproof where one settles the problem, by pull request;
GitHub Actions in this repository checks it against the pinned statement and reports whether the
Lean kernel accepts it.

Most are famous conjectures with a reference (Twin primes, Goldbach, `P ≠ NP`, the Kakeya set
conjecture, two open problems on quantum states). The rest are smaller open questions from the same
collection. A formal statement can say something other than the problem it names: a proof of a Lean
statement that turns out to have the wrong meaning settles nothing, so this repository pins the
statement it checks and says where it came from.

Listed on research-crafter.com/open.

## No prize

Nothing here pays. The problems are the mathematical community's; the statements are the Formal
Conjectures Authors'. A proof verified here is a machine-checked proof of the Lean statement listed
below, credited to the GitHub handle on the pull request.

## Statements, and reporting a wrong one

The statements are vendored unchanged from
[`google-deepmind/formal-conjectures`](https://github.com/google-deepmind/formal-conjectures) at
commit [`0cad5b9`](https://github.com/google-deepmind/formal-conjectures/tree/0cad5b952cd6db11cf9d9b0e014a4d692553e882),
Apache-2.0, under [`upstream/`](upstream) (see [NOTICE](NOTICE)). The `upstream/` files keep their
licence headers and are not edited.

The collection's own words: statements may not match their sources, and upstream retags problems as
they are solved. If a target does not say what its title says, or a problem is no longer open,
please [open an issue](../../issues/new); we fix or withdraw the problem rather than leave a wrong
target standing.

## The problems

`type_of% @X` is the type of the formal-conjectures theorem `X`, so a `solution` target is exactly
that statement and a `disproof` target is its negation. Both files are checked the same way: Lean
must accept a term of that exact type.

<!-- problems:start -->
| id | problem | target | disproof accepted |
|---|---|---|---|
| [abc-conjecture](https://en.wikipedia.org/wiki/Abc_conjecture) | The abc conjecture | `solution`: `type_of% @ABC.abc`<br>`disproof`: `¬ (type_of% @ABC.abc)` | yes |
| [ame-8-4](https://oqp.iqoqi.oeaw.ac.at) | An AME(8,4) state | `solution`: `type_of% @OpenQuantumProblem35.ame_8_4_open`<br>`disproof`: `¬ (type_of% @OpenQuantumProblem35.ame_8_4_open)` | yes |
| [bing-borsuk-conjecture](https://en.wikipedia.org/wiki/Bing%E2%80%93Borsuk_conjecture) | The Bing-Borsuk conjecture | `solution`: `type_of% @BingBorsuk.bing_borsuk_conjecture`<br>`disproof`: `¬ (type_of% @BingBorsuk.bing_borsuk_conjecture)` | yes |
| [bloch-constant](https://en.wikipedia.org/wiki/Bloch%27s_theorem_(complex_analysis)) | The exact Bloch constant | `solution`: `type_of% @Bloch.blochConstant_exact_value`<br>`disproof`: `¬ (type_of% @Bloch.blochConstant_exact_value)` | yes |
| [carmichael-totient](https://en.wikipedia.org/wiki/Carmichael%27s_totient_function_conjecture) | Carmichael's totient conjecture | `solution`: `type_of% @CarmichaelTotient.charmichaelTotient`<br>`disproof`: `¬ (type_of% @CarmichaelTotient.charmichaelTotient)` | yes |
| [cerny-conjecture](https://en.wikipedia.org/wiki/Synchronizing_word) | Cerny's conjecture | `solution`: `type_of% @CernyConjecture.cerny_conjecture`<br>`disproof`: `¬ (type_of% @CernyConjecture.cerny_conjecture)` | yes |
| [curling-number-conjecture](https://arxiv.org/abs/0912.2382) | The curling number conjecture | `solution`: `type_of% @Arxiv.«0912.2382».curling_number_conjecture`<br>`disproof`: `¬ (type_of% @Arxiv.«0912.2382».curling_number_conjecture)` | yes |
| [euclid-numbers](https://en.wikipedia.org/wiki/Euclid_number) | Infinitely many prime Euclid numbers | `solution`: `type_of% @EuclidNumbers.infinite_prime_euclid_numbers`<br>`disproof`: `¬ (type_of% @EuclidNumbers.infinite_prime_euclid_numbers)` | yes |
| [gerstenhaber-three-matrices](https://doi.org/10.2307/1970336) | Gerstenhaber's theorem on three commuting matrices | `solution`: `type_of% @Gerstenhaber.finrank_adjoin_triple_le`<br>`disproof`: `¬ (type_of% @Gerstenhaber.finrank_adjoin_triple_le)` | yes |
| [goldbach-conjecture](https://en.wikipedia.org/wiki/Goldbach%27s_conjecture) | Goldbach's conjecture | `solution`: `type_of% @GoldbachConjecture.goldbach`<br>`disproof`: `¬ (type_of% @GoldbachConjecture.goldbach)` | yes |
| [graceful-tree-conjecture](https://en.wikipedia.org/wiki/Graceful_labeling) | The graceful tree conjecture | `solution`: `type_of% @GracefulLabeling.graceful_tree_conjecture`<br>`disproof`: `¬ (type_of% @GracefulLabeling.graceful_tree_conjecture)` | yes |
| [graph-isomorphism-in-p](https://en.wikipedia.org/wiki/Graph_isomorphism_problem) | Graph isomorphism is in P | `solution`: `type_of% @GraphIsomorphism.isPolyTime_graphIsomorphic`<br>`disproof`: `¬ (type_of% @GraphIsomorphism.isPolyTime_graphIsomorphic)` | yes |
| [hadamard-conjecture](https://en.wikipedia.org/wiki/Hadamard_matrix) | Hadamard's conjecture | `solution`: `type_of% @Hadamard.HadamardConjecture`<br>`disproof`: `¬ (type_of% @Hadamard.HadamardConjecture)` | yes |
| [inscribed-square-problem](https://en.wikipedia.org/wiki/Inscribed_square_problem) | The inscribed square problem | `solution`: `type_of% @InscribedSquare.inscribed_square_problem`<br>`disproof`: `¬ (type_of% @InscribedSquare.inscribed_square_problem)` | yes |
| [invariant-subspace-problem](https://en.wikipedia.org/wiki/Invariant_subspace_problem) | The invariant subspace problem | `solution`: `type_of% @InvariantSubspaceProblem.Invariant_subspace_problem`<br>`disproof`: `¬ (type_of% @InvariantSubspaceProblem.Invariant_subspace_problem)` | yes |
| [jacobian-conjecture](https://en.wikipedia.org/wiki/Jacobian_conjecture) | The Jacobian conjecture in dimension 2 | `solution`: `type_of% @JacobianConjecture.jacobian_conjecture_two_variables`<br>`disproof`: `¬ (type_of% @JacobianConjecture.jacobian_conjecture_two_variables)` | yes |
| [kakeya-set-conjecture](https://en.wikipedia.org/wiki/Kakeya_set) | The Kakeya set conjecture | `solution`: `type_of% @Kakeya.kakeya_set_conjecture`<br>`disproof`: `¬ (type_of% @Kakeya.kakeya_set_conjecture)` | yes |
| [legendre-conjecture](https://en.wikipedia.org/wiki/Legendre%27s_conjecture) | Legendre's conjecture | `solution`: `type_of% @LegendreConjecture.legendre_conjecture`<br>`disproof`: `¬ (type_of% @LegendreConjecture.legendre_conjecture)` | yes |
| [lehmer-mahler-measure](https://en.wikipedia.org/wiki/Lehmer%27s_conjecture) | Lehmer's Mahler measure problem | `solution`: `type_of% @LehmerMahlerMeasureProblem.lehmer_mahler_measure_problem`<br>`disproof`: `¬ (type_of% @LehmerMahlerMeasureProblem.lehmer_mahler_measure_problem)` | yes |
| [lovasz-conjecture](https://en.wikipedia.org/wiki/Lov%C3%A1sz_conjecture) | Lovasz's conjecture | `solution`: `type_of% @LovaszConjecture.lovasz_conjecture`<br>`disproof`: `¬ (type_of% @LovaszConjecture.lovasz_conjecture)` | yes |
| [montgomery-pair-correlation](https://en.wikipedia.org/wiki/Montgomery%27s_pair_correlation_conjecture) | Montgomery's pair correlation conjecture | `solution`: `type_of% @MontgomeryPairCorrelationConjecture.montgomery_pair_correlation_conjecture`<br>`disproof`: `¬ (type_of% @MontgomeryPairCorrelationConjecture.montgomery_pair_correlation_conjecture)` | yes |
| [odd-perfect-number](https://en.wikipedia.org/wiki/Perfect_number) | No odd perfect number | `solution`: `type_of% @PerfectNumbers.odd_perfect_number_conjecture`<br>`disproof`: `¬ (type_of% @PerfectNumbers.odd_perfect_number_conjecture)` | yes |
| [oppermann-conjecture](https://en.wikipedia.org/wiki/Oppermann%27s_conjecture) | Oppermann's conjecture, part i | `solution`: `type_of% @Oppermann.oppermann_conjecture.parts.i`<br>`disproof`: `¬ (type_of% @Oppermann.oppermann_conjecture.parts.i)` | yes |
| [p-ne-np](https://en.wikipedia.org/wiki/P_versus_NP_problem) | P is not NP | `solution`: `type_of% @ComplexityTheory.P_ne_NP`<br>`disproof`: `¬ (type_of% @ComplexityTheory.P_ne_NP)` | yes |
| [perfect-cuboid](https://en.wikipedia.org/wiki/Euler_brick) | Existence of a perfect cuboid | `solution`: `type_of% @EulerBrick.perfect_euler_brick_existence`<br>`disproof`: `¬ (type_of% @EulerBrick.perfect_euler_brick_existence)` | yes |
| [reconstruction-conjecture](https://en.wikipedia.org/wiki/Reconstruction_conjecture) | The reconstruction conjecture | `solution`: `type_of% @ReconstructionConjecture.reconstruction_conjecture`<br>`disproof`: `¬ (type_of% @ReconstructionConjecture.reconstruction_conjecture)` | yes |
| [rectangles-cover-unit-square](https://mathoverflow.net/q/34145) | Rectangles covering the unit square | `solution`: `type_of% @Mathoverflow34145.rectangles_cover_unit_square`<br>`disproof`: `¬ (type_of% @Mathoverflow34145.rectangles_cover_unit_square)` | yes |
| [schanuel-conjecture](https://en.wikipedia.org/wiki/Schanuel%27s_conjecture) | Schanuel's conjecture | `solution`: `type_of% @Schanuel.schanuel_conjecture`<br>`disproof`: `¬ (type_of% @Schanuel.schanuel_conjecture)` | yes |
| [sic-povm-dimension-56](https://oqp.iqoqi.oeaw.ac.at/sic-povms-and-zauners-conjecture) | A SIC-POVM in dimension 56 | `solution`: `type_of% @OpenQuantumProblem23.hasSICPOVM_56`<br>`disproof`: `¬ (type_of% @OpenQuantumProblem23.hasSICPOVM_56)` | yes |
| [small-cohen-macaulay-modules](https://en.wikipedia.org/wiki/Homological_conjectures_in_commutative_algebra) | Small Cohen-Macaulay modules (existence) | `solution`: `type_of% @SmallCohenMacaulayModules.exists_isSmallCohenMacaulay`<br>`disproof`: `¬ (type_of% @SmallCohenMacaulayModules.exists_isSmallCohenMacaulay)` | yes |
| [total-coloring-conjecture](https://en.wikipedia.org/wiki/Total_coloring) | The total coloring conjecture | `solution`: `type_of% @TotalColoringConjecture.total_coloring_conjecture`<br>`disproof`: `¬ (type_of% @TotalColoringConjecture.total_coloring_conjecture)` | yes |
| [tuza-conjecture](https://en.wikipedia.org/wiki/Tuza%27s_conjecture) | Tuza's conjecture | `solution`: `type_of% @TuzaConjecture.tuza_conjecture`<br>`disproof`: `¬ (type_of% @TuzaConjecture.tuza_conjecture)` | yes |
| [twin-primes](https://en.wikipedia.org/wiki/Twin_prime) | Twin prime conjecture | `solution`: `type_of% @TwinPrimes.twin_primes`<br>`disproof`: `¬ (type_of% @TwinPrimes.twin_primes)` | yes |
| [union-closed-sets](https://en.wikipedia.org/wiki/Union-closed_sets_conjecture) | The union-closed sets conjecture (Frankl) | `solution`: `type_of% @UnionClosed.union_closed`<br>`disproof`: `¬ (type_of% @UnionClosed.union_closed)` | yes |
| [vaught-conjecture](https://en.wikipedia.org/wiki/Vaught_conjecture) | Vaught's conjecture | `solution`: `type_of% @VaughtConjecture.vaught_conjecture`<br>`disproof`: `¬ (type_of% @VaughtConjecture.vaught_conjecture)` | yes |
| [vizing-conjecture](https://en.wikipedia.org/wiki/Vizing%27s_conjecture) | Vizing's conjecture | `solution`: `type_of% @VizingConjecture.vizing_conjecture`<br>`disproof`: `¬ (type_of% @VizingConjecture.vizing_conjecture)` | yes |
| [weighing-matrix-conjecture](https://en.wikipedia.org/wiki/Weighing_matrix) | The weighing matrix conjecture | `solution`: `type_of% @WeighingMatrix.weighing_matrix_conjecture`<br>`disproof`: `¬ (type_of% @WeighingMatrix.weighing_matrix_conjecture)` | yes |
| [wieferich-primes](https://en.wikipedia.org/wiki/Wieferich_prime) | Infinitely many Wieferich primes | `solution`: `type_of% @WieferichPrime.infinite_isWieferichPrime`<br>`disproof`: `¬ (type_of% @WieferichPrime.infinite_isWieferichPrime)` | yes |
| [zagier-mzv-conjecture](https://people.mpim-bonn.mpg.de/zagier/files/scanned/ValuesofZetaFunsAndApplications/fulltext.pdf) | Zagier's dimension conjecture for multiple zeta values | `solution`: `type_of% @ZagierMZV.zagier_conjecture`<br>`disproof`: `¬ (type_of% @ZagierMZV.zagier_conjecture)` | yes |
<!-- problems:end -->

## How to submit

1. Fork this repository.
2. Add exactly one file, `proofs/<problem-id>/<github-login>-<yyyymmdd>.lean`, where `<problem-id>`
   is the id in the table and `<github-login>` is your GitHub login. It must be a Lean file that
   proves the target: for the `solution` target, a theorem named `solution` with the target's type;
   for a disproof, a theorem named `disproof` with the negated type.
3. Open a pull request that adds that file and changes nothing else.

A skeleton for `twin-primes`:

```lean
import FormalConjectures.Wikipedia.TwinPrimes

theorem solution : type_of% @TwinPrimes.twin_primes := by
  sorry -- replace this with the proof
```

The file must start with that exact import (the problem's `statement.module`) and then the theorem.
Imports, `axiom`, `sorry`, `native_decide` and other code-running or axiom-adding constructs are
refused before Lean sees the file, and the proof may use no axioms beyond `propext`,
`Classical.choice` and `Quot.sound`.

## What the check does

On every PR, the `check` workflow (always the copy on the default branch, never the PR's):

- **submission-shape**: lists the PR's changed files through the GitHub API and fails unless the PR
  adds exactly one file matching the name above, for a known problem, named after the PR author.
- **lint**: reads the file as data (not as Lean) and refuses every construct that can run code, add
  an axiom or change the imports. The PR's text never reaches a shell.
- **compile (sandboxed, untrusted)**: builds the file in a network-less sandbox to give the
  submitter Lean's messages early. Nothing downstream trusts this job.
- **verify (comparator, fresh runner)**: rebuilds the target statement and the submitted proof in
  their own sandboxes and compares them with Lean FRO's comparator, which checks that the proof's
  theorem has exactly the target's statement, that every constant it mentions is the same, and that
  it uses no disallowed axiom; then it replays the proof into the Lean kernel.
- **comment**: posts one PR comment, updated in place, with each stage's result.

A verified PR is merged by a maintainer; the index records the result against the contributor's
GitHub handle.

## Licence

This repository's own code is MIT ([LICENSE](LICENSE)). `upstream/` is Apache-2.0, Copyright
2025-2026 The Formal Conjectures Authors; see [NOTICE](NOTICE).
