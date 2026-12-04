"""Record approved candidate requirements in a suite's files.

For the approved ids in a decisions file, this tool
  - marks each approved candidate's "Decision required" line in <suite>/candidate-requirements.md as approved,
    with its option when one was chosen, and
  - in <suite>/changes.json and changes.assigned.json, removes the approved ids from each test's
    "Provisional until decided: ..." sentence; a Provisional test with no open id left becomes
    "Pending approval" and loses the sentence.
Tests named in "keep" stay Provisional. Run check_tests.py and build_test_plan.py --apply afterwards.

Decisions file (JSON):
  {"suite": "Home_page",
   "approved": {"CR-101": "", "CR-506": "option A"},
   "keep": ["GLASS-AM-025"]}

Usage:
  python tools/resolve_candidates.py work <decisions.json> [--dry-run]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

SENTENCE = re.compile(r"Provisional until decided: ([^.]*)\.\s*")
ID = re.compile(r"(?:CR|DS)-\d+")


def tidy(items):
    return ", ".join(items)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("decisions", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run = m.safe_out(a.run)
    dec = m.read_json(a.decisions)
    suite = m.suites_dir(run) / dec["suite"]
    approved = dec["approved"]
    keep = set(dec.get("keep", []))
    moved = []
    for name in ("changes.json", "changes.assigned.json"):
        p = suite / name
        if not p.is_file():
            continue
        data = m.read_json(p)
        for t in data["tests"]:
            if t.get("status") != "Provisional" or t.get("id") in keep:
                continue
            mm = SENTENCE.search(t.get("notes") or "")
            if not mm:
                continue
            ids = ID.findall(mm.group(1))
            left = [i for i in ids if i not in approved]
            if len(left) == len(ids):
                continue
            if left:
                t["notes"] = t["notes"].replace(mm.group(0), f"Provisional until decided: {tidy(left)}. ", 1)
            else:
                t["notes"] = (t["notes"][:mm.start()] + t["notes"][mm.end():]).strip()
                t["status"] = "Pending approval"
                if name == "changes.json":
                    moved.append(t["id"])
        if not a.dry_run:
            m.write_json(p, data)
    cr = suite / "candidate-requirements.md"
    marked = 0
    if cr.is_file():
        text = cr.read_text(encoding="utf-8")
        parts = re.split(r"(?m)^(?=## )", text)
        for i, part in enumerate(parts):
            head = part.split("\n", 1)[0]
            cid = ID.match(head[3:]) if head.startswith("## ") else None
            if cid and cid.group(0) in approved:
                opt = approved[cid.group(0)]
                new = re.sub(r"(?m)^(- (?:\*\*)?Decision required:(?:\*\*)?).*$",
                             lambda x: f"- **Decision:** Approved" + (f" ({opt})" if opt else ""), part, count=1)
                if new != part:
                    parts[i] = new
                    marked += 1
        if not a.dry_run:
            m.write_textfile(cr, "".join(parts))
    print(f"{dec['suite']}: {marked} candidate(s) marked approved; {len(moved)} test(s) now Pending approval: {', '.join(moved)}")


if __name__ == "__main__":
    main()
