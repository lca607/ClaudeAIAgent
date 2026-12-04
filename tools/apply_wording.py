"""Apply an approved plain-words list to the change sets of a run folder.

The rules file (templates/plain-words.json) lists find/replace rules. Each rule may be
limited to suite folders ("files": ["Home_page", ...]) and to tests whose title matches ("title": regex).
Rules run in order, on tester text only (title, objectives, precondition, steps, cleanup, setup profiles;
never Notes), and never inside quoted on-screen labels ('Close Add Activities dialog'). A match that starts
with a capital letter keeps its capital in the replacement, unless the rule says "case": "keep".

Usage:
  python tools/apply_wording.py templates/plain-words.json [--run work] [--dry-run] [--examples]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

QUOTED = re.compile(r"(?<![A-Za-z0-9])'[^'\n]*?'(?![A-Za-z0-9])")


def apply_rules(text, rules, suite, title, hits, examples):
    """Apply the rules that fit this suite and test title to one text, outside quoted labels."""
    if not text:
        return text
    pieces, last = [], 0
    for q in QUOTED.finditer(text):
        pieces.append((text[last:q.start()], False))
        pieces.append((q.group(0), True))
        last = q.end()
    pieces.append((text[last:], False))
    out = []
    for piece, quoted in pieces:
        if not quoted:
            for i, r in enumerate(rules):
                if r.get("files") and suite not in r["files"]:
                    continue
                if r.get("title") and not re.search(r["title"], title):
                    continue

                def sub(mm, r=r, i=i):
                    new = mm.expand(r["replace"])
                    if r.get("case") != "keep" and mm.group(0)[:1].isupper() and new[:1].islower():
                        new = new[:1].upper() + new[1:]
                    hits[i] = hits.get(i, 0) + 1
                    if len(examples.setdefault(i, [])) < 2:
                        a = max(0, mm.start() - 40)
                        examples[i].append((piece[a:mm.end() + 30]).replace("\n", " ") + "  ->  " + new)
                    return new
                piece = re.sub(r["find"], sub, piece, flags=re.I)
        out.append(piece)
    return "".join(out)


def process(path, rules, dry, hits, examples):
    ch = m.read_json(path)
    suite = Path(path).parent.name
    changed = False

    def fix(value, title):
        nonlocal changed
        new = apply_rules(value, rules, suite, title, hits, examples)
        if new != value:
            changed = True
        return new

    for sp in ch.get("setup_profiles", []):
        sp["setup"] = fix(sp.get("setup", ""), "")
    for t in ch.get("tests", []):
        title = t.get("title", "")
        t["title"] = fix(title, title)
        t["objective"] = [fix(o, title) for o in t.get("objective", [])]
        t["precondition"] = fix(t.get("precondition", ""), title)
        for s in t.get("steps", []) + t.get("cleanup", []):
            for k in ("action", "data", "expected"):
                s[k] = fix(s.get(k, ""), title)
    if changed and not dry:
        m.write_json(path, ch)
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rules", type=Path)
    ap.add_argument("--run", type=Path, help="folder holding the suite folders (default: work)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--examples", action="store_true", help="print two before/after samples per rule")
    a = ap.parse_args()
    rules = m.read_json(a.rules)["rules"]
    run = m.suites_dir(a.run or m.WORK_ROOT)
    hits, examples = {}, {}
    for f in sorted(run.glob("*/changes.json")):
        process(f, rules, a.dry_run, hits, examples)
    total = sum(hits.values())
    print(f"{'Would change' if a.dry_run else 'Changed'} {total} places in {len(list(run.glob('*/changes.json')))} change sets.")
    for i, r in enumerate(rules):
        n = hits.get(i, 0)
        print(f"  {n:4}  {r['find']}  ->  {r['replace']}" + (f"   [{', '.join(r['files'])}]" if r.get("files") else ""))
        if a.examples:
            for e in examples.get(i, []):
                print(f"          {e}")


if __name__ == "__main__":
    main()
