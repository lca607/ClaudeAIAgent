"""Change test titles in a run's suite change sets from a reviewed list.

The list is JSON: {"GLASS-AM-002": ["<existing title>", "<new title>"], ...}. A title is changed only when the
existing title matches exactly, and a new title must keep "[<id>] <title>" within 90 characters. Both
<suite>/changes.json and <suite>/changes.assigned.json are updated. Run build_test_plan.py --apply afterwards.

Usage:
  python tools/retitle.py work <titles.json> [--dry-run]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("titles", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run = m.safe_out(a.run)
    want = m.read_json(a.titles)
    done = set()
    for name in ("changes.json", "changes.assigned.json"):
        for p in sorted(m.suites_dir(run).glob(f"*/{name}")):
            data = m.read_json(p)
            hit = False
            for t in data.get("tests", []):
                pair = want.get(t.get("id"))
                if not pair:
                    continue
                old, new = pair
                if t["title"] == new:
                    done.add(t["id"])
                    continue
                if t["title"] != old:
                    sys.exit(f"{t['id']}: existing title differs from the list: {t['title']!r}")
                if len(f"[{t['id']}] {new}") > 90:
                    sys.exit(f"{t['id']}: new title is over 90 characters with its prefix")
                t["title"] = new
                done.add(t["id"])
                hit = True
            if hit and not a.dry_run:
                m.write_json(p, data)
    missing = sorted(set(want) - done)
    print(f"{len(done)} title(s) set" + (f"; not found: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
