"""The problem files are complete and consistent with the vendored statements and the README."""

import re

import pytest

from checker.challenge import challenge_source, config
from checker.problems import REPO_ROOT, all_problems
from checker.readme import main as readme_main

UPSTREAM = REPO_ROOT / "upstream"
IDS = {p["id"] for p in all_problems()}


def test_every_problem_has_the_required_fields():
    for p in all_problems():
        assert p["id"] and p["number"] == p["id"], p
        assert p["title"] and p["url"].startswith("https://"), p
        assert p["status"]["value"] in ("open", "solved"), p
        assert p["statement"]["commit"] and p["statement"]["module"], p
        assert p["targets"] and {t["theorem"] for t in p["targets"]} >= {"solution"}, p
        assert any(t["theorem"] == "disproof" for t in p["targets"]) == p["accepts_negation"], p


def test_ids_are_unique_and_url_and_title_are_set():
    ids = [p["id"] for p in all_problems()]
    assert len(ids) == len(set(ids))
    assert len(ids) == 39


@pytest.mark.parametrize("p", all_problems(), ids=lambda p: p["id"])
def test_each_statement_is_the_vendored_one(p):
    path = REPO_ROOT / p["statement"]["file"]
    assert path.is_file(), path
    rel = path.relative_to(UPSTREAM).with_suffix("")
    # Lake reads a numeric (or dotted) path component as a quoted identifier: 35.lean is «35».
    parts = ["«" + part + "»" if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", part) else part for part in rel.parts]
    assert p["statement"]["module"] == ".".join(parts)
    text = path.read_text()
    for t in p["targets"]:
        name = t["upstream"].split(".")[-1]
        assert re.search(rf"^\s*(?:theorem|lemma)\s+[\w.«».]*{re.escape(name)}\b", text, re.MULTILINE), (p["id"], name)
        assert re.search(r"@\[category research open", text), p["id"]
        assert t["negated"] == (t["theorem"] == "disproof")


def test_the_challenge_is_generated_from_the_statement_module():
    p = all_problems()[0]
    assert p["statement"]["module"] in challenge_source(p, "solution")
    assert config("solution")["theorem_names"] == ["solution"]


def test_every_problem_is_in_the_readme_table():
    table = (REPO_ROOT / "README.md").read_text()
    for i in IDS:
        assert f"[{i}](" in table, i


def test_readme_in_sync():
    assert readme_main(["--check"]) == 0
