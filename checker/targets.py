"""Build every problem's trusted Challenge statement, catching a wrong module or theorem name.

    python -m checker.targets [problems/<id> ...]

For each target of each problem this writes `Challenge.lean` exactly as a submission's check does
(checker/challenge.py) and runs `lake build Challenge`, which elaborates the target's type. A typo in
a problem's `statement.module` or in a target's `type` fails here, on the default branch, instead of
in every contributor's pull request. Needs the built .lake directory (warm-cache.yml restores it).

Exit 0: every target elaborated. 1: at least one did not; its error is printed.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from .challenge import challenge_source
from .problems import REPO_ROOT, all_problems, load

CHALLENGE = REPO_ROOT / "Challenge.lean"


def build(problem: dict, theorem: str) -> tuple[bool, str]:
    CHALLENGE.write_text(challenge_source(problem, theorem))
    done = subprocess.run(["lake", "build", "Challenge"], cwd=REPO_ROOT, capture_output=True, text=True)
    return done.returncode == 0, (done.stdout + done.stderr)[-3000:]


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    a.add_argument("problem", nargs="*", type=Path, help="problems/<id> directories (default: all)")
    args = a.parse_args(argv)
    problems = [load(p) for p in args.problem] if args.problem else all_problems()
    bad = 0
    for p in problems:
        for t in p["targets"]:
            ok, log = build(p, t["theorem"])
            print(f"{'ok  ' if ok else 'FAIL'} {p['id']} {t['theorem']}")
            if not ok:
                bad += 1
                print(log, file=sys.stderr)
    CHALLENGE.unlink(missing_ok=True)
    print(f"{len(problems)} problems, {bad} target(s) did not elaborate", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
