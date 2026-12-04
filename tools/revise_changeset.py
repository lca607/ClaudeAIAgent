"""Apply a reviewed revision to a change set (changes.json).

A revision is a JSON file written by the agent after a review:

  {
    "schema": "glass-testplan-revision/1",
    "relabel_checks": true,              # 'Check n:' -> 'Objective n:' in every expected result
    "first_step_prefix": "Refer to ...", # added to the start of step 1 of every test that is not a
                                         # one-time setup test (Test Type 'Setup'), once
    "tests": {
      "GLASS-CV-002": {"objective": [...], "steps": [...], "cleanup": [...], "notes": "..."},
      "GLASS-CV-004": {"step_updates": {"1": {"expected": "Setup step: ..."}},
                     "setup_ref": "Refer to the setup test [GLASS-CV-001] '<title>' for 'Context A'."}
    }
  }

Only the fields given for a test are replaced; every other field is kept. Test IDs, titles and the 'replaces'
lists are never changed here. A test whose content changes and whose status is Ready for export or Exported goes
back to Pending approval, so that approval makes it Ready for export again and it reaches approved/zephyr/exports/.
Other statuses (Pending approval, Provisional, Deferred) are kept. The change set is rewritten in place; run
check_tests.py afterwards.

Usage:
  python tools/revise_changeset.py work/suites/<Suite>/changes.json <revision.json>
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

REVISION_SCHEMA = "glass-testplan-revision/1"
EDITABLE = {"title", "objective", "precondition", "steps", "cleanup", "notes", "requirement_ids", "code_exercised",
            "risk_ids", "priority", "test_type"}
OLD_LABEL = re.compile(r"\bCheck (\d+):")
SETUP_REF = re.compile(r"^Refer to the setup test \[GLASS-[A-Z]{2}-\d{3}\] '[^']+' for [^.]*\.\s*")


def relabel(steps):
    for s in steps:
        s["expected"] = OLD_LABEL.sub(r"Objective \1:", s.get("expected", ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("changes", type=Path)
    ap.add_argument("revision", type=Path)
    a = ap.parse_args()
    ch, rev = m.read_json(a.changes), m.read_json(a.revision)
    if rev.get("schema") != REVISION_SCHEMA:
        sys.exit(f"revision schema must be '{REVISION_SCHEMA}'")
    by_id = {t.get("id"): t for t in ch.get("tests", [])}
    before = {i: json.dumps(t, sort_keys=True) for i, t in by_id.items()}
    unknown = [i for i in rev.get("tests", {}) if i not in by_id]
    if unknown:
        sys.exit(f"tests not in the change set: {unknown}")
    changed = []
    for tid, fields in rev.get("tests", {}).items():
        fields = dict(fields)
        step_updates = fields.pop("step_updates", {})     # {"3": {"expected": "..."}}: one step only
        setup_ref = fields.pop("setup_ref", None)         # sentence that opens step 1; "" removes it
        bad = set(fields) - EDITABLE
        if bad:
            sys.exit(f"{tid}: fields that a revision may not change: {sorted(bad)}")
        by_id[tid].update(fields)
        steps = by_id[tid].get("steps", [])
        for n, part in step_updates.items():
            if not 1 <= int(n) <= len(steps) or set(part) - {"action", "data", "expected"}:
                sys.exit(f"{tid}: bad step update for step {n}")
            steps[int(n) - 1].update(part)
        if setup_ref is not None and steps:
            rest = SETUP_REF.sub("", steps[0].get("action", ""))
            steps[0]["action"] = f"{setup_ref} {rest}".strip() if setup_ref else rest
        changed.append(tid)
    prefix = m.text(rev.get("first_step_prefix"))
    for t in ch.get("tests", []):
        if rev.get("relabel_checks"):
            relabel(t.get("steps", []))
            relabel(t.get("cleanup", []))
        if prefix and t.get("test_type") != "Setup" and t.get("steps"):
            first = t["steps"][0]
            if not first.get("action", "").startswith(prefix):
                first["action"] = f"{prefix} {first.get('action', '')}".strip()
    reset = []
    for i, t in by_id.items():
        if t.get("status") in (m.READY, m.EXPORTED) and json.dumps(t, sort_keys=True) != before[i]:
            t["status"] = m.PENDING
            reset.append(i)
    m.write_json(a.changes, ch)
    print(f"Revised {len(changed)} test(s) in full: {', '.join(changed) or 'none'}")
    if reset:
        print(f"Back to Pending approval ({len(reset)}): {', '.join(reset)}")
    print(f"Relabeled: {'yes' if rev.get('relabel_checks') else 'no'}; first-step prefix: {'yes' if prefix else 'no'}")


if __name__ == "__main__":
    main()
