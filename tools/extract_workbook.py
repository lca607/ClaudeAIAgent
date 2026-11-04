"""Read-only extractor for the Glass requirements baseline.

Reads every tab of  Glass Application Directory.xlsx  and writes a frozen copy
the QA agent can read with ordinary text tools:

    output/<run-id>/baseline/requirements.json   machine-readable, with metadata
    output/<run-id>/baseline/requirements.md     human-readable, one section per tab
    output/<run-id>/baseline/changes_since_snapshot.md
                                                 rows added / removed / changed vs
                                                 TestPlan/_req_snapshot_latest.json
    output/<run-id>/baseline/branch_report.md / .json
                                                 how the checked-out Glass branch
                                                 differs from main (tools/branch_report.py)

<run-id> = YYYY-MM-DD_<Glass short HEAD sha>   (CLAUDE.md, Draft and Approval Workflow)

The workbook and the Glass repo are only READ. Nothing is written outside
ClaudeAIAgent/output.

Requirement IDs are  "<Tab>|<n>"  where n is the 1-based data-row number on that
tab, matching the "<Tab>|<n>|<claim>" ids used in TestPlan/_req_derivation_*.json.
They are POSITIONAL: inserting or deleting a workbook row renumbers the rows below
it. Each row also carries a content fingerprint so a renumbered row can be matched.

Usage:
    python tools/extract_workbook.py                 # defaults below
    python tools/extract_workbook.py --workbook <path.xlsx> --out <dir>
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))   # works under python -I too
import branch_report  # noqa: E402

DEFAULT_WORKBOOK = Path(r"C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx")
AGENT_ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["UI Area", "Area Section", "Item", "Secondary Item",
           "PreCondition", "Action", "Secondary Action", "Requirements"]
MATCH_KEY = ["Area Section", "Item", "Secondary Item", "PreCondition", "Action", "Secondary Action"]


def clean(v):
    """Cell value -> trimmed text; non-breaking-space-only cells count as empty."""
    if v is None:
        return ""
    return str(v).replace("\xa0", " ").strip()


def git(repo, *args):
    try:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def find_repo_root(start):
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    return None


def read_workbook(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    tabs, problems = {}, []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        header = [clean(c) for c in (rows[0] if rows else [])]
        if header[:len(COLUMNS)] != COLUMNS:
            problems.append(f"Tab '{ws.title}': header {header} does not match the expected columns {COLUMNS}")
        out, n = [], 0
        for excel_row, r in enumerate(rows[1:], start=2):
            vals = [clean(c) for c in r][:len(COLUMNS)] + [""] * (len(COLUMNS) - len(r))
            if not any(vals):
                continue
            n += 1
            rec = dict(zip(COLUMNS, vals))
            fp = hashlib.sha256("\x1f".join(vals).encode("utf-8")).hexdigest()[:12]
            out.append({"id": f"{ws.title}|{n}", "excel_row": excel_row, "fingerprint": fp, **rec})
        tabs[ws.title] = out
    wb.close()
    return tabs, problems


def key_of(row):
    return tuple(clean(row.get(k, "")) for k in MATCH_KEY)


def diff_against_snapshot(tabs, snapshot):
    lines = []
    for tab in sorted(set(tabs) | set(snapshot)):
        cur = {key_of(r): r for r in tabs.get(tab, [])}
        old = {key_of(r): r for r in snapshot.get(tab, [])}
        added = [cur[k] for k in cur if k not in old]
        removed = [old[k] for k in old if k not in cur]
        changed = [(old[k], cur[k]) for k in cur if k in old
                   and clean(old[k].get("Requirements")) != clean(cur[k].get("Requirements"))]
        if not (added or removed or changed):
            lines.append(f"## {tab}\nNo changes.\n")
            continue
        lines.append(f"## {tab}\nAdded: {len(added)} | Removed: {len(removed)} | Requirements text changed: {len(changed)}\n")
        for r in added:
            lines.append(f"- ADDED `{r['id']}` {r['Area Section']} / {r['Item']} {('/ ' + r['Secondary Item']) if r['Secondary Item'] else ''}")
        for r in removed:
            lines.append(f"- REMOVED {clean(r.get('Area Section'))} / {clean(r.get('Item'))} {('/ ' + clean(r.get('Secondary Item'))) if clean(r.get('Secondary Item')) else ''}")
        for o, c in changed:
            lines.append(f"- CHANGED `{c['id']}` {c['Area Section']} / {c['Item']}\n  - was: {clean(o.get('Requirements'))}\n  - now: {c['Requirements']}")
        lines.append("")
    return lines


def md_cell(s):
    return s.replace("|", "\\|").replace("\n", "<br>")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    ap.add_argument("--out", type=Path, default=None,
                    help="output folder (default: ClaudeAIAgent/output/<run-id>/baseline)")
    a = ap.parse_args()

    wbp = a.workbook.resolve()
    if not wbp.is_file():
        sys.exit(f"Workbook not found: {wbp}")
    repo = find_repo_root(wbp.parent)
    sha = git(repo, "rev-parse", "--short", "HEAD") if repo else "unknown"
    meta = {
        "workbook": str(wbp),
        "workbook_sha256": hashlib.sha256(wbp.read_bytes()).hexdigest(),
        "workbook_modified": dt.datetime.fromtimestamp(wbp.stat().st_mtime).isoformat(timespec="seconds"),
        "glass_repo": str(repo) if repo else "not found",
        "glass_branch": git(repo, "rev-parse", "--abbrev-ref", "HEAD") if repo else "unknown",
        "glass_head": git(repo, "rev-parse", "HEAD") if repo else "unknown",
        "glass_version_json": "unknown",
        "workbook_has_uncommitted_changes": None,
        "extracted_at": dt.datetime.now().isoformat(timespec="seconds"),
        "id_scheme": "<Tab>|<n> = 1-based data-row number on that tab; positional, see fingerprint",
    }
    if repo:
        vj = repo / "version.json"
        if vj.is_file():
            try:
                meta["glass_version_json"] = json.loads(vj.read_text(encoding="utf-8")).get("version", "unknown")
            except ValueError:
                pass
        rel = wbp.relative_to(repo).as_posix()
        meta["workbook_has_uncommitted_changes"] = bool(git(repo, "status", "--porcelain", "--", rel))

    run_id = f"{dt.date.today().isoformat()}_{sha}"
    out = (a.out or AGENT_ROOT / "output" / run_id / "baseline").resolve()
    if not str(out).lower().startswith(str((AGENT_ROOT / "output").resolve()).lower()):
        sys.exit(f"Refusing to write outside ClaudeAIAgent/output: {out}")
    out.mkdir(parents=True, exist_ok=True)

    tabs, problems = read_workbook(wbp)
    total = sum(len(v) for v in tabs.values())

    (out / "requirements.json").write_text(json.dumps(
        {"meta": meta, "problems": problems,
         "counts": {t: len(v) for t, v in tabs.items()}, "total_rows": total, "tabs": tabs},
        indent=2, ensure_ascii=False), encoding="utf-8")

    md = [f"# Requirements baseline: Glass Application Directory",
          "",
          f"- Run id: `{run_id}`",
          f"- Glass branch / HEAD: `{meta['glass_branch']}` / `{meta['glass_head']}` (version.json: `{meta['glass_version_json']}`)",
          f"- Workbook SHA-256: `{meta['workbook_sha256']}` (modified {meta['workbook_modified']})",
          f"- Workbook has uncommitted changes in Glass: **{meta['workbook_has_uncommitted_changes']}**",
          f"- Extracted: {meta['extracted_at']}",
          f"- Rows: {total} ({', '.join(f'{t}: {len(v)}' for t, v in tabs.items())})",
          "",
          "IDs are positional (`<Tab>|<n>`). Inserting a row in the workbook renumbers the rows below it.",
          ""]
    if problems:
        md += ["## Problems found while reading", *[f"- {p}" for p in problems], ""]
    for tab, rows in tabs.items():
        md += [f"## {tab} ({len(rows)} rows)", "",
               "| ID | Area Section | Item | Secondary Item | PreCondition | Action | Secondary Action | Requirements |",
               "|---|---|---|---|---|---|---|---|"]
        md += ["| " + " | ".join([f"`{r['id']}`"] + [md_cell(r[c]) for c in COLUMNS[1:]]) + " |" for r in rows]
        md.append("")
    (out / "requirements.md").write_text("\n".join(md), encoding="utf-8")

    snap = wbp.parent / "TestPlan" / "_req_snapshot_latest.json"
    if snap.is_file():
        snapshot = json.loads(snap.read_text(encoding="utf-8"))
        lines = ["# Changes since the last snapshot",
                 "",
                 f"Compared with `{snap}`. Rows are matched on Area Section, Item, Secondary Item, "
                 "PreCondition, Action and Secondary Action. A row whose match fields changed shows "
                 "as one REMOVED plus one ADDED.",
                 ""] + diff_against_snapshot(tabs, snapshot)
        (out / "changes_since_snapshot.md").write_text("\n".join(lines), encoding="utf-8")

    branch = None
    if repo:
        branch = branch_report.build(repo, wbp)
        branch_report.write(branch, out)

    print(f"Run id: {run_id}")
    print(f"Rows extracted: {total}  " + ", ".join(f"{t}={len(v)}" for t, v in tabs.items()))
    print(f"Problems: {len(problems)}")
    if branch:
        print(f"Branch '{branch['branch']}' vs {branch.get('base_ref')}: "
              f"{branch.get('ahead')} ahead, {branch.get('behind')} behind")
        for w in branch["warnings"]:
            print(f"WARNING: {w}")
        if branch["warnings"]:
            print("See branch_report.md. Tell the user about these warnings before analysing.")
    print(f"Written to: {out}")


if __name__ == "__main__":
    main()
