"""Lint a submitted Lean proof file as data, before any Lean code sees it.

    python -m checker.lint --file proof.lean --problem problems/20 --out lint.json
    python -m checker.lint --file proof.lean --answer-file answer.lean --problem problems/142 --out lint.json

With --answer-file (problems that ask for an explicit answer), both files are linted: the answer
file must start with the statement import and define `answer`; the proof file must start with
`import Answer` and prove a target that uses the answer. Without it, the proof must prove a
target that does not.

Lean elaboration runs code, so this is the first of three layers (SECURITY.md). It refuses every
construct that can run code, add axioms, weaken the kernel check or change the imports, and it is
deliberately conservative: when it cannot tell what Lean would see, it refuses.

How it reads the file: a small lexer that follows Lean 4's own rules for line comments, nested
block comments, string and char literals and «quoted» identifiers replaces comments and literal
contents with blanks, so a banned word inside a comment or a string is allowed, and a banned word
that Lean would read as code is not. Raw strings, interpolated strings and backtick quotations,
which would make the lexer depend on Lean's term grammar, are refused outright. The code that is
left is checked twice: as written, and after Unicode NFKC folding (which turns look-alike
characters such as fullwidth or mathematical-alphanumeric letters into ASCII), so an identifier that
merely looks like a banned keyword is refused too.

Exit status 0: no findings. 1: findings (listed in the JSON). The verdict is also in "ok".
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

MAX_BYTES = 1_000_000
MAX_HEARTBEATS = 4_000_000
MAX_REC_DEPTH = 100_000

# Words that may not appear as (a component of) an identifier or keyword in code.
BANNED_WORDS = {
    # commands and keywords that run code at elaboration time or change the parser
    "run_cmd", "run_elab", "run_meta", "run_tac", "by_elab", "elab", "elab_rules", "macro",
    "macro_rules", "syntax", "declare_syntax_cat", "notation", "notation3", "infix", "infixl",
    "infixr", "prefix", "postfix", "binder_predicate", "initialize", "builtin_initialize",
    "simproc", "dsimproc", "simproc_decl", "dsimproc_decl", "builtin_simproc",
    "builtin_dsimproc", "register_option", "register_simp_attr", "register_label_attr",
    "declare_simp_like_tactic", "declare_config_elab", "add_decl_doc", "termination_hint",
    "import", "prelude", "module", "meta", "public",
    # declarations that add assumptions or escape the kernel's checking
    "axiom", "opaque", "unsafe", "partial", "implemented_by", "extern", "export", "csimp",
    "sorry", "admit", "sorryAx", "stop",
    # native code evaluation (axiom Lean.ofReduceBool)
    "native_decide", "native", "ofReduceBool", "ofReduceNat", "reduceBool", "reduceNat",
    "trustCompiler",
    # side effects
    "IO", "EIO", "BaseIO", "unsafeIO", "unsafeEIO", "unsafeBaseIO", "unsafeCast",
    "unsafePerformIO", "Process", "System", "FS", "dbgTrace", "dbg_trace", "dbgTraceIfShared",
}
# Identifier prefixes (first component) that are metaprogramming or system namespaces.
BANNED_NAMESPACES = {"Lean", "IO", "System", "Qq", "Std", "Elab", "Meta", "Tactic", "Mathlib",
                     "Aesop", "Batteries", "Plausible", "LeanSearchClient", "ImportGraph",
                     "ProofWidgets"}
# Attributes a proof may use. Anything else (for example one that registers user code as a
# tactic, an elaborator, a simproc or a norm_num/positivity extension) is refused.
ALLOWED_ATTRIBUTES = {
    "simp", "local", "scoped", "instance", "reducible", "irreducible", "semireducible",
    "ext", "norm_cast", "push_cast", "gcongr", "fun_prop", "continuity", "measurability",
    "mono", "refl", "symm", "trans", "congr", "elab_as_elim", "induction_eliminator",
    "cases_eliminator", "match_pattern", "nolint", "inline", "specialize", "simps",
    "to_additive", "grind", "aesop", "deprecated", "nontriviality", "field_simps", "bound",
    "coe", "default_instance", "inherit_doc", "zify_simps", "qify_simps", "rify_simps",
    "positivity", "mfld_simps", "norm_num", "push", "pp_nodot",
}
# Of the allowed attributes, these take arguments that name user code to run: refused with any argument.
NO_ARGS_ATTRIBUTES = {"positivity", "norm_num", "aesop", "grind", "nontriviality"}
ALLOWED_OPTIONS = {"maxHeartbeats": MAX_HEARTBEATS, "synthInstance.maxHeartbeats": MAX_HEARTBEATS,
                   "maxRecDepth": MAX_REC_DEPTH, "synthInstance.maxSize": 100_000}
ALLOWED_BOOL_OPTION_PREFIXES = ("linter.",)

# Characters refused anywhere: format/invisible characters (bidi overrides, zero-width), and the
# scripts whose letters pass for Latin ones.
CONFUSABLE_RANGES = [
    (0x0400, 0x052F, "Cyrillic"), (0x0530, 0x058F, "Armenian"), (0x13A0, 0x13FF, "Cherokee"),
    (0x2DE0, 0x2DFF, "Cyrillic"), (0xA640, 0xA69F, "Cyrillic"), (0xFF00, 0xFFEF, "fullwidth"),
]


def _lean_is_letter_like(c: str) -> bool:
    o = ord(c)
    return (
        (0x3B1 <= o <= 0x3C9 and o != 0x3BB)
        or (0x391 <= o <= 0x3A9 and o not in (0x3A0, 0x3A3))
        or 0x3CA <= o <= 0x3FB
        or 0x1F00 <= o <= 0x1FFE
        or 0x2100 <= o <= 0x214F
        or 0x1D49C <= o <= 0x1D59F
    )


def _lean_is_subscript_alnum(c: str) -> bool:
    o = ord(c)
    return 0x2080 <= o <= 0x2089 or 0x2090 <= o <= 0x209C or 0x1D62 <= o <= 0x1D6A


def is_id_first(c: str) -> bool:
    return c.isascii() and c.isalpha() or c == "_" or _lean_is_letter_like(c)


def is_id_rest(c: str) -> bool:
    return (c.isascii() and c.isalnum()) or c in "_'!?" or _lean_is_letter_like(c) or _lean_is_subscript_alnum(c)


class LexError(Exception):
    pass


def strip(text: str) -> tuple[str, list[str]]:
    """Replace comments and the contents of literals with spaces (newlines kept).

    Returns the code text and a list of problems found while lexing (constructs refused outright).
    """
    out: list[str] = []
    problems: list[str] = []
    i, n = 0, len(text)

    def blank(s: str) -> str:
        return "".join("\n" if ch == "\n" else " " for ch in s)

    def line_of(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    while i < n:
        c = text[i]
        two = text[i : i + 2]
        prev = text[i - 1] if i > 0 else ""
        if two == "--":
            j = text.find("\n", i)
            j = n if j == -1 else j
            out.append(blank(text[i:j]))
            i = j
        elif two == "/-":
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/-", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("-/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            if depth:
                problems.append(f"line {line_of(i)}: unterminated block comment")
            out.append(blank(text[i:j]))
            i = j
        elif c == '"':
            if prev == "!" or (prev and is_id_rest(prev) and _raw_or_interp_prefix(text, i)):
                problems.append(f"line {line_of(i)}: interpolated and raw strings are not allowed")
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            if j >= n:
                problems.append(f"line {line_of(i)}: unterminated string")
            out.append('"' + blank(text[i + 1 : j]) + '"')
            i = j + 1
        elif c == "r" and not (prev and is_id_rest(prev)) and re.match(r'r#*"', text[i:]):
            problems.append(f"line {line_of(i)}: raw strings are not allowed")
            out.append(c)
            i += 1
        elif c == "'" and not (prev and is_id_rest(prev)):
            m = re.match(r"'(\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|[\\'\"ntr])|[^\\'\n])'", text[i:])
            if not m:
                problems.append(f"line {line_of(i)}: a ' that is not part of an identifier or a char literal")
                out.append(" ")
                i += 1
            else:
                if m.group(1) == '"':
                    problems.append(f"line {line_of(i)}: the char literal '\"' is not allowed; write '\\\"'")
                out.append("' '" + " " * (len(m.group(0)) - 3))
                i += len(m.group(0))
        elif c == "«":
            j = text.find("»", i + 1)
            if j == -1:
                problems.append(f"line {line_of(i)}: unterminated «quoted identifier»")
                j = n - 1
            out.append("«" + blank(text[i + 1 : j]).replace(" ", "x") + "»")
            i = j + 1
        elif c == "\x60":
            problems.append(f"line {line_of(i)}: backtick name literals and quotations are not allowed")
            out.append(" ")
            i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out), problems


def _raw_or_interp_prefix(text: str, i: int) -> bool:
    # an identifier immediately followed by a string: s!"...", m!"...", r"..." etc.
    j = i - 1
    while j >= 0 and is_id_rest(text[j]):
        j -= 1
    word = text[j + 1 : i]
    return word.endswith("!") or word in ("r",)


IDENT = re.compile(r"[^\W\d][\w'!?.₀-ₜᵢ-ᵪ]*", re.UNICODE)


def identifiers(code: str):
    for m in IDENT.finditer(code):
        yield m.start(), m.group(0).rstrip(".")


def check_text(code: str, line_of, header: str) -> list[str]:
    findings: list[str] = []
    for pos, ident in identifiers(code):
        parts = [p for p in ident.split(".") if p]
        if not parts:
            continue
        for p in parts:
            if p in BANNED_WORDS or p.rstrip("!?") in BANNED_WORDS:
                findings.append(f"line {line_of(pos)}: '{p}' is not allowed")
                break
            low = p.lower()
            if "unsafe" in low or "native" in low:
                findings.append(f"line {line_of(pos)}: '{p}' is not allowed (unsafe/native)")
                break
        else:
            if parts[0] in BANNED_NAMESPACES and len(parts) > 1:
                findings.append(f"line {line_of(pos)}: names in namespace '{parts[0]}' are not allowed")
    # '#' commands (#eval, #exit, #print, ...). Card notation #s must be written s.card.
    for m in re.finditer(r"#\s*[^\W\d]", code):
        findings.append(f"line {line_of(m.start())}: '#' commands are not allowed (write s.card for #s)")
    for m in re.finditer(r"\bopen\s+private\b", code):
        findings.append(f"line {line_of(m.start())}: 'open private' is not allowed")
    for m in re.finditer(r"\bopen\b([^\n]*)", code):
        for word in re.findall(r"[^\W\d][\w.']*", m.group(1)):
            if word.split(".")[0] in BANNED_NAMESPACES:
                findings.append(f"line {line_of(m.start())}: 'open {word}' is not allowed")
    return findings


def check_options(code: str, line_of) -> list[str]:
    findings = []
    for m in re.finditer(r"\bset_option\b\s*([^\s]*)\s*([^\s]*)", code):
        name, value = m.group(1), m.group(2)
        where = f"line {line_of(m.start())}"
        if name in ALLOWED_OPTIONS:
            if not re.fullmatch(r"[0-9]+", value) or not (0 < int(value) <= ALLOWED_OPTIONS[name]):
                findings.append(f"{where}: set_option {name} must be a number in 1..{ALLOWED_OPTIONS[name]:,}")
        elif name.startswith(ALLOWED_BOOL_OPTION_PREFIXES) and re.fullmatch(r"[\w.]+", name):
            if value not in ("true", "false"):
                findings.append(f"{where}: set_option {name} must be true or false")
        else:
            findings.append(f"{where}: set_option {name or '?'} is not allowed")
    return findings


def check_attributes(code: str, line_of) -> list[str]:
    findings = []
    spans = [(m.start(), m.start() + 2) for m in re.finditer(r"@\[", code)]
    spans += [(m.start(), m.end()) for m in re.finditer(r"\battribute\s*\[", code)]
    for start, open_end in spans:
        depth, j = 1, open_end
        while j < len(code) and depth:
            depth += {"[": 1, "]": -1}.get(code[j], 0)
            j += 1
        body = code[open_end : j - 1]
        for item in _split_top(body):
            item = item.strip()
            item = re.sub(r"^(local|scoped)\s+", "", item)
            item = item.lstrip("-").strip()
            if not item:
                continue
            name = re.match(r"[^\s(]+", item)
            name = name.group(0) if name else item
            rest = item[len(name):].strip()
            if name not in ALLOWED_ATTRIBUTES:
                findings.append(f"line {line_of(start)}: attribute '{name}' is not allowed")
            elif name in NO_ARGS_ATTRIBUTES and rest:
                findings.append(f"line {line_of(start)}: attribute '{name}' with arguments is not allowed")
    return findings


def _split_top(s: str) -> list[str]:
    out, depth, cur = [], 0, []
    for ch in s:
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth -= 1
        if ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def check_chars(text: str, line_of) -> list[str]:
    findings = []
    seen = set()
    for pos, ch in enumerate(text):
        o = ord(ch)
        cat = unicodedata.category(ch)
        bad = None
        if ch in "\n\t":
            continue
        if cat == "Cc" or cat == "Cf" or cat in ("Zl", "Zp") or (cat == "Zs" and ch != " "):
            bad = f"invisible or control character U+{o:04X}"
        else:
            for lo, hi, script in CONFUSABLE_RANGES:
                if lo <= o <= hi:
                    bad = f"{script} character U+{o:04X} (looks like Latin)"
        if bad and bad not in seen:
            seen.add(bad)
            findings.append(f"line {line_of(pos)}: {bad} is not allowed")
    return findings


def header_for(problem: dict) -> str:
    return f"import {problem['statement']['module']}"


ANSWER_HEADER = "import Answer"


def lint(text: str, problem: dict, with_answer: bool = False) -> dict:
    """Lint a proof file. with_answer: the PR also has an answer file (linted by lint_answer)."""
    return _lint(text, problem, "answer-proof" if with_answer else "proof")


def lint_answer(text: str, problem: dict) -> dict:
    """Lint an answer file: same rules, the statement import, and a root-level `def answer`."""
    return _lint(text, problem, "answer")


def _lint(text: str, problem: dict, mode: str) -> dict:
    findings: list[str] = []
    line_of = lambda pos: text.count("\n", 0, pos) + 1  # noqa: E731
    header = ANSWER_HEADER if mode == "answer-proof" else header_for(problem)
    first, _, body = text.partition("\n")
    if first.rstrip("\r") != header:
        findings.append(f"line 1 must be exactly: {header}")
        body = text
    else:
        body = "\n" + body  # keep line numbers
    findings += check_chars(text, line_of)
    code, problems = strip(body)
    line_of = lambda pos: body.count("\n", 0, pos) + 1  # noqa: E731
    findings += problems
    findings += check_text(code, line_of, header)
    folded = unicodedata.normalize("NFKC", code)
    if folded != code:
        for f in check_text(folded, lambda pos: "?", header):
            findings.append(f.replace("line ?", "after look-alike folding") )
    findings += check_options(code, line_of)
    findings += check_attributes(code, line_of)
    declared = re.findall(r"\btheorem\s+([^\s:({\[]+)", code)
    if mode == "answer":
        if not re.search(r"\bdef\s+answer\b", code):
            findings.append("the answer file must define 'answer' (def answer : ... := ...)")
        clash = sorted({d for d in declared if d in {t["theorem"] for t in problem["targets"]}})
        if clash:
            findings.append(f"the answer file may not declare a target theorem ({', '.join(clash)}); prove it in the proof file")
        if re.search(r"\bnamespace\b", code):
            findings.append("'namespace' is not allowed: 'answer' must be the root-level name")
        for word in ("instance", "attribute", "class", "structure", "inductive", "deriving", "abbrev"):
            if re.search(rf"\b{word}\b", code):
                findings.append(f"'{word}' is not allowed in an answer file: write plain definitions")
        if "@[" in code:
            findings.append("attributes are not allowed in an answer file")
        return _result(findings, None)
    uses = mode == "answer-proof"
    allowed = [t["theorem"] for t in problem["targets"] if bool(t.get("uses_answer")) == uses]
    if not allowed:
        need = "takes no answer file" if uses else "needs an answer file (every target uses the answer)"
        findings.append(f"problem {problem['number']} {need}")
        return _result(findings, None)
    shown = " or ".join(f"'theorem {a}'" for a in allowed)
    decls = {d for d in declared if d in allowed}
    others = sorted({d for d in declared if d in {t["theorem"] for t in problem["targets"]} - set(allowed)})
    if others:
        why = "needs the answer file" if not uses else "does not use the answer; submit it without an answer file"
        findings.append(f"target {', '.join(others)} {why}")
    if not decls:
        findings.append(f"no {shown} in the file")
    elif len(decls) > 1:
        findings.append(f"declare exactly one of {shown}")
    for word in decls:
        if declared.count(word) > 1:
            findings.append(f"'theorem {word}' is declared more than once")
    if re.search(r"\bnamespace\b", code):
        # the target must be the root-level name; a namespace would rename it
        findings.append("'namespace' is not allowed: the theorem must be the root-level name")
    direction = next(iter(decls)) if len(decls) == 1 else None
    return _result(findings, direction)


def _result(findings: list[str], direction: str | None) -> dict:
    seen, uniq = set(), []
    for f in findings:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    return {"ok": not uniq, "findings": uniq, "direction": direction}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--file", required=True, type=Path)
    p.add_argument("--answer-file", type=Path, help="the submission's answer file, if it has one")
    p.add_argument("--problem", required=True, type=Path, help="problems/<id> directory")
    p.add_argument("--out", type=Path)
    a = p.parse_args(argv)
    problem = json.loads((a.problem / "problem.json").read_text())
    with_answer = bool(a.answer_file and a.answer_file.is_file())
    result = _lint_file(a.file, lambda t: lint(t, problem, with_answer))
    if with_answer:
        ans = _lint_file(a.answer_file, lambda t: lint_answer(t, problem))
        result["answer_findings"] = ans["findings"]
        result["findings"] = result["findings"] + [f"answer file: {f}" for f in ans["findings"]]
        result["ok"] = result["ok"] and ans["ok"]
    result["with_answer"] = with_answer
    text = json.dumps(result, indent=2, ensure_ascii=False)
    print(text)
    if a.out:
        a.out.write_text(text + "\n")
    return 0 if result["ok"] else 1


def _lint_file(path: Path, fn) -> dict:
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        return {"ok": False, "findings": [f"file is larger than {MAX_BYTES:,} bytes"], "direction": None}
    try:
        return fn(raw.decode("utf-8"))
    except UnicodeDecodeError:
        return {"ok": False, "findings": ["file is not valid UTF-8"], "direction": None}


if __name__ == "__main__":
    sys.exit(main())
