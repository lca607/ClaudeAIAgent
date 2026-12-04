"""Export Zephyr CSVs from the master Test Plan workbook (All Tests tab).

Writes DRAFTS under ClaudeAIAgent/output/<run-id>/zephyr/ :
  sections/TestSuite_<Suite>.csv   full list of exportable tests per section
                                   (status Ready for export, Exported)
  exports/TestSuite_<Suite>.csv    only the tests to export next, to import into Zephyr (status
                                   Ready for export); written only for sections that have any
                                   (in both CSVs, the suite's setup test comes first)
  export-report.md                 per-section comparison with the current TestPlan/csv/

Format matches the existing exports: 18 columns, UTF-8 with BOM, LF line endings,
one row per step, test-level fields on the first row only. Zephyr's layout has a Key
column; it is always left empty (tests are matched to Zephyr by their test ID, outside this repo).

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


SP_RE = re.compile(r"\bSetup-\d+\b")                  # a setup profile id, for example Setup-21
BUILDS_ON = re.compile(r"^As (Setup-\d+)\.\s*")        # a profile that starts "As Setup-21." builds on Setup-21


def setup_first(tests):
    """Each suite's one-time setup test (Test Type 'Setup') comes first; the rest keep their order."""
    return sorted(tests, key=lambda t: 0 if t.get("test_type") == "Setup" else 1)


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
    """Zephyr has no Setup tab: write each referenced Setup- profile out in full, without its id.
    'Setup-01' -> '<setup text>'. Unknown profile ids are left as they are."""
    if not pre or not SP_RE.search(pre):
        return pre
    # A profile whose text starts "As Setup-21." builds on Setup-21: Setup-21 is written out first, once, and the
    # pointer is dropped, so the tester reads the whole setup and never meets "As Setup-21".
    ordered, texts, extends = [], {}, set()

    def add(p):
        if p in ordered:
            return
        text = profiles.get(p)
        if text:
            mm = BUILDS_ON.match(text)
            if mm:
                add(mm.group(1))
                text = text[mm.end():]
                extends.add(p)
            texts[p] = text
        ordered.append(p)

    for p in dict.fromkeys(SP_RE.findall(pre)):
        add(p)
    rest = SP_RE.sub("", pre).strip(" ;,+.\n")
    while True:                                       # connectors left between profile ids ("Setup-22 and Setup-24")
        trimmed = re.sub(r"^(?:and|or)\b[\s;,+]*|[\s;,+]*\b(?:and|or)$", "", rest).strip(" ;,+.\n")
        if trimmed == rest:
            break
        rest = trimmed
    # the profile ids are for the workbook: a tester reads the text. A base profile is written as it is; the
    # profiles that build on it follow as bullets under "Also needed:"; an unknown id is left as it is.
    rest = re.sub(r"\n\s*\.\s+", "\n", rest)          # a full stop left behind where a profile id was
    # "From the setup test: <data>." names what the test uses from the setup test; it goes with the base profile
    needs = re.search(r"\s*From the setup test:.*$", rest, re.S)
    fragment = ""
    if needs:
        fragment = needs.group(0).strip().rstrip(".") + "."
        rest = rest[:needs.start()].strip(" ;,+.\n")
    parts = [texts[p] if p in texts else p for p in ordered if p not in extends]
    if fragment:
        parts.append(fragment)
    extra = [texts[p] for p in ordered if p in extends]
    if extra:
        parts.append("Also needed:\n" + "\n".join(f"- {x}" for x in extra))
    if rest:
        parts.append(rest)
    return "\n\n".join(parts)


def zephyr_rows(t, profiles=None):
    rows = []
    for i, s in enumerate(t["steps"]):
        r = dict.fromkeys(ZEPHYR_COLUMNS, "")
        if i == 0:
            r.update({"Name": t["name"], "Status": "Draft",
                      "Precondition": expand_precondition(t["precondition"], profiles or {}),
                      "Objective": t["objective"],
                      "Folder": m.FOLDER[t["suite"]], "Priority": t["priority"],
                      "Labels": t["test_type"]})
        r.update({STEP: s["action"], DATA: s["data"], EXP: s["expected"]})
        rows.append([r[c] for c in ZEPHYR_COLUMNS])
    return rows


def write_csv(path, tests, profiles=None):
    p = m.safe_out(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(ZEPHYR_COLUMNS)
        for t in tests:
            w.writerows(zephyr_rows(t, profiles))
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
            diffs = [c for c in ZEPHYR_COLUMNS[1:13] if current[n][c] != draft[n][c]]
            if current[n]["steps"] != draft[n]["steps"]:
                diffs.append("steps")
            if diffs:
                changed.append((n, diffs))
    return added, removed, changed


def deferred_lines(tests):
    """The Deferred tests by reason, with what releases each group. Deferred tests are never exported."""
    d = [t for t in tests if t["status"] == m.DEFERRED]
    out = [f"## Deferred tests by reason ({len(d)} tests, not in Zephyr)", "",
           "| Reason | Tests | Released when | Test IDs |", "|---|---|---|---|"]
    for key, (label, release) in m.DEFERRED_REASONS.items():
        ids = sorted(t["id"] for t in d if m.deferred_reason(t) == key)
        if ids:
            out.append(f"| {label} | {len(ids)} | {release} | {', '.join(ids)} |")
    return out + [""]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--master", type=Path, required=True)
    ap.add_argument("--current-csv", type=Path, default=m.DOCS_TESTPLAN / "csv",
                    help="current Zephyr CSV folder to compare with (default: glass/qa/glass-manual-test-plan TestPlan/csv)")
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
             "| Section | In section CSV | To export | Added vs current | Removed vs current | Changed vs current |",
             "|---|---|---|---|---|---|"]
    detail, problems = [], []
    for suite in m.EXPORT_SUITES:
        st = [t for t in tests if t["suite"] == suite]
        sec = setup_first([t for t in st if t["status"] in m.IN_SECTION_CSV])
        imp = setup_first([t for t in st if t["status"] in m.IN_IMPORT_CSV])
        names = [t["name"] for t in sec]
        if len(names) != len(set(names)):
            problems.append(f"{suite}: duplicate test Names in the section export")
        if any(t.get("id") for t in sec) and not any(t.get("test_type") == "Setup" for t in sec):
            problems.append(f"{suite}: new-style tests are exported without the suite's setup test")
        f = write_csv(out / "sections" / m.CSV_FILE[suite], sec, profiles=profiles)
        if imp:
            write_csv(out / "exports" / m.CSV_FILE[suite], imp, profiles=profiles)
        added, removed, changed = compare(read_zephyr_csv(a.current_csv / m.CSV_FILE[suite]),
                                          read_zephyr_csv(f))
        lines.append(f"| {suite} | {len(sec)} | {len(imp)} | {len(added)} | {len(removed)} | {len(changed)} |")
        if added or removed or changed:
            detail.append(f"## {suite}")
            detail += [f"- ADDED: {n}" for n in added]
            detail += [f"- REMOVED: {n}" for n in removed]
            detail += [f"- CHANGED: {n} ({', '.join(d)})" for n, d in changed]
            detail.append("")
    lines += [""] + [f"- PROBLEM: {x}" for x in problems] + detail
    lines += ["Not exported: Pending approval, Provisional, Retired and Deferred tests, and the "
              "Glass Chat suite (deferred).", ""]
    deferred = deferred_lines(tests)
    lines += deferred
    m.write_textfile(out / "export-report.md", "\n".join(lines) + "\n")
    print("\n".join(lines[:6 + len(m.EXPORT_SUITES) + 3]))
    print("\n".join(deferred))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
