"""Merge each suite's findings-additions.json into the run's findings.json.

A suite's additions use placeholder ids: R-HP-1 (risk), D-AM-2 (defect), Q-GC-1 (question to the Glass team),
UX-ON-3 (UX suggestion). This tool gives each the next free number in findings.json (R, D, Q and UX are
counted separately), writes the entries into findings.json, and replaces every placeholder with its real id in
the suites' change sets and notes (changes.json, *.md, findings-additions.json). It also replaces references
to a replaced test (GLASS-HP-012) in findings.json with the ids of the tests that replaced it. A merged additions file is
marked, so running the tool again does nothing for it. Run it after test ids are assigned.

Usage:
  python tools/merge_findings.py work [--dry-run]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

PLACEHOLDER = re.compile(r"\b(R|D|Q|UX)-(HP|AM|CV|ON|ST|GC)-(\d+)\b")
REPLACED = re.compile(r"\bGLASS-(?:HP|AM|CV|ON|ST|GC)-\d{3}\b")
SUITE_ORDER = ["Home_page", "Alarm_Manager", "Object_Navigator", "Settings", "Glass_Chat"]
LISTS = {"risks": ("R",), "defects": ("D", "Q"), "ux": ("UX",)}


def next_numbers(f):
    nxt = {"R": 1, "D": 1, "Q": 1, "UX": 1}
    for entries in f.values():
        if not isinstance(entries, list):
            continue
        for e in entries:
            mm = re.match(r"^(R|D|Q|UX)(?:-)?(\d+)$", str(e.get("id", "")))
            if mm:
                nxt[mm.group(1)] = max(nxt[mm.group(1)], int(mm.group(2)) + 1)
    return nxt


def replace_all(text, mapping):
    return PLACEHOLDER.sub(lambda mm: mapping.get(mm.group(0), mm.group(0)), text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run = m.safe_out(a.run)
    findings_path = run / "findings.json"
    f = m.read_json(findings_path)
    nxt = next_numbers(f)
    sd = m.suites_dir(run)
    suites = [s for s in SUITE_ORDER if (sd / s / "findings-additions.json").is_file()]
    mapping, added = {}, {"risks": 0, "defects": 0, "ux": 0}
    todo = []
    for s in suites:
        add = m.read_json(sd / s / "findings-additions.json")
        if add.get("merged_into_findings"):
            continue
        todo.append((s, add))
        for kind in LISTS:
            for e in add.get(kind, []):
                mm = PLACEHOLDER.match(str(e.get("id", "")))
                if not mm:
                    continue
                letter = mm.group(1)
                mapping[e["id"]] = f"{letter}{nxt[letter]}" if letter != "UX" else f"UX-{nxt[letter]}"
                nxt[letter] += 1
    # references to a replaced test -> the tests that replaced it
    new_ids = {}
    for chg in sorted(sd.glob("*/changes.json")):
        for t in m.read_json(chg).get("tests", []):
            for old in t.get("replaces", []):
                new_ids.setdefault(old, [])
                if t.get("id") and t["id"] not in new_ids[old]:
                    new_ids[old].append(t["id"])
    swap_replaced = lambda s: REPLACED.sub(lambda mm: "/".join(new_ids.get(mm.group(0), [mm.group(0)])), s)

    def fix_entry(e):
        for k, v in list(e.items()):
            if isinstance(v, str):
                e[k] = swap_replaced(replace_all(v, mapping))
        return e

    for s, add in todo:
        for kind in LISTS:
            for e in add.get(kind, []):
                new = dict(e)
                if e.get("id") in mapping:
                    new["id"] = mapping[e["id"]]
                f.setdefault(kind, []).append(fix_entry(new))
                added[kind] += 1
    for kind in LISTS:
        f[kind] = [fix_entry(e) for e in f.get(kind, [])]
    print(f"Findings added: {added['risks']} risks, {added['defects']} defects and questions, {added['ux']} UX suggestions")
    print(f"Placeholders replaced: {len(mapping)}; references swapped for {len(new_ids)} replaced tests")
    if a.dry_run:
        return
    m.write_json(findings_path, f)
    texts = [p for s in suites for p in (sd / s).glob("*") if p.suffix in (".md", ".json") and p.is_file()]
    for p in texts:
        raw = p.read_text(encoding="utf-8")
        new = replace_all(raw, mapping)
        if new != raw:
            m.write_textfile(p, new)
    for s, add in todo:
        add["merged_into_findings"] = True
        m.write_json(sd / s / "findings-additions.json", add)
    print("Merged additions are marked merged_into_findings.")


if __name__ == "__main__":
    main()
