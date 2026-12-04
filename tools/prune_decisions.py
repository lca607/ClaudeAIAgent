"""Remove answered items from a suite's decisions.md.

Drops every table row or bullet whose line matches one of the regular expressions, in the sections whose heading
starts with "Open" (Open decisions, Open questions). Approved rows are never touched.

Usage:
  python tools/prune_decisions.py work/suites/<Suite>/decisions.md "<regex>" ["<regex>" ...] [--dry-run]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("patterns", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    path = m.safe_out(a.file)
    pats = [re.compile(p) for p in a.patterns]
    out, in_open, dropped = [], False, []
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("## "):
            in_open = line[3:].startswith("Open")
        if in_open and (line.startswith("|") or line.startswith("- ")) and any(p.search(line) for p in pats):
            dropped.append(line[:90])
            continue
        out.append(line)
    print(f"{path.parent.name}: {len(dropped)} item(s) removed")
    for d in dropped:
        print("  -", d)
    if not a.dry_run:
        m.write_textfile(path, "\n".join(out))


if __name__ == "__main__":
    main()
