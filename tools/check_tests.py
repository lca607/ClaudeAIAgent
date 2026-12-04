"""Check a change set against the approved test-writing standard.

Rules come from templates/test-writing-standard.md and the test-case-design skill. ERROR = must be fixed before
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
              "callback", "payload"]
# a test that uses the API is Deferred while API access is not set up in the test environment
API_USE = re.compile(r"\bAPI\b")
DEV_TOOLS_WORDS = ["developer tools", "devtools", "f12", "network tab", "'network'", "websocket",
                   "console", "?ticket", "'ws'", "inspect element"]
DEV_TOOLS_NOTE = re.compile(r"Developer tools:\s*(verify|validate|simulate|perform)", re.I)
# discrepancy / candidate / open item / risk ids, branch names, web addresses with parameters
INTERNAL_REF = re.compile(r"\b(?:DS|D|CR|O|RS)-\d+\b|\bUpdates_\d+\b|\b\w+\?\w+=")
FILLER_STEP = re.compile(r"^\s*(navigate to:|focus on:|precondition:)", re.I)
CHECK_REF = re.compile(r"\bObjective (\d+):")              # result label: which objective it verifies
OLD_CHECK_LABEL = re.compile(r"\bCheck \d+:")
SETUP_RESULT = re.compile(r"^\(?setup step\b", re.I)
SETUP_TEST_REF = re.compile(r"setup test \[GLASS-[A-Z]{2}-\d{3}\] '[^']+'")
UNDEFINED_LABEL = re.compile(r"record an? [\w-]+(?: [\w-]+)? \((?!silent failure\))[^)]*\)", re.I)
MAX_RESULT_WORDS = 50
# sub-systems added by a test: two with the same connection are duplicates (one server added twice)
SUBSYS_NAME = re.compile(r"(?im)^\s*Name:\s*(.+?)\s*$")
SUBSYS_DEFAULTS = {"system simulator": ("systemsimulator", "10443", "admin")}
DUPLICATION_OBJECTIVE = re.compile(r"(?i)duplicat|same (connection|server|host)|twice")


def subsystem_connections(steps):
    """{name: (gateway, hostname, port, username)} for each sub-system a test's Test Data adds."""
    found = {}
    for s in steps:
        data = m.text(s.get("data"))
        names = list(SUBSYS_NAME.finditer(data))
        for k, nm in enumerate(names):
            seg = data[nm.start(): names[k + 1].start() if k + 1 < len(names) else len(data)]
            gw = re.search(r"(?im)^\s*Gateway:\s*(.+?)\s*$", seg)
            if not gw:
                continue
            g = gw.group(1).lower()
            d = SUBSYS_DEFAULTS.get(g, (None, None, None))
            def val(key, default):
                mm = re.search(rf"(?im)^\s*{key}:\s*([^\s(]+)", seg)
                return mm.group(1).lower() if mm else default
            found.setdefault(nm.group(1), (g, val("Hostname", d[0]), val("Port", d[1]), val("Username", d[2])))
    return found
# Readability warnings are questions for the user, not rules to fix silently: the agent presents
# each one and asks how to resolve it (a long result may be long because every word adds value).
ASK = "ASK USER: "
SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "cloud access key"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), "token (JWT)"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{20,}"), "bearer token"),
    (re.compile(r"(?i)\b(client[_-]?secret|api[_-]?key|access[_-]?token)\s*[:=]\s*\S{8,}"), "secret value"),
    (re.compile(r"(?i)(server|data source|host)=[^;]+;[^\n]*(password|pwd)=[^;\s]+"), "connection string"),
]
# set-ups and results that would hide a silent failure or a defect
MASKING = [
    (re.compile(r"before recording a defect", re.I), "retry/reload fallback before a defect is recorded"),
    (re.compile(r"\bkeep the window at least\b", re.I), "a width floor that avoids a known case"),
    (re.compile(r"\bdo not scroll\b", re.I), "an instruction that avoids a behavior"),
    (re.compile(r"\bor are marked\b|\bor is marked\b", re.I), "an 'or' result that passes either way"),
    (re.compile(r"record the widest window tried", re.I), "an escape that skips the check"),
    (re.compile(r"\bgo to cleanup\b", re.I), "an exit that skips later checks"),
    (re.compile(r"\bno message about the failure is shown\b", re.I), "a silent failure used as the pass condition"),
]
# actions whose failure the user must be told about (silent-failure rule)
FAILABLE = re.compile(r"(play button|opposite command|'unlock'|'lock'|'goto'|'export video'|'change state')", re.I)
SILENT_CLAUSE = re.compile(r"silent failure", re.I)
BULK_API_NOTE = re.compile(r"\bAPI\b[^:\n]{0,30}:")
MAX_STEPS = 12
MAX_NAME = 90
VALID_STATUS = {m.PENDING, m.PROVISIONAL, m.READY, m.EXPORTED, m.DEFERRED}


def words_in(texts, words):
    blob = " " + " ".join(texts).lower() + " "
    return sorted({w.strip() for w in words if w in blob})


def check_test(t, require_ids):
    E, W = [], []
    title = t.get("title", "")
    tid = t.get("id")
    if require_ids and not tid:
        E.append("no id (run test_ids.py assign)")
    if tid and not re.match(r"^GLASS-(HP|AM|CV|ON|ST|GC)-\d{3,}$", tid):
        E.append(f"invalid id '{tid}'")
    if t.get("suite") not in m.SUITE_NAMES:
        E.append(f"unknown suite '{t.get('suite')}'")
    if not re.match(r"^[^:]{2,}: \S", title):
        E.append("title must be '<Item>: <what the test checks>'")
    if title.startswith("["):
        E.append("title must not include the [ID] prefix; the tools add it")
    name_len = len(f"[{tid or 'GLASS-XX-000'}] {title}")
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
    is_setup_test = t.get("test_type") == "Setup"
    checked_seen = False
    if steps and not is_setup_test and SETUP_TEST_REF.search(m.text(steps[0].get("action"))):
        W.append("step 1 refers to the setup test: the Precondition already says it has been run "
                 "(use 'From the setup test: <data>.' in the Precondition for specific data)")
    for i, s in enumerate(steps + t.get("cleanup", []), 1):
        a, e = m.text(s.get("action")), m.text(s.get("expected"))
        if not a:
            E.append(f"step {i}: no action")
        if FILLER_STEP.match(a):
            E.append(f"step {i}: 'Navigate to / Focus on / Precondition' steps are not allowed")
        if not e:
            E.append(f"step {i}: no expected result (start it with 'Setup step:' for a setup-only step)")
        if OLD_CHECK_LABEL.search(e):
            E.append(f"step {i}: use 'Objective n:' to label a result, not 'Check n:'")
        for n in CHECK_REF.findall(e):
            if i <= len(steps):             # cleanup steps restore state; they never prove an objective
                referenced.add(int(n))
            checked_seen = True
            if int(n) > len(obj):
                E.append(f"step {i}: refers to Objective {n}, but the test has {len(obj)} objective(s)")
        if i <= len(steps) and SETUP_RESULT.match(e) and checked_seen and not is_setup_test:
            W.append(ASK + f"step {i}: setup step after a checked step; list the test's own setup steps first")
        for ph in BANNED_PHRASES:
            if re.search(rf"\b{re.escape(ph)}\b", e, re.I):
                E.append(f"step {i}: expected result uses banned phrase '{ph}'")
        if any(re.search(r"\S.*\bObjective \d+:", ln) for ln in e.split("\n")):
            E.append(f"step {i}: each 'Objective n:' result must start its own line in the cell")
        if any(re.search(r"[.:]\s+If\b[^\n]*\brecord\b", ln) for ln in e.split("\n")):
            E.append(f"step {i}: an 'If ..., record ...' line must start its own line in the cell")
        for ln in e.split("\n"):
            if len(ln.split()) > MAX_RESULT_WORDS:
                W.append(ASK + f"step {i}: a result line has {len(ln.split())} words (keep under "
                         f"{MAX_RESULT_WORDS} unless every word adds value)")
        if_lines = sum(1 for ln in e.split("\n") if ln.startswith("If "))
        if if_lines > max(1, len(CHECK_REF.findall(e))):
            W.append(ASK + f"step {i}: more than one 'If ..., record ...' line for one result")
        lab = UNDEFINED_LABEL.search(e)
        if lab:
            W.append(ASK + f"step {i}: undefined label '{lab.group(0)}'; use 'record a defect (silent failure)' "
                     "or no label")
    by_conn = {}
    for name, conn in subsystem_connections(steps).items():
        by_conn.setdefault(conn, []).append(name)
    for conn, names in by_conn.items():
        if len(names) > 1 and not DUPLICATION_OBJECTIVE.search(" ".join(obj)):
            W.append(ASK + f"sub-systems {', '.join(names)} use the same connection ({conn[0]}, {conn[1]}:{conn[2]}, "
                     f"user {conn[3]}): the same server added twice, and no objective is about duplication")
    for n in range(1, len(obj) + 1):
        if n not in referenced:
            E.append(f"Objective {n} has no expected result labeled 'Objective {n}:'")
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
    tester = [title] + obj + [m.text(s.get(k)) for s in steps for k in ("action", "data", "expected")]
    for rx, label in MASKING:
        hits = [x for x in tester if rx.search(x)]
        if hits:
            W.append(f"may hide a defect: {label} ('{rx.search(hits[0]).group(0)}')")
    is_setup = t.get("test_type") == "Setup"
    acts = " ".join(m.text(s.get("action")) for s in steps)
    results_text = " ".join(m.text(s.get("expected")) for s in steps)
    if not is_setup and FAILABLE.search(acts) and not SILENT_CLAUSE.search(results_text):
        W.append("an action that can fail has no 'record a defect (silent failure)' clause in the results")
    uses_api = any(API_USE.search(x) for x in tester + [m.text(t.get("precondition"))])
    if uses_api and t.get("status") != m.DEFERRED:
        W.append("uses the API but is not Deferred (API access is not set up in the test environment)")
    if uses_api and not re.search(r"API access is not set up", m.text(t.get("precondition")), re.I):
        W.append("uses the API: the Precondition must say the test is Deferred because API access is not set up")
    notes = m.text(t.get("notes"))
    data_text = " ".join(m.text(s.get("data")) for s in steps)
    if t.get("status") == m.DEFERRED and re.search(r"Deferred: bulk data", notes, re.I) \
            and not BULK_API_NOTE.search(data_text):
        W.append("deferred for bulk data, but no step's Test Data gives the API calls ('API: ...')")
    if not t.get("requirement_ids"):
        W.append("no requirement_ids (traceability)")
    if not t.get("code_exercised"):
        W.append("no code_exercised (traceability)")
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
