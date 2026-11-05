"""Shared model for the Glass Test Plan tools.

Used by build_test_plan.py, test_ids.py, check_tests.py and export_zephyr_csv.py.
Defines the suites, the All Tests columns, the test statuses, the change-set format,
and helpers to read and write tests. Everything written goes under ClaudeAIAgent/output.
"""
import datetime as dt
import json
import subprocess
from pathlib import Path

from openpyxl.styles import Alignment, Font, PatternFill

AGENT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ROOT = AGENT_ROOT / "output"
DOCS_TESTPLAN = Path(r"C:\Users\lca\Repos\glass\docs\GlassTestingDocs\TestPlan")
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
SUITE_TABS = EXPORT_SUITES                               # old per-suite tabs (pre-migration)
DEFERRED_SUITES = {s[0] for s in SUITES if not s[2]}    # every test in these stays Deferred
# Old deferred tabs (banner in row 1, header in row 2). Each test's suite comes from its
# "Navigate to: <Suite> - ..." step. Migrated into All Tests with status Deferred.
DEFERRED_TABS = ["Glass Chat", "Accessibility (Deferred)", "API Tests (Deferred)"]

LEGACY_TAB_COLUMNS = ["Key", "Title", "Test Type", "Preconditions", "Test Steps",
                      "Test Data", "Expected Result", "Priority"]

ALL_TESTS_TAB = "All Tests"
SETUP_TAB = "Setup"
ALL_TESTS_COLUMNS = [
    "Test ID", "Legacy Ref", "Suite", "Status", "Key", "Name", "Objective", "Test Type",
    "Priority", "Preconditions", "Step", "Test Steps", "Test Data", "Expected Result",
    "Requirement IDs", "Code exercised", "Risk IDs", "Replaces", "Replaced by",
    "Branch basis", "Browser check", "Notes",
]
TEST_LEVEL = ["Test ID", "Legacy Ref", "Suite", "Status", "Key", "Name", "Objective",
              "Test Type", "Priority", "Preconditions", "Requirement IDs", "Code exercised",
              "Risk IDs", "Replaces", "Replaced by", "Branch basis", "Browser check", "Notes"]
STEP_LEVEL = ["Step", "Test Steps", "Test Data", "Expected Result"]
COLUMN_WIDTHS = {"Test ID": 13, "Legacy Ref": 11, "Suite": 16, "Status": 16, "Key": 11,
                 "Name": 55, "Objective": 45, "Test Type": 13, "Priority": 9,
                 "Preconditions": 34, "Step": 6, "Test Steps": 52, "Test Data": 40,
                 "Expected Result": 55, "Requirement IDs": 18, "Code exercised": 40,
                 "Risk IDs": 10, "Replaces": 14, "Replaced by": 14, "Branch basis": 24,
                 "Browser check": 10, "Notes": 40}

# Test statuses
LEGACY = "Legacy"                    # old-style test, awaiting rewrite (still in Zephyr/CSV)
PENDING = "Pending approval"         # drafted, not yet approved
READY = "Ready for export"           # approved, not yet imported into Zephyr
EXPORTED = "Exported"                # imported into Zephyr (has a Key)
PROVISIONAL = "Provisional"          # depends on an unapproved candidate requirement
RETIRED = "Retired"                  # replaced or dropped; old Zephyr key to archive
DEFERRED = "Deferred"                # kept but held back from export (old, or rewritten and approved)
STATUSES = [LEGACY, PENDING, READY, EXPORTED, PROVISIONAL, RETIRED, DEFERRED]
IN_SECTION_CSV = {LEGACY, READY, EXPORTED}   # full per-section mirror
IN_IMPORT_CSV = {READY}                       # what to import into Zephyr next
ACTIVE = {LEGACY, PENDING, READY, EXPORTED, PROVISIONAL}   # counted on the Summary (not Deferred)
KEPT = ACTIVE | {DEFERRED}                                  # every test not Retired


def not_rewritten(t):
    """An old-style test still waiting for its rewrite: has a Legacy Ref, no GLS id, not Retired."""
    return bool(t.get("legacy_ref")) and not t.get("id") and t.get("status") != RETIRED

TEST_TYPES = ["Positive", "Negative", "Edge_Case", "Error_Handling", "Risk-Based",
              "Regression", "Accessibility", "Setup"]
PRIORITIES = ["High", "Normal", "Low"]

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(bold=True, color="FFFFFF")
CHANGED_FILL = PatternFill("solid", fgColor="D9EAD3")   # light green, as in earlier revisions
WRAP = Alignment(wrap_text=True, vertical="top")


def text(v):
    """Cell value -> trimmed text."""
    if v is None:
        return ""
    return str(v).replace("\xa0", " ").strip()


def now_local():
    return dt.datetime.now().astimezone()


def stamp():
    return now_local().strftime("%Y-%m-%d %H:%M:%S %Z")


# ---------------------------------------------------------------- repository facts

def _repo_query(repo, *args):
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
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


def run_id(basis):
    return f"{dt.date.today().isoformat()}_{basis['short']}"


def safe_out(path):
    """Refuse to write anywhere except under ClaudeAIAgent/output."""
    p = Path(path).resolve()
    root = OUTPUT_ROOT.resolve()
    if p != root and root not in p.parents:
        raise SystemExit(f"Refusing to write outside ClaudeAIAgent/output: {p}")
    return p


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

FIELD = {"Test ID": "id", "Legacy Ref": "legacy_ref", "Suite": "suite", "Status": "status",
         "Key": "key", "Name": "name", "Objective": "objective", "Test Type": "test_type",
         "Priority": "priority", "Preconditions": "precondition",
         "Requirement IDs": "requirement_ids", "Code exercised": "code_exercised",
         "Risk IDs": "risk_ids", "Replaces": "replaces", "Replaced by": "replaced_by",
         "Branch basis": "branch_basis", "Browser check": "browser_check", "Notes": "notes"}
LIST_FIELDS = {"requirement_ids", "code_exercised", "risk_ids", "replaces", "replaced_by"}


def blank_test():
    t = {f: ([] if f in LIST_FIELDS else "") for f in FIELD.values()}
    t["steps"] = []
    return t


def test_ref(t):
    """Stable handle: the GLS id if any, else the legacy reference."""
    return t.get("id") or t.get("legacy_ref")


def read_legacy_tab(ws, suite, header_row=1):
    """Read an old per-suite tab (header in `header_row`, one row per step).
    suite=None: take each test's suite from its 'Navigate to: <Suite> - ...' step."""
    rows = list(ws.iter_rows(values_only=True))
    header = [text(c) for c in rows[header_row - 1]]
    if header[:len(LEGACY_TAB_COLUMNS)] != LEGACY_TAB_COLUMNS:
        raise SystemExit(f"Tab '{ws.title}': unexpected header {header}")
    tests = _read_legacy_rows(ws, rows, suite, header_row)
    if suite is None:
        for t in tests:
            nav = next((s["action"] for s in t["steps"] if s["action"].startswith("Navigate to:")), "")
            area = nav[len("Navigate to:"):].split(" - ")[0].strip()
            if area not in SUITE_NAMES:
                raise SystemExit(f"Tab '{ws.title}' row {t['source_row']}: cannot tell the suite of "
                                 f"'{t['name'][:60]}' (Navigate to: '{area}')")
            t["suite"] = area
    return tests


def tab_banner(ws):
    """Text of cell A1 (the deferred tabs' explanation line)."""
    return text(next(ws.iter_rows(min_row=1, max_row=1, values_only=True))[0])


def _read_legacy_rows(ws, rows, suite, header_row):
    tests, cur = [], None
    for excel_row, r in enumerate(rows[header_row:], start=header_row + 1):
        vals = dict(zip(LEGACY_TAB_COLUMNS, [text(c) for c in r] + [""] * 8))
        if not any(vals.values()):
            continue
        if vals["Title"]:
            cur = blank_test()
            cur.update(suite=suite, key=vals["Key"], name=vals["Title"], test_type=vals["Test Type"],
                       precondition=vals["Preconditions"], priority=vals["Priority"],
                       source_row=excel_row)
            tests.append(cur)
        elif cur is None:
            raise SystemExit(f"Tab '{ws.title}' row {excel_row}: step row before any test title")
        cur["steps"].append({"action": vals["Test Steps"], "data": vals["Test Data"],
                             "expected": vals["Expected Result"]})
    return tests


def _join(v):
    return "\n".join(v) if isinstance(v, list) else text(v)


def _split(v):
    return [x.strip() for x in text(v).split("\n") if x.strip()]


def objective_text(t):
    obj = t.get("objective")
    if isinstance(obj, list):
        return "Checks:\n" + "\n".join(f"{i}. {c}" for i, c in enumerate(obj, 1)) if obj else ""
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
                                "Expected Result": s["expected"]}[col])
                elif first:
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
    if header != ALL_TESTS_COLUMNS:
        raise SystemExit(f"'{ws.title}' header does not match the expected All Tests columns")
    tests, cur = [], None
    for r in rows[1:]:
        v = dict(zip(header, [text(c) for c in r] + [""] * len(header)))
        if not any(v.values()):
            continue
        if v["Test ID"] or v["Legacy Ref"]:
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
