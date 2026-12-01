"""Render the README's problem table from problems/*/problem.json (test-only problems are left out).

    python -m checker.readme          # rewrite the table in README.md
    python -m checker.readme --check  # exit 1 if README.md is out of date
"""

from __future__ import annotations

import argparse
import sys

from .problems import REPO_ROOT, all_problems

START, END = "<!-- problems:start -->", "<!-- problems:end -->"


def table(problems: list[dict]) -> str:
    rows = [
        "| id | problem | target | disproof accepted |",
        "|---|---|---|---|",
    ]
    for p in problems:
        targets = "<br>".join(f"`{t['theorem']}`: `{t['type']}`" for t in p["targets"])
        rows.append(
            f"| [{p['id']}]({p['url']}) | {p['title']} | {targets} | "
            f"{'yes' if p['accepts_negation'] else 'no'} |"
        )
    return "\n".join(rows)


def render(text: str) -> str:
    head, _, rest = text.partition(START)
    _, _, tail = rest.partition(END)
    return f"{head}{START}\n{table(all_problems())}\n{END}{tail}"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true")
    a = p.parse_args(argv)
    path = REPO_ROOT / "README.md"
    text = path.read_text()
    new = render(text)
    if a.check:
        if new != text:
            print("README.md is out of date: run python -m checker.readme")
            return 1
        return 0
    path.write_text(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
