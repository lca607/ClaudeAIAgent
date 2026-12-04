"""Revise setup profiles in the suites' change sets, and add a profile to the tests that need it.

Config (JSON):
  {"texts": {"Setup-01": "new text", ...},                      replaces the text of profiles that exist
   "new": [{"id": "Setup-03", "base": "Setup-01", "setup": "text", "notes": "text",
            "append_if": "<regex>"}]}                            adds a profile to the suite that has the base
                                                                 profile, and adds it to every test of that suite
                                                                 whose objectives, steps or cleanup match the regex
A profile is added to a test's Precondition as "<first profile id> and <new id>". A test that already names the
new id is left alone. Both <suite>/changes.json and changes.assigned.json are updated. Prints what changed.

Usage:
  python tools/revise_profiles.py <config.json> [--dry-run]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ID = re.compile(r"\bSetup-\d+\b")


def tests_text(t):
    parts = list(t.get("objective", []))
    for s in t.get("steps", []) + t.get("cleanup", []):
        parts += [s.get("action", ""), s.get("data", ""), s.get("expected", "")]
    return " ".join(parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = m.read_json(a.config)
    for name in ("changes.json", "changes.assigned.json"):
        for p in sorted(m.suites_dir(m.WORK_ROOT).glob(f"*/{name}")):
            data = m.read_json(p)
            profiles = {pr["id"]: pr for pr in data.get("setup_profiles", [])}
            changed = []
            for pid, text in cfg.get("texts", {}).items():
                if pid in profiles and profiles[pid]["setup"] != text:
                    profiles[pid]["setup"] = text
                    changed.append(f"text of {pid}")
            for new in cfg.get("new", []):
                if new["base"] not in profiles:
                    continue
                if new["id"] not in profiles:
                    entry = {"id": new["id"], "setup": new["setup"], "notes": new.get("notes", "")}
                    data["setup_profiles"].append(entry)
                    profiles[new["id"]] = entry
                    changed.append(f"added {new['id']}")
                rx = re.compile(new["append_if"])
                n = 0
                for t in data["tests"]:
                    pre = t.get("precondition", "")
                    if new["id"] in pre or not ID.search(pre) or not rx.search(tests_text(t)):
                        continue
                    t["precondition"] = ID.sub(lambda mm: f"{mm.group(0)} and {new['id']}", pre, count=1)
                    n += 1
                changed.append(f"{new['id']} added to {n} test(s)")
            if changed and name == "changes.json":
                print(f"{p.parent.name}: " + "; ".join(changed))
            if changed and not a.dry_run:
                m.write_json(p, data)


if __name__ == "__main__":
    main()
