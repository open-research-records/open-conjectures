"""Elaborate every problem's target statement, catching a wrong module or theorem name.

    python -m checker.targets [problems/<id> ...]

Each target becomes one `example : <target type> := sorry` line in a single `Targets.lean` that
imports every problem's statement module; `lake env lean Targets.lean` elaborates all of them in one
pass (much faster than building a Challenge per problem, and the target type is the same expression
checker/challenge.py writes). A typo in a problem's `statement.module` or in a target's `type` fails
here, on the default branch, instead of in every contributor's pull request.

Needs the built .lake directory (warm-cache.yml restores it).

Exit 0: every target elaborated. 1: at least one did not; the failing problem and its error print.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from .problems import REPO_ROOT, all_problems, load

TARGETS = REPO_ROOT / "Targets.lean"
ERROR = re.compile(r"^Targets\.lean:(\d+):\d+: error", re.MULTILINE)


def source(problems: list[dict]) -> tuple[str, list[tuple[int, str, str]]]:
    """The Lean file, and for each example line the (line, problem id, theorem) it checks."""
    modules = sorted({p["statement"]["module"] for p in problems})
    lines = [f"import {m}" for m in modules] + [""]
    where: list[tuple[int, str, str]] = []
    for p in problems:
        for t in p["targets"]:
            lines.append(f"-- {p['id']} {t['theorem']}")
            lines.append(f"example : {t['type']} := sorry")
            where.append((len(lines), p["id"], t["theorem"]))
    return "\n".join(lines) + "\n", where


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    a.add_argument("problem", nargs="*", type=Path, help="problems/<id> directories (default: all)")
    args = a.parse_args(argv)
    problems = [load(p) for p in args.problem] if args.problem else all_problems()
    text, where = source(problems)
    TARGETS.write_text(text)
    try:
        done = subprocess.run(["lake", "env", "lean", TARGETS.name], cwd=REPO_ROOT, capture_output=True, text=True)
    finally:
        TARGETS.unlink(missing_ok=True)
    out = done.stdout + done.stderr
    failed_lines = {int(m.group(1)) for m in ERROR.finditer(out)}
    by_line = {line: (pid, theorem) for line, pid, theorem in where}
    failed = sorted({by_line[line][0] for line in failed_lines if line in by_line})
    print(f"{len(problems)} problems, {len(where)} targets, {len(failed)} failed")
    if failed:
        print(out[-6000:], file=sys.stderr)
        print("failed: " + ", ".join(failed), file=sys.stderr)
    return 1 if failed or done.returncode != 0 else 0


if __name__ == "__main__":
    sys.exit(main())
