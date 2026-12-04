"""List every expected result that states message behavior, with the source that supports it.

A result may state what a message says or what Glass tells the user only if one of these supports it:
  workbook   a requirement row named by the test's requirement_ids says it (quoted text or most of its words)
  code       a quoted text in the result is in the Glass source (read only)
  approved   the test is listed under an approved candidate requirement or discrepancy
Results with none of these have no source: they are rewritten to "Record what the screen shows" plus the
silent-failure line. The report lists every result and its source and puts the results with no source first.

Usage:
  python tools/results_review.py work
Writes work/results-review.md.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

GLASS = str(m.DOCS_TESTPLAN.parents[2])   # the Glass checkout, read only
MSG = re.compile(r"(?i)(a message (says|tells|reads|shows|on the)|clear (error )?message|tells the user|is told|says that|natural end|"
                 r"clear streaming|the (tab|line|window|pane|dialog|pop-up window) says|says the |are told|is reported)")
QUOTE = re.compile(r"'([^']{8,}?)'")
STOP = set("the a an and or of to in on is are was be it its that this with for from by at as not no only each every when after before while "
           "than then which who has have had will can may must should does do did into onto out up down over under again still also".split())
_code_cache = {}


def in_code(text):
    key = text.replace("…", "").replace("...", "").strip()
    if len(key) < 6:
        return False
    if key not in _code_cache:
        r = subprocess.run([m.git_exe(), "-C", GLASS, "grep", "-q", "-F", "-e", key, "--", "*.ts", "*.tsx", "*.cs", "*.json"],
                           capture_output=True)
        _code_cache[key] = r.returncode == 0
    return _code_cache[key]


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def test_ids(text):
    ids, suite = [], None
    for tok in re.findall(r"GLASS-([A-Z]{2})-(\d{3})|\b(\d{3})\b|\bto\b", text):
        pass
    for mm in re.finditer(r"GLASS-([A-Z]{2})-(\d{3})(?:\s+to\s+(?:GLASS-[A-Z]{2}-)?(\d{3}))?|(?<![\w-])(\d{3})(?![\w-])", text):
        if mm.group(1):
            suite = mm.group(1)
            lo = int(mm.group(2))
            hi = int(mm.group(3)) if mm.group(3) else lo
            ids += [f"GLASS-{suite}-{n:03d}" for n in range(lo, hi + 1)]
        elif suite:
            ids.append(f"GLASS-{suite}-{int(mm.group(4)):03d}")
    return ids


def approved_ids(decisions_md):
    """CR and DS ids in the Approved table of decisions.md, ranges like 'CR-401 to CR-408' expanded."""
    text = decisions_md.read_text(encoding="utf-8")
    sec = re.search(r"(?ms)^## Approved\n(.*?)(?=^## |\Z)", text)
    ids = set()
    if not sec:
        return ids
    for row in sec.group(1).split("\n"):
        if re.search(r"(?i)not approved|rejected", row):
            continue
        first = row.split("|")[1] if row.startswith("|") and row.count("|") > 2 else ""
        for mm in re.finditer(r"((?:CR|DS))-(\d+)(?:\s+to\s+(?:(?:CR|DS)-)?(\d+))?", first):
            lo = int(mm.group(2))
            hi = int(mm.group(3)) if mm.group(3) else lo
            ids |= {f"{mm.group(1)}-{n}" for n in range(lo, hi + 1)}
    return ids


def approved_map(run):
    out = {}
    for sd in m.suites_dir(run).iterdir():
        md, dec, chg = sd / "candidate-requirements.md", sd / "decisions.md", sd / "changes.json"
        if not (md.is_file() and dec.is_file() and chg.is_file()):
            continue
        ok = approved_ids(dec)
        titles = {t["title"]: t["id"] for t in m.read_json(chg)["tests"] if t.get("id")}
        for sec in re.split(r"(?m)^(?=## )", md.read_text(encoding="utf-8")):
            head = re.match(r"## ((?:CR|DS)-\d+)", sec)
            if not head or head.group(1) not in ok:
                continue
            tl = re.search(r"(?m)^- (?:\*\*)?Tests(?: affected)?:(?:\*\*)? (.*)$", sec)
            if not tl:
                continue
            hit = set(test_ids(tl.group(1)))
            for part in re.split(r";\s*", tl.group(1)):
                name = part.strip().rstrip(".")
                for title, tid in titles.items():
                    if title == name or (len(name) > 15 and title.startswith(name)):
                        hit.add(tid)
            for t in hit:
                out.setdefault(t, []).append(head.group(1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", type=Path)
    a = ap.parse_args()
    run = m.safe_out(a.run)
    req = {}
    for tab, rows in m.read_json(run / "baseline" / "requirements.json")["tabs"].items():
        for r in rows:
            req[r["id"]] = " ".join(str(v) for k, v in r.items() if k not in ("id", "excel_row", "fingerprint"))
    approved = approved_map(run)
    results = []
    for chg in sorted(m.suites_dir(run).glob("*/changes.json")):
        for t in m.read_json(chg)["tests"]:
            for i, s in enumerate(t["steps"], 1):
                for line in s["expected"].split("\n"):
                    if line.startswith("If ") or not MSG.search(line):
                        continue
                    body = re.sub(r"^(Objective \d+|Setup step):\s*", "", line)
                    src = None
                    texts = " ".join(req.get(r, "") for r in t.get("requirement_ids", []))
                    quotes = QUOTE.findall(body)
                    bw = words(QUOTE.sub("", body))
                    if any(q in texts for q in quotes) or (texts and bw and len(bw & words(texts)) >= max(4, int(0.6 * len(bw)))):
                        src = "workbook"
                    if not src and any(in_code(q) for q in quotes):
                        src = "code"
                    if not src and t["id"] in approved:
                        src = "approved " + ", ".join(sorted(set(approved[t["id"]])))
                    results.append((t["id"], i, t["status"], line, src or "none"))
    none = [r for r in results if r[4] == "none"]
    by = {}
    for r in results:
        k = r[4].split()[0]
        by[k] = by.get(k, 0) + 1
    out = ["# Results review", "", f"{len(results)} results state message behavior. Sources: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())), ""]
    out += [f"## No source ({len(none)})", "", "| Test | Step | Status | Result | "]
    out += ["|---|---|---|---|"] + [f"| {t} | {i} | {st} | {l} |" for t, i, st, l, _ in none]
    out += ["", "## With a source", "", "| Test | Step | Source | Result |", "|---|---|---|---|"]
    out += [f"| {t} | {i} | {src} | {l} |" for t, i, st, l, src in results if src != "none"]
    m.write_textfile(run / "results-review.md", "\n".join(out) + "\n")
    print(f"{len(results)} results; sources: {by}; no source: {len(none)}")


if __name__ == "__main__":
    main()
