"""The Master List tab: every GLASS test ID ever issued, one row per ID. A row is never removed.

Columns A to D (Test ID, Name, Test type, Priority) are written by the tools. Columns E and F belong to other
users: the tools never write, clear, move or delete them, and whatever data is there stays exactly as it is
(copying the list into pending/ carries it over unchanged). Column G holds a note when a test is changed or
retired. A new test gets a row and no note. A value in A to F never changes without a note in G.

Usage:
  python tools/master_list.py sync [--run output/<run-id>]
      Copies the approved plan's Master List into the pending plan, then adds the pending-only new tests.
"""
import argparse
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

TAB = "Master List"
HEADER = ["Test ID", "Name", "Test type", "Priority"]
WIDTHS = {"A": 14, "B": 88.3, "C": 14.3, "D": 7.6}
NOTE_COL = 7                       # column G
LAST_USER_COL = 6                  # columns A to F are never changed without a note in G
OLD_LIST_HEADING = "All tests"     # the list the Summary tab carried before this tab existed


def _values(t):
    return [t["id"], t["name"], t.get("test_type", ""), t.get("priority", "")]


def _find_rows(ws):
    return {m.text(ws.cell(r, 1).value): r for r in range(2, ws.max_row + 1) if m.text(ws.cell(r, 1).value)}


def _drop_summary_list(wb):
    """Delete a leftover 'All tests' block from the Summary (it is the last block on the sheet)."""
    ws = wb["Summary"]
    start = next((r for r in range(1, ws.max_row + 1) if m.text(ws.cell(r, 1).value) == OLD_LIST_HEADING), None)
    if start:
        ws.delete_rows(start, ws.max_row - start + 1)
        return [f"Summary: the test list moved to the '{TAB}' tab."]
    return []


def ensure(wb, tests):
    """Create the tab if it is missing and add a row for every test ID that has none. Never changes or removes a row."""
    notes = _drop_summary_list(wb)
    if TAB not in wb.sheetnames:
        ws = wb.create_sheet(TAB, wb.sheetnames.index("Summary") + 1)
        for j, h in enumerate(HEADER, 1):
            ws.cell(1, j).value = h
        m.style_header_row(ws, 1)
        for letter, width in WIDTHS.items():
            ws.column_dimensions[letter].width = width
    ws = wb[TAB]
    rows = _find_rows(ws)
    added = 0
    for t in tests:
        if t.get("id") and t["id"] not in rows:
            r = ws.max_row + 1
            for j, v in enumerate(_values(t), 1):
                ws.cell(r, j).value = v
            rows[t["id"]] = r
            added += 1
    if added:
        notes.append(f"{TAB}: {added} test(s) added.")
    return notes


def record(wb, tests, changed, retired, stamp):
    """Write the notes for approved changes. changed: {id: [fields]}; retired: {id: reason or ''}.
    A changed test also has its Name, Test type and Priority refreshed. Notes are added to, never replaced."""
    ensure(wb, tests)
    ws = wb[TAB]
    rows = _find_rows(ws)
    by_id = {t["id"]: t for t in tests if t.get("id")}
    for tid, fields in changed.items():
        r = rows[tid]
        for j, v in enumerate(_values(by_id[tid]), 1):
            if m.text(ws.cell(r, j).value) != m.text(v):
                ws.cell(r, j).value = v
        _add_note(ws, r, f"Changed {stamp}: {', '.join(fields)}")
    for tid, reason in retired.items():
        if tid not in rows:
            continue
        _add_note(ws, rows[tid], f"Retired {stamp}" + (f": {reason}" if reason else ""))


def _add_note(ws, r, text):
    cell = ws.cell(r, NOTE_COL)
    old = m.text(cell.value)
    cell.value = f"{old}\n{text}" if old else text


def snapshot(wb):
    """{test id: (A..G values)} of the Master List, or {} when the tab does not exist."""
    if TAB not in wb.sheetnames:
        return {}
    ws = wb[TAB]
    return {tid: tuple(m.text(ws.cell(r, c).value) for c in range(1, NOTE_COL + 1))
            for tid, r in _find_rows(ws).items()}


def verify(before, after):
    """Stop when a row was removed, or a value in A to F changed without a new note in G."""
    problems = [f"{tid}: row removed" for tid in before if tid not in after]
    for tid, old in before.items():
        new = after.get(tid)
        if not new:
            continue
        if old[4:LAST_USER_COL] != new[4:LAST_USER_COL]:
            problems.append(f"{tid}: column E or F changed")
        if old[:LAST_USER_COL] != new[:LAST_USER_COL] and old[NOTE_COL - 1] == new[NOTE_COL - 1]:
            problems.append(f"{tid}: columns A to D changed without a note in G")
        if not new[NOTE_COL - 1].startswith(old[NOTE_COL - 1]):
            problems.append(f"{tid}: an earlier note in G was changed")
    if problems:
        sys.exit("Master List not saved:\n  " + "\n  ".join(problems))


def copy_rows(src_wb, dst_wb):
    """Replace the destination's Master List with the source's rows (A to G and the column widths)."""
    if TAB in dst_wb.sheetnames:
        del dst_wb[TAB]
    ws = dst_wb.create_sheet(TAB, dst_wb.sheetnames.index("Summary") + 1)
    src = src_wb[TAB]
    for r in range(1, src.max_row + 1):
        for c in range(1, NOTE_COL + 1):
            v = src.cell(r, c).value
            if v is not None:
                ws.cell(r, c).value = v
    m.style_header_row(ws, 1)
    for letter, dim in src.column_dimensions.items():
        if dim.width:
            ws.column_dimensions[letter].width = dim.width


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["sync"])
    ap.add_argument("--run", type=Path)
    a = ap.parse_args()
    run = m.safe_out(a.run) if a.run else m.safe_out(m.OUTPUT_ROOT / m.run_id(m.repo_basis()))
    approved, pending = run / "approved" / "testplan" / m.MASTER_NAME, run / "pending" / "testplan" / m.MASTER_NAME
    awb, pwb = openpyxl.load_workbook(approved), openpyxl.load_workbook(pending)
    before = snapshot(pwb)
    copy_rows(awb, pwb)
    ensure(pwb, m.read_all_tests(pwb[m.ALL_TESTS_TAB]))
    pwb.save(pending)
    print(f"{pending}: Master List copied from the approved plan; {len(snapshot(pwb))} rows "
          f"(was {len(before)}).")


if __name__ == "__main__":
    main()
