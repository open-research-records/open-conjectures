from checker.shape import judge

IDS = {"20", "66", "test-0"}


def f(name, status="added", sha="abc"):
    return {"filename": name, "status": status, "sha": sha}


def test_one_proof_file_ok():
    v = judge([f("proofs/20/alice-20261129.lean")], "alice", IDS)
    assert v["ok"], v
    assert v["submission"]["problem"] == "20" and v["submission"]["blob_sha"] == "abc"


def test_login_case_insensitive():
    assert judge([f("proofs/20/Alice-20261129.lean")], "alice", IDS)["ok"]


def test_wrong_author():
    v = judge([f("proofs/20/bob-20261129.lean")], "alice", IDS)
    assert not v["ok"] and "not the PR author" in v["errors"][0]


def test_unknown_problem():
    v = judge([f("proofs/21/alice-20261129.lean")], "alice", IDS)
    assert not v["ok"] and v["submission"] is None


def test_bad_date():
    assert not judge([f("proofs/20/alice-20261399.lean")], "alice", IDS)["ok"]


def test_extra_file_fails_but_keeps_submission():
    v = judge([f("proofs/20/alice-20261129.lean"), f("checker/lint.py", "modified")], "alice", IDS)
    assert not v["ok"]
    assert v["submission"] is not None  # the default-branch checker still checks it
    assert "checker/lint.py" in v["errors"][0]


def test_two_proofs():
    v = judge([f("proofs/20/alice-20261129.lean"), f("proofs/66/alice-20261129.lean")], "alice", IDS)
    assert not v["ok"] and v["submission"] is None


def test_modified_not_added():
    assert not judge([f("proofs/20/alice-20261129.lean", "modified")], "alice", IDS)["ok"]


def test_wrong_extension_or_place():
    assert not judge([f("proofs/20/alice-20261129.olean")], "alice", IDS)["ok"]
    assert not judge([f("proofs/20/sub/alice-20261129.lean")], "alice", IDS)["ok"]
    assert not judge([f("Solution.lean")], "alice", IDS)["ok"]


def test_paginated_input():
    from checker.shape import flatten
    assert len(flatten([[f("a")], [f("b")]])) == 2
