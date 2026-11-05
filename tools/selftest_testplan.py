"""End-to-end self-test of the Test Plan tools, on a SAMPLE change set.

Runs: standard check (good and bad samples) -> id assignment -> apply to a master
draft -> mapping/archive list -> Zephyr export, and asserts the results. Everything
is written to ClaudeAIAgent/output/selftest/. The sample tests are not real tests.

Usage:
  python tools/selftest_testplan.py --master output/<run>/testplan/Glass_Test_Plan.xlsx
Exit code 0 = all assertions passed.
"""
import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402
import check_tests  # noqa: E402
import test_ids  # noqa: E402

TOOLS = Path(__file__).resolve().parent
SAMPLE_NOTE = "SELFTEST SAMPLE - not a real test"


def good_test(title, replaces, new=False):
    return {"id": None, "suite": "Context Viewer", "title": title,
            "objective": ["First sample check.", "Second sample check."],
            "test_type": "Positive", "priority": "High", "precondition": "SP-99",
            "steps": [{"action": "In Context Viewer, click 'Sample A'.", "data": "",
                       "expected": "Check 1: the sample panel opens."},
                      {"action": "Click 'Sample B'.", "data": "Name: Sample B",
                       "expected": "Check 2: the panel title reads 'Sample B'."}],
            "cleanup": [], "requirement_ids": ["Context Viewer|1"],
            "code_exercised": ["sample/file.tsx:Sample"], "risk_ids": ["R1"],
            "replaces": replaces, "new": new, "status": "Pending approval",
            "browser_check": "no", "notes": SAMPLE_NOTE}


def bad_test():
    return {"id": None, "suite": "Context Viewer", "title": "no colon title",
            "objective": ["Only check."], "test_type": "Happy", "priority": "Urgent",
            "precondition": "",
            "steps": [{"action": "Navigate to: Context Viewer", "data": "",
                       "expected": "The page works as expected."}],
            "replaces": [], "notes": SAMPLE_NOTE}


def run(cmd):
    r = subprocess.run([sys.executable, "-I", *cmd], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout + r.stderr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--master", type=Path, required=True)
    a = ap.parse_args()
    work = m.safe_out(m.OUTPUT_ROOT / "selftest")
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    failures = []

    def expect(cond, msg):
        print(("PASS  " if cond else "FAIL  ") + msg)
        if not cond:
            failures.append(msg)

    # 1. standard checker: the bad sample must fail with the expected errors, the good must pass
    bad = {"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [bad_test()]}
    errs, res = check_tests.check_changeset(bad)
    msgs = " | ".join(e for _, E, _ in res for e in E)
    for needle in ("title must be", "test_type", "priority", "Navigate to", "banned phrase 'works'",
                   "banned phrase 'as expected'", "Check 1 has no expected result"):
        expect(needle in msgs, f"checker flags bad sample: {needle}")
    ch = {"schema": m.CHANGESET_SCHEMA, "area": "Context Viewer (selftest)",
          "branch_basis": "selftest",
          "setup_profiles": [{"id": "SP-99", "setup": "Selftest profile", "notes": SAMPLE_NOTE}],
          "tests": [good_test("Sample item: rewritten from two old tests", ["L-CV-001", "L-CV-003"]),
                    good_test("Sample item: new coverage", [], new=True)],
          "retire": [{"ref": "L-CV-002", "reason": "selftest drop", "replaced_by": []}]}
    errs, res = check_tests.check_changeset(ch)
    n_err = len(errs) + sum(len(E) for _, E, _ in res)
    expect(n_err == 0, f"checker passes good sample (errors: {n_err})")

    # 2. id assignment, with an empty registry
    cpath = m.write_json(work / "changes.json", ch)
    c2, reg, ids = test_ids.assign(cpath, registry_path=work / "no-registry.json")
    expect(ids == ["GLS-CV-001", "GLS-CV-002"], f"ids assigned in order: {ids}")
    _, _, ids_again = test_ids.assign(c2, registry_path=reg)
    expect(ids_again == [], "re-running assign issues no new ids")

    # 3. apply to a copy of the master
    code, out = run([str(TOOLS / "build_test_plan.py"), "--apply", str(c2), "--master", str(a.master),
                     "--out", str(work / "testplan")])
    expect(code == 0, "apply runs" + ("" if code == 0 else f": {out[-400:]}"))
    master2 = work / "testplan" / m.MASTER_NAME
    wb = openpyxl.load_workbook(master2, read_only=True, data_only=True)
    tests = {m.test_ref(t): t for t in m.read_all_tests(wb[m.ALL_TESTS_TAB])}
    setup = [r for r in wb[m.SETUP_TAB].iter_rows(values_only=True)]
    wb.close()
    expect(tests["GLS-CV-001"]["name"] == "[GLS-CV-001] Sample item: rewritten from two old tests",
           "Name has the ID prefix")
    expect(tests["GLS-CV-001"]["objective"].startswith("Checks:\n1. "), "Objective lists numbered checks")
    expect(tests["L-CV-001"]["status"] == m.RETIRED and tests["L-CV-001"]["replaced_by"] == ["GLS-CV-001"],
           "replaced legacy test is Retired with 'Replaced by'")
    expect(tests["L-CV-002"]["status"] == m.RETIRED and "selftest drop" in tests["L-CV-002"]["notes"],
           "dropped legacy test is Retired with its reason")
    expect(tests["L-CV-004"]["status"] == m.LEGACY, "untouched legacy test stays Legacy")
    expect(any(r[0] == "SP-99" for r in setup), "setup profile added to the Setup tab")

    # 4. mark the new tests Ready (as if approved), then export
    wbw = openpyxl.load_workbook(master2)
    ws = wbw[m.ALL_TESTS_TAB]
    alltests = m.read_all_tests(ws)
    for t in alltests:
        if t["id"] in ("GLS-CV-001", "GLS-CV-002"):
            t["status"] = m.READY
    m.write_all_tests(ws, alltests)
    wbw.save(master2)
    code, out = run([str(TOOLS / "export_zephyr_csv.py"), "--master", str(master2),
                     "--out", str(work / "zephyr")])
    expect(code == 0, "export runs" + ("" if code == 0 else f": {out[-400:]}"))
    imp = work / "zephyr" / "import" / "TestSuite_Context_Viewer.csv"
    expect(imp.is_file(), "import CSV written for Context Viewer")
    if imp.is_file():
        with open(imp, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        firsts = [r for r in rows if r["Name"]]
        expect(len(firsts) == 2 and all(r["Key"] == "" for r in firsts), "import CSV: 2 tests, Key blank")
        expect(firsts[0]["Objective"].startswith("Checks:"), "import CSV carries the Objective")
        expect(firsts[0]["Precondition"] == "SP-99: Selftest profile",
               "import CSV writes the setup profile out in full in Precondition")
    sec = work / "zephyr" / "sections" / "TestSuite_Context_Viewer.csv"
    with open(sec, encoding="utf-8-sig", newline="") as fh:
        names = [r["Name"] for r in csv.DictReader(fh) if r["Name"]]
    expect(len(names) == 32 - 3 + 2, f"section CSV: 32 old - 3 retired + 2 new = {len(names)}")
    with open(work / "zephyr" / "archive-list.csv", encoding="utf-8-sig", newline="") as fh:
        arch = list(csv.DictReader(fh))
    keyed = sum(1 for k in ("L-CV-001", "L-CV-002", "L-CV-003") if tests[k]["key"])
    expect(len(arch) == keyed, f"archive list holds the {keyed} retired test(s) that have a Zephyr Key")

    # 5. deferred tests: on All Tests, never exported, counted in the rewrite progress
    deferred = [t for t in tests.values() if t["status"] == m.DEFERRED]
    expect(len(deferred) > 0 and all(m.not_rewritten(t) for t in deferred),
           f"deferred tests are on All Tests and count as not rewritten ({len(deferred)})")
    expect(not (work / "zephyr" / "sections" / "TestSuite_Glass_Chat.csv").exists()
           and not (work / "zephyr" / "import" / "TestSuite_Glass_Chat.csv").exists(),
           "no Glass Chat CSV is written")
    exported_names = set()
    for f in (work / "zephyr" / "sections").glob("*.csv"):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            exported_names |= {r["Name"] for r in csv.DictReader(fh) if r["Name"]}
    expect(not any(t["name"] in exported_names for t in deferred), "no Deferred test is in a section CSV")
    report = (work / "zephyr" / "export-report.md").read_text(encoding="utf-8")
    cv_old = sum(1 for t in tests.values() if t["suite"] == "Context Viewer" and t.get("legacy_ref"))
    expect(f"| Context Viewer | {cv_old} | 3 | {cv_old - 3} |" in report,
           "export report shows Context Viewer rewrite progress (3 rewritten or retired)")

    # 6. a rewrite of a Deferred test cannot be made Ready for export
    d_old = next(t for t in deferred if t["suite"] == "Context Viewer")
    bad_d = {"schema": m.CHANGESET_SCHEMA, "area": "selftest deferred", "branch_basis": "selftest",
             "tests": [dict(good_test("Sample item: rewrite of a deferred test", [d_old["legacy_ref"]]),
                            id="GLS-CV-099", status=m.READY)]}
    code, out = run([str(TOOLS / "build_test_plan.py"), "--apply", str(m.write_json(work / "bad-deferred.json", bad_d)),
                     "--master", str(master2), "--out", str(work / "testplan-bad")])
    expect(code != 0 and "must be 'Deferred'" in out, "apply refuses 'Ready for export' for a rewrite of a Deferred test")
    gc = {"schema": m.CHANGESET_SCHEMA, "area": "selftest gc",
          "tests": [dict(good_test("Sample item: glass chat", [], new=True), suite="Glass Chat", status=m.READY)]}
    _, res = check_tests.check_changeset(gc)
    expect(any("is deferred" in e for _, E, _ in res for e in E), "checker refuses 'Ready for export' in the Glass Chat suite")

    print(f"\n{'ALL PASSED' if not failures else f'{len(failures)} FAILED'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
