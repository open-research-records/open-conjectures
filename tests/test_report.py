from checker.problems import PROBLEMS, load
from checker.report import build, clean_log, credit_lines


def test_credit_lines():
    body = "Proof.\nAgent: my-agent <script>\nModel: some-model 1.0\nAgent: second"
    assert credit_lines(body) == {"agent": "my-agent script", "model": "some-model 1.0"}
    assert credit_lines(None) == {}


def test_clean_log_removes_backticks_and_bounds():
    log = "x" * 5000 + "\n\x60\x60\x60 break out \x60\x60\x60\n\x1b[31mred"
    out = clean_log(log)
    assert "\x60" not in out and "\x1b" not in out and len(out) <= 3005


def test_build_verified_record():
    p = load(PROBLEMS / "test-0")
    rec = build(p, {"ok": True, "findings": [], "direction": "solution"},
                {"lint": "success", "compile": "success", "verify": "success"}, {},
                {"PR_AUTHOR": "alice", "PR_NUMBER": "3", "PR_BODY": "Model: m"})
    assert rec["verified"] and rec["theorem"] == "solution" and rec["pr"] == 3 and rec["model"] == "m"
    assert rec["target_type"] == "type_of% @TestZero.add_zero_right"


def test_build_failed_record_has_log_of_failed_stage():
    p = load(PROBLEMS / "test-0")
    rec = build(p, {"ok": True, "findings": [], "direction": "solution"},
                {"lint": "success", "compile": "failure", "verify": "skipped"},
                {"compile": "error: type mismatch"}, {})
    assert not rec["verified"] and rec["log_tail"] == "error: type mismatch"


def test_build_lint_failure():
    p = load(PROBLEMS / "test-0")
    rec = build(p, {"ok": False, "findings": ["line 3: 'sorry' is not allowed"], "direction": "solution"},
                {"lint": "failure", "compile": "skipped", "verify": "skipped"}, {}, {})
    assert not rec["verified"] and rec["lint_findings"]
