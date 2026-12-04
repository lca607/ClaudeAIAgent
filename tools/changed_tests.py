"""List the tests added or updated since the last approval.

Compares the pending Test Plan (output/<run-id>/pending/testplan/) with the approved one
(output/<run-id>/approved/testplan/, or --previous) and writes output/<run-id>/pending/changed-tests.md: every test
that was added or updated, with the fields that changed and whether the change shows in the Zephyr export.
Unchanged tests are not listed. With no approved workbook yet, every GLASS test counts as added.

Zephyr shows: Name, Objective, Precondition, Priority, Test Type, and each step's action, data and result.
Workbook only: Suite, Status, Requirement IDs, Code exercised, Risk IDs, Branch basis and Notes.

Usage:
  python tools/changed_tests.py output/<run-id>/pending/testplan/Glass_Test_Plan.xlsx [--previous <approved workbook>]
"""
import argparse
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ZEPHYR = {"name", "objective", "precondition", "priority", "test_type", "steps"}


def load(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if m.ALL_TESTS_TAB not in wb.sheetnames:
        wb.close()
        return {}
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    wb.close()
    return {t["id"]: t for t in tests if t.get("id")}


def previous_default(master):
    """The approved workbook of the same run folder, if there is one."""
    f = master.resolve().parents[2] / "approved" / "testplan" / m.MASTER_NAME
    return f if f.is_file() else None


def diff_fields(old, new):
    out = []
    for k in new:
        if k in ("steps", "branch_basis"):
            continue
        if old.get(k) != new.get(k):
            out.append(k)
    if old.get("steps") != new.get("steps"):
        out.append("steps")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("master", type=Path)
    ap.add_argument("--previous", type=Path)
    a = ap.parse_args()
    new = load(a.master)
    prev_path = a.previous or previous_default(a.master)
    old = load(prev_path) if prev_path else {}
    rows = []
    for tid, t in sorted(new.items()):
        if tid not in old:
            rows.append((tid, t, "Added", "", "yes"))
            continue
        changed = diff_fields(old[tid], t)
        if changed:
            shown = "yes" if any(c in ZEPHYR for c in changed) else "no"
            rows.append((tid, t, "Updated", ", ".join(changed), shown))
    run = a.master.resolve().parents[1]      # the pending folder
    branch_dir = a.master.resolve().parents[2].name
    lines = ["# Changed tests", "", f"Run folder: {branch_dir} (the date is when the branch's changes started)", "",
             f"Compared with: {prev_path if prev_path else 'nothing (every test counts as added)'}", "",
             f"{sum(r[2] == 'Added' for r in rows)} added, {sum(r[2] == 'Updated' for r in rows)} updated. "
             "'In Zephyr' says whether the change reaches the Zephyr export.", "",
             "| Test | Name | Suite | Status | Change | Fields changed | In Zephyr |", "|---|---|---|---|---|---|---|"]
    for tid, t, kind, fields, shown in rows:
        lines.append(f"| {tid} | {t['name']} | {t['suite']} | {t['status']} | {kind} | {fields} | {shown} |")
    out = m.write_textfile(run / "changed-tests.md", "\n".join(lines) + "\n")
    print(f"{out}: {len(rows)} test(s) added or updated")


if __name__ == "__main__":
    main()
