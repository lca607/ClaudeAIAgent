"""GLS test IDs: registry, assignment, old-to-new mapping and archive list.

The registry (_test_id_registry.json) records every ID ever issued, so IDs are never
reused. The approved copy lives in glass/docs/GlassTestingDocs/TestPlan/. This tool
reads it (or a newer draft) and writes updated drafts under ClaudeAIAgent/output.

Commands:
  assign  <changes.json> [--registry <file>]
      Fills missing test ids in the change set and writes changes.assigned.json and an
      updated registry draft next to it.
  mapping <master.xlsx> [--out <folder>]
      Writes id-mapping.csv (old test -> replacement) and archive-list.csv (old Zephyr
      keys to archive in Zephyr after the new tests are imported).
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ID_RE = re.compile(r"^GLS-(HP|AM|CV|ON|ST|GC)-(\d{3,})$")
REGISTRY_SCHEMA = "glass-test-id-registry/1"


def load_registry(path):
    if path and Path(path).is_file():
        reg = m.read_json(path)
        if reg.get("schema") != REGISTRY_SCHEMA:
            sys.exit(f"{path}: not a test ID registry")
        return reg
    return {"schema": REGISTRY_SCHEMA, "next": {}, "issued": {}}


def default_registry_path(changes_path):
    """Newest draft next to the change set, else the approved copy in glass/docs."""
    local = Path(changes_path).parent / m.REGISTRY_NAME
    return local if local.is_file() else m.DOCS_TESTPLAN / m.REGISTRY_NAME


def assign(changes_path, registry_path=None):
    ch = m.read_json(changes_path)
    reg_path = Path(registry_path) if registry_path else default_registry_path(changes_path)
    reg = load_registry(reg_path)
    issued = reg["issued"]
    for n in issued:   # keep counters ahead of anything already issued
        mm = ID_RE.match(n)
        if mm:
            reg["next"][mm.group(1)] = max(reg["next"].get(mm.group(1), 1), int(mm.group(2)) + 1)
    new_ids, errors = [], []
    seen = set()
    for t in ch.get("tests", []):
        area = m.AREA_CODE.get(t.get("suite"))
        if not area:
            errors.append(f"'{t.get('title', '?')}': unknown suite '{t.get('suite')}'")
            continue
        if t.get("id"):
            mm = ID_RE.match(t["id"])
            if not mm or mm.group(1) != area:
                errors.append(f"'{t['id']}': not a valid id for suite {t['suite']}")
            elif t["id"] in seen:
                errors.append(f"'{t['id']}' is used twice in this change set")
            seen.add(t["id"])
            issued.setdefault(t["id"], {"title": t.get("title", ""), "issued": m.stamp()})
            continue
        n = reg["next"].get(area, 1)
        tid = f"GLS-{area}-{n:03d}"
        while tid in issued:
            n += 1
            tid = f"GLS-{area}-{n:03d}"
        reg["next"][area] = n + 1
        t["id"] = tid
        issued[tid] = {"title": t.get("title", ""), "issued": m.stamp(),
                       "change_set": Path(changes_path).name}
        new_ids.append(tid)
        seen.add(tid)
    if errors:
        sys.exit("IDs not assigned:\n  " + "\n  ".join(errors))
    out_changes = m.write_json(Path(changes_path).with_name("changes.assigned.json"), ch)
    out_reg = m.write_json(Path(changes_path).with_name(m.REGISTRY_NAME), reg)
    return out_changes, out_reg, new_ids


def mapping(master, out_dir):
    wb = openpyxl.load_workbook(master, read_only=True, data_only=True)
    tests = m.read_all_tests(wb[m.ALL_TESTS_TAB])
    wb.close()
    out = m.safe_out(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    legacy = [t for t in tests if t.get("legacy_ref")]
    with open(m.safe_out(out / "id-mapping.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["Legacy Ref", "Suite", "Zephyr Key", "Old title", "Status", "Replaced by", "Notes"])
        for t in legacy:
            w.writerow([t["legacy_ref"], t["suite"], t["key"], t["name"], t["status"],
                        " ".join(t["replaced_by"]), t["notes"]])
    to_archive = [t for t in tests if t["status"] == m.RETIRED and t["key"]]
    with open(m.safe_out(out / "archive-list.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["Zephyr Key", "Old title", "Suite", "Replaced by", "Reason / notes"])
        for t in to_archive:
            w.writerow([t["key"], t["name"], t["suite"], " ".join(t["replaced_by"]), t["notes"]])
    no_key = sum(1 for t in tests if t["status"] == m.RETIRED and not t["key"])
    return out / "id-mapping.csv", out / "archive-list.csv", len(to_archive), no_key


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("assign")
    a1.add_argument("changes", type=Path)
    a1.add_argument("--registry", type=Path)
    a2 = sub.add_parser("mapping")
    a2.add_argument("master", type=Path)
    a2.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.cmd == "assign":
        c, r, ids = assign(a.changes, a.registry)
        print(f"Assigned {len(ids)} new id(s): {', '.join(ids) or 'none'}")
        print(f"Change set with ids: {c}\nRegistry draft: {r}")
    else:
        f1, f2, n, no_key = mapping(a.master, a.out or a.master.parent)
        print(f"Mapping: {f1}\nArchive list: {f2} ({n} Zephyr key(s) to archive)")
        if no_key:
            print(f"Note: {no_key} retired test(s) have no Zephyr Key, so there is nothing to archive for them.")


if __name__ == "__main__":
    main()
