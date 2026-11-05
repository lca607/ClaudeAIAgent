"""Check a change set against the approved test-writing standard.

Rules come from templates/test-writing-standard.md (v1.0). ERROR = must be fixed before
the tests are shown to the user. WARN = review; may be acceptable with a reason.

Usage:
  python tools/check_tests.py <changes.json> [--require-ids] [--report <file.md>]
Exit code 0 = no errors, 1 = errors found.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

BANNED_PHRASES = ["works", "working correctly", "as expected", "completes without error",
                  "without error", "without errors", "is displayed and available",
                  "correctly", "properly", "verify that it", "should work"]
CODE_WORDS = ["signalr", "component", "render", "props", " prop ", "backend", "endpoint",
              "useeffect", "redux", "dom ", ".tsx", ".ts ", "undefined", "null", "boolean",
              "callback", "payload", "api "]
DEV_TOOLS_WORDS = ["developer tools", "devtools", "f12", "network tab", "'network'", "websocket",
                   "console", "?ticket", "'ws'", "inspect element"]
DEV_TOOLS_NOTE = re.compile(r"Developer tools:\s*(verify|validate|simulate|perform)", re.I)
# discrepancy / candidate / open item / risk ids, branch names, web addresses with parameters
INTERNAL_REF = re.compile(r"\b(?:D|CR|O|RS|A)-\d+\b|\bUpdates_\d+\b|\b\w+\?\w+=")
FILLER_STEP = re.compile(r"^\s*(navigate to:|focus on:|precondition:)", re.I)
CHECK_REF = re.compile(r"\bcheck\s+(\d+)\b", re.I)
SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "cloud access key"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), "token (JWT)"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{20,}"), "bearer token"),
    (re.compile(r"(?i)\b(client[_-]?secret|api[_-]?key|access[_-]?token)\s*[:=]\s*\S{8,}"), "secret value"),
    (re.compile(r"(?i)(server|data source|host)=[^;]+;[^\n]*(password|pwd)=[^;\s]+"), "connection string"),
]
MAX_STEPS = 12
MAX_NAME = 90
VALID_STATUS = {m.PENDING, m.PROVISIONAL, m.READY, m.DEFERRED}


def words_in(texts, words):
    blob = " " + " ".join(texts).lower() + " "
    return sorted({w.strip() for w in words if w in blob})


def check_test(t, require_ids):
    E, W = [], []
    title = t.get("title", "")
    tid = t.get("id")
    if require_ids and not tid:
        E.append("no id (run test_ids.py assign)")
    if tid and not re.match(r"^GLS-(HP|AM|CV|ON|ST|GC)-\d{3,}$", tid):
        E.append(f"invalid id '{tid}'")
    if t.get("suite") not in m.SUITE_NAMES:
        E.append(f"unknown suite '{t.get('suite')}'")
    if not re.match(r"^[^:]{2,}: \S", title):
        E.append("title must be '<Item>: <what the test checks>'")
    if title.startswith("["):
        E.append("title must not include the [ID] prefix; the tools add it")
    name_len = len(f"[{tid or 'GLS-XX-000'}] {title}")
    if name_len > MAX_NAME:
        W.append(f"Name is {name_len} characters (target under {MAX_NAME})")
    obj = t.get("objective")
    if not isinstance(obj, list) or not obj:
        E.append("objective must be a non-empty list of checks")
        obj = []
    if t.get("test_type") not in m.TEST_TYPES:
        E.append(f"test_type '{t.get('test_type')}' is not one of {m.TEST_TYPES}")
    if t.get("priority") not in m.PRIORITIES:
        E.append(f"priority '{t.get('priority')}' is not one of {m.PRIORITIES}")
    if not m.text(t.get("precondition")):
        W.append("no precondition (setup profile) given")
    if t.get("status", m.PENDING) not in VALID_STATUS:
        E.append(f"status '{t.get('status')}' is not allowed in a change set")
    if t.get("suite") in m.DEFERRED_SUITES and t.get("status") == m.READY:
        E.append(f"suite '{t['suite']}' is deferred: an approved test gets status 'Deferred', "
                 "not 'Ready for export'")
    steps = t.get("steps", [])
    if not steps:
        E.append("no steps")
    if len(steps) > MAX_STEPS:
        W.append(f"{len(steps)} steps (standard: split beyond about {MAX_STEPS})")
    referenced = set()
    for i, s in enumerate(steps + t.get("cleanup", []), 1):
        a, e = m.text(s.get("action")), m.text(s.get("expected"))
        if not a:
            E.append(f"step {i}: no action")
        if FILLER_STEP.match(a):
            E.append(f"step {i}: 'Navigate to / Focus on / Precondition' steps are not allowed")
        if not e:
            E.append(f"step {i}: no expected result (use '(setup step)' for setup-only steps)")
        for n in CHECK_REF.findall(e):
            referenced.add(int(n))
            if int(n) > len(obj):
                E.append(f"step {i}: refers to Check {n}, but the objective has {len(obj)} check(s)")
        for ph in BANNED_PHRASES:
            if re.search(rf"\b{re.escape(ph)}\b", e, re.I):
                E.append(f"step {i}: expected result uses banned phrase '{ph}'")
    for n in range(1, len(obj) + 1):
        if n not in referenced:
            E.append(f"Check {n} has no expected result that says 'Check {n}:'")
    plain = [title] + obj + [m.text(s.get(k)) for s in steps for k in ("action", "expected")]
    cw = words_in(plain, CODE_WORDS)
    if cw:
        W.append(f"code words in title/steps/results: {', '.join(cw)} (plain language rule)")
    dt = words_in(plain, DEV_TOOLS_WORDS)
    if dt and not DEV_TOOLS_NOTE.search(m.text(t.get("notes"))):
        W.append(f"developer tools in steps/results ({', '.join(dt)}) but notes do not say what for: "
                 "add 'Developer tools: verify / validate / simulate data / perform <action> ...'. "
                 "Manual user actions are preferred; say why if the tools perform the action.")
    refs = sorted({mm.group(0) for x in plain for mm in INTERNAL_REF.finditer(x)})
    if refs:
        W.append(f"internal references in tester text: {', '.join(refs)} (move them to notes)")
    alltext = " ".join([m.text(t.get("precondition"))] +
                       [m.text(s.get(k)) for s in steps + t.get("cleanup", []) for k in ("action", "data", "expected")])
    for rx, label in SECRET_PATTERNS:
        if rx.search(alltext):
            E.append(f"possible system secret ({label}); only test-account credentials are allowed")
    flags = len(re.findall(r"(Data needed|Setup method needed):", alltext))
    if flags:
        W.append(f"{flags} open 'Data needed' / 'Setup method needed' flag(s)")
    if not t.get("requirement_ids"):
        W.append("no requirement_ids (traceability)")
    if not t.get("code_exercised"):
        W.append("no code_exercised (traceability)")
    if not t.get("new") and not t.get("replaces"):
        W.append("neither 'new' nor 'replaces': where does this test come from?")
    if t.get("browser_check") not in ("yes", "partial", "no", "manual"):
        W.append("browser_check not recorded (yes / partial / no / manual)")
    return E, W


def check_changeset(ch, require_ids=False):
    results, errors = [], []
    if ch.get("schema") != m.CHANGESET_SCHEMA:
        errors.append(f"schema must be '{m.CHANGESET_SCHEMA}'")
    ids = [t.get("id") for t in ch.get("tests", []) if t.get("id")]
    for d in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"id {d} is used more than once")
    replaced = [r for t in ch.get("tests", []) for r in t.get("replaces", [])]
    for d in sorted({r for r in replaced if replaced.count(r) > 1}):
        results.append(("(change set)", [], [f"{d} is replaced by more than one test (a split?) - "
                                            "confirm this is intended"]))
    for t in ch.get("tests", []):
        E, W = check_test(t, require_ids)
        results.append((t.get("id") or t.get("title", "?"), E, W))
    for r in ch.get("retire", []):
        if not m.text(r.get("reason")):
            results.append((r.get("ref", "?"), ["retire entry has no reason"], []))
    return errors, results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("changes", type=Path)
    ap.add_argument("--require-ids", action="store_true")
    ap.add_argument("--report", type=Path)
    a = ap.parse_args()
    ch = m.read_json(a.changes)
    errors, results = check_changeset(ch, a.require_ids)
    n_err = len(errors) + sum(len(E) for _, E, _ in results)
    n_warn = sum(len(W) for _, _, W in results)
    lines = [f"# Standard check: {a.changes.name}", "",
             f"Tests: {len(ch.get('tests', []))} | Errors: {n_err} | Warnings: {n_warn} | "
             f"Result: **{'PASS' if n_err == 0 else 'FAIL'}**", ""]
    lines += [f"- ERROR (change set): {e}" for e in errors]
    for ref, E, W in results:
        if E or W:
            lines.append(f"## {ref}")
            lines += [f"- ERROR: {e}" for e in E] + [f"- WARN: {w}" for w in W]
            lines.append("")
    report = "\n".join(lines) + "\n"
    if a.report:
        m.write_textfile(a.report, report)
    print(report)
    sys.exit(1 if n_err else 0)


if __name__ == "__main__":
    main()
