"""Unit tests for checker.lint: every banned construct, and the tricky lexing cases."""

import pytest

from checker.lint import lint
from checker.problems import PROBLEMS

# Two shapes of problem: one that accepts only a proof, one that also accepts a disproof.
PROOF_ONLY = {
    "number": "twin-primes",
    "statement": {"module": "FormalConjectures.Wikipedia.TwinPrimes"},
    "targets": [{"theorem": "solution", "kind": "proof", "type": "type_of% @TwinPrimes.twin_primes"}],
}
BOTH = {
    "number": "goldbach-conjecture",
    "statement": {"module": "FormalConjectures.Wikipedia.GoldbachConjecture"},
    "targets": [
        {"theorem": "solution", "kind": "proof", "type": "type_of% @GoldbachConjecture.goldbach"},
        {"theorem": "disproof", "kind": "disproof", "type": "¬ (type_of% @GoldbachConjecture.goldbach)"},
    ],
}
HEADER = "import FormalConjectures.Wikipedia.TwinPrimes\n"
GOOD = "theorem solution : type_of% @TwinPrimes.twin_primes := by\n  exact foo\n"


def run(body, problem=PROOF_ONLY, header=HEADER):
    return lint(header + body, problem)


def refused(body, problem=PROOF_ONLY, needle=None):
    r = run(body, problem)
    assert not r["ok"], f"expected a finding for: {body!r}"
    if needle:
        assert any(needle in f for f in r["findings"]), r["findings"]
    return r


def allowed(body, problem=PROOF_ONLY):
    r = run(body, problem)
    assert r["ok"], r["findings"]
    return r


def test_valid_file():
    r = allowed(GOOD)
    assert r["direction"] == "solution"


def test_disproof_only_where_accepted():
    body = "theorem disproof : ¬ (type_of% @GoldbachConjecture.goldbach) := by\n  exact foo\n"
    r = lint("import FormalConjectures.Wikipedia.GoldbachConjecture\n" + body, BOTH)
    assert r["ok"], r["findings"]
    assert r["direction"] == "disproof"
    refused("theorem disproof : ¬ (type_of% @TwinPrimes.twin_primes) := by\n  exact foo\n", needle="no 'theorem solution'")


def test_header_must_be_exact():
    assert not lint(GOOD, PROOF_ONLY)["ok"]
    assert not lint("import Mathlib\n" + GOOD, PROOF_ONLY)["ok"]
    assert not lint("import FormalConjectures.Wikipedia.ABC\n" + GOOD, PROOF_ONLY)["ok"]
    assert not lint(" " + HEADER + GOOD, PROOF_ONLY)["ok"]


def test_extra_import_refused():
    refused("import Mathlib\n" + GOOD, needle="'import'")


@pytest.mark.parametrize("bad", [
    "#eval 1 + 1",
    "#eval IO.Process.run { cmd := \"ls\" }",
    "#exit",
    "#print axioms solution",
    "#  eval 1",
    "run_cmd pure ()",
    "run_elab pure ()",
    "run_meta pure ()",
    "elab \"foo\" : tactic => pure ()",
    "elab_rules : tactic | _ => pure ()",
    "macro \"foo\" : tactic => \x60(tactic| rfl)",
    "macro_rules | _ => pure ()",
    "syntax \"foo\" : tactic",
    "notation \"ℕ\" => Int",
    "local notation \"x\" => 1",
    "infixl:65 \" +++ \" => HAdd.hAdd",
    "initialize pure ()",
    "builtin_initialize pure ()",
    "@[extern \"foo\"] def f : Nat := 0",
    "@[implemented_by g] def f : Nat := 0",
    "attribute [implemented_by g] f",
    "@[tactic foo] def f := 0",
    "@[positivity foo] def f := 0",
    "@[export foo] def f : Nat := 0",
    "unsafe def f : Nat := 0",
    "partial def f : Nat → Nat := f",
    "axiom cheat : False",
    "opaque f : Nat",
    "set_option debug.skipKernelTC true",
    "set_option maxHeartbeats 0",
    "set_option maxHeartbeats 4000001",
    "set_option trace.Meta.synthInstance true",
    "set_option pp.all true",
    "open private foo in",
    "open Lean Elab in",
    "theorem t : 2 = 2 := by native_decide",
    "theorem t : 2 = 2 := by decide +native",
    "theorem t : 2 = 2 := Lean.ofReduceBool _ _ rfl",
    "def f := unsafeCast 0",
    "def f := unsafeBaseIO (pure 0)",
    "def f : IO Unit := pure ()",
    "def f := IO.println \"x\"",
    "simproc foo (_) := fun _ => pure .continue",
    "theorem t : True := by sorry",
    "theorem t : True := by admit",
    "theorem t : True := sorryAx _",
    "theorem t : True := by stop",
    "prelude",
    "namespace Foo",
    "def f := s!\"{1}\"",
    "def f := r#\"x\"#",
    "def f := \x60foo",
])
def test_banned(bad):
    refused(bad + "\n" + GOOD)


@pytest.mark.parametrize("ok", [
    "set_option maxHeartbeats 400000 in",
    "set_option maxHeartbeats 4000000 in",
    "set_option synthInstance.maxHeartbeats 100000 in",
    "set_option maxRecDepth 10000 in",
    "set_option linter.unusedVariables false in",
    "attribute [-simp] Nat.add_comm",
    "attribute [local simp] Nat.add_comm",
    "@[simp] lemma l : (1 : ℕ) = 1 := rfl",
    "open Nat Finset Real",
    "open scoped BigOperators",
    "noncomputable def g : ℕ → ℕ := fun n => n",
    "def α' : ℕ := 0",
    "lemma helper (ε : ℝ) (hε : 0 < ε) : 0 < ε := hε",
    "def card' := (Finset.range 3).card",
    "instance : Inhabited ℕ := ⟨0⟩",
])
def test_allowed(ok):
    allowed(ok + "\n" + GOOD)


@pytest.mark.parametrize("ok", [
    "-- #eval axiom unsafe sorry IO\n",
    "/- #eval axiom unsafe sorry -/\n",
    "/-- A doc comment: \x60#eval\x60, \x60axiom\x60, native_decide. -/\n",
    "/-! Module doc: macro syntax notation -/\n",
    "/- outer /- nested #eval -/ still a comment: axiom -/\n",
    "def s := \"#eval axiom -- /- sorry\"\n",
    "def s := \"a \\\" #eval\"\n",
    "def c := '\\\"'\n",
    "def c := 'x'\n",
    "def «weird name» := 0\n",
    "def «#eval» := 0\n",
])
def test_banned_words_in_comments_and_strings_are_allowed(ok):
    allowed(ok + GOOD)


@pytest.mark.parametrize("bad, needle", [
    ("/- a -/ #eval 1 -/\n", "'#' commands"),                       # comment closed before #eval
    ("/- /- -/ -/ axiom x : False\n", "'axiom'"),                   # nesting closes properly
    ("def s := \"a \\\\\" #eval 1\n", "'#' commands"),              # escaped backslash ends the string
    ("def s := \"--\" axiom x : False\n", "'axiom'"),               # -- inside a string is not a comment
    ("def s := \"/-\" axiom x : False -- \"-/\"\n", "'axiom'"),      # /- inside a string is not a comment
    ("def c := '\"'  axiom x : False\n", "char literal"),          # a '"' char literal is refused outright
    ("/- unterminated #eval\n", "unterminated block comment"),
    ("def s := \"unterminated\n", "unterminated string"),
])
def test_lexer_tricks(bad, needle):
    refused(bad + GOOD, needle=needle)


@pytest.mark.parametrize("bad, needle", [
    ("аxiom x : False\n", "Cyrillic"),                         # Cyrillic а
    ("def f := іо\n", "Cyrillic"),
    ("ａｘｉｏｍ x : False\n", "fullwidth"),     # ａｘｉｏｍ
    ("ax​iom x : False\n", "invisible"),                        # zero-width space
    ("def s := 1 ‮-- \n", "invisible"),                         # bidi override
    ("def f :=   1\n", "invisible"),                            # no-break space
    ("\U0001d41a\U0001d431\U0001d422\U0001d428\U0001d426 x : False\n", "look-alike"),  # math bold "axiom"
    ("def x := \U0001d5dc\U0001d5e2.println\n", "look-alike"),       # math sans-serif "IO"
])
def test_unicode_lookalikes(bad, needle):
    refused(bad + GOOD, needle=needle)


def test_greek_and_math_letters_allowed():
    allowed("lemma l (α β : Type) (ε : ℝ) (f : ℕ → ℝ) : ∀ᶠ n in Filter.atTop, f n = f n := sorry_free\n".replace("sorry_free", "Filter.Eventually.of_forall (fun _ => rfl)") + GOOD)


def test_exactly_one_target_theorem():
    refused(GOOD + GOOD, needle="more than once")
    refused("theorem other : True := trivial\n", needle="no 'theorem solution'")


def test_size_and_encoding(tmp_path):
    from checker.lint import main
    big = tmp_path / "big.lean"
    big.write_bytes(HEADER.encode() + b"-" * 1_000_001)
    assert main(["--file", str(big), "--problem", str(PROBLEMS / "test-0")]) == 1
    bad = tmp_path / "bad.lean"
    bad.write_bytes(HEADER.encode() + b"\xff\xfe")
    assert main(["--file", str(bad), "--problem", str(PROBLEMS / "test-0")]) == 1
    good = tmp_path / "good.lean"
    good.write_text(HEADER + GOOD)
    assert main(["--file", str(good), "--problem", str(PROBLEMS / "twin-primes")]) == 0
