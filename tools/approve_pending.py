"""Approve pending changes: merge them into the approved Test Plan.

Each branch has one run folder, output/<run-id>/:
  approved/testplan/  the approved Test Plan; changes only through this tool
  approved/zephyr/    the Zephyr exports of the approved tests (exports/ holds the tests to import)
  pending/testplan/   the working Test Plan: the approved tests plus every change made since
  pending/changed-tests.md  the tests added or updated since the last approval
Approving tests sets their status to Ready for export (Glass Chat tests, which stay Deferred, and Deferred and
Provisional tests keep their status), merges them into the approved Test Plan with one Revision History row per
suite that names the test IDs, rebuilds the approved Zephyr exports, and rebuilds pending/ and changed-tests.md.
The change sets' `retire` entries for the approved suites (or named with --tests) are applied to the approved plan
too; the Master List keeps each retired test with a note.
The first approval must be --all (there is no approved plan to merge into yet).

Usage:
  python tools/approve_pending.py --all [--run output/<run-id>] [--dry-run]
  python tools/approve_pending.py --suite "Home page" [--suite "Settings"] ...
  python tools/approve_pending.py --tests GLASS-ST-001 GLASS-ST-002 ...
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_test_plan as b  # noqa: E402
import changed_tests as ct  # noqa: E402
import master_list  # noqa: E402
import testplan_model as m  # noqa: E402

TOOLS = Path(__file__).resolve().parent


def run_tool(script, *args):
    r = subprocess.run([sys.executable, str(TOOLS / script), *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{script} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


def retire_reason(change_sets, test_id):
    """Why a test left the plan, from the change sets: its retire reason, or the test that replaced it."""
    for data in change_sets.values():
        for r in data.get("retire", []):
            if r.get("ref") == test_id:
                return r.get("reason", "")
        for t in data["tests"]:
            if test_id in t.get("replaces", []):
                return f"replaced by {t['id']}"
    return ""


AREA_SUITE = {code: suite for suite, code in m.AREA_CODE.items()}


def retire_refs(data, args):
    """The change set's retire entries to apply with this approval: all of them for --all, those of a chosen suite
    (the area code in the GLASS id says which), or those named with --tests."""
    out = []
    for r in data.get("retire", []):
        ref = r["ref"]
        area = ref.split("-")[1] if ref.count("-") == 2 else ""
        if args.all or AREA_SUITE.get(area) in (args.suite or []) or ref in (args.tests or []):
            out.append(r)
    return out


def select(change_sets, args):
    """The ids chosen for approval, per change-set file."""
    chosen = {}
    for path, data in change_sets.items():
        ids = []
        for t in data["tests"]:
            if args.all or t["suite"] in (args.suite or []) or t["id"] in (args.tests or []):
                ids.append(t["id"])
        chosen[path] = ids
    return chosen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--suite", action="append", choices=m.SUITE_NAMES)
    g.add_argument("--tests", nargs="+")
    ap.add_argument("--run", type=Path, help="run folder (default: the branch's folder)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--mark-exported", action="store_true",
                    help="the selected Ready for export tests are now in Zephyr (you confirmed the import): "
                         "their status becomes Exported")
    a = ap.parse_args()
    run = m.safe_out(a.run) if a.run else m.safe_out(m.OUTPUT_ROOT / m.run_id(m.repo_basis()))
    pending_dir, approved_dir = run / "pending" / "testplan", run / "approved" / "testplan"
    pending, approved = pending_dir / m.MASTER_NAME, approved_dir / m.MASTER_NAME
    if not pending.is_file():
        sys.exit(f"No pending Test Plan at {pending}")
    if not approved.is_file() and not a.all:
        sys.exit("There is no approved Test Plan yet: the first approval must be --all.")

    sd = m.suites_dir(m.WORK_ROOT)
    change_sets = {p: m.read_json(p) for p in sorted(sd.glob("*/changes.json"))}
    chosen = select(change_sets, a)
    flips = 0
    for path, data in change_sets.items():
        for t in data["tests"]:
            if t["id"] in chosen[path] and t.get("status") == m.PENDING:
                t["status"] = m.DEFERRED if t["suite"] in m.DEFERRED_SUITES else m.READY
                flips += 1
            if a.mark_exported and t["id"] in chosen[path] and t.get("status") == m.READY:
                t["status"] = m.EXPORTED
                flips += 1
    n_sel = sum(len(v) for v in chosen.values())
    print(f"{n_sel} test(s) selected; {flips} test(s) change status "
          f"({'Ready for export to Exported' if a.mark_exported else 'Pending approval to Ready for export or Deferred'}).")
    if a.dry_run:
        return
    for path, data in change_sets.items():          # statuses go back into the change sets
        m.write_json(path, data)
        asg = path.with_name("changes.assigned.json")
        if asg.is_file():
            m.write_json(asg, data)

    # 1. pending: every change set applied again, so the statuses are current
    for path in change_sets:
        run_tool("build_test_plan.py", "--apply", path, "--master", pending, "--out", pending_dir, "--no-revision")
    run_tool("findings.py", "apply", m.WORK_ROOT / "findings.json", "--master", pending)

    # 2. approved: the first approval is the pending plan; later ones merge only the chosen tests
    before = ct.load(approved) if approved.is_file() else {}
    ledger_before = master_list.snapshot(openpyxl.load_workbook(approved)) if approved.is_file() else {}
    approved_dir.mkdir(parents=True, exist_ok=True)
    if not approved.is_file():
        shutil.copy2(pending, approved)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            for path, data in change_sets.items():
                ids = set(chosen[path])
                retire = [r for r in retire_refs(data, a) if r["ref"] in before]   # only tests still in the approved plan
                if not ids and not retire:
                    continue
                part = dict(data, tests=[t for t in data["tests"] if t["id"] in ids], retire=retire)
                tmp_file = Path(tmp) / f"{path.parent.name}.json"
                tmp_file.write_text(json.dumps(part), encoding="utf-8")
                b.apply_changes(tmp_file, approved, approved_dir, "agent", revision=False)
    after = ct.load(approved)
    # one Revision History row per suite, naming the test IDs
    wb = openpyxl.load_workbook(approved)
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    basis = m.repo_basis()
    # the Master List: a note for each changed or retired test; no row is ever removed
    changed = {i: [f for f in ct.diff_fields(before[i], t) if f != "status"]
               for i, t in after.items() if i in before}
    changed = {i: f for i, f in changed.items() if f}
    retired = {i: retire_reason(change_sets, i) for i in before if i not in after}
    master_list.record(wb, tests, changed, retired, datetime.date.today().isoformat())
    master_list.verify(ledger_before, master_list.snapshot(wb))
    for suite in m.SUITE_NAMES:
        added = [i for i, t in after.items() if t["suite"] == suite and i not in before]
        updated = [i for i, t in after.items() if t["suite"] == suite and i in before and ct.diff_fields(before[i], t)]
        removed = [i for i, t in before.items() if t["suite"] == suite and i not in after]
        if added or updated or removed:
            label = "Exported to Zephyr: " if a.mark_exported else "Approved: "
            b.add_revision(wb, tests, basis, label + b.change_line(suite, added, updated, removed), "agent")
    wb.save(approved)
    run_tool("findings.py", "apply", m.WORK_ROOT / "findings.json", "--master", approved)
    run_tool("master_list.py", "sync", "--run", run)      # pending starts from the approved Master List

    # 3. exports of the approved tests, and the changes still pending
    print(run_tool("export_zephyr_csv.py", "--master", approved).strip().splitlines()[-1])
    print(run_tool("changed_tests.py", pending).strip())
    print(f"Approved plan: {approved}")


if __name__ == "__main__":
    main()
