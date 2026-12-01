"""Compile and verify one submitted proof, the way check.yml does (also used by tests/lean/selftest.py).

    python -m checker.pipeline compile --problem problems/20 --file proof.lean --log compile.log
    python -m checker.pipeline verify  --problem problems/20 --theorem solution --file proof.lean --log verify.log

compile: copies the file to Solution.lean and runs 'lake build Solution' in the sandbox
(checker/sandbox.sh). Its result only gives the submitter Lean's messages early; nothing trusts it.

verify: writes the trusted Challenge.lean for the target (checker/challenge.py) and runs Lean FRO's
comparator in the sandbox. comparator rebuilds Challenge and Solution itself (each build inside its
own landrun sandbox), exports both with lean4export, checks that the theorem's statement and every
constant it mentions are identical to the challenge's, that the proof uses no axiom beyond propext,
Classical.choice and Quot.sound, and replays the solution into the Lean kernel. Exit 0 means
all of that held.

With --answer-file (problems that ask for an explicit answer) the answer file is placed as
Answer.lean next to Solution.lean; without it, any Answer.lean left over is removed.

Both exit with the command's status (124 or 137 on a timeout). --no-sandbox runs without
bubblewrap and with comparator's fake landrun: for local development on machines without
bubblewrap or landrun only, never on untrusted files.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .challenge import challenge_source, config
from .problems import load

REPO_ROOT = Path(__file__).resolve().parent.parent
SANDBOX = REPO_ROOT / "checker" / "sandbox.sh"


def run(cmd: list[str], log: Path, timeout: int, sandbox: bool, env_extra: dict | None = None) -> int:
    env = dict(os.environ)
    env["SANDBOX_TIMEOUT"] = str(timeout)
    env.update(env_extra or {})
    full = [str(SANDBOX), str(REPO_ROOT), *cmd] if sandbox else cmd
    with open(log, "wb") as out:
        try:
            p = subprocess.run(full, cwd=REPO_ROOT, stdout=out, stderr=subprocess.STDOUT, env=env,
                               timeout=None if sandbox else timeout)
            return p.returncode
        except subprocess.TimeoutExpired:
            out.write(b"\n[timed out]\n")
            return 124


def place_solution(file: Path, answer: Path | None = None) -> None:
    shutil.copyfile(file, REPO_ROOT / "Solution.lean")
    if answer is not None:
        shutil.copyfile(answer, REPO_ROOT / "Answer.lean")
    else:
        (REPO_ROOT / "Answer.lean").unlink(missing_ok=True)


def compile_proof(problem_dir: Path, file: Path, log: Path, timeout: int, sandbox: bool,
                  answer: Path | None = None) -> int:
    load(problem_dir)
    place_solution(file, answer)
    return run(["lake", "build", *(["Answer"] if answer else []), "Solution"], log, timeout, sandbox)


def verify_proof(problem_dir: Path, theorem: str, file: Path, log: Path, timeout: int, sandbox: bool,
                 answer: Path | None = None) -> int:
    problem = load(problem_dir)
    (REPO_ROOT / "Challenge.lean").write_text(challenge_source(problem, theorem))
    (REPO_ROOT / "comparator.json").write_text(json.dumps(config(theorem), indent=2) + "\n")
    place_solution(file, answer)
    extra = {}
    if not sandbox:
        tools = Path(os.environ.get("TOOLS_DIR", ""))
        extra = {"COMPARATOR_LANDRUN": os.environ.get("COMPARATOR_LANDRUN", str(tools / "fake-landrun.sh")),
                 "COMPARATOR_LEAN4EXPORT": os.environ.get("COMPARATOR_LEAN4EXPORT", str(tools / "lean4export")),
                 "PATH": f"{tools}:{os.environ['PATH']}"}
    return run(["lake", "env", "comparator", "comparator.json"], log, timeout, sandbox, extra)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("compile", "verify"):
        s = sub.add_parser(name)
        s.add_argument("--problem", required=True, type=Path)
        s.add_argument("--file", required=True, type=Path)
        s.add_argument("--log", required=True, type=Path)
        s.add_argument("--timeout", type=int, default=1200)
        s.add_argument("--no-sandbox", action="store_true")
        s.add_argument("--answer-file", type=Path)
        if name == "verify":
            s.add_argument("--theorem", required=True)
    a = p.parse_args(argv)
    file = a.file.resolve()
    answer = a.answer_file.resolve() if a.answer_file and a.answer_file.is_file() else None
    if a.cmd == "compile":
        code = compile_proof(a.problem, file, a.log, a.timeout, not a.no_sandbox, answer)
    else:
        code = verify_proof(a.problem, a.theorem, file, a.log, a.timeout, not a.no_sandbox, answer)
    print(f"{a.cmd}: exit {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
