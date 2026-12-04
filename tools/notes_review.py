"""List the Notes of every test that hold only internal bookkeeping, and propose the Notes without it.

A tester needs a note only for something they must do or know to run the test: developer-tools use, data or
setup caveats, why a test is Deferred. Internal bookkeeping (candidate, discrepancy, risk, defect and UX ids,
code references, "Provisional until decided", "New test", "Rewrite of") belongs in decisions.md and the
Requirement IDs, Risk IDs and Code exercised columns.

The report lists every test whose Notes would change: the existing Notes and the proposed Notes in full.
Nothing is changed unless --apply is given.

Usage:
  python tools/notes_review.py work [--apply]     (the report goes to work/notes-review.md)
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

INTERNAL = [
    re.compile(r"^Provisional until decided"),
    re.compile(r"^Provisional:"),
    re.compile(r"^(New test|Rewrite of|Replaces|Merges|Splits|Split from|Kept against)"),
    re.compile(r"\b(CR|DS)-\d+\b"),
    re.compile(r"\bUX-\d+\b"),
    re.compile(r"\b(D|R|Q)\d{1,3}\b"),
    re.compile(r"\.(tsx?|cs|json):\d"),
    re.compile(r"(?i)\bcandidate\b|\boption [AB]\b|\bUpdates_2747\b"),
]
ALWAYS = re.compile(r"(?i)developer tools|not currently enabled|^Deferred:|known defects?\b")
KEEP = re.compile(r"(?i)developer tools|data needed|setup method needed|not currently enabled|^Deferred:|\bneeds direct API|known defects?\b"
                  r"|^(Run|Use|Do not|Wait|Stop|Start|Before|Leave|Keep|Sign|Open|Click|Record|Turn|Clear|Close|Press|Add|Delete|Restart|Refresh)\b")
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z'])")


def propose(notes, status=""):
    if status == "Provisional":
        return notes or ""
    out_paras = []
    for para in (notes or "").split("\n"):
        kept = []
        for s in SPLIT.split(para.strip()):
            if not s:
                continue
            if KEEP.search(s) and not (any(p.search(s) for p in INTERNAL) and not ALWAYS.search(s)):
                kept.append(s)
        if kept:
            out_paras.append(" ".join(kept))
    return "\n".join(out_paras)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    run = m.safe_out(a.run)
    lines = ["# Notes review", "", "Every test whose Notes would change. Existing and proposed Notes in full.", ""]
    changed = total = 0
    for chg in sorted(m.suites_dir(run).glob("*/changes.json")):
        data = m.read_json(chg)
        rows = []
        for t in data["tests"]:
            total += 1
            old = t.get("notes") or ""
            new = propose(old, t.get("status", ""))
            if new != old:
                changed += 1
                rows.append((t["id"], old, new))
                if a.apply:
                    t["notes"] = new
        lines += [f"## {chg.parent.name}", "", f"{len(rows)} of {len(data['tests'])} tests", ""]
        for tid, old, new in rows:
            lines += [f"### {tid}", "", "Existing:", "", old.replace("\n", "\n\n"), "", "Proposed:", "", new.replace("\n", "\n\n") or "(empty)", ""]
        if a.apply:
            m.write_json(chg, data)
            asg = chg.parent / "changes.assigned.json"
            if asg.is_file():
                d2 = m.read_json(asg)
                byid = {t["id"]: t for t in data["tests"]}
                for t in d2["tests"]:
                    if t.get("id") in byid:
                        t["notes"] = byid[t["id"]]["notes"]
                m.write_json(asg, d2)
    if not a.apply:
        m.write_textfile(run / "notes-review.md", "\n".join(lines) + "\n")
    print(f"{changed} of {total} tests have internal bookkeeping in Notes" + ("" if a.apply else "; report: notes-review.md"))


if __name__ == "__main__":
    main()
