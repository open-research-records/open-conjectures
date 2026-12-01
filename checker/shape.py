"""Decide whether a pull request has the shape of a submission, from its file list only.

A submission PR adds exactly one file, proofs/<problem>/<github-login>-<yyyymmdd>.lean, where
<github-login> is the PR author and <problem> is a directory under problems/. For a problem that
asks for an explicit answer (problem.json has "answer"), the PR may also add the answer file
proofs/<problem>/<github-login>-<yyyymmdd>.answer.lean, with the same name stem; nothing else.

    python -m checker.shape --files files.json --author LOGIN --problems problems --out shape.json

files.json is the output of 'gh api --paginate --slurp repos/O/R/pulls/N/files' (a list of pages)
or a flat list of file objects. Always exits 0; the verdict is the "ok" field.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

NAME = re.compile(r"^proofs/([a-z0-9][a-z0-9-]*)/([A-Za-z0-9][A-Za-z0-9-]{0,38})-([0-9]{8})\.lean$")
ANSWER = re.compile(r"^proofs/([a-z0-9][a-z0-9-]*)/([A-Za-z0-9][A-Za-z0-9-]{0,38})-([0-9]{8})\.answer\.lean$")
SHAPE = "proofs/<problem>/<github-login>-<yyyymmdd>.lean"


def flatten(files) -> list[dict]:
    if files and isinstance(files[0], list):
        return [f for page in files for f in page]
    return list(files)


def judge(files: list[dict], author: str, problem_ids: set[str], answer_ids: set[str] = frozenset()) -> dict:
    """answer_ids: the problems that take an answer file (problem.json has "answer")."""
    errors: list[str] = []
    candidates = [f for f in files if NAME.match(f.get("filename", "")) and f.get("status") == "added"]
    answers = [f for f in files if ANSWER.match(f.get("filename", "")) and f.get("status") == "added"]
    submission = None
    if len(candidates) == 1:
        f = candidates[0]
        pid, login, date = NAME.match(f["filename"]).groups()
        submission = {"path": f["filename"], "problem": pid, "login": login, "date": date, "blob_sha": f["sha"]}
        if pid not in problem_ids:
            errors.append(f"unknown problem '{pid}'; see the README for the list")
            submission = None
        else:
            if login.lower() != author.lower():
                errors.append(f"file name login '{login}' is not the PR author '{author}'")
            try:
                dt.datetime.strptime(date, "%Y%m%d")
            except ValueError:
                errors.append(f"'{date}' is not a yyyymmdd date")
    elif not candidates:
        errors.append(f"no new {SHAPE} file in this PR")
    chosen = candidates[0] if len(candidates) == 1 else None
    answer = None
    if chosen and len(answers) == 1 and answers[0]["filename"] == chosen["filename"][: -len(".lean")] + ".answer.lean":
        answer = answers[0]
        if submission is not None:
            if submission["problem"] not in answer_ids:
                errors.append(f"problem '{submission['problem']}' takes no answer file")
            else:
                submission["answer_path"] = answer["filename"]
                submission["answer_blob_sha"] = answer["sha"]
    others = [f for f in files if f is not chosen and f is not answer]
    if len(candidates) > 1:
        errors.append(f"{len(candidates)} proof files; a PR adds exactly one")
    elif others:
        shown = ", ".join(f"{f.get('filename')} ({f.get('status')})" for f in others[:10])
        more = f" and {len(others) - 10} more" if len(others) > 10 else ""
        errors.append(f"a submission PR adds one proof file (and, where the problem asks for an answer, its "
                      f".answer.lean file) and changes nothing else; also changed: {shown}{more}")
    return {"ok": not errors, "errors": errors, "submission": submission, "files_changed": len(files)}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--files", required=True, type=Path)
    p.add_argument("--author", required=True)
    p.add_argument("--problems", required=True, type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args(argv)
    files = flatten(json.loads(a.files.read_text()))
    ids = {d.name for d in a.problems.iterdir() if (d / "problem.json").is_file()}
    answer_ids = {d for d in ids if "answer" in json.loads((a.problems / d / "problem.json").read_text())}
    verdict = judge(files, a.author, ids, answer_ids)
    text = json.dumps(verdict, indent=2)
    print(text)
    if a.out:
        a.out.write_text(text + "\n")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        sub = verdict["submission"] or {}
        with open(gh_out, "a") as f:
            f.write(f"ok={'true' if verdict['ok'] else 'false'}\n")
            f.write(f"problem={sub.get('problem', '')}\n")
            f.write(f"blob_sha={sub.get('blob_sha', '')}\n")
            f.write(f"answer_blob_sha={sub.get('answer_blob_sha', '')}\n")
            f.write(f"verdict={json.dumps(verdict, separators=(',', ':'))}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
