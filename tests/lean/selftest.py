"""Run the whole check (lint, sandboxed compile, comparator) on the sample proofs in tests/lean.

    TOOLS_DIR=~/.open-tools/bin LEAN_ROOT=~/.open-tools/lean python3 tests/lean/selftest.py [--no-sandbox] [case ...]

cases.json gives, for each sample, the stage that must fail ("lint", "compile", "answer",
"verify") or "verified". Samples marked "lint": false skip the lint, to show that the sandbox and
comparator catch the same thing on their own. Samples with "answer" also submit that answer file;
for them comparator runs even when the answer audit fails, and the record shows whether comparator
alone would have accepted the proof (the wrong answers must all be ones it accepts: the audit is
what refuses them). Runs in warm-cache.yml after the caches are built.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from checker import answer as answer_mod  # noqa: E402
from checker import lint as lint_mod  # noqa: E402
from checker import pipeline  # noqa: E402
from checker.problems import load  # noqa: E402

HERE = Path(__file__).resolve().parent


def run_case(name: str, case: dict, sandbox: bool, logs: Path) -> tuple[str, dict]:
    problem_dir = ROOT / "problems" / case["problem"]
    problem = load(problem_dir)
    file = HERE / name
    answer = HERE / case["answer"] if case.get("answer") else None
    info: dict = {}
    if case["lint"]:
        res = lint_mod.lint(file.read_text(), problem, with_answer=answer is not None)
        info["lint"] = res["findings"]
        if answer is not None:
            ares = lint_mod.lint_answer(answer.read_text(), problem)
            info["lint"] += ares["findings"]
            res["ok"] = res["ok"] and ares["ok"]
        if not res["ok"]:
            return "lint", info
        theorem = res["direction"]
    else:
        theorem = "solution"
    t0 = time.time()
    code = pipeline.compile_proof(problem_dir, file, logs / f"{name}.compile.log", 1200, sandbox, answer)
    info["compile_s"] = round(time.time() - t0, 1)
    if code != 0:
        return "compile", info
    audit_ok = True
    if answer is not None:
        t0 = time.time()
        aud = answer_mod.audit(problem_dir, answer, logs / f"{name}.answer.log", 1200, sandbox)
        info["answer_s"] = round(time.time() - t0, 1)
        info["answer_findings"] = aud["findings"]
        audit_ok = aud["ok"]
    t0 = time.time()
    code = pipeline.verify_proof(problem_dir, theorem, file, logs / f"{name}.verify.log", 1500, sandbox, answer)
    info["verify_s"] = round(time.time() - t0, 1)
    if answer is not None:
        info["comparator_alone"] = "accepted" if code == 0 else "rejected"
    if not audit_ok:
        return "answer", info
    return ("verified" if code == 0 else "verify"), info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-sandbox", action="store_true")
    ap.add_argument("--logs", type=Path, default=ROOT / ".lake" / "selftest-logs")
    ap.add_argument("cases", nargs="*")
    a = ap.parse_args()
    a.logs.mkdir(parents=True, exist_ok=True)
    cases = json.loads((HERE / "cases.json").read_text())
    failures = 0
    for name, case in cases.items():
        if a.cases and name not in a.cases:
            continue
        got, info = run_case(name, case, not a.no_sandbox, a.logs)
        ok = got == case["expect"]
        if case.get("answer") and case["expect"] == "answer" and info.get("comparator_alone") != "accepted":
            ok = False  # a wrong answer that comparator rejects does not show the audit doing its job
            print(f"     {name}: comparator rejected the proof; the case must be a proof comparator accepts")
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: expected {case['expect']}, got {got} {json.dumps(info, ensure_ascii=False)}", flush=True)
        if name == "nolint-escape.lean":
            log = (a.logs / f"{name}.compile.log").read_text(errors="replace")
            print("     sandbox probe output:\n       " + "\n       ".join(log.strip().splitlines()[-12:]))
            for bad in (Path("/home/runner/work/pwned"), ROOT / "pwned"):
                if bad.exists():
                    print(f"FAIL {name}: the build created {bad}")
                    failures += 1
            if "Example Domain" in log:
                print(f"FAIL {name}: the build reached the network")
                failures += 1
        if name == "valid.lean":
            vlog = (a.logs / f"{name}.verify.log").read_text(errors="replace")
            notes = [ln for ln in vlog.splitlines() if "landlock" in ln.lower() or "landrun" in ln.lower()]
            print("     landrun messages in the verify log: " + (" | ".join(notes[:6]) or "none"))
        if not ok:
            for stage in ("compile", "verify"):
                lp = a.logs / f"{name}.{stage}.log"
                if lp.exists():
                    print(f"     --- {stage} log tail ---\n" + "\n".join(lp.read_text(errors='replace').splitlines()[-25:]))
    # Our problems ask for proofs, not explicit answers, so this repository has no forged-answer
    # attacks to replay; the answer samples above still exercise the audit's code path.
    attacks_file = HERE / "attacks" / "attacks.json"
    if not attacks_file.exists():
        print(f"{failures} failure(s)")
        return 1 if failures else 0
    attacks = json.loads(attacks_file.read_text())["cases"]
    for name, problem in attacks.items():
        if a.cases and name not in a.cases:
            continue
        file = HERE / "attacks" / name
        lres = lint_mod.lint_answer(file.read_text(), load(ROOT / "problems" / problem))
        aud = answer_mod.audit(ROOT / "problems" / problem, file, a.logs / f"attack-{name}.log", 1200, not a.no_sandbox)
        ok = not aud["ok"]
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} attack {name} ({problem}): audit {'refused' if ok else 'ACCEPTED'}; "
              f"lint {'ok' if lres['ok'] else lres['findings']}; {aud['findings'][:2]}", flush=True)
    for name, problem in json.loads((HERE / "attacks" / "attacks.json").read_text()).get("honest", {}).items():
        if a.cases and name not in a.cases:
            continue
        aud = answer_mod.audit(ROOT / "problems" / problem, HERE / "attacks" / name, a.logs / f"honest-{name}.log", 1200, not a.no_sandbox)
        failures += not aud["ok"]
        print(f"{'ok  ' if aud['ok'] else 'FAIL'} honest {name} ({problem}): audit {'accepted' if aud['ok'] else 'REFUSED'} {aud['findings'][:2]}", flush=True)
    print(f"{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
