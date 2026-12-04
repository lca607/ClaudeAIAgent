"""Risk Analysis, Defects and UX Suggestions tabs of the Test Plan, kept current against the Glass code.

The agent re-checks every risk, defect and UX suggestion against the Glass code each time it compares
the Test Plan with the Glass repo, updates findings.json (status, last checked, wording, evidence, new
findings), checks it, and writes the three tabs into a draft of the Test Plan.

Commands:
  check  <findings.json>                                   rules below; exit 1 on errors
  apply  <findings.json> --master <xlsx> [--out <folder>]  writes the three tabs into a draft

Format (schema glass-findings/1):
  {"schema": "glass-findings/1", "checked_against": "<branch @ commit>",
   "risks":   [{"id": "R1", "title", "severity", "what_user_sees", "why_it_matters",
                "covered_by", "status", "last_checked", "code_evidence"}],
   "defects": [{"id": "D1", "title", "severity", "steps", "what_happens", "why_problem",
                "covered_by", "status", "last_checked", "code_evidence"}],
   "ux":      [{"id": "UX-1", "area", "item", "field", "steps", "severity", "what_happens",
                "why_problem", "what_to_do", "covered_by", "tester_comments", "status",
                "last_checked", "code_evidence"}]}
Severity: C (Critical), H (High), M (Medium), L (Low); empty only for Accepted or To confirm.
Plain-language fields are written like test steps and results: no code words.
"""
import argparse
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402
from check_tests import CODE_WORDS, words_in  # noqa: E402

SCHEMA = "glass-findings/1"
STATUSES = ["Open", "Fixed", "Changed", "Cannot verify from code", "To confirm", "Accepted"]
SEVERITIES = ["C", "H", "M", "L"]
NO_SEVERITY_OK = {"Accepted", "To confirm"}
RISK_TAB, DEFECT_TAB, UX_TAB = "Risk Analysis", "Defects", "UX Suggestions"
UX_COLS = [("ID", "id", 7), ("Area", "area", 14), ("Item", "item", 24), ("Field affected", "field", 30),
           ("Steps to see it", "steps", 45), ("Severity", "severity", 8), ("What happens", "what_happens", 50),
           ("Why it is a problem", "why_problem", 45), ("What to do", "what_to_do", 45),
           ("Covered by", "covered_by", 30), ("Tester comments", "tester_comments", 22),
           ("Status", "status", 12), ("Last checked", "last_checked", 22), ("Code evidence", "code_evidence", 40)]
OPTIONAL = {"covered_by", "code_evidence", "tester_comments", "field", "what_to_do", "severity"}
RISK_COLS = [("ID", "id", 6), ("Risk", "title", 34), ("Severity", "severity", 10),
             ("What the user sees", "what_user_sees", 55), ("Why it matters", "why_it_matters", 50),
             ("Covered by", "covered_by", 45), ("Status", "status", 14),
             ("Last checked", "last_checked", 22), ("Code evidence", "code_evidence", 45)]
DEFECT_COLS = [("ID", "id", 6), ("Defect", "title", 34), ("Severity", "severity", 10),
               ("Steps to see it", "steps", 50), ("What happens", "what_happens", 50),
               ("Why it is a problem", "why_problem", 45), ("Covered by", "covered_by", 35),
               ("Status", "status", 14), ("Last checked", "last_checked", 22),
               ("Code evidence", "code_evidence", 45)]
PLAIN = {"title", "what_user_sees", "why_it_matters", "steps", "what_happens", "why_problem", "item"}
INTRO = {RISK_TAB: "Risks to an operator found in the Glass code, re-checked every time the Test Plan is "
                   "compared with the Glass repo. Severity (C, H, M, L) is the risk to an operator, not a "
                   "test priority.",
         DEFECT_TAB: "Defects found in the Glass code, to report. Re-checked every time the Test Plan is "
                     "compared with the Glass repo. Severity: C, H, M, L.",
         UX_TAB: "Areas of Glass that may confuse a user or could be improved. Suggestions only. Re-checked "
                 "every time the Test Plan is compared with the Glass repo. Severity: C, H, M, L."}
KINDS = (("risks", RISK_TAB, RISK_COLS), ("defects", DEFECT_TAB, DEFECT_COLS), ("ux", UX_TAB, UX_COLS))


def check(f):
    errors, warns = [], []
    if f.get("schema") != SCHEMA:
        errors.append(f"schema must be '{SCHEMA}'")
    for kind, _, cols in KINDS:
        ids = [x.get("id") for x in f.get(kind, [])]
        for d in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"{kind}: id {d} used twice")
        for x in f.get(kind, []):
            ref = x.get("id", "?")
            for _, key, _ in cols:
                if key not in OPTIONAL and not m.text(x.get(key)):
                    errors.append(f"{ref}: '{key}' is empty")
            if x.get("status") not in STATUSES:
                errors.append(f"{ref}: status '{x.get('status')}' is not one of {STATUSES}")
            sev = m.text(x.get("severity"))
            if sev not in SEVERITIES and not (sev == "" and x.get("status") in NO_SEVERITY_OK):
                errors.append(f"{ref}: severity '{sev}' is not one of {SEVERITIES}")
            cw = words_in([m.text(x.get(k)) for k in PLAIN], CODE_WORDS)
            if cw or re.search(r"\w+\.(tsx?|cs|json)\b|\w+\(\)", " ".join(m.text(x.get(k)) for k in PLAIN)):
                warns.append(f"{ref}: code words in plain-language fields ({', '.join(cw) or 'file or function name'})"
                             " - move them to code_evidence")
            if x.get("status") == "Open" and not m.text(x.get("code_evidence")):
                warns.append(f"{ref}: Open but no code evidence")
    return errors, warns


def write_tab(wb, name, cols, rows, pos):
    if name in wb.sheetnames:
        pos = wb.sheetnames.index(name)
        del wb[name]
    ws = wb.create_sheet(name, pos)
    ws.append([INTRO[name]])
    ws.append([])
    ws.append([c for c, _, _ in cols])
    m.style_header_row(ws, 3)
    for i, (_, _, w) in enumerate(cols, 1):
        ws.column_dimensions[ws.cell(3, i).column_letter].width = w
    ws.freeze_panes = "A4"
    for x in rows:
        ws.append([m.text(x.get(k)) for _, k, _ in cols])
        for c in ws[ws.max_row]:
            c.alignment = m.WRAP


def apply(path, master, out_dir, author="agent"):
    import build_test_plan as b
    f = m.read_json(path)
    errors, warns = check(f)
    if errors:
        sys.exit("Findings not applied:\n  " + "\n  ".join(errors))
    wb = openpyxl.load_workbook(master)
    for _, tab, _ in KINDS:
        if tab in wb.sheetnames:
            del wb[tab]
    pos = wb.sheetnames.index("Summary") + 1
    for i, (kind, tab, cols) in enumerate(KINDS):
        if f.get(kind):
            write_tab(wb, tab, cols, f[kind], pos + i)
    # Revision History records tests and codebase updates only: a re-check adds a line only
    # when the codebase moved since the last line
    b.add_revision(wb, m.read_all_tests(wb[m.ALL_TESTS_TAB]), m.repo_basis(), "", author)
    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / m.MASTER_NAME
    wb.save(target)
    return target, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("findings", type=Path)
    a2 = sub.add_parser("apply")
    a2.add_argument("findings", type=Path)
    a2.add_argument("--master", type=Path, required=True)
    a2.add_argument("--out", type=Path)
    a2.add_argument("--author", choices=["agent", "claude", "user"], default="agent")
    a = ap.parse_args()
    if a.cmd == "check":
        errors, warns = check(m.read_json(a.findings))
        print("\n".join([f"ERROR: {e}" for e in errors] + [f"WARN: {w}" for w in warns]) or "OK")
        print(f"Errors: {len(errors)} | Warnings: {len(warns)}")
        sys.exit(1 if errors else 0)
    target, warns = apply(a.findings, a.master, a.out or a.master.parent, a.author)
    print(f"Draft workbook: {target}" + "".join(f"\nWARN: {w}" for w in warns))


if __name__ == "__main__":
    main()
