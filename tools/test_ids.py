"""GLASS test IDs: registry and assignment.

The registry (_test_id_registry.json) records every ID ever issued, so IDs are never
reused. The approved copy lives in glass/qa/glass-manual-test-plan/TestPlan/. This tool
reads it (or a newer draft) and writes updated drafts under ClaudeAIAgent/output.

Commands:
  assign  <changes.json> [--registry <file>]
      Fills missing test ids, writes them back into the change set (so re-runs and
      revisions keep them), and writes changes.assigned.json and an updated registry
      draft next to it. Tests that already have an id keep it.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

ID_RE = re.compile(r"^GLASS-(HP|AM|CV|ON|ST|GC)-(\d{3,})$")
REGISTRY_SCHEMA = "glass-test-id-registry/1"


def load_registry(path):
    if path and Path(path).is_file():
        reg = m.read_json(path)
        if reg.get("schema") != REGISTRY_SCHEMA:
            sys.exit(f"{path}: not a test ID registry")
        return reg
    return {"schema": REGISTRY_SCHEMA, "next": {}, "issued": {}}


def run_registry_path(changes_path):
    """The shared registry, work/_test_id_registry.json, when the change set sits in a suite folder under work/
    (or under output/ for the self-test); else None."""
    base = m.state_root(Path(changes_path).resolve().parent)
    for root in (m.WORK_ROOT.resolve(), m.OUTPUT_ROOT.resolve()):
        if base == root or root in base.parents:
            return base / m.REGISTRY_NAME
    return None


def default_registry_path(changes_path):
    """The run-wide registry, else one next to the change set, else the approved copy in glass/qa/glass-manual-test-plan."""
    run = run_registry_path(changes_path)
    if run and run.is_file():
        return run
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
        tid = f"GLASS-{area}-{n:03d}"
        while tid in issued:
            n += 1
            tid = f"GLASS-{area}-{n:03d}"
        reg["next"][area] = n + 1
        t["id"] = tid
        issued[tid] = {"title": t.get("title", ""), "issued": m.stamp(),
                       "change_set": Path(changes_path).name}
        new_ids.append(tid)
        seen.add(tid)
    if errors:
        sys.exit("IDs not assigned:\n  " + "\n  ".join(errors))
    if new_ids:
        # write the ids back into the change set too, so a re-run or a revision keeps them
        m.write_json(Path(changes_path), ch)
    out_changes = m.write_json(Path(changes_path).with_name("changes.assigned.json"), ch)
    # the updated registry goes back where it was read from (the run-wide file); a registry the user named is
    # written back to that file; otherwise it starts next to the change set
    named = Path(registry_path).resolve() if registry_path else None
    if named and any(named == r or r in named.parents for r in (m.OUTPUT_ROOT.resolve(), m.WORK_ROOT.resolve())):
        target = named
    else:
        target = run_registry_path(changes_path) or Path(changes_path).with_name(m.REGISTRY_NAME)
    out_reg = m.write_json(target, reg)
    return out_changes, out_reg, new_ids


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("assign")
    a1.add_argument("changes", type=Path)
    a1.add_argument("--registry", type=Path)
    a = ap.parse_args()
    c, r, ids = assign(a.changes, a.registry)
    print(f"Assigned {len(ids)} new id(s): {', '.join(ids) or 'none'}")
    print(f"Change set with ids: {c}\nRegistry draft: {r}")


if __name__ == "__main__":
    main()
