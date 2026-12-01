"""Turn the stage results of one check run into the record written to the artifact and the comment.

    python -m checker.report --problem problems/20 --lint lint.json --compile-result success \
        --compile-log compile.log --verify-result success --verify-log verify.log --out record.json \
        [--answer answer.json]

--answer is the answer audit's result (checker/answer.py), for targets that use an answer: the
proof is verified only if comparator accepted it and the answer passed the audit.

Reads PR_AUTHOR, PR_BODY, PR_NUMBER, HEAD_SHA, CHECKER_COMMIT from the environment (never from the
command line, so no PR text passes through a shell). The logs are untrusted (they contain Lean's
messages about the submitted file); only a cleaned, bounded tail is kept.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from .problems import load, target

CREDIT_LINE = re.compile(r"^\s*(Agent|Model)\s*:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
SAFE = re.compile(r"[^A-Za-z0-9 ._/:+()@-]")
LOG_TAIL = 3000


def credit_lines(body: str | None) -> dict:
    """The optional Agent: and Model: lines of a PR body, first of each, sanitised to 80 plain characters."""
    out: dict = {}
    for key, value in CREDIT_LINE.findall(body or ""):
        key = key.lower()
        if key not in out:
            clean = SAFE.sub("", value)[:80].strip()
            if clean:
                out[key] = clean
    return out


def clean_log(text: str, limit: int = LOG_TAIL) -> str:
    """A bounded tail of an untrusted log, safe to put inside a fenced code block."""
    text = text.replace("\r", "")
    text = re.sub(r"[^\S\n]+\n", "\n", text)
    text = "".join(ch for ch in text if ch == "\n" or (ch.isprintable() and ch != "\x60"))
    lines = [ln for ln in text.split("\n") if not ln.startswith("WARNING: THIS IS NOT REAL LANDRUN")]
    text = "\n".join(lines).strip()
    if len(text) > limit:
        text = "…\n" + text[-limit:]
    return text


def build(problem: dict, lint: dict | None, stages: dict, logs: dict, env: dict, answer: dict | None = None) -> dict:
    record: dict = {"problem": problem["number"]}
    theorem = (lint or {}).get("direction")
    uses_answer = False
    if theorem:
        t = target(problem, theorem)
        uses_answer = bool(t.get("uses_answer"))
        record.update(theorem=theorem, kind=t["kind"], target_type=t["type"], upstream=t["upstream"])
        if t.get("note"):
            record["target_note"] = t["note"]
    if uses_answer:
        stages = {**stages, "answer": "success" if answer and answer.get("ok") else ("failure" if answer else "skipped")}
        record["answer_findings"] = [str(f)[:300] for f in (answer or {}).get("findings", [])][:30]
        record["answer_constants"] = [str(c)[:120] for c in (answer or {}).get("constants", [])][:200]
    record["stages"] = stages
    record["lint_findings"] = (lint or {}).get("findings", [])
    record["verified"] = stages.get("verify") == "success" and (not uses_answer or stages.get("answer") == "success")
    if record["verified"]:
        record["axioms"] = "at most propext, Classical.choice, Quot.sound"
    failed = next((s for s in ("lint", "compile", "answer", "verify") if stages.get(s) not in (None, "success", "skipped")), None)
    if failed and failed in logs:
        record["log_tail"] = clean_log(logs[failed])
    record["solver"] = env.get("PR_AUTHOR", "")
    record.update(credit_lines(env.get("PR_BODY")))
    for key, name in (("PR_NUMBER", "pr"), ("HEAD_SHA", "head_sha"), ("CHECKER_COMMIT", "checker_commit")):
        if env.get(key):
            record[name] = int(env[key]) if key == "PR_NUMBER" else env[key]
    return record


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--problem", required=True, type=Path)
    p.add_argument("--lint", type=Path)
    p.add_argument("--compile-result", default="skipped")
    p.add_argument("--compile-log", type=Path)
    p.add_argument("--verify-result", default="skipped")
    p.add_argument("--verify-log", type=Path)
    p.add_argument("--answer", type=Path, help="the answer audit's JSON (checker/answer.py)")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args(argv)
    problem = load(a.problem)
    lint = json.loads(a.lint.read_text()) if a.lint and a.lint.is_file() else None
    stages = {
        "lint": "success" if lint and lint.get("ok") else ("failure" if lint else "skipped"),
        "compile": a.compile_result or "skipped",
        "verify": a.verify_result or "skipped",
    }
    logs = {}
    for name, path in (("compile", a.compile_log), ("verify", a.verify_log)):
        if path and path.is_file():
            logs[name] = path.read_text(errors="replace")[-200_000:]
    answer = None
    if a.answer and a.answer.is_file():
        try:
            answer = json.loads(a.answer.read_text())
        except json.JSONDecodeError:
            answer = {"ok": False, "findings": ["unreadable answer audit result"]}
    record = build(problem, lint, stages, logs, dict(os.environ), answer)
    a.out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("## lean-check result\n\n~~~json\n" + json.dumps(record, indent=2, ensure_ascii=False) + "\n~~~\n")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a") as f:
            f.write(f"record={json.dumps(record, separators=(',', ':'), ensure_ascii=False)}\n")
            f.write(f"verified={'true' if record['verified'] else 'false'}\n")
    print(json.dumps(record, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
