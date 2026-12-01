"""Load the problem files (problems/<id>/problem.json)."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PROBLEMS = REPO_ROOT / "problems"


def load(problem_dir: Path) -> dict:
    return json.loads((Path(problem_dir) / "problem.json").read_text())


def all_problems(root: Path = PROBLEMS, include_tests: bool = False) -> list[dict]:
    out = []
    for d in sorted(root.iterdir(), key=lambda d: (not d.name.isdigit(), int(d.name) if d.name.isdigit() else 0, d.name)):
        if (d / "problem.json").is_file():
            p = load(d)
            if include_tests or not p.get("test_only"):
                out.append(p)
    return out


def target(problem: dict, theorem: str) -> dict:
    for t in problem["targets"]:
        if t["theorem"] == theorem:
            return t
    raise KeyError(f"problem {problem['number']} has no target '{theorem}'")
