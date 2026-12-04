"""End-to-end self-test of the Test Plan tools, on a SAMPLE change set.

Runs: standard check (good and bad samples) -> id assignment -> apply to a master
draft -> Zephyr export, and asserts the results. Everything
is written to ClaudeAIAgent/output/selftest/. The sample tests are not real tests.

Usage:
  python tools/selftest_testplan.py
  (by default it copies this branch's approved Test Plan into output/selftest/base first)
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
import master_list as ml  # noqa: E402

TOOLS = Path(__file__).resolve().parent
SAMPLE_NOTE = "SELFTEST SAMPLE - not a real test"


def good_test(title, replaces, new=False):
    return {"id": None, "suite": "Context Viewer", "title": title,
            "objective": ["First sample check.", "Second sample check."],
            "test_type": "Positive", "priority": "High", "precondition": "Setup-99",
            "steps": [{"action": "Refer to the setup test [GLASS-CV-001] 'Context Viewer setup: sample data (run once)' "
                                 "for the shared data. In Context Viewer, click 'Sample A'.", "data": "",
                       "expected": "Objective 1: The sample panel opens."},
                      {"action": "Click 'Sample B'.", "data": "Name: Sample B",
                       "expected": "Objective 2: The panel title reads 'Sample B'."}],
            "cleanup": [], "requirement_ids": ["Context Viewer|1"],
            "code_exercised": ["sample/file.tsx:Sample"], "risk_ids": ["R1"],
            "replaces": replaces, "new": new, "status": "Pending approval",
            "notes": SAMPLE_NOTE}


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
    ap.add_argument("--master", type=Path,
                    help="a Test Plan with approved Context Viewer tests (default: a copy of this branch's "
                         "approved Test Plan, in output/selftest/base)")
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

    if a.master is None:
        source = m.OUTPUT_ROOT / m.run_id(m.repo_basis()) / "approved" / "testplan" / m.MASTER_NAME
        expect(source.is_file(), f"the branch's approved Test Plan exists ({source})")
        if not source.is_file():
            sys.exit(1)
        (work / "base").mkdir(parents=True)
        a.master = work / "base" / m.MASTER_NAME
        shutil.copy2(source, a.master)
    wbb = openpyxl.load_workbook(a.master, read_only=True, data_only=True)
    base_tests = m.read_all_tests(wbb[m.ALL_TESTS_TAB])
    wbb.close()
    base = {t["id"]: t for t in base_tests}
    cv = [t for t in base_tests if t["suite"] == "Context Viewer" and t["status"] == m.EXPORTED
          and t["test_type"] != "Setup"]
    old1, old2, dropped, kept_id = (cv[i]["id"] for i in range(4))     # replaced twice, retired, left alone
    setup_name = next(t["name"] for t in base_tests if t["suite"] == "Context Viewer" and t["test_type"] == "Setup")

    # 1. standard checker: the bad sample must fail with the expected errors, the good must pass
    bad = {"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [bad_test()]}
    errs, res = check_tests.check_changeset(bad)
    msgs = " | ".join(e for _, E, _ in res for e in E)
    for needle in ("title must be", "test_type", "priority", "Navigate to", "banned phrase 'works'",
                   "banned phrase 'as expected'", "Objective 1 has no expected result"):
        expect(needle in msgs, f"checker flags bad sample: {needle}")
    ch = {"schema": m.CHANGESET_SCHEMA, "area": "Context Viewer (selftest)",
          "branch_basis": "selftest",
          "setup_profiles": [{"id": "Setup-99", "setup": "Selftest profile", "notes": SAMPLE_NOTE}],
          "tests": [good_test("Sample item: replaces two tests", [old1, old2]),
                    good_test("Sample item: a new test", [], new=True)],
          "retire": [{"ref": dropped, "reason": "selftest drop"}]}
    errs, res = check_tests.check_changeset(ch)
    n_err = len(errs) + sum(len(E) for _, E, _ in res)
    expect(n_err == 0, f"checker passes good sample (errors: {n_err})")
    good_warns = " | ".join(w for _, _, W in res for w in W)
    expect("may hide a defect" not in good_warns and "silent failure" not in good_warns,
           "defect-hiding rules raise no warning on the good sample")

    # 1b. masking set-ups, missing silent-failure clause, bulk-data deferral without API
    masked = good_test("Sample item: masked failure", [], new=True)
    masked["steps"][0]["action"] = "Click 'Sample A'. Do not scroll. Click the opposite command."
    masked["steps"][1]["expected"] = ("Objective 2: No message about the failure is shown. If the old value is shown, "
                                      "reload before recording a defect.")
    deferred = good_test("Sample item: bulk data", [], new=True)
    deferred["status"] = m.DEFERRED
    deferred["notes"] = SAMPLE_NOTE + " Deferred: bulk data (50 contexts)."
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest",
                                          "tests": [masked, deferred]})
    warns = " | ".join(w for _, _, W in res for w in W)
    for needle in ("'Do not scroll'", "'No message about the failure is shown'", "'before recording a defect'",
                   "no 'record a defect (silent failure)' clause", "no step's Test Data gives the API calls"):
        expect(needle in warns, f"checker flags masking sample: {needle}")

    # 1c. numbered expected results: one per line in the cell
    expect(m.split_numbered('1. Icon is gray. 2. "Status" displays. 3. Link displays.')
           == '1. Icon is gray.\n2. "Status" displays.\n3. Link displays.',
           "numbered expected results are put on separate lines")
    expect(m.split_numbered("1. The count reads 2. Only doors show.") == "1. The count reads 2. Only doors show.",
           "a count such as 'reads 2.' is not split")
    expect(m.split_numbered("1. A. 2. B. 4. C.") == "1. A.\n2. B.\n4. C.",
           "a skipped number in the source still splits")
    expect(m.format_expected("Objective 3: Row opens.\nIf not, record a defect.\nObjective 4: Commands show.")
           == "Objective 3: Row opens.\nIf not, record a defect.\nObjective 4: Commands show.",
           "each result keeps its 'Objective n:' label in the workbook and CSV")
    inline = good_test("Sample item: inline checks", [], new=True)
    inline["steps"][0]["expected"] = "Objective 1: The row opens. Objective 2: The commands show."
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [inline]})
    errs1 = " | ".join(e for _, E, _ in res for e in E)
    expect("must start its own line" in errs1, "checker refuses 'Objective n:' results run together on one line")
    dup = good_test("Sample item: two simulators", [], new=True)
    dup["steps"][0]["data"] = "Name: Sim One\nGateway: System Simulator\nPassword: admin"
    dup["steps"][1]["data"] = "Name: Sim Two\nGateway: System Simulator\nHostname: systemsimulator\nPassword: admin"
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [dup]})
    expect(any(w.startswith("ASK USER: ") and "same connection" in w for _, _, W in res for w in W),
           "checker asks the user about two sub-systems with the same connection")
    inl_if = good_test("Sample item: inline if", [], new=True)
    inl_if["steps"][0]["expected"] = "Objective 1: The row opens. If it does not, record a defect (silent failure)."
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [inl_if]})
    expect("'If ..., record ...' line must start its own line" in " | ".join(e for _, E, _ in res for e in E),
           "checker refuses an 'If ..., record ...' clause inside a result line")
    old = good_test("Sample item: old label", [], new=True)
    old["steps"][0]["expected"] = "Check 1: The row opens."
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [old]})
    expect("not 'Check n:'" in " | ".join(e for _, E, _ in res for e in E), "checker refuses the old 'Check n:' label")
    late = good_test("Sample item: late setup", [], new=True)
    late["steps"].append({"action": "Add a context.", "data": "", "expected": "Setup step: the context is listed."})
    long_ = good_test("Sample item: long result", [], new=True)
    long_["steps"][0]["action"] = "In Context Viewer, click 'Sample A'."
    long_["steps"][0]["expected"] = "Objective 1: " + "word " * 60 + "\nIf a, record a defect (stale data).\nIf b, record a defect."
    _, res = check_tests.check_changeset({"schema": m.CHANGESET_SCHEMA, "area": "selftest", "tests": [late, long_]})
    w2 = " | ".join(w for _, _, W in res for w in W)
    for needle in ("list the test's own setup steps first", "keep under", "more than one 'If", "undefined label"):
        expect(any(needle in w and w.startswith("ASK USER: ") for _, _, W in res for w in W),
               f"checker asks the user about: {needle}")

    # 2. id assignment, on a copy of the real registry so the new ids continue after the issued ones
    cpath = m.write_json(work / "changes.json", ch)
    shutil.copy2(m.WORK_ROOT / "_test_id_registry.json", work / "registry.json")
    c2, reg, ids = test_ids.assign(cpath, registry_path=work / "registry.json")
    expect(len(ids) == 2 and all(i.startswith("GLASS-CV-") and i not in base for i in ids),
           f"two new ids are issued after the ones already used: {ids}")
    new1, new2 = ids
    _, _, ids_again = test_ids.assign(c2, registry_path=reg)
    expect(ids_again == [], "re-running assign issues no new ids")
    _, _, ids_src = test_ids.assign(cpath, registry_path=reg)
    src_ids = [t["id"] for t in m.read_json(cpath)["tests"]]
    expect(ids_src == [] and src_ids == [new1, new2],
           f"ids are written back to changes.json and kept on a re-run: {src_ids}")

    # 3. apply to a copy of the master
    code, out = run([str(TOOLS / "build_test_plan.py"), "--apply", str(c2), "--master", str(a.master),
                     "--out", str(work / "testplan")])
    expect(code == 0, "apply runs" + ("" if code == 0 else f": {out[-400:]}"))
    master2 = work / "testplan" / m.MASTER_NAME
    wb = openpyxl.load_workbook(master2, read_only=True, data_only=True)
    tests = {m.test_ref(t): t for t in m.read_all_tests(wb[m.ALL_TESTS_TAB])}
    setup = [r for r in wb[m.SETUP_TAB].iter_rows(values_only=True)]
    wb.close()
    expect(tests[new1]["name"] == f"[{new1}] Sample item: replaces two tests", "Name has the ID prefix")
    expect(tests[new1]["objective"].startswith("Objectives:\n1. "), "Objective lists numbered objectives")
    expect(all(k not in tests for k in (old1, old2, dropped)),
           "replaced and retired tests are removed from the plan")
    expect(kept_id in tests and tests[kept_id]["status"] == base[kept_id]["status"],
           "a test the change set does not name is untouched")
    expect(not any(t["status"] == m.RETIRED for t in tests.values()), "no Retired rows remain")
    wbh = openpyxl.load_workbook(master2, read_only=True)
    header = [c.value for c in next(wbh[m.ALL_TESTS_TAB].iter_rows(min_row=1, max_row=1))]
    suite_col = header.index("Suite")
    data_rows = [r for r in wbh[m.ALL_TESTS_TAB].iter_rows(min_row=2, values_only=True) if any(r)]
    expect(all(r[suite_col] for r in data_rows),
           f"every All Tests row that has data shows its Suite, so a Suite filter keeps the step rows ({len(data_rows)} rows)")
    expect(header == m.ALL_TESTS_COLUMNS and not {"Replaces", "Replaced by", "Browser check"} & set(header),
           "All Tests has the current columns (no Replaces, Replaced by, Browser check)")
    expect({"Risk Analysis", "Defects", "Requirements Suggestions"} <= set(wbh.sheetnames)
           and "Code Coverage Review" not in wbh.sheetnames,
           "Risk Analysis, Defects and Requirements Suggestions tabs; no Code Coverage Review tab")
    summ = " ".join(m.text(r[0]) for r in wbh["Summary"].iter_rows(values_only=True) if r and r[0])
    expect(all(h not in summ for h in ("Changes this revision", "Parity notes carried forward",
                                       "Cases that require direct API interaction", "Risk analysis",
                                       "Requirements suggestions", "Code coverage review (",
                                       "Defects found by the coverage review")),
           "Summary has no revision notes, API-cases section or moved sections")
    rev = [[m.text(c) for c in r] for r in wbh["Revision History"].iter_rows(values_only=True) if r and r[0]]
    hdr = next(r for r in rev if r[0] == "Rev")
    expect(hdr[:5] == ["Rev", "Date", "Author", "Change", "Codebase basis"] and not any(hdr[5:]),
           "Revision History has Rev, Date, Author, Change, Codebase basis (no Active cases)")
    expect(rev[-1][2] == "AI agent (Claude)" and len(rev[-1][3]) <= 160,
           f"newest revision row names the author and is one short line: {rev[-1][2]} | {rev[-1][3][:60]}")
    ign = [[m.text(c) for c in r] for r in wbh["Ignored"].iter_rows(min_row=3, values_only=True) if r and r[0]]
    expect(all(r[0].lower().startswith("deferred") or "as designed" in " ".join(r[3:5]).lower() for r in ign),
           f"Ignored tab keeps only as-designed and deferred items ({len(ign)} rows)")
    sug_head = [m.text(c) for c in next(wbh["Requirements Suggestions"].iter_rows(max_row=1, values_only=True))]
    wb_cols = ["UI Area", "Area Section", "Item", "Secondary Item", "PreCondition", "Action",
               "Secondary Action", "Requirements"]
    expect(sug_head[3:11] == wb_cols,
           "Requirements Suggestions shows the eight Glass Application Directory columns, in workbook order")
    applied_col = sug_head.index("Applied to Glass Application Directory")
    sug = list(wbh["Requirements Suggestions"].iter_rows(min_row=2, values_only=True))
    expect(len(sug) > 0 and all(r[applied_col] for r in sug),
           f"each requirements suggestion shows when it was applied ({len(sug)} rows)")
    expect("Test IDs" in summ and "GLASS-<area>-<nnn>" in summ and "L-<area>-<nnn>" not in summ
           and all(code in summ for code in m.AREA_CODE.values()),
           "Summary explains the test ID format and every area code")
    n_def = sum(1 for t in tests.values() if t["status"] == m.DEFERRED)
    expect(f"Deferred: {n_def} tests" in summ, f"Summary Deferred line is recounted ({n_def})")
    wbh.close()
    expect(any(r[0] == "Setup-99" for r in setup), "setup profile added to the Setup tab")

    # 3b. Master List: every GLASS test has a row and no note; a changed or retired test gets a note and keeps its row;
    # nothing is removed; columns E and F are never written; a Summary test list is moved
    wbm = openpyxl.load_workbook(master2)
    glass_ids = sorted(tests)
    rows0 = ml.snapshot(wbm)
    expect("Master List" in wbm.sheetnames and set(glass_ids) <= set(rows0) and not rows0[new1][6] and not rows0[new2][6]
           and set(base) <= set(rows0),
           f"Master List has a row for each of the {len(rows0)} tests, and no note for the new tests")
    wbm["Master List"]["E2"], wbm["Master List"]["F2"] = "other user", "other user"
    rows1 = ml.snapshot(wbm)
    changed_id, gone_id = new1, new2
    kept = [t for t in m.read_all_tests(wbm[m.ALL_TESTS_TAB]) if t.get("id") != gone_id]
    next(t for t in kept if t.get("id") == changed_id)["priority"] = "Low"
    ml.record(wbm, kept, {changed_id: ["priority"]}, {gone_id: "selftest"}, "2000-01-01")
    rows2 = ml.snapshot(wbm)
    ml.verify(rows1, rows2)
    expect(rows2[changed_id][3] == "Low" and rows2[changed_id][6] == "Changed 2000-01-01: priority"
           and rows2[gone_id][6] == "Retired 2000-01-01: selftest" and len(rows2) == len(rows1)
           and all(v[6] == rows1[k][6] for k, v in rows2.items() if k not in (changed_id, gone_id))
           and all(v[4:6] == rows1[k][4:6] for k, v in rows2.items()),
           "Master List: changed test updated with a note, retired test kept with a note, other rows untouched")
    broken = {k: v for k, v in rows2.items() if k != gone_id}
    try:
        ml.verify(rows2, broken)
        expect(False, "Master List: a removed row is refused")
    except SystemExit:
        expect(True, "Master List: a removed row is refused")

    # 4. mark the new tests Ready (as if approved), then export
    wbw = openpyxl.load_workbook(master2)
    ws = wbw[m.ALL_TESTS_TAB]
    alltests = m.read_all_tests(ws)
    for t in alltests:
        if t["id"] in (new1, new2):
            t["status"] = m.READY
    m.write_all_tests(ws, alltests)
    wbw.save(master2)
    code, out = run([str(TOOLS / "export_zephyr_csv.py"), "--master", str(master2),
                     "--out", str(work / "zephyr")])
    expect(code == 0, "export runs" + ("" if code == 0 else f": {out[-400:]}"))
    imp = work / "zephyr" / "exports" / "TestSuite_Context_Viewer.csv"
    expect(imp.is_file(), "import CSV written for Context Viewer")
    if imp.is_file():
        with open(imp, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        firsts = [r for r in rows if r["Name"]]
        expect(len(firsts) == 2 and all(r["Key"] == "" for r in firsts), "import CSV: 2 tests, Key blank")
        expect(firsts[0]["Objective"].startswith("Objectives:"), "import CSV carries the Objective")
        expect(firsts[0]["Precondition"].startswith("Selftest profile"),
               "import CSV writes the setup profile out in full in Precondition")
    sec = work / "zephyr" / "sections" / "TestSuite_Context_Viewer.csv"
    with open(sec, encoding="utf-8-sig", newline="") as fh:
        names = [r["Name"] for r in csv.DictReader(fh) if r["Name"]]
    n_base = sum(1 for t in base_tests if t["suite"] == "Context Viewer" and t["status"] in m.IN_SECTION_CSV)
    expect(len(names) == n_base - 3 + 2, f"section CSV: {n_base} before - 3 removed + 2 new = {len(names)}")
    expect(names[0] == setup_name, "section CSV: the suite's setup test comes first")
    expect(not (work / "zephyr" / "archive-list.csv").exists(), "no archive list is written")

    # 5. deferred tests: on All Tests and never exported
    deferred = [t for t in tests.values() if t["status"] == m.DEFERRED]
    expect(len(deferred) > 0, f"deferred tests are on All Tests ({len(deferred)})")
    expect(not (work / "zephyr" / "sections" / "TestSuite_Glass_Chat.csv").exists()
           and not (work / "zephyr" / "exports" / "TestSuite_Glass_Chat.csv").exists(),
           "no Glass Chat CSV is written")
    exported_names = set()
    for f in (work / "zephyr" / "sections").glob("*.csv"):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            exported_names |= {r["Name"] for r in csv.DictReader(fh) if r["Name"]}
    expect(not any(t["name"] in exported_names for t in deferred), "no Deferred test is in a section CSV")
    report = (work / "zephyr" / "export-report.md").read_text(encoding="utf-8")
    expect("Rewrite progress" not in report and "Legacy" not in report, "the export report has no rewrite progress")

    # 6. a rewrite of a Deferred test cannot be made Ready for export
    d_old = next(t for t in deferred if t["suite"] in m.EXPORT_SUITES)
    bad_d = {"schema": m.CHANGESET_SCHEMA, "area": "selftest deferred", "branch_basis": "selftest",
             "tests": [dict(good_test("Sample item: rewrite of a deferred test", [d_old["id"]]),
                            id="GLASS-CV-999", suite=d_old["suite"], status=m.READY)]}
    code, out = run([str(TOOLS / "build_test_plan.py"), "--apply", str(m.write_json(work / "bad-deferred.json", bad_d)),
                     "--master", str(master2), "--out", str(work / "testplan-bad")])
    expect(code != 0 and "must be 'Deferred'" in out, "apply refuses 'Ready for export' for a rewrite of a Deferred test")
    gc = {"schema": m.CHANGESET_SCHEMA, "area": "selftest gc",
          "tests": [dict(good_test("Sample item: glass chat", [], new=True), suite="Glass Chat", status=m.READY)]}
    _, res = check_tests.check_changeset(gc)
    expect(any("is deferred" in e for _, E, _ in res for e in E), "checker refuses 'Ready for export' in the Glass Chat suite")

    # 7. retirement: a retired test that is still listed in the change set is refused; approval picks the retire
    # entries of the chosen suites (the area code of the id says which suite), all of them for --all, or the named ones
    dup_ret = {"schema": m.CHANGESET_SCHEMA, "area": "selftest retire", "branch_basis": "selftest",
               "tests": [dict(good_test("Sample item: retired and still listed", [], new=True), id="GLASS-CV-998")],
               "retire": [{"ref": "GLASS-CV-998", "reason": "selftest"}]}
    code, out = run([str(TOOLS / "build_test_plan.py"), "--apply", str(m.write_json(work / "dup-retire.json", dup_ret)),
                     "--master", str(master2), "--out", str(work / "testplan-retire")])
    expect(code != 0 and "would add it back" in out, "apply refuses a retire entry whose test is still in the change set")
    import approve_pending as approve
    data = {"retire": [{"ref": "GLASS-ST-001", "reason": "x"}, {"ref": "GLASS-CV-002", "reason": "y"}]}
    pick = lambda **kw: [r["ref"] for r in approve.retire_refs(data, argparse.Namespace(**{"all": False, "suite": None,
                                                                                        "tests": None, **kw}))]
    expect(pick(suite=["Settings"]) == ["GLASS-ST-001"] and pick(all=True) == ["GLASS-ST-001", "GLASS-CV-002"]
           and pick(tests=["GLASS-CV-002"]) == ["GLASS-CV-002"] and pick() == [],
           "approval applies the retire entries of the chosen suites, all of them, or the ones named")

    # 8. a revision sends a changed Exported or Ready test back to Pending approval; other tests keep their status
    def sample(i, status):
        return dict(good_test(f"Sample item: revision {i}", [], new=True), id=f"GLASS-CV-9{i}", status=status)
    rev_set = {"schema": m.CHANGESET_SCHEMA, "area": "selftest revision", "branch_basis": "selftest",
               "tests": [sample(1, m.EXPORTED), sample(2, m.EXPORTED), sample(3, m.PROVISIONAL), sample(4, m.READY)]}
    rev_file = {"schema": "glass-testplan-revision/1",
                "tests": {"GLASS-CV-91": {"notes": "changed"}, "GLASS-CV-93": {"notes": "changed"},
                          "GLASS-CV-94": {"notes": SAMPLE_NOTE}}}
    cset = m.write_json(work / "revise-set.json", rev_set)
    code, out = run([str(TOOLS / "revise_changeset.py"), str(cset), str(m.write_json(work / "revision.json", rev_file))])
    st = {t["id"]: t["status"] for t in m.read_json(cset)["tests"]}
    expect(code == 0 and st == {"GLASS-CV-91": m.PENDING, "GLASS-CV-92": m.EXPORTED, "GLASS-CV-93": m.PROVISIONAL,
                                 "GLASS-CV-94": m.READY},
           f"a revision sends a changed Exported test back to Pending approval; unchanged and Provisional tests keep their status ({st})")

    # 9. Deferred tests are grouped by reason, and the groups add up to every Deferred test
    classified = {k: 0 for k in m.DEFERRED_REASONS}
    for t in deferred:
        classified[m.deferred_reason(t)] += 1
    expect(sum(classified.values()) == len(deferred) and classified["other"] == 0
           and classified["Glass Chat"] > 0 and classified["API"] > 0 and classified["accessibility"] > 0,
           f"every Deferred test has a reason: {classified}")
    expect(m.deferred_reason({"suite": "Settings", "test_type": "Positive", "notes": "Deferred: needs direct API calls.",
                              "precondition": ""}) == "API"
           and m.deferred_reason({"suite": "Settings", "test_type": "Accessibility", "notes": "", "precondition": ""})
           == "accessibility", "Deferred reasons are read from the test type, Notes and Precondition")

    print(f"\n{'ALL PASSED' if not failures else f'{len(failures)} FAILED'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
