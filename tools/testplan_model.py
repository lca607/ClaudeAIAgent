"""Shared model for the Glass Test Plan tools.

Used by build_test_plan.py, test_ids.py, check_tests.py and export_zephyr_csv.py.
Defines the suites, the All Tests columns, the test statuses, the change-set format,
and helpers to read and write tests. Everything written goes under ClaudeAIAgent/output.
"""
import datetime as dt
import json
import re
import shutil
import subprocess
from pathlib import Path

from openpyxl.styles import Alignment, Font, PatternFill

AGENT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ROOT = AGENT_ROOT / "output"     # dated deliverables: the Test Plan, Zephyr exports, changed tests
WORK_ROOT = AGENT_ROOT / "work"         # the latest working state: suites, findings, ID registry, baseline, approvals
DOCS_TESTPLAN = Path(r"C:\Users\lca\Repos\glass\qa\glass-manual-test-plan\TestPlan")
MASTER_NAME = "Glass_Test_Plan.xlsx"
REGISTRY_NAME = "_test_id_registry.json"
CHANGESET_SCHEMA = "glass-testplan-changes/1"

# (workbook suite / tab name, ID area code, Zephyr CSV file, Zephyr folder)
SUITES = [
    ("Home page", "HP", "TestSuite_Home_page.csv", "/Glass/Home Page"),
    ("Alarm Manager", "AM", "TestSuite_Alarm_Manager.csv", "/Glass/Alarm Manager"),
    ("Context Viewer", "CV", "TestSuite_Context_Viewer.csv", "/Glass/Context Viewer"),
    ("Object Navigator", "ON", "TestSuite_Object_Navigator.csv", "/Glass/Object Navigator"),
    ("Settings", "ST", "TestSuite_Settings.csv", "/Glass/Settings Page"),
    ("Glass Chat", "GC", None, "/Glass/Glass Chat"),   # deferred suite: no CSV, never exported
]
SUITE_NAMES = [s[0] for s in SUITES]
AREA_CODE = {s[0]: s[1] for s in SUITES}
CSV_FILE = {s[0]: s[2] for s in SUITES}
FOLDER = {s[0]: s[3] for s in SUITES}
EXPORT_SUITES = [s[0] for s in SUITES if s[2]]          # suites with a Zephyr CSV
DEFERRED_SUITES = {s[0] for s in SUITES if not s[2]}    # every test in these stays Deferred

ALL_TESTS_TAB = "All Tests"
SETUP_TAB = "Setup"
ALL_TESTS_COLUMNS = [
    "Test ID", "Suite", "Status", "Name", "Objective", "Test Type",
    "Priority", "Preconditions", "Step", "Test Steps", "Test Data", "Expected Result",
    "Requirement IDs", "Code exercised", "Risk IDs", "Branch basis", "Notes",
]
TEST_LEVEL = ["Test ID", "Suite", "Status", "Name", "Objective",
              "Test Type", "Priority", "Preconditions", "Requirement IDs", "Code exercised",
              "Risk IDs", "Branch basis", "Notes"]
STEP_LEVEL = ["Step", "Test Steps", "Test Data", "Expected Result"]
# test-level columns repeated on every step row, so an Excel filter on them keeps a test's step rows
EVERY_ROW = {"Suite"}
COLUMN_WIDTHS = {"Test ID": 13, "Suite": 16, "Status": 16,
                 "Name": 55, "Objective": 45, "Test Type": 13, "Priority": 9,
                 "Preconditions": 34, "Step": 6, "Test Steps": 52, "Test Data": 40,
                 "Expected Result": 55, "Requirement IDs": 18, "Code exercised": 40,
                 "Risk IDs": 10, "Branch basis": 24, "Notes": 40}

# Test statuses
PENDING = "Pending approval"         # drafted, not yet approved
READY = "Ready for export"           # approved, not yet imported into Zephyr
EXPORTED = "Exported"                # the user confirmed the import into Zephyr (matched by Test ID)
PROVISIONAL = "Provisional"          # depends on an unapproved candidate requirement
RETIRED = "Retired"                  # replaced or dropped; --apply removes these rows
DEFERRED = "Deferred"                # kept but held back from export
STATUSES = [PENDING, READY, EXPORTED, PROVISIONAL, RETIRED, DEFERRED]
IN_SECTION_CSV = {READY, EXPORTED}   # full per-section mirror
IN_IMPORT_CSV = {READY}                       # what to import into Zephyr next
ACTIVE = {PENDING, READY, EXPORTED, PROVISIONAL}   # counted on the Summary (not Deferred)
KEPT = ACTIVE | {DEFERRED}                                  # every test not Retired

# Why a test is Deferred, and what releases it. A Deferred test is released only when the user says so.
DEFERRED_REASONS = {
    "Glass Chat": ("Glass Chat is not enabled", "the user says Glass Chat is enabled"),
    "API": ("Needs the Glass API (API access is not set up in the test environment)",
            "the user says API access is enabled"),
    "accessibility": ("Keyboard and screen-reader (accessibility) testing is not enabled",
                      "the user says accessibility testing is enabled"),
    "other": ("Other reason (see the test's Notes)", "the user decides"),
}


def deferred_reason(t):
    """Key of DEFERRED_REASONS for a Deferred test, from its suite, type, Notes and Precondition."""
    n, p = t.get("notes", ""), t.get("precondition", "")
    if t.get("suite") in DEFERRED_SUITES or "'Glass Chat' tab" in n:
        return "Glass Chat"
    if t.get("test_type") == "Accessibility" or "accessibility" in n.lower():
        return "accessibility"
    if "uses the Glass API" in p or re.search(r"\bAPI\b", n):
        return "API"
    return "other"


TEST_TYPES = ["Positive", "Negative", "Edge_Case", "Error_Handling", "Risk-Based",
              "Regression", "Accessibility", "Setup"]
PRIORITIES = ["High", "Normal", "Low"]

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(bold=True, color="FFFFFF")
CHANGED_FILL = PatternFill("solid", fgColor="D9EAD3")   # light green: rows changed by this apply
WRAP = Alignment(wrap_text=True, vertical="top")


def text(v):
    """Cell value -> trimmed text."""
    if v is None:
        return ""
    return str(v).replace("\xa0", " ").strip()


_FIRST_ITEM = re.compile(r"(?:^|\n)[ \t]*(?:Check |Objective )?1(?:[.)]|:)[ \t]")


def split_numbered(v):
    """Expected Result: put each numbered result on its own line within the cell.
    Starts only where a cell has a '1.', '1)' or 'Check 1:' at the start of a line, then breaks before
    '2.', '3.', ... in order, and only where the number follows the end of a sentence or clause
    (. ; : ! ? or a closing quote/bracket), so counts such as "reads 2. Only" are left alone."""
    s = text(v)
    start = _FIRST_ITEM.search(s)
    if not start:
        return s
    pos, n = start.end(), 2
    while True:
        # the next number in order; a gap of up to two (a skipped number in the source) is tolerated
        nxt = re.compile(rf"(?<=[.;:!?\"')\]])[ \t]+((?:Check |Objective )?({n}|{n + 1}|{n + 2})(?:[.)]|:)[ \t])").search(s, pos)
        if not nxt:
            return s
        s = s[:nxt.start()] + "\n" + s[nxt.start(1):]
        pos, n = nxt.start() + 1 + len(nxt.group(1)), int(nxt.group(2)) + 1


def format_expected(v):
    """Expected Result as shown in the workbook and the Zephyr CSV: one result per line. Each result
    keeps its 'Objective n:' label, so a reviewer can see which objective it verifies. Old-style
    numbered results ('1. ... 2. ...') are put on separate lines."""
    return split_numbered(v)


def now_local():
    return dt.datetime.now().astimezone()


def stamp():
    return now_local().strftime("%Y-%m-%d %H:%M:%S %Z")


# ---------------------------------------------------------------- repository facts

def git_exe():
    """git from PATH, else the default Git for Windows install (a session may start without it on PATH)."""
    found = shutil.which("git")
    if found:
        return found
    for p in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe"):
        if Path(p).is_file():
            return p
    return "git"


def _repo_query(repo, *args):
    try:
        r = subprocess.run([git_exe(), "-C", str(repo), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return r.stdout.strip() if r.returncode == 0 else ""
    except OSError:
        return ""


def find_repo_root(start):
    for p in [Path(start), *Path(start).parents]:
        if (p / ".git").exists():
            return p
    return None


def repo_basis(testplan_dir=DOCS_TESTPLAN):
    """Branch, HEAD and main comparison of the Glass repo that holds the Test Plan."""
    root = find_repo_root(testplan_dir)
    if not root:
        return {"root": None, "branch": "unknown", "head": "unknown", "short": "unknown", "text": "unknown"}
    branch = _repo_query(root, "branch", "--show-current") or "(detached)"
    head = _repo_query(root, "rev-parse", "HEAD")
    short = head[:8]
    ahead_behind = _repo_query(root, "rev-list", "--left-right", "--count", "HEAD...origin/main")
    rel = ""
    if ahead_behind:
        a, b = ahead_behind.split()
        rel = f", {a} ahead / {b} behind origin/main"
    version = ""
    vj = root / "version.json"
    if vj.is_file():
        try:
            version = json.loads(vj.read_text(encoding="utf-8")).get("version", "")
        except ValueError:
            pass
    return {"root": root, "branch": branch, "head": head, "short": short, "version": version,
            "text": f"branch {branch} @ {short}{rel}"}


def branch_slug(branch):
    """Folder-safe branch name: letters, digits, '.', '_' and '-' stay; anything else becomes '-'."""
    return re.sub(r"[^A-Za-z0-9._-]+", "-", branch or "unknown").strip("-") or "unknown"


def run_id(basis):
    """Name of the branch's run folder: <date the branch's changes started>_<branch>. A branch keeps one
    folder: when output/ already holds one for this branch, its name (and so its start date) is kept."""
    slug = branch_slug(basis.get("branch"))
    if basis.get("branch") == "(detached)":
        slug = f"detached-{basis['short']}"
    pat = re.compile(rf"^\d{{4}}-\d{{2}}-\d{{2}}_{re.escape(slug)}$")
    existing = sorted(p.name for p in OUTPUT_ROOT.glob("*") if p.is_dir() and pat.match(p.name)) if OUTPUT_ROOT.is_dir() else []
    return existing[0] if existing else f"{dt.date.today().isoformat()}_{slug}"


def safe_out(path):
    """Refuse to write anywhere except under ClaudeAIAgent/output or ClaudeAIAgent/work."""
    p = Path(path).resolve()
    for root in (OUTPUT_ROOT.resolve(), WORK_ROOT.resolve()):
        if p == root or root in p.parents:
            return p
    raise SystemExit(f"Refusing to write outside ClaudeAIAgent/output and ClaudeAIAgent/work: {p}")


def suites_dir(root):
    """The folder holding the suite folders: <root>/suites when it exists (work/), else <root> itself."""
    root = Path(root)
    return root / "suites" if (root / "suites").is_dir() else root


def state_root(suite_folder):
    """The folder that holds a suite folder's shared state (registry, findings): the suite folder's parent,
    or its grandparent when the parent is 'suites'."""
    parent = Path(suite_folder).resolve().parent
    return parent.parent if parent.name == "suites" else parent


def write_json(path, data):
    p = safe_out(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return p


def write_textfile(path, content):
    p = safe_out(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- tests in memory
# A test is a dict with the TEST_LEVEL fields (snake_case keys below) and "steps":
#   [{"action": str, "data": str, "expected": str}, ...]

FIELD = {"Test ID": "id", "Suite": "suite", "Status": "status",
         "Name": "name", "Objective": "objective", "Test Type": "test_type",
         "Priority": "priority", "Preconditions": "precondition",
         "Requirement IDs": "requirement_ids", "Code exercised": "code_exercised",
         "Risk IDs": "risk_ids", "Branch basis": "branch_basis", "Notes": "notes"}
LIST_FIELDS = {"requirement_ids", "code_exercised", "risk_ids"}


def blank_test():
    t = {f: ([] if f in LIST_FIELDS else "") for f in FIELD.values()}
    t["steps"] = []
    return t


def test_ref(t):
    """Stable handle of a test: its GLASS id."""
    return t.get("id")


def _join(v):
    return "\n".join(v) if isinstance(v, list) else text(v)


def _split(v):
    return [x.strip() for x in text(v).split("\n") if x.strip()]


def objective_text(t):
    obj = t.get("objective")
    if isinstance(obj, list):
        return "Objectives:\n" + "\n".join(f"{i}. {c}" for i, c in enumerate(obj, 1)) if obj else ""
    return text(obj)


def write_all_tests(ws, tests, highlight_refs=()):
    """Write tests to the All Tests sheet: header + one row per step."""
    ws.delete_rows(1, ws.max_row)
    ws.append(ALL_TESTS_COLUMNS)
    for i, name in enumerate(ALL_TESTS_COLUMNS, 1):
        c = ws.cell(row=1, column=i)
        c.fill, c.font, c.alignment = HEADER_FILL, HEADER_FONT, WRAP
        ws.column_dimensions[c.column_letter].width = COLUMN_WIDTHS.get(name, 14)
    ws.freeze_panes = "A2"
    hl = set(highlight_refs)
    for t in tests:
        first = True
        steps = t["steps"] or [{"action": "", "data": "", "expected": ""}]
        for n, s in enumerate(steps, 1):
            row = []
            for col in ALL_TESTS_COLUMNS:
                if col in STEP_LEVEL:
                    row.append({"Step": n, "Test Steps": s["action"], "Test Data": s["data"],
                                "Expected Result": format_expected(s["expected"])}[col])
                elif first or col in EVERY_ROW:
                    f = FIELD[col]
                    row.append(objective_text(t) if f == "objective" else _join(t.get(f, "")))
                else:
                    row.append("")
            ws.append(row)
            if test_ref(t) in hl:
                for c in ws[ws.max_row]:
                    c.fill = CHANGED_FILL
            for c in ws[ws.max_row]:
                c.alignment = WRAP
            first = False
    ws.auto_filter.ref = ws.dimensions


def read_all_tests(ws):
    rows = list(ws.iter_rows(values_only=True))
    header = [text(c) for c in rows[0]]
    missing = [c for c in ALL_TESTS_COLUMNS if c not in header]
    if missing:   # columns dropped from the layout are ignored when reading
        raise SystemExit(f"'{ws.title}' is missing the All Tests columns {missing}")
    tests, cur = [], None
    for r in rows[1:]:
        v = dict(zip(header, [text(c) for c in r] + [""] * len(header)))
        if not any(v.values()):
            continue
        if v["Test ID"]:
            cur = blank_test()
            for col, f in FIELD.items():
                cur[f] = _split(v[col]) if f in LIST_FIELDS else v[col]
            tests.append(cur)
        cur["steps"].append({"action": v["Test Steps"], "data": v["Test Data"],
                             "expected": v["Expected Result"]})
    return tests


def style_header_row(ws, row=1):
    for c in ws[row]:
        if c.value not in (None, ""):
            c.fill, c.font, c.alignment = HEADER_FILL, HEADER_FONT, WRAP
