"""Build a DRAFT of the master Test Plan workbook (Glass_Test_Plan.xlsx).

Two modes. Both read the current workbook and write a new draft under
ClaudeAIAgent/output/<run-id>/testplan/ ; the workbook in glass/docs is never changed.

  --migrate
      One-time conversion to the approved layout: the five suite tabs and the three
      deferred tabs (Glass Chat, Accessibility, API Tests; status Deferred) become one
      "All Tests" tab; a "Setup" tab lists the setups the old tests use; Summary counts
      are recalculated; a Revision History row is added. Old tests get a Legacy Ref
      (L-<area>-<nnn>) and status Legacy, or Pending approval if they are not yet in
      TestPlan/csv/. Every test and cell is compared before and after.

  --apply <changes.json>  [--master <draft workbook>]
      Applies an approved change set (format: tools/CHANGESET.md) to the master:
      adds or updates GLS- tests, retires the tests they replace, adds setup profiles,
      highlights changed rows, recalculates Summary counts, adds a Revision History row.
      Run test_ids.py assign and check_tests.py first.

Usage:
  python tools/build_test_plan.py --migrate
  python tools/build_test_plan.py --apply output/<run>/<area>/changes.json --master output/<run>/testplan/Glass_Test_Plan.xlsx
"""
import argparse
import csv
import sys
from collections import Counter, OrderedDict
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ASSUMPTIONS = [
    "'In export' on the Summary = tests with a Zephyr Key (derived from the Key; to be confirmed by the user).",
    "Section CSVs mirror every Legacy, Ready for export and Exported test in that section (user default 'full list').",
    "Changed rows are highlighted light green (D9EAD3), as in earlier revisions.",
]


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
    if heads != ["Test Suite", "Cases", "In export", "Removed", "High", "Medium", "Low"]:
        notes.append(f"Summary: unexpected suite table header {heads}; counts not updated.")
        return notes
    totals = [0] * 6
    r = hdr + 1
    while m.text(ws.cell(r, 1).value) and m.text(ws.cell(r, 1).value) != "TOTAL":
        suite = m.text(ws.cell(r, 1).value)
        st = [t for t in tests if t["suite"] == suite]
        active = [t for t in st if t["status"] in m.ACTIVE]
        pr = Counter(t["priority"] for t in active)
        vals = [len(active),
                sum(1 for t in active if t["key"]),
                sum(1 for t in st if t["status"] == m.RETIRED),
                pr.get("High", 0), pr.get("Normal", 0) + pr.get("Medium", 0), pr.get("Low", 0)]
        for i, v in enumerate(vals):
            ws.cell(r, 2 + i).value = str(v)
            totals[i] += v
        r += 1
    if m.text(ws.cell(r, 1).value) == "TOTAL":
        for i, v in enumerate(totals):
            ws.cell(r, 2 + i).value = str(v)
    phrases = ["suite tab", "'glass chat' tab", "(deferred)' tab", "accessibility (deferred)",
               "api tests (deferred)"]
    mentions = sorted({rr for rr in range(1, ws.max_row + 1) for c in range(1, 8)
                       if any(ph in m.text(ws.cell(rr, c).value).lower() for ph in phrases)})
    if mentions:
        notes.append("Summary prose still mentions tabs that no longer exist (suite tabs or deferred "
                     "tabs) in rows " + ", ".join(map(str, mentions))
                     + ". The wording needs a manual update; the tool does not rewrite prose.")
    return notes


def add_revision(wb, tests, basis, what, evidence):
    ws = wb["Revision History"]
    last = max((int(m.text(ws.cell(r, 1).value)) for r in range(2, ws.max_row + 1)
                if m.text(ws.cell(r, 1).value).isdigit()), default=0)
    active = sum(1 for t in tests if t["status"] in m.ACTIVE)
    ws.append([str(last + 1), m.stamp(), "Senior QA Analyst agent - generated with Claude",
               basis["text"], str(active), what, evidence])
    for c in ws[ws.max_row]:
        c.alignment = m.WRAP
    return last + 1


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
    rows = OrderedDict((r[0], r) for r in existing if r[1] == "Setup profile")
    for p in profiles or []:
        rows[p["id"]] = [p["id"], "Setup profile", p.get("setup", ""), "", p.get("notes", "")]
    # usage of SP- profiles by active tests
    for pid, r in rows.items():
        r[3] = str(sum(1 for t in tests if t["status"] in m.KEPT and pid in t["precondition"]))
        ws.append(r)
    # old-style setups (first-step Test Data of Legacy/Pending legacy tests)
    legacy = Counter(t["steps"][0]["data"] for t in tests
                     if t.get("legacy_ref") and t["status"] in m.KEPT and t["steps"])
    for i, (s, c) in enumerate(legacy.most_common(), 1):
        ws.append([f"LS-{i:02d}", "Old-style setup", s, str(c),
                   "From existing tests. To be consolidated into SP- profiles when the tests are rewritten."])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = m.WRAP
    return ws


# ---------------------------------------------------------------- migrate

def csv_titles(csv_dir):
    out = {}
    for suite in m.EXPORT_SUITES:
        f = Path(csv_dir) / m.CSV_FILE[suite]
        out[suite] = set()
        if f.is_file():
            with open(f, encoding="utf-8-sig", newline="") as fh:
                out[suite] = {m.text(r["Name"]) for r in csv.DictReader(fh) if m.text(r["Name"])}
    return out


def migrate(source, out_dir):
    basis = m.repo_basis(Path(source).parent)
    wb = openpyxl.load_workbook(source)
    missing = [s for s in m.SUITE_TABS + m.DEFERRED_TABS if s not in wb.sheetnames]
    if missing:
        sys.exit(f"Tabs missing: {missing}")
    if m.ALL_TESTS_TAB in wb.sheetnames:
        sys.exit("This workbook already has an 'All Tests' tab: it has been migrated. Use --apply.")
    in_csv = csv_titles(Path(source).parent / "csv")

    tests, seq, from_tab = [], Counter(), Counter()

    def next_ref(suite):
        seq[suite] += 1
        return f"L-{m.AREA_CODE[suite]}-{seq[suite]:03d}"

    for suite in m.SUITE_TABS:
        for t in m.read_legacy_tab(wb[suite], suite):
            t["legacy_ref"] = next_ref(suite)
            t["status"] = m.LEGACY if t["name"] in in_csv[suite] else m.PENDING
            t["branch_basis"] = "not verified (legacy)"
            if t["status"] == m.PENDING:
                t["notes"] = "Not yet in TestPlan/csv/ (pending csv_updates delta)."
            tests.append(t)
    for tab in m.DEFERRED_TABS:
        banner = m.tab_banner(wb[tab])
        for t in m.read_legacy_tab(wb[tab], None, header_row=2):
            t["legacy_ref"] = next_ref(t["suite"])
            t["status"] = m.DEFERRED
            t["branch_basis"] = "not verified (legacy)"
            t["notes"] = f"Deferred (from the '{tab}' tab): {banner}"
            tests.append(t)
            from_tab[tab] += 1
    source_snapshot = [(t["suite"], t["name"], t["key"], t["test_type"], t["precondition"],
                        t["priority"], tuple((s["action"], s["data"], s["expected"]) for s in t["steps"]))
                       for t in tests]

    pos = wb.sheetnames.index(m.SUITE_TABS[0])
    ws = wb.create_sheet(m.ALL_TESTS_TAB, pos)
    m.write_all_tests(ws, tests)
    write_setup_tab(wb, tests)
    wb.move_sheet(m.SETUP_TAB, offset=(wb.sheetnames.index(m.ALL_TESTS_TAB) + 1) - wb.sheetnames.index(m.SETUP_TAB))
    for tab in m.SUITE_TABS + m.DEFERRED_TABS:
        del wb[tab]
    notes = update_summary(wb["Summary"], tests, basis)
    counts = Counter(t["suite"] for t in tests)
    rev = add_revision(wb, tests, basis,
                       "Migrated to the master-list layout: the five suite tabs and the three deferred "
                       "tabs were merged into one 'All Tests' tab (" + ", ".join(
                           f"{s} {counts[s]}" for s in m.SUITE_NAMES)
                       + f"; total {len(tests)}, of which {sum(from_tab.values())} Deferred). Added a "
                       "'Setup' tab. Old tests carry Legacy Refs. No test content was changed.",
                       "tools/build_test_plan.py --migrate; migration-report.md")

    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / m.MASTER_NAME
    wb.save(target)

    # verify: re-read the saved draft and compare every test, field and step
    wb2 = openpyxl.load_workbook(target, read_only=True, data_only=True)
    after = m.read_all_tests(wb2[m.ALL_TESTS_TAB])
    after_snapshot = [(t["suite"], t["name"], t["key"], t["test_type"], t["precondition"],
                       t["priority"], tuple((s["action"], s["data"], s["expected"]) for s in t["steps"]))
                      for t in after]
    problems = []
    if len(after_snapshot) != len(source_snapshot):
        problems.append(f"Test count differs: {len(source_snapshot)} before, {len(after_snapshot)} after.")
    for i, (a, b) in enumerate(zip(source_snapshot, after_snapshot)):
        if a != b:
            problems.append(f"Test {i + 1} ({a[1][:60]}) differs after migration.")
    steps_before = sum(len(s[6]) for s in source_snapshot)
    steps_after = sum(len(s[6]) for s in after_snapshot)
    tabs_after = wb2.sheetnames
    wb2.close()

    st = Counter(t["status"] for t in tests)
    lines = [
        "# Migration report: Glass_Test_Plan.xlsx to master-list layout", "",
        f"- Source: `{source}`",
        f"- Draft: `{target}`",
        f"- Codebase basis: {basis['text']}",
        f"- Revision added: Rev {rev}",
        f"- Tabs after: {', '.join(tabs_after)}", "",
        "## Verification",
        f"- Tests before: {len(source_snapshot)} | after: {len(after_snapshot)}",
        f"- Steps before: {steps_before} | after: {steps_after}",
        f"- Every test compared field by field and step by step: "
        f"**{'PASS' if not problems else 'FAIL'}**",
        *[f"  - {p}" for p in problems[:50]], "",
        "## Tests per suite",
        "| Suite | Tests | Legacy (in csv/) | Pending approval (not in csv/) | Deferred (not exported) | With Zephyr Key |",
        "|---|---|---|---|---|---|",
        *[f"| {s} | {counts[s]} | {sum(1 for t in tests if t['suite'] == s and t['status'] == m.LEGACY)} | "
          f"{sum(1 for t in tests if t['suite'] == s and t['status'] == m.PENDING)} | "
          f"{sum(1 for t in tests if t['suite'] == s and t['status'] == m.DEFERRED)} | "
          f"{sum(1 for t in tests if t['suite'] == s and t['key'])} |" for s in m.SUITE_NAMES],
        f"| **Total** | {len(tests)} | {st[m.LEGACY]} | {st[m.PENDING]} | {st[m.DEFERRED]} | "
        f"{sum(1 for t in tests if t['key'])} |", "",
        "Deferred tests read per old tab: " + ", ".join(f"{k} {v}" for k, v in from_tab.items()) + ".",
        "All tests above are old-style and wait for their rewrite (Legacy, Pending approval and Deferred).", "",
        "## Notes for the reviewer",
        *[f"- {n}" for n in notes],
        "- Earlier light-green highlighting (Rev 41 additions) is not carried over: highlighting now "
        "marks rows changed in the current revision, and this migration changes no test content.",
        "- The Glass Chat, Accessibility (Deferred) and API Tests (Deferred) tabs were moved onto All Tests "
        "with status Deferred; each test's Notes keep the tab's explanation line. Deferred tests are not "
        "counted on the Summary suite table and are never exported.",
        "- The Summary suite table has no Glass Chat row; Glass Chat tests are all Deferred.", "",
        "## Assumptions (please confirm)",
        *[f"- {a}" for a in ASSUMPTIONS],
    ]
    report = m.write_textfile(out / "migration-report.md", "\n".join(lines) + "\n")
    return target, report, problems


# ---------------------------------------------------------------- apply

def apply_changes(changes_path, master, out_dir):
    ch = m.read_json(changes_path)
    if ch.get("schema") != m.CHANGESET_SCHEMA:
        sys.exit(f"{changes_path}: schema must be '{m.CHANGESET_SCHEMA}'")
    missing_ids = [t.get("title", "?") for t in ch.get("tests", []) if not t.get("id")]
    if missing_ids:
        sys.exit(f"{len(missing_ids)} test(s) have no id. Run: python tools/test_ids.py assign {changes_path}")

    basis = m.repo_basis()
    wb = openpyxl.load_workbook(master)
    if m.ALL_TESTS_TAB not in wb.sheetnames:
        sys.exit("Master has no 'All Tests' tab. Run --migrate first.")
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    by_ref = {m.test_ref(t): t for t in tests}
    changed, added, updated, retired, errors = [], [], [], [], []

    for c in ch.get("tests", []):
        deferred_old = [o for o in c.get("replaces", []) if by_ref.get(o, {}).get("status") == m.DEFERRED]
        if c.get("status") in (m.READY, m.EXPORTED) and (deferred_old or c["suite"] in m.DEFERRED_SUITES):
            errors.append(f"{c['id']}: replaces a Deferred test or is in a deferred suite, so its status "
                          f"must be 'Deferred' (or Pending approval / Provisional), not '{c['status']}'.")
            continue
        t = by_ref.get(c["id"]) or m.blank_test()
        is_new = c["id"] not in by_ref
        t.update(id=c["id"], suite=c["suite"], status=c.get("status", m.PENDING),
                 name=f"[{c['id']}] {c['title']}", objective=c.get("objective", []),
                 test_type=c.get("test_type", ""), priority=c.get("priority", ""),
                 precondition=c.get("precondition", ""),
                 requirement_ids=c.get("requirement_ids", []), code_exercised=c.get("code_exercised", []),
                 risk_ids=c.get("risk_ids", []), replaces=c.get("replaces", []),
                 branch_basis=c.get("branch_basis") or ch.get("branch_basis", ""),
                 browser_check=c.get("browser_check", ""), notes=c.get("notes", ""),
                 steps=[{"action": s.get("action", ""), "data": s.get("data", ""),
                         "expected": s.get("expected", "")}
                        for s in c.get("steps", []) + c.get("cleanup", [])])
        if c.get("new"):
            t["notes"] = ("New test. " + t["notes"]).strip()
        if is_new:
            tests.append(t)
            by_ref[c["id"]] = t
            added.append(c["id"])
        else:
            updated.append(c["id"])
        changed.append(c["id"])
        for old in c.get("replaces", []):
            o = by_ref.get(old)
            if not o:
                errors.append(f"{c['id']} replaces '{old}', which is not in the master.")
                continue
            o["status"] = m.RETIRED
            if c["id"] not in o["replaced_by"]:
                o["replaced_by"].append(c["id"])
            retired.append(old)
            changed.append(old)

    for r in ch.get("retire", []):
        o = by_ref.get(r["ref"])
        if not o:
            errors.append(f"retire: '{r['ref']}' is not in the master.")
            continue
        o["status"] = m.RETIRED
        o["replaced_by"] = r.get("replaced_by", []) or o["replaced_by"]
        o["notes"] = (f"Retired: {r.get('reason', 'no reason given')}. " + o["notes"]).strip()
        retired.append(r["ref"])
        changed.append(r["ref"])

    if errors:
        sys.exit("Change set not applied:\n  " + "\n  ".join(errors))

    order = {s: i for i, s in enumerate(m.SUITE_NAMES)}
    tests.sort(key=lambda t: (order.get(t["suite"], 99), 0 if t.get("legacy_ref") else 1,
                              t.get("legacy_ref") or t.get("id")))
    m.write_all_tests(wb[m.ALL_TESTS_TAB], tests, highlight_refs=changed)
    write_setup_tab(wb, tests, ch.get("setup_profiles"))
    notes = update_summary(wb["Summary"], tests, basis)
    rev = add_revision(wb, tests, basis,
                       f"{ch.get('area', 'Change set')}: {len(added)} test(s) added, {len(updated)} updated, "
                       f"{len(set(retired))} retired. Changed rows highlighted light green.",
                       f"{Path(changes_path).name}; tools/build_test_plan.py --apply")
    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / m.MASTER_NAME
    wb.save(target)
    lines = [f"# Apply report: {ch.get('area', '')}", "",
             f"- Change set: `{changes_path}`", f"- Master in: `{master}`", f"- Draft out: `{target}`",
             f"- Revision added: Rev {rev}", "",
             f"- Added ({len(added)}): {', '.join(added) or 'none'}",
             f"- Updated ({len(updated)}): {', '.join(updated) or 'none'}",
             f"- Retired ({len(set(retired))}): {', '.join(sorted(set(retired))) or 'none'}", "",
             *[f"- {n}" for n in notes]]
    report = m.write_textfile(out / "apply-report.md", "\n".join(lines) + "\n")
    return target, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--migrate", action="store_true")
    g.add_argument("--apply", type=Path, metavar="CHANGES_JSON")
    ap.add_argument("--source", type=Path, default=m.DOCS_TESTPLAN / m.MASTER_NAME,
                    help="workbook to migrate (default: the one in glass/docs)")
    ap.add_argument("--master", type=Path, help="master workbook to apply changes to")
    ap.add_argument("--out", type=Path, help="output folder (default: output/<run-id>/testplan)")
    a = ap.parse_args()
    out = a.out or (m.OUTPUT_ROOT / m.run_id(m.repo_basis()) / "testplan")
    if a.migrate:
        target, report, problems = migrate(a.source, out)
        print(f"Draft workbook: {target}\nReport: {report}")
        print("Verification: " + ("PASS" if not problems else f"FAIL ({len(problems)} problem(s))"))
        sys.exit(1 if problems else 0)
    if not a.master:
        sys.exit("--apply needs --master <draft workbook>")
    target, report = apply_changes(a.apply, a.master, out)
    print(f"Draft workbook: {target}\nReport: {report}")


if __name__ == "__main__":
    main()
