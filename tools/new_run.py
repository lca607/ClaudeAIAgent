"""Start the run folder of the checked-out Glass branch.

Each branch has one run folder, output/<date the branch's changes started>_<branch>/. Starting a run on a branch
that already has a folder keeps that folder (and its date); a new branch gets a new folder dated today.

  approved/testplan/  the approved Test Plan (changes only through tools/approve_pending.py)
  approved/zephyr/    Zephyr exports of the approved tests
  pending/testplan/   the working Test Plan: approved tests plus every change made since
  pending/changed-tests.md   tests added or updated since the last approval

The working state (suites, findings, ID registry, baseline, approvals) lives in work/ and is not dated.
For a new branch folder this tool copies the latest workbooks from the newest other run folder, so the next change
applies to the latest plan, and prints the command to delete the older folder. An older run folder in the earlier
layout (testplan/ and zephyr/ directly in the folder) is converted: its workbook becomes pending/testplan/. It
never deletes anything.

Usage:
  python tools/new_run.py [--from output/<older run folder>] [--dry-run]
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

RUN_DIR = re.compile(r"^\d{4}-\d{2}-\d{2}_.+$")
MASTER = m.MASTER_NAME


def workbooks(folder):
    """[(relative destination, source)] of the Test Plan workbooks in a run folder, in either layout."""
    found = []
    for rel in ("approved/testplan", "pending/testplan"):
        f = folder / rel / MASTER
        if f.is_file():
            found.append((Path(rel) / MASTER, f))
    legacy = folder / "testplan" / MASTER
    if legacy.is_file() and not any(r.parts[0] == "pending" for r, _ in found):
        found.append((Path("pending/testplan") / MASTER, legacy))
    return found


def newest_other(today):
    runs = [p for p in m.OUTPUT_ROOT.iterdir() if p.is_dir() and RUN_DIR.match(p.name) and p.name != today
            and workbooks(p)]
    return max(runs, key=lambda p: max(f.stat().st_mtime for _, f in workbooks(p)), default=None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="old", type=Path, help="older run folder (default: the newest other one)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be copied, copy nothing")
    a = ap.parse_args()
    basis = m.repo_basis()
    today = m.run_id(basis)
    new = m.safe_out(m.OUTPUT_ROOT / today)
    print(f"Branch:             {basis['branch']}")
    print(f"Run folder:         {new}" + ("" if new.exists() else "  (new)"))
    print(f"Working state:      {m.WORK_ROOT}")
    old = a.old.resolve() if a.old else newest_other(today)
    if old is not None and old != new:
        copies = [(rel, src) for rel, src in workbooks(old) if not (new / rel).exists()]
        for rel, src in copies:
            print(f"{'would copy' if a.dry_run else 'copy'}  {rel}  (from {old.name})")
            if not a.dry_run:
                m.safe_out(new / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, new / rel)
        if not copies:
            print(f"Nothing to carry forward from {old.name}.")
        print("Delete the older run folder yourself once this one is complete:")
        print(f'  Remove-Item -Recurse "{old}"')
    elif old is None:
        print("No other run folder: nothing to carry forward.")
    # a run folder still in the earlier layout (testplan/ directly inside it) is converted in place
    legacy = new / "testplan" / MASTER
    if legacy.is_file() and not (new / "pending" / "testplan" / MASTER).exists():
        print(f"{'would convert' if a.dry_run else 'convert'}  testplan/{MASTER}  ->  pending/testplan/{MASTER}")
        if not a.dry_run:
            m.safe_out(new / "pending" / "testplan").mkdir(parents=True, exist_ok=True)
            shutil.copy2(legacy, new / "pending" / "testplan" / MASTER)
        print(f"Then delete the old testplan and zephyr folders: Remove-Item -Recurse \"{new / 'testplan'}\",\"{new / 'zephyr'}\"")
    if not a.dry_run:
        new.mkdir(parents=True, exist_ok=True)
        m.WORK_ROOT.mkdir(parents=True, exist_ok=True)
    print("Next: python tools/extract_workbook.py   (baseline for this run, written to work/baseline)")


if __name__ == "__main__":
    main()
