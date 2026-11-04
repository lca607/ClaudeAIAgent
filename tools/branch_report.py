"""Read-only report: how the checked-out Glass branch differs from main.

Writes  branch_report.md  and  branch_report.json  into the given output folder and
returns the report as a dict. Called by extract_workbook.py on every run; can also
be run on its own:

    python tools/branch_report.py [--out <folder under ClaudeAIAgent/output>]

Compares against origin/main when it exists (falls back to local main). Uses only
read-only repository queries. It does NOT fetch, so the comparison is only as fresh
as the user's last fetch; the report shows when that was.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

DEFAULT_WORKBOOK = Path(r"C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx")
AGENT_ROOT = Path(__file__).resolve().parent.parent
AREAS = ["Applications/glass-react/src", "Services", "Translators", "Libraries",
         "SharedComponents", "docs/GlassTestingDocs"]
FETCH_STALE_DAYS = 7
LIST_LIMIT = 60
EVIDENCE_PATH = re.compile(r"((?:Applications|Services|Translators|Libraries|SharedComponents|WebClients)"
                           r"/[\w./-]+\.(?:tsx?|jsx?|cs|json|ya?ml|sql|css|scss))")


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else None


def _lines(s):
    return [x for x in (s or "").splitlines() if x.strip()]


def _changed(repo, spec, path):
    return _lines(_git(repo, "diff", "--name-status", spec, "--", path))


def build(repo, workbook=None):
    repo = Path(repo)
    branch = _git(repo, "branch", "--show-current") or "(detached HEAD)"
    head = _git(repo, "rev-parse", "HEAD")
    base_ref = next((r for r in ("origin/main", "main")
                     if _git(repo, "rev-parse", "--verify", "-q", r)), None)
    rep = {"generated": dt.datetime.now().isoformat(timespec="seconds"), "branch": branch,
           "head": head, "base_ref": base_ref, "warnings": [], "areas": {}}
    if not base_ref:
        rep["warnings"].append("No main or origin/main branch found: cannot compare with main.")
        return rep

    rep["base_sha"] = _git(repo, "rev-parse", base_ref)
    rep["merge_base"] = _git(repo, "merge-base", "HEAD", base_ref)
    ahead, behind = (int(x) for x in (_git(repo, "rev-list", "--left-right", "--count",
                                           f"HEAD...{base_ref}") or "0 0").split())
    rep.update(ahead=ahead, behind=behind)
    if base_ref == "origin/main" and _git(repo, "rev-parse", "--verify", "-q", "main"):
        la, lb = (int(x) for x in (_git(repo, "rev-list", "--left-right", "--count",
                                        "main...origin/main") or "0 0").split())
        rep["local_main_vs_origin"] = {"ahead": la, "behind": lb}

    fh = repo / ".git" / "FETCH_HEAD"
    if fh.is_file():
        last = dt.datetime.fromtimestamp(fh.stat().st_mtime)
        rep["last_fetch"] = last.isoformat(timespec="minutes")
        rep["last_fetch_age_days"] = (dt.datetime.now() - last).days
    else:
        rep["last_fetch"], rep["last_fetch_age_days"] = None, None

    on_main = branch == "main" and ahead == 0 and behind == 0
    if not on_main:
        rep["warnings"].append(f"Checked out '{branch}', not main.")
    if behind:
        rep["warnings"].append(f"'{branch}' is {behind} commit(s) behind {base_ref}: "
                               "behaviour on main may differ from what is analysed.")
    if ahead:
        rep["warnings"].append(f"'{branch}' has {ahead} commit(s) not on {base_ref}: "
                               "it contains changes that main does not have.")
    if rep["last_fetch_age_days"] is None or rep["last_fetch_age_days"] > FETCH_STALE_DAYS:
        rep["warnings"].append(f"Last fetch: {rep['last_fetch'] or 'never'}. {base_ref} may be "
                               "out of date; the user should fetch before relying on this report.")

    mb = rep["merge_base"]
    for area in AREAS:
        on_main_side = _changed(repo, f"{mb}..{rep['base_sha']}", area)   # changed on main since branching
        on_branch_side = _changed(repo, f"{mb}..HEAD", area)              # changed on the branch since branching
        rep["areas"][area] = {"changed_on_main": on_main_side, "changed_on_branch": on_branch_side}

    status = _lines(_git(repo, "status", "--porcelain"))
    docs = [s for s in status if "docs/GlassTestingDocs" in s]
    rep["uncommitted"] = {"total": len(status), "in_GlassTestingDocs": docs}
    if status:
        rep["warnings"].append(f"{len(status)} uncommitted change(s) in the Glass working tree "
                               f"({len(docs)} under docs/GlassTestingDocs).")

    if workbook:
        rel = Path(workbook).resolve().relative_to(repo.resolve()).as_posix()
        differs_committed = _git(repo, "diff", "--name-only", rep["base_sha"], "HEAD", "--", rel)
        differs_local = _git(repo, "status", "--porcelain", "--", rel)
        rep["workbook"] = {"path": rel, "differs_from_main_in_commits": bool(differs_committed),
                           "has_uncommitted_changes": bool(differs_local)}
        if differs_committed:
            rep["warnings"].append(f"The requirements workbook differs between '{branch}' and {base_ref}.")
        if differs_local:
            rep["warnings"].append("The requirements workbook has uncommitted local changes: "
                                   "the baseline is the working copy, not a committed version.")

        # earlier derivation claims whose evidence files differ between the branch and main
        derivs = sorted(Path(workbook).parent.glob("TestPlan/_req_derivation_*.json"))
        changed_files = {line.split("\t")[-1] for a in rep["areas"].values()
                         for line in a["changed_on_main"] + a["changed_on_branch"]}
        if derivs and changed_files:
            claims = json.loads(derivs[-1].read_text(encoding="utf-8")).get("claims", [])
            hit = [{"id": c.get("id"), "file": p} for c in claims
                   for p in set(EVIDENCE_PATH.findall(c.get("evidence", ""))) if p in changed_files]
            rep["derivation_claims_affected"] = {"file": derivs[-1].name, "claims": hit}
            if hit:
                rep["warnings"].append(f"{len(hit)} earlier derivation claim(s) cite files that differ "
                                       f"between '{branch}' and {base_ref}.")
    return rep


def to_markdown(rep):
    md = ["# Branch report: checked-out Glass branch vs main", "",
          f"- Generated: {rep['generated']}",
          f"- Checked out: `{rep['branch']}` at `{(rep.get('head') or '')[:10]}`",
          f"- Compared with: `{rep.get('base_ref')}` at `{(rep.get('base_sha') or '')[:10]}` "
          f"(merge base `{(rep.get('merge_base') or '')[:10]}`)",
          f"- Commits: **{rep.get('ahead', '?')} ahead**, **{rep.get('behind', '?')} behind**",
          f"- Last fetch: {rep.get('last_fetch') or 'never'}"]
    if "local_main_vs_origin" in rep:
        l = rep["local_main_vs_origin"]
        md.append(f"- Local `main` vs `origin/main`: {l['ahead']} ahead, {l['behind']} behind")
    md += ["", "## Warnings", *([f"- ⚠️ {w}" for w in rep["warnings"]] or ["- None: on current main."]), ""]
    md += ["## Differences by area", "",
           "| Area | Changed on main since branching | Changed on this branch since branching |",
           "|---|---|---|"]
    for area, a in rep["areas"].items():
        md.append(f"| `{area}` | {len(a['changed_on_main'])} | {len(a['changed_on_branch'])} |")
    for area, a in rep["areas"].items():
        for side, label in (("changed_on_main", "on main only"), ("changed_on_branch", "on this branch only")):
            if a[side]:
                md += ["", f"### `{area}`: changed {label} ({len(a[side])})",
                       *[f"- `{x}`" for x in a[side][:LIST_LIMIT]]]
                if len(a[side]) > LIST_LIMIT:
                    md.append(f"- ... {len(a[side]) - LIST_LIMIT} more (see branch_report.json)")
    d = rep.get("derivation_claims_affected")
    if d and d["claims"]:
        md += ["", f"## Earlier derivation claims citing files that differ ({d['file']})",
               *[f"- `{c['id']}`: `{c['file']}`" for c in d["claims"][:LIST_LIMIT]]]
    u = rep.get("uncommitted")
    if u and u["in_GlassTestingDocs"]:
        md += ["", "## Uncommitted changes under docs/GlassTestingDocs",
               *[f"- `{x}`" for x in u["in_GlassTestingDocs"]]]
    md += ["", "Status codes: A added, M modified, D deleted, R renamed."]
    return "\n".join(md) + "\n"


def write(rep, out):
    out = Path(out).resolve()
    if not str(out).lower().startswith(str((AGENT_ROOT / "output").resolve()).lower()):
        raise SystemExit(f"Refusing to write outside ClaudeAIAgent/output: {out}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "branch_report.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "branch_report.md").write_text(to_markdown(rep), encoding="utf-8")


def find_repo_root(start):
    for p in [Path(start), *Path(start).parents]:
        if (p / ".git").exists():
            return p
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    ap.add_argument("--out", type=Path, default=AGENT_ROOT / "output" / "branch-check")
    a = ap.parse_args()
    root = find_repo_root(a.workbook.parent)
    if not root:
        raise SystemExit("Glass repo not found from the workbook path.")
    r = build(root, a.workbook)
    write(r, a.out)
    print(f"Branch '{r['branch']}' vs {r.get('base_ref')}: {r.get('ahead')} ahead, {r.get('behind')} behind")
    for w in r["warnings"]:
        print(f"WARNING: {w}")
    print(f"Written to: {Path(a.out).resolve()}")
