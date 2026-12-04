"""Build a DRAFT of the master Test Plan workbook (Glass_Test_Plan.xlsx).

Reads the current workbook and writes a new draft under ClaudeAIAgent/output/<run-id>/pending/testplan/ ;
the workbook in glass/qa/glass-manual-test-plan is never changed.

  --apply <changes.json>  --master <draft workbook>
      Applies a change set (format: tools/CHANGESET.md) to the master: adds or updates GLASS- tests,
      removes the tests they replace or retire, adds setup profiles, highlights changed rows,
      recalculates Summary counts, adds a Revision History row, and adds new tests to the Master List tab.
      Keeps the Summary tab to current content and Risk analysis on its own tab.
      Run test_ids.py assign and check_tests.py first.

  --relayout --master <draft workbook>
      Brings a master to the current layout (for example drops a column that is no longer used).

Usage:
  python tools/build_test_plan.py --apply work/suites/<Suite>/changes.json --master output/<run>/testplan/Glass_Test_Plan.xlsx
"""
import argparse
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402
import requirement_candidates  # noqa: E402
import master_list  # noqa: E402

# ---------------------------------------------------------------- Summary + Revision History

def find_row(ws, label, col=1):
    for r in range(1, ws.max_row + 1):
        if m.text(ws.cell(r, col).value) == label:
            return r
    return None


def update_summary(ws, tests, basis):
    """Recalculate the suite table and the basis lines. Prose is left untouched."""
    notes = []
    for label, value in (("Codebase Version", f"{basis.get('version') or 'unknown'} in version.json"),
                         ("Codebase Basis", basis["text"]),
                         ("Generated (local date/time)", m.stamp())):
        r = find_row(ws, label)
        if r:
            ws.cell(r, 2).value = value
        else:
            notes.append(f"Summary: row '{label}' not found; not updated.")
    hdr = find_row(ws, "Test Suite")
    if not hdr:
        notes.append("Summary: suite table ('Test Suite' header) not found; counts not updated.")
        return notes
    heads = [m.text(ws.cell(hdr, c).value) for c in range(1, 8)]
    new_heads = ["Test Suite", "Cases", "In export", "High", "Medium", "Low"]
    if heads[:6] != new_heads and heads != ["Test Suite", "Cases", "In export", "Removed", "High", "Medium", "Low"]:
        notes.append(f"Summary: unexpected suite table header {heads}; counts not updated.")
        return notes
    for i, h in enumerate(new_heads + [None]):     # the 'Removed' column is dropped
        ws.cell(hdr, 1 + i).value = h
    totals = [0] * 5
    r = hdr + 1
    while m.text(ws.cell(r, 1).value) and m.text(ws.cell(r, 1).value) != "TOTAL":
        suite = m.text(ws.cell(r, 1).value)
        active = [t for t in tests if t["suite"] == suite and t["status"] in m.ACTIVE]
        pr = Counter(t["priority"] for t in active)
        vals = [len(active), sum(1 for t in active if t["status"] == m.EXPORTED),
                pr.get("High", 0), pr.get("Normal", 0) + pr.get("Medium", 0), pr.get("Low", 0)]
        for i, v in enumerate(vals):
            ws.cell(r, 2 + i).value = str(v)
            totals[i] += v
        ws.cell(r, 7).value = None
        r += 1
    if m.text(ws.cell(r, 1).value) == "TOTAL":
        for i, v in enumerate(totals):
            ws.cell(r, 2 + i).value = str(v)
        ws.cell(r, 7).value = None
    phrases = ["suite tab", "'glass chat' tab", "(deferred)' tab", "accessibility (deferred)",
               "api tests (deferred)"]
    mentions = sorted({rr for rr in range(1, ws.max_row + 1) for c in range(1, 8)
                       if any(ph in m.text(ws.cell(rr, c).value).lower() for ph in phrases)})
    if mentions:
        notes.append("Summary prose still mentions tabs that no longer exist (suite tabs or deferred "
                     "tabs) in rows " + ", ".join(map(str, mentions))
                     + ". The wording needs a manual update; the tool does not rewrite prose.")
    return notes


SUMMARY_SECTIONS = ["Test Suites", "Changes this revision", "Parity notes carried forward",
                    "Requirements suggestions", "Ignored", "Risk analysis",
                    "Cases that require direct API interaction", "Code coverage review",
                    "Defects found by the coverage review"]
SUMMARY_REMOVE = ["Changes this revision", "Parity notes carried forward",
                  "Cases that require direct API interaction", "Code coverage review",
                  "Requirements suggestions"]           # the tab is rebuilt from the suggestions log
SUMMARY_MOVE = {"Risk analysis": "Risk Analysis",                  # section heading -> own tab
                "Defects found by the coverage review": "Defects"}
DROPPED_TABS = ["Code Coverage Review"]
AUTHORS = {"agent": "AI agent (Claude)", "claude": "Claude", "user": "lca"}
REF_RE = re.compile(r"\bGLASS-(?:HP|AM|CV|ON|ST|GC)-\d{3,}\b")   # a test ID
SUGGESTIONS_LOG_PATH = None                                         # set by --suggestions-log
REV_COLUMNS = ["Rev", "Date", "Author", "Change", "Codebase basis"]


def deferred_line(tests):
    """The Summary's Deferred line, counted from the tests on every build."""
    d = [t for t in tests if t["status"] == m.DEFERRED]
    c = Counter(m.deferred_reason(t) for t in d)
    parts = [f"{c['Glass Chat']} Glass Chat tests" if c["Glass Chat"] else "",
             f"{c['accessibility']} keyboard and screen-reader (accessibility) tests" if c["accessibility"] else "",
             f"{c['API']} tests that use the Glass API (API access is not set up in the test environment)"
             if c["API"] else "",
             f"{c['other']} other tests" if c["other"] else ""]
    parts = [x for x in parts if x]
    listed = ", ".join(parts[:-1]) + (" and " if len(parts) > 1 else "") + parts[-1] if parts else "none"
    return (f"Deferred: {len(d)} tests, on the All Tests tab with status Deferred: {listed}. Their Notes give "
            "the reason for deferral. All are excluded from the active TOTAL and from every export.")


def summary_sections(ws):
    """{heading: (first row, last row)} for the known Summary section headings in column A."""
    starts = []
    for r in range(1, ws.max_row + 1):
        v = m.text(ws.cell(r, 1).value)
        head = next((h for h in SUMMARY_SECTIONS if v == h or v.startswith(h + " (")), None)
        if head and ws.cell(r, 2).value in (None, ""):
            starts.append((r, head))
    out = {}
    for i, (r, head) in enumerate(starts):
        end = (starts[i + 1][0] - 1) if i + 1 < len(starts) else ws.max_row
        while end > r and all(ws.cell(end, c).value in (None, "") for c in range(1, ws.max_column + 1)):
            end -= 1
        out[head] = (r, end)
    return out


def tidy_ignored(wb):
    """Ignored tab keeps only items ignored because they are as designed or deferred. Items that
    were merged into other tests, removed, reverted or are no longer an issue are not recorded."""
    if "Ignored" not in wb.sheetnames:
        return []
    ws = wb["Ignored"]
    hdr = next((r for r in range(1, ws.max_row + 1) if m.text(ws.cell(r, 1).value) == "Kind"), None)
    if not hdr:
        return ["Ignored: no 'Kind' header found; not tidied."]
    drop = []
    for r in range(hdr + 1, ws.max_row + 1):
        vals = [m.text(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)]
        if not any(vals):
            continue
        kind, reason = vals[0].lower(), " ".join(vals[3:5]).lower()
        if not (kind.startswith("deferred") or "as designed" in reason):
            drop.append(r)
    for r in reversed(drop):
        ws.delete_rows(r, 1)
    return [f"Ignored: {len(drop)} rows removed (merged, removed, reverted or no longer an issue); "
            "kept only as-designed and deferred items."] if drop else []


ID_LEGEND = "Test IDs"


def write_id_legend(ws):
    """Summary: what each part of a test ID means. Rewritten on every build (safe to run again)."""
    start = next((r for r in range(1, ws.max_row + 1) if m.text(ws.cell(r, 1).value) == ID_LEGEND), None)
    if start:
        ws.delete_rows(start, ws.max_row - start + 1)
    last = max((rr for rr in range(1, ws.max_row + 1)
                if any(m.text(ws.cell(rr, c).value) for c in range(1, ws.max_column + 1))), default=0)
    r = last + 2                       # one blank row after the last filled row, however often this runs
    lines = [[ID_LEGEND],
             ["GLASS-<area>-<nnn>: a new-style test. <nnn> is a number per area, assigned once and never "
              "reused, even after the test is removed. The ID also starts the test's Name."],
             ["Setup-nn: setup profile (Setup tab)."],
             ["R<n>: risk (Risk Analysis tab). D<n>: defect and Q<n>: open question for the Glass team "
              "(Defects tab). UX-<n>: UX suggestion (UX Suggestions tab)."],
             ["Requirement IDs: '<tab>|<row>' of the Glass Application Directory, for example "
              "'Context Viewer|1'. RQ-<nnn>: requirement suggestion (Requirements Suggestions tab). "
              "HARM-<n> in code evidence: a Jira ticket."],
             ["Severity: C (Critical), H (High), M (Medium), L (Low)."],
             ["Area code", "Area"]] + [[code, suite] for suite, code in m.AREA_CODE.items()]
    for i, vals in enumerate(lines):
        for j, v in enumerate(vals, 1):
            ws.cell(r + i, j).value = v
    ws.cell(r, 1).font = openpyxl.styles.Font(bold=True)
    m.style_header_row(ws, r + len(lines) - len(m.AREA_CODE) - 1)
    return []


def restructure_summary(wb, tests):
    """Summary keeps current content only: revision notes and the API-cases section are
    removed; Risk analysis, Requirements suggestions and Code coverage review move to their
    own tabs; the Deferred line is recounted. Safe to run more than once."""
    ws = wb["Summary"]
    sec = summary_sections(ws)
    notes = []
    pos = wb.sheetnames.index("Summary") + 1
    for head, tab in SUMMARY_MOVE.items():
        if head not in sec:
            continue
        a, b = sec[head]
        if tab not in wb.sheetnames:
            nt = wb.create_sheet(tab, pos)
            for i, r in enumerate(range(a, b + 1), 1):
                for c in range(1, ws.max_column + 1):
                    src, dst = ws.cell(r, c), nt.cell(i, c)
                    dst.value = src.value
                    if src.has_style:
                        dst._style = src._style
            for c in range(1, ws.max_column + 1):
                letter = ws.cell(1, c).column_letter
                nt.column_dimensions[letter].width = ws.column_dimensions[letter].width or 14
            notes.append(f"Summary rows {a}-{b} ('{head}') moved to the '{tab}' tab.")
        pos += 1
    drop = [sec[h] for h in SUMMARY_REMOVE + list(SUMMARY_MOVE) if h in sec]
    for a, b in sorted(drop, reverse=True):
        blank_after = all(ws.cell(b + 1, c).value in (None, "") for c in range(1, ws.max_column + 1))
        ws.delete_rows(a, b - a + 1 + (1 if blank_after else 0))
    removed = [h for h in SUMMARY_REMOVE if h in sec]
    if removed:
        notes.append("Summary: removed " + ", ".join(removed) + ".")
    for tab in DROPPED_TABS:
        if tab in wb.sheetnames:
            del wb[tab]
            notes.append(f"Removed the '{tab}' tab.")
    notes += tidy_ignored(wb)
    notes += write_id_legend(ws)
    notes += master_list.ensure(wb, tests)
    r = next((r for r in range(1, ws.max_row + 1) if m.text(ws.cell(r, 1).value).startswith("Deferred:")), None)
    if r:
        ws.cell(r, 1).value = deferred_line(tests)
    else:
        notes.append("Summary: no 'Deferred:' line found; deferred count not written.")
    return notes


def short_basis(text):
    """'branch Updates_2747 @ 6f47ba2d, 0 ahead / 96 behind ...' -> 'Updates_2747 @ 6f47ba2d'."""
    mm = re.search(r"branch\s+(\S+)\s+@\s+(?:main\s+\S+\s+\(.*?,\s*)?([0-9a-f]{7,})", text or "")
    return f"{mm.group(1)} @ {mm.group(2)[:8]}" if mm else m.text(text)[:40]


def short_change(text):
    """One succinct line: the first sentence, without a 'Rev NN - ' prefix, at most ~140 characters."""
    t = re.sub(r"^Rev\s*\d+\s*[-–:]\s*", "", m.text(text)).replace("\n", " ")
    first = re.split(r"(?<=\.)\s+(?=[A-Z])", t)[0].rstrip(".")
    if first.count("(") > first.count(")") or len(first) > 140:
        first = re.split(r"\s*\(", first)[0]          # drop an unclosed or long bracketed aside
    if len(first) > 140:
        first = first[:137].rsplit(" ", 1)[0] + "..."
    return first[:1].upper() + first[1:]


def author_label(text):
    t = m.text(text)
    if t in AUTHORS.values():
        return t
    if "agent" in t.lower():
        return AUTHORS["agent"]
    if "claude" in t.lower():
        return AUTHORS["claude"]
    return t


def tidy_revision_history(wb):
    """Revision History: Rev | Date | Author | Change | Codebase basis, one short line per change.
    Rewrites older, longer rows into that form. Safe to run more than once."""
    ws = wb["Revision History"]
    rows = [[m.text(c) for c in r] for r in ws.iter_rows(min_row=1, values_only=True)]
    hdr_i = next((i for i, r in enumerate(rows) if r and r[0] == "Rev"), None)
    if hdr_i is None:
        return ["Revision History: no 'Rev' header found; not tidied."]
    head = rows[hdr_i]
    if head[:len(REV_COLUMNS)] == REV_COLUMNS:
        return []
    col = {h: i for i, h in enumerate(head)}
    out = []
    for r in rows[hdr_i + 1:]:
        if not r or not r[0]:
            continue
        g = lambda h: r[col[h]] if h in col and col[h] < len(r) else ""
        out.append([g("Rev"), g("Date / time (local)")[:16] or g("Date")[:16], author_label(g("Author")),
                    short_change(g("What changed") or g("Change")), short_basis(g("Codebase basis"))])
    ws.delete_rows(hdr_i + 1, ws.max_row)
    for c in range(1, ws.max_column + 1):
        ws.cell(hdr_i + 1, c).value = None
    for i, h in enumerate(REV_COLUMNS, 1):
        ws.cell(hdr_i + 1, i).value = h
    for c in range(len(REV_COLUMNS) + 1, ws.max_column + 1):
        ws.cell(hdr_i + 1, c).value = None
    m.style_header_row(ws, hdr_i + 1)
    for r in out:
        ws.append(r)
        for c in ws[ws.max_row]:
            c.alignment = m.WRAP
    for letter, w in zip("ABCDEFG", (6, 17, 18, 100, 26, 2, 2)):
        ws.column_dimensions[letter].width = w
    return [f"Revision History: {len(out)} rows rewritten as one short line each (columns {', '.join(REV_COLUMNS)})."]


def compact_ids(ids):
    """['GLASS-AM-001', 'GLASS-AM-002', 'GLASS-AM-005'] -> 'GLASS-AM-001 to 002, GLASS-AM-005' (runs of 3 or more
    consecutive numbers in one area are shortened; shorter runs are listed)."""
    parts = []
    by_area = OrderedDict()
    for i in sorted(set(ids)):
        mm = re.match(r"^(.*-)(\d+)$", i)
        if mm:
            by_area.setdefault(mm.group(1), []).append((int(mm.group(2)), len(mm.group(2))))
        else:
            parts.append(i)
    for prefix, nums in by_area.items():
        run = []
        for n, w in nums + [(None, 0)]:
            if run and (n is None or n != run[-1][0] + 1):
                if len(run) >= 3:
                    parts.append(f"{prefix}{run[0][0]:0{run[0][1]}d} to {run[-1][0]:0{run[-1][1]}d}")
                else:
                    parts += [f"{prefix}{x:0{wd}d}" for x, wd in run]
                run = []
            if n is not None:
                run.append((n, w))
    return ", ".join(parts)


def change_line(area, added, updated, removed):
    """One Revision History line that names the tests: 'Alarm Manager: added GLASS-AM-001 to 076; updated ...'."""
    bits = []
    if added:
        bits.append(f"added {compact_ids(added)}")
    if updated:
        bits.append(f"updated {compact_ids(updated)}")
    if removed:
        bits.append(f"removed {compact_ids(removed)}")
    return f"{area}: " + "; ".join(bits)


def add_revision(wb, tests, basis, what, author="agent"):
    """Revision History records only tests added, changed or removed, and codebase updates.
    A codebase update gets its own line when the Glass branch @ commit differs from the last line."""
    tidy_revision_history(wb)
    ws = wb["Revision History"]
    nums = [r for r in range(2, ws.max_row + 1) if m.text(ws.cell(r, 1).value).isdigit()]
    last = max((int(m.text(ws.cell(r, 1).value)) for r in nums), default=0)
    prev_basis = m.text(ws.cell(nums[-1], 5).value) if nums else ""
    now = short_basis(basis["text"])
    lines = []
    if prev_basis and now != prev_basis:
        lines.append(f"Codebase updated: {prev_basis} to {now}")
    if what:
        lines.append(what)
    for text in lines:
        last += 1
        ws.append([str(last), m.stamp()[:16], AUTHORS.get(author, author), text, now])
        for c in ws[ws.max_row]:
            c.alignment = m.WRAP
    return last


# ---------------------------------------------------------------- Setup tab

def write_setup_tab(wb, tests, profiles=None):
    ws = wb[m.SETUP_TAB] if m.SETUP_TAB in wb.sheetnames else wb.create_sheet(m.SETUP_TAB)
    existing = []
    if ws.max_row > 1:
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r and r[0]:
                existing.append([m.text(c) for c in r][:5])
    ws.delete_rows(1, ws.max_row)
    ws.append(["Profile ID", "Kind", "Setup", "Used by (tests)", "Notes"])
    m.style_header_row(ws)
    for col, w in zip("ABCDE", (12, 16, 110, 14, 50)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    # profiles named SP-nn before the rename to Setup-nn are dropped; the change sets carry the Setup-nn ones
    rows = OrderedDict((r[0], r) for r in existing if r[1] == "Setup profile" and not r[0].startswith("SP-"))
    for p in profiles or []:
        rows[p["id"]] = [p["id"], "Setup profile", p.get("setup", ""), "", p.get("notes", "")]
    # usage of Setup- profiles by active tests
    for pid, r in rows.items():
        r[3] = str(sum(1 for t in tests if t["status"] in m.KEPT and pid in t["precondition"]))
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = m.WRAP
    return ws


SUGGESTIONS_TAB = "Requirements Suggestions"
SUGGESTIONS_LOG = "_requirements_suggestions_log.json"
# The eight Glass Application Directory columns, in workbook order and with workbook names, sit between
# the ID/tab/change columns and the decision columns, so a suggestion reads like the row it adds or changes.
WORKBOOK_COLUMNS = [("UI Area", "ui_area"), ("Area Section", "area_section"), ("Item", "item"),
                    ("Secondary Item", "secondary_item"), ("PreCondition", "precondition"),
                    ("Action", "action"), ("Secondary Action", "secondary_action"),
                    ("Requirements", "requirements")]
SUGGESTION_COLUMNS = (["ID", "Requirements tab", "Change"] + [h for h, _ in WORKBOOK_COLUMNS]
                      + ["Wording it replaced", "Decision", "Applied to Glass Application Directory",
                         "Code evidence"])
SUGGESTION_WIDTHS = (8, 16, 18, 14, 14, 18, 18, 30, 22, 22, 70, 50, 26, 18, 40)


def write_suggestions_tab(wb, log_path=None):
    """Requirements Suggestions tab: one row per suggestion, with its decision and the date it was
    applied to the Glass Application Directory. Source: work/_requirements_suggestions_log.json."""
    p = Path(log_path or SUGGESTIONS_LOG_PATH or m.WORK_ROOT / SUGGESTIONS_LOG)
    if not p.is_file():
        return [f"Requirements Suggestions: {p} not found; tab not written."]
    entries = m.read_json(p).get("entries", [])
    candidates = requirement_candidates.load()          # CR-n and DS-n of every suite, with their decision
    entries = entries + candidates
    old_pos = wb.sheetnames.index(SUGGESTIONS_TAB) if SUGGESTIONS_TAB in wb.sheetnames else None
    if old_pos is not None:
        del wb[SUGGESTIONS_TAB]
    pos = old_pos if old_pos is not None else (
        wb.sheetnames.index("Summary") + 1 + sum(1 for t in SUMMARY_MOVE.values() if t in wb.sheetnames))
    ws = wb.create_sheet(SUGGESTIONS_TAB, pos)         # an existing tab keeps its place
    ws.append(SUGGESTION_COLUMNS)
    m.style_header_row(ws)
    ws.freeze_panes = "A2"
    for idx, w in enumerate(SUGGESTION_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    for i, e in enumerate(entries, 1):
        dec = m.text(e.get("decision"))
        applied = re.search(r"Added (\d{4}-\d\d-\d\d)", dec)
        ws.append([m.text(e.get("id")) or f"RQ-{i:03d}", m.text(e.get("requirements_sheet")),
                   m.text(e.get("change"))]
                  + [m.text(e.get(key)) for _, key in WORKBOOK_COLUMNS]
                  + [m.text(e.get("current_wording_replaced")), dec,
                     applied.group(1) if applied else "Not applied", m.text(e.get("evidence"))])
        for c in ws[ws.max_row]:
            c.alignment = m.WRAP
    ws.auto_filter.ref = ws.dimensions
    return [f"Requirements Suggestions: {len(entries) - len(candidates)} suggestions written from {p.name} "
            f"and {len(candidates)} candidates and discrepancies from the suites."]


def relayout(master, out_dir, author):
    """Bring an existing master to the current layout. Test content is unchanged; the only test change
    is layout: numbered expected results are put on their own lines (m.format_expected)."""
    wb = openpyxl.load_workbook(master)
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    relined = [m.test_ref(t) for t in tests
               if any(m.format_expected(s["expected"]) != m.text(s["expected"]) for s in t["steps"])]
    m.write_all_tests(wb[m.ALL_TESTS_TAB], tests)
    basis = m.repo_basis()
    notes = update_summary(wb["Summary"], tests, basis) + restructure_summary(wb, tests)
    notes += write_suggestions_tab(wb) + tidy_revision_history(wb)
    what = (f"{len(relined)} tests changed: numbered expected results put on separate lines in the cell"
            if relined else "")
    if relined:
        notes.append(f"Expected results relined in {len(relined)} tests: {', '.join(relined)}")
    add_revision(wb, tests, basis, what, author)        # with no relined test: records a codebase update only
    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / m.MASTER_NAME
    wb.save(target)
    return target, notes


# ---------------------------------------------------------------- apply

def shown(t):
    """A test as the workbook shows it, to tell whether re-applying a change set changed anything."""
    lists = lambda v: "\n".join(v) if isinstance(v, list) else m.text(v)
    return (t.get("status"), t.get("name"), m.objective_text(t), m.text(t.get("test_type")),
            m.text(t.get("priority")), m.text(t.get("precondition")), lists(t.get("requirement_ids")),
            lists(t.get("code_exercised")), lists(t.get("risk_ids")), m.text(t.get("branch_basis")),
            m.text(t.get("notes")),
            tuple((m.text(s.get("action")), m.text(s.get("data")), m.format_expected(s.get("expected")))
                  for s in t.get("steps", [])))


def apply_changes(changes_path, master, out_dir, author="agent", revision=True):
    ch = m.read_json(changes_path)
    if ch.get("schema") != m.CHANGESET_SCHEMA:
        sys.exit(f"{changes_path}: schema must be '{m.CHANGESET_SCHEMA}'")
    missing_ids = [t.get("title", "?") for t in ch.get("tests", []) if not t.get("id")]
    if missing_ids:
        sys.exit(f"{len(missing_ids)} test(s) have no id. Run: python tools/test_ids.py assign {changes_path}")

    basis = m.repo_basis()
    wb = openpyxl.load_workbook(master)
    if m.ALL_TESTS_TAB not in wb.sheetnames:
        sys.exit("Master has no 'All Tests' tab.")
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    by_ref = {m.test_ref(t): t for t in tests}
    changed, added, updated, retired, errors = [], [], [], [], []
    # Re-applying a revised change set to the latest draft: its tests are already in the master and the
    # tests they replaced are already gone. Those missing tests are counted as removed, not errors.
    reapply = any(c.get("id") in by_ref for c in ch.get("tests", []))
    already_gone = []

    for c in ch.get("tests", []):
        deferred_old = [o for o in c.get("replaces", []) if by_ref.get(o, {}).get("status") == m.DEFERRED]
        if c.get("status") in (m.READY, m.EXPORTED) and (deferred_old or c["suite"] in m.DEFERRED_SUITES):
            errors.append(f"{c['id']}: replaces a Deferred test or is in a deferred suite, so its status "
                          f"must be 'Deferred' (or Pending approval / Provisional), not '{c['status']}'.")
            continue
        t = by_ref.get(c["id"]) or m.blank_test()
        is_new = c["id"] not in by_ref
        before = shown(t)
        t.update(id=c["id"], suite=c["suite"], status=c.get("status", m.PENDING),
                 name=f"[{c['id']}] {c['title']}", objective=c.get("objective", []),
                 test_type=c.get("test_type", ""), priority=c.get("priority", ""),
                 precondition=c.get("precondition", ""),
                 requirement_ids=c.get("requirement_ids", []), code_exercised=c.get("code_exercised", []),
                 risk_ids=c.get("risk_ids", []),
                 branch_basis=c.get("branch_basis") or ch.get("branch_basis", ""),
                 notes=c.get("notes", ""),
                 steps=[{"action": s.get("action", ""), "data": s.get("data", ""),
                         "expected": s.get("expected", "")}
                        for s in c.get("steps", []) + c.get("cleanup", [])])
        if c.get("new"):
            t["notes"] = ("New test. " + t["notes"]).strip()
        if is_new:
            tests.append(t)
            by_ref[c["id"]] = t
            added.append(c["id"])
            changed.append(c["id"])
        elif shown(t) != before:                     # re-applied unchanged tests are not 'updated'
            updated.append(c["id"])
            changed.append(c["id"])
        for old in c.get("replaces", []):
            if old in by_ref:
                retired.append(old)
            elif reapply:
                already_gone.append(old)
            else:
                errors.append(f"{c['id']} replaces '{old}', which is not in the master.")

    in_set = {c["id"] for c in ch.get("tests", [])}
    for r in ch.get("retire", []):
        if r["ref"] in in_set:
            errors.append(f"retire: '{r['ref']}' is also in the change set's tests, so the next apply would add it "
                          "back. Remove it from the tests.")
        elif r["ref"] in by_ref:
            retired.append(r["ref"])
        elif reapply:
            already_gone.append(r["ref"])
        else:
            errors.append(f"retire: '{r['ref']}' is not in the master.")

    if errors:
        sys.exit("Change set not applied:\n  " + "\n  ".join(errors))

    # replaced or retired tests leave the plan (Retired rows from older drafts too)
    gone = set(retired)
    tests = [t for t in tests if m.test_ref(t) not in gone and t["status"] != m.RETIRED]
    # every reference to a removed test now names the test(s) that replaced it
    new_ids = {}
    for c in ch.get("tests", []):
        for o in c.get("replaces", []):
            new_ids.setdefault(o, []).append(c["id"])
    swap = lambda s: REF_RE.sub(lambda mm: "/".join(new_ids.get(mm.group(0), [mm.group(0)])), s) if s else s
    for t in tests:
        t["notes"], t["precondition"] = swap(t["notes"]), swap(t["precondition"])
        for s in t["steps"]:
            for k in ("action", "data", "expected"):
                s[k] = swap(s[k])
    for name in ("Risk Analysis", "Defects", "Ignored"):
        if name in wb.sheetnames:
            for row in wb[name].iter_rows():
                for cell in row:
                    if isinstance(cell.value, str):
                        cell.value = swap(cell.value)
    order = {s: i for i, s in enumerate(m.SUITE_NAMES)}
    tests.sort(key=lambda t: (order.get(t["suite"], 99), t.get("id")))
    m.write_all_tests(wb[m.ALL_TESTS_TAB], tests, highlight_refs=changed)
    write_setup_tab(wb, tests, ch.get("setup_profiles"))
    notes = update_summary(wb["Summary"], tests, basis) + restructure_summary(wb, tests)
    notes += write_suggestions_tab(wb)
    what = change_line(ch.get("area", "Change set"), added, updated, gone) if (added or updated or gone) else ""
    rev = add_revision(wb, tests, basis, what, author) if revision else 0
    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / m.MASTER_NAME
    wb.save(target)
    lines = [f"# Apply report: {ch.get('area', '')}", "",
             f"- Change set: `{changes_path}`", f"- Master in: `{master}`", f"- Draft out: `{target}`",
             f"- Revision added: Rev {rev}", "",
             f"- Added ({len(added)}): {', '.join(added) or 'none'}",
             f"- Updated ({len(updated)}): {', '.join(updated) or 'none'}",
             f"- Tests removed ({len(gone)}): {', '.join(sorted(gone)) or 'none'}",
             f"- Already removed by an earlier apply ({len(set(already_gone))}): "
             f"{', '.join(sorted(set(already_gone))) or 'none'}", "",
             *[f"- {n}" for n in notes]]
    report = m.write_textfile(out / "apply-report.md", "\n".join(lines) + "\n")
    return target, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--apply", type=Path, metavar="CHANGES_JSON")
    g.add_argument("--relayout", action="store_true", help="bring --master to the current layout")
    ap.add_argument("--master", type=Path, help="master workbook to apply changes to")
    ap.add_argument("--out", type=Path, help="output folder (default: output/<run-id>/pending/testplan)")
    ap.add_argument("--no-revision", action="store_true",
                    help="do not add a Revision History row (the pending plan; approval adds the row)")
    ap.add_argument("--author", choices=sorted(AUTHORS), default="agent",
                    help="who made the change, for Revision History: agent (default), claude or user")
    ap.add_argument("--suggestions-log", type=Path,
                    help="requirements suggestions log to build the tab from (default: work/_requirements_suggestions_log.json)")
    a = ap.parse_args()
    global SUGGESTIONS_LOG_PATH
    SUGGESTIONS_LOG_PATH = a.suggestions_log
    out = a.out or (m.OUTPUT_ROOT / m.run_id(m.repo_basis()) / "pending" / "testplan")
    if not a.master:
        sys.exit("--apply and --relayout need --master <draft workbook>")
    if a.relayout:
        target, notes = relayout(a.master, out, a.author)
        print(f"Draft workbook: {target}\n" + "\n".join(notes))
        return
    target, report = apply_changes(a.apply, a.master, out, a.author, revision=not a.no_revision)
    print(f"Draft workbook: {target}\nReport: {report}")


if __name__ == "__main__":
    main()
