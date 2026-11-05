"""Export Zephyr CSVs from the master Test Plan workbook (All Tests tab).

Writes DRAFTS under ClaudeAIAgent/output/<run-id>/zephyr/ :
  sections/TestSuite_<Suite>.csv   full list of exportable tests per section
                                   (status Legacy, Ready for export, Exported)
  import/TestSuite_<Suite>.csv     only tests to import next (status Ready for export,
                                   Key blank); written only for sections that have any
  archive-list.csv                 old Zephyr keys to archive after the import
  export-report.md                 per-section comparison with the current TestPlan/csv/,
                                   and the rewrite progress (old-style tests left per suite)

Format matches the existing exports: 18 columns, UTF-8 with BOM, LF line endings,
one row per step, test-level fields on the first row only.

Usage:
  python tools/export_zephyr_csv.py --master output/<run>/testplan/Glass_Test_Plan.xlsx
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ZEPHYR_COLUMNS = ["Key", "Name", "Status", "Precondition", "Objective", "Folder", "Priority",
                  "Component", "Labels", "Owner", "Estimated Time", "Coverage (Issues)",
                  "Coverage (Pages)", "Test Script (Step-by-Step) - Step",
                  "Test Script (Step-by-Step) - Test Data",
                  "Test Script (Step-by-Step) - Expected Result",
                  "Test Script (Plain Text)", "Test Script (BDD)"]
STEP, DATA, EXP = ZEPHYR_COLUMNS[13], ZEPHYR_COLUMNS[14], ZEPHYR_COLUMNS[15]


SP_RE = re.compile(r"\bSP-\d+\b")


def read_setup_profiles(wb):
    """{profile id: setup text} from the master's Setup tab (setup profiles only)."""
    if m.SETUP_TAB not in wb.sheetnames:
        return {}
    out = {}
    for r in wb[m.SETUP_TAB].iter_rows(min_row=2, values_only=True):
        if r and r[0] and m.text(r[1]) == "Setup profile":
            out[m.text(r[0])] = m.text(r[2])
    return out


def expand_precondition(pre, profiles):
    """Zephyr has no Setup tab: write each referenced SP- profile out in full.
    'SP-01' -> 'SP-01: <setup text>'. Unknown profile ids are left as they are."""
    if not pre or not SP_RE.search(pre):
        return pre
    ids = SP_RE.findall(pre)
    rest = SP_RE.sub("", pre).strip(" ;,+\n")
    parts = [f"{p}: {profiles[p]}" if profiles.get(p) else p for p in dict.fromkeys(ids)]
    if rest:
        parts.append(rest)
    return "\n\n".join(parts)


def zephyr_rows(t, blank_key=False, profiles=None):
    rows = []
    for i, s in enumerate(t["steps"]):
        r = dict.fromkeys(ZEPHYR_COLUMNS, "")
        if i == 0:
            r.update({"Key": "" if blank_key else t["key"], "Name": t["name"], "Status": "Draft",
                      "Precondition": expand_precondition(t["precondition"], profiles or {}),
                      "Objective": t["objective"],
                      "Folder": m.FOLDER[t["suite"]], "Priority": t["priority"],
                      "Labels": t["test_type"]})
        r.update({STEP: s["action"], DATA: s["data"], EXP: s["expected"]})
        rows.append([r[c] for c in ZEPHYR_COLUMNS])
    return rows


def write_csv(path, tests, blank_key=False, profiles=None):
    p = m.safe_out(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(ZEPHYR_COLUMNS)
        for t in tests:
            w.writerows(zephyr_rows(t, blank_key, profiles))
    return p


def read_zephyr_csv(path):
    """Parse a Zephyr CSV into {Name: test fields + steps}."""
    tests, cur = {}, None
    if not Path(path).is_file():
        return tests
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if m.text(r["Name"]):
                cur = {c: m.text(r[c]) for c in ZEPHYR_COLUMNS[:13]}
                cur["steps"] = []
                tests[cur["Name"]] = cur
            if cur is not None:
                cur["steps"].append((m.text(r[STEP]), m.text(r[DATA]), m.text(r[EXP])))
    return tests


def compare(current, draft):
    added = [n for n in draft if n not in current]
    removed = [n for n in current if n not in draft]
    changed = []
    for n in draft:
        if n in current:
            diffs = [c for c in ZEPHYR_COLUMNS[:13] if current[n][c] != draft[n][c]]
            if current[n]["steps"] != draft[n]["steps"]:
                diffs.append("steps")
            if diffs:
                changed.append((n, diffs))
    return added, removed, changed


def progress_lines(tests):
    """Rewrite progress: every old test (Legacy Ref) must be rewritten in the new style."""
    out = ["## Rewrite progress (every old-style test must be rewritten)", "",
           "| Suite | Old tests | Rewritten or retired | Left to rewrite | of which Deferred | New-style tests (GLS) |",
           "|---|---|---|---|---|---|"]
    tot = [0] * 5
    for suite in m.SUITE_NAMES:
        st = [t for t in tests if t["suite"] == suite]
        old = [t for t in st if t.get("legacy_ref")]
        left = [t for t in old if m.not_rewritten(t)]
        vals = [len(old), len(old) - len(left), len(left),
                sum(1 for t in left if t["status"] == m.DEFERRED),
                sum(1 for t in st if t.get("id") and t["status"] != m.RETIRED)]
        tot = [a + b for a, b in zip(tot, vals)]
        out.append(f"| {suite} | " + " | ".join(map(str, vals)) + " |")
    out.append("| **Total** | " + " | ".join(map(str, tot)) + " |")
    out += ["", f"Old-style tests left to rewrite: {tot[2]}"
            + (" - rewrite complete." if tot[2] == 0 else "."), ""]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--master", type=Path, required=True)
    ap.add_argument("--current-csv", type=Path, default=m.DOCS_TESTPLAN / "csv",
                    help="current Zephyr CSV folder to compare with (default: glass/docs TestPlan/csv)")
    ap.add_argument("--out", type=Path, help="output folder (default: <master folder>/../zephyr)")
    a = ap.parse_args()

    wb = openpyxl.load_workbook(a.master, read_only=True, data_only=True)
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    profiles = read_setup_profiles(wb)
    wb.close()
    out = m.safe_out(a.out or a.master.parent.parent / "zephyr")
    bad = [m.test_ref(t) for t in tests if t["suite"] not in m.SUITE_NAMES]
    if bad:
        sys.exit(f"Tests with an unknown suite: {bad[:10]}")

    lines = ["# Zephyr export report", "", f"- Master: `{a.master}`",
             f"- Compared with: `{a.current_csv}`", f"- Output: `{out}`", "",
             "| Section | In section CSV | To import | Added vs current | Removed vs current | Changed vs current |",
             "|---|---|---|---|---|---|"]
    detail, problems = [], []
    for suite in m.EXPORT_SUITES:
        st = [t for t in tests if t["suite"] == suite]
        sec = [t for t in st if t["status"] in m.IN_SECTION_CSV]
        imp = [t for t in st if t["status"] in m.IN_IMPORT_CSV]
        names = [t["name"] for t in sec]
        if len(names) != len(set(names)):
            problems.append(f"{suite}: duplicate test Names in the section export")
        f = write_csv(out / "sections" / m.CSV_FILE[suite], sec, profiles=profiles)
        if imp:
            write_csv(out / "import" / m.CSV_FILE[suite], imp, blank_key=True, profiles=profiles)
        added, removed, changed = compare(read_zephyr_csv(a.current_csv / m.CSV_FILE[suite]),
                                          read_zephyr_csv(f))
        lines.append(f"| {suite} | {len(sec)} | {len(imp)} | {len(added)} | {len(removed)} | {len(changed)} |")
        if added or removed or changed:
            detail.append(f"## {suite}")
            detail += [f"- ADDED: {n}" for n in added]
            detail += [f"- REMOVED: {n}" for n in removed]
            detail += [f"- CHANGED: {n} ({', '.join(d)})" for n, d in changed]
            detail.append("")
    archive = [t for t in tests if t["status"] == m.RETIRED and t["key"]]
    p = m.safe_out(out / "archive-list.csv")
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["Zephyr Key", "Old title", "Suite", "Replaced by", "Reason / notes"])
        for t in archive:
            w.writerow([t["key"], t["name"], t["suite"], " ".join(t["replaced_by"]), t["notes"]])
    lines += ["", f"Old Zephyr keys to archive after import: {len(archive)} (archive-list.csv)", ""]
    lines += [f"- PROBLEM: {x}" for x in problems] + detail
    lines += ["Not exported: Pending approval, Provisional, Retired and Deferred tests, and the "
              "Glass Chat suite (deferred).", ""]
    progress = progress_lines(tests)
    lines += progress
    m.write_textfile(out / "export-report.md", "\n".join(lines) + "\n")
    print("\n".join(lines[:6 + len(m.EXPORT_SUITES) + 3]))
    print("\n".join(progress))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
