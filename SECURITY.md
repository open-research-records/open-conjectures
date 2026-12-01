# Security model

Pull requests here come from strangers, and the check must comment on them, so the `check`
workflow runs on `pull_request_target`: from the default branch, with this repository's token.
Unlike a data checker, it has to run the submission: **elaborating a Lean file runs code** (`#eval`,
macros, elaborators, tactics and `initialize` blocks can do anything the Lean process can). The
design is defence in depth: no PR code from the repository's side is ever run, the submitted file is
refused if it uses anything that runs code, and even so it is only ever elaborated inside a sandbox
on a runner that holds nothing worth stealing; the trusted verdict comes from a separate run on a
fresh runner that does not believe the first one.

## Layers

1. **No PR code, and the proof is data.** The workflow file, the checker, the problem files, the
   vendored statements and the lakefile are checked out from the default branch; the PR head is
   never checked out. `submission-shape` lists the PR's files through the API and fails any PR that
   does more than add one `proofs/<problem-id>/<login>-<yyyymmdd>.lean` file (plus, for a problem that asks
   for an explicit answer, its `.answer.lean` file), so a PR that edits
   `checker/`, `.github/`, `problems/` or `upstream/` cannot pass; if it also contains a proof
   file, the default-branch checker still checks that file. The file is downloaded as a git blob
   by sha through the API, at most 1 MB, and handed to the other jobs as an artifact.
2. **Lint, on the file as text** (`checker/lint.py`). The first line must be the problem's
   statement import and no other import is allowed. A lexer that follows Lean's rules for line
   comments, nested block comments, strings, char literals and «quoted» identifiers removes
   comments and literal contents; the remaining code may not contain any construct that runs code
   at elaboration time (`#` commands, `run_cmd`/`run_elab`/`run_meta`/`run_tac`/`by_elab`,
   `macro`, `syntax`, `notation` and its relatives, `elab`, `simproc`, `initialize`), escapes
   the kernel (`axiom`, `opaque`, `unsafe`, `partial`, `implemented_by`, `extern`,
   `native_decide`/`+native`/`Lean.ofReduceBool`, `sorry`), reaches the system (`IO`, `Process`,
   `System`, `unsafe*`, the `Lean`/`Elab`/`Meta` namespaces and `open` of them), or changes
   checking (`set_option` other than bounded heartbeats, recursion depth and linters, which blocks
   `debug.skipKernelTC` and `maxHeartbeats 0`; attributes outside an allowlist, which blocks
   user-registered tactics, elaborators and extensions). Constructs that would make the lexer depend
   on Lean's term grammar (raw strings, interpolated strings, backtick quotations, a `'"'` char
   literal) are refused outright. Invisible and format characters (bidi overrides, zero-width
   spaces) and Cyrillic, Armenian, Cherokee and fullwidth letters are refused, and the code is checked
   again after Unicode NFKC folding so a look-alike of a banned word is refused too. When in doubt
   the lint refuses.
3. **Compile, sandboxed and untrusted** (job `compile`). Only `contents: read` and no secrets.
   `lake build Solution` runs in a bubblewrap sandbox (`checker/sandbox.sh`): new user, network,
   pid, ipc and uts namespaces (so no network at all and no view of the runner's processes), an
   empty environment, a file system made of `/usr`, the toolchain and the project read-only plus the
   project's `.lake` and a private `/tmp` writable, and a 20-minute limit. The runner's home
   directory, its credentials and the runner's own files are not mounted. Only the log leaves the
   job. Its success is not trusted by anything: it exists to give the submitter Lean's messages.
4. **Verify, trusted, on a fresh runner** (job `verify`, `contents: read` only). The verdict comes from
   [comparator](https://github.com/leanprover/comparator), Lean FRO's judge for untrusted proofs,
   built from a pinned commit. The checker writes a trusted `Challenge.lean` from
   `problems/<id>/problem.json` (`theorem solution : type_of% @TwinPrimes.twin_primes := sorry`).
   comparator builds Challenge and Solution, each inside its own landrun (Landlock) sandbox that
   can write only `.lake`; exports both environments with lean4export (also sandboxed); checks that
   the target theorem's name, universe parameters and type are identical to the challenge's and
   that every constant the statement mentions, and every permitted axiom, is identical in the two
   exports; checks that the proof uses no axiom beyond `propext`, `Classical.choice` and
   `Quot.sound` (so `sorry`, `native_decide` and new axioms fail); and replays the solution's
   declarations into a fresh Lean kernel environment. comparator never loads the submission's
   `.olean` into its own process; only the sandboxed exporter reads it. Here the whole comparator
   run is additionally inside the bubblewrap sandbox of layer 3. Weakening the target is therefore
   impossible: the statement must be the target exactly (writing it as `type_of% @…` guarantees
   that), not something defeq-close or stronger-looking.
5. **Least privilege.** The workflow default is `permissions: {}`. `submission-shape` gets
   `contents: read` and `pull-requests: read` (to list files and read the blob); `lint`,
   `compile` and `verify` get `contents: read` only, to check out the default branch (needed while
   the repository is private). Checkouts do not persist credentials, no step passes the token to a
   command, and the sandbox has no network and no view of the runner's processes or files, so
   submitted code cannot reach it. Only `comment`, which runs no repository code, gets
   `pull-requests: write`. No secrets exist.
6. **No PR text in shells, untrusted logs bounded.** The PR author, body and file names reach
   scripts only through environment variables or JSON. Lean's messages about the submission are
   untrusted: the comment shows at most a 3,000-character tail with backticks and control
   characters removed, inside a fenced block, and the optional `Agent:`/`Model:` credit lines are
   reduced to 80 plain characters.
7. **Pinned inputs; caches written only from the default branch.** Lean `v4.33.1` is downloaded
   from its GitHub release and checked against a pinned sha256; comparator, lean4export and landrun
   are built from pinned commits (`checker/tools.json`); Mathlib is pinned in
   `lake-manifest.json` and its prebuilt files come from Mathlib's own cache (`lake exe cache get`).
   All of this is built by `warm-cache.yml` on the default branch and saved to the Actions cache;
   the check jobs only restore it (`actions/cache/restore`, exact keys, failing on a miss). Untrusted
   code only ever runs inside the sandbox, which has no network and so cannot reach the cache
   service. Actions are pinned to commit shas.
8. **Bounded runs.** One run per PR at a time (`concurrency: pr-<number>`, older runs cancelled),
   a 20-minute sandbox limit for compile, 25 minutes for verify, and job timeouts above both.

9. **Answers are audited like proofs are checked.** For a target with an explicit answer, the
   answer file is linted like a proof, compiled in the same sandbox, and the trusted Challenge
   imports it (so the target is `Target answer` with the submitted `answer`). The answer audit
   (`checker/answercheck/AnswerAudit.lean`, default branch only) then loads the compiled answer in
   the sandbox and refuses any answer that is not an explicit formula (README, "Problems that ask
   for a formula"). It reads the same kind of untrusted `.olean` the exporter reads, and the lint
   has already refused anything in the answer file that could run code at elaboration time. Its
   output is one marked JSON line; the answer file cannot print (no `#` commands), so it cannot
   forge it.

Records are not written by CI: a maintainer merges verified proofs.

## Residual risks

- **Sandbox escapes.** A kernel or bubblewrap vulnerability could let code out of the sandbox on
  the compile or verify runner. Out of the sandbox it would find a runner whose token has no
  permissions and no secrets; the cache service would be reachable, so cache poisoning is the
  worst case. Re-running warm-cache from a clean key (bump `checker/tools.json`) recovers.
- **Inside the verify sandbox,** the submission's build runs beside the trusted comparator process
  (same user, same sandbox). landrun's Landlock domain stops it from writing outside `.lake`,
  from signalling processes outside its domain and from using abstract UNIX sockets (Landlock ABI
  6), and Landlock and Yama stop it from tracing its parent. GitHub's ubuntu-24.04 runners had
  Landlock ABI 8 on 2026-11-29, so landrun reports that pathname UNIX socket and UDP restrictions
  (ABI 9 and 10) are not enforced; the bubblewrap layer covers both (an empty network namespace,
  and no host sockets in the mounted file system). If a runner kernel lacked Landlock, landrun's
  best-effort mode would leave only the bubblewrap layer and Yama.
- **The exporter reads the submission's `.olean`.** A crafted `.olean` that exploits lean4export
  could make it print a fake export. comparator still requires the fake export's statement,
  statement dependencies and axioms to match the trusted challenge exactly and re-checks every
  declaration in the Lean kernel, so the attacker would also need a kernel bug.
- **Kernel soundness.** The Lean kernel is trusted (comparator's optional second kernel, nanoda, is
  not enabled here).
- **The lint is a filter, not a parser.** It is deliberately conservative and is not relied on for
  soundness: every check it makes is repeated by comparator (axioms, statement) or contained by the
  sandbox (code execution).
- **The answer audit is a grammar over a list, not a proof of explicitness.** It refuses
  everything outside the grammar. Its risk is a list entry that can encode a computation: sums,
  rounding and remainders are kept to constant subterms for that reason, and binders, partial
  application, function-typed values and non-standard instances are refused. Instances are
  compared with the ones Lean synthesises in an environment where the answer file could not add
  any. The attacks that broke the first version are kept as tests.
- **Statement faithfulness is not a security property.** A Lean statement that says less than the
  problem can be proved without settling the problem. That is what human review of statements and
  issue reports are for.

To report a problem with this model, open a private security advisory on this repository.
