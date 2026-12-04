"""Read the candidate requirements and discrepancies of every suite, so the Test Plan's Requirements Suggestions tab
shows all of them with their decision.

Source: work/suites/<Suite>/candidate-requirements.md (the wording as Glass Application Directory rows) and the
Approved table of work/suites/<Suite>/decisions.md. A candidate keeps its CR-n or DS-n id until it is added to the
Glass Application Directory (only then does it get an RQ id). Nothing here is added to the Directory.

Decision shown for each:
  Approved ...       the user approved the wording (with the chosen option, if there is one)
  Not approved       the user rejected it
  Deferred           the user postponed it
  Open - decision required   no decision yet
The column "Applied to Glass Application Directory" stays "Not applied" until the user approves adding it.

Usage:
  python tools/requirement_candidates.py     (prints the count per suite and decision)
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import testplan_model as m  # noqa: E402

TAB_OF = {"Context_Viewer": "Context Viewer", "Home_page": "Home page", "Alarm_Manager": "Alarm Manager",
          "Object_Navigator": "Object Navigator", "Settings": "Settings", "Glass_Chat": "Glass Chat (Deferred)"}
KEY = re.compile(r"^- (?:\*\*)?([A-Za-z][A-Za-z ,()/\-]*?)(?::\*\*|:)\s*(.*)$")
ID = re.compile(r"(CR|DS)-(\d+)")


def decisions(dec_md):
    """{'CR-6': 'Approved (option A)', ...} from the Approved table, plus deferred and not-approved rows."""
    out = {}
    if not dec_md.is_file():
        return out
    text = dec_md.read_text(encoding="utf-8")
    approved = re.search(r"(?ms)^## Approved\n(.*?)(?=^## |\Z)", text)
    for row in (approved.group(1).split("\n") if approved else []):
        cells = [c.strip() for c in row.split("|")[1:-1]] if row.startswith("|") else []
        if len(cells) < 2:
            continue
        verdict = ("Not approved" if re.search(r"(?i)not approved|rejected", cells[1])
                   else "Dropped" if re.search(r"(?i)^dropped", cells[1]) else "Approved")
        ids = []
        for mm in re.finditer(r"((?:CR|DS))-(\d+)(?:\s+to\s+(?:(?:CR|DS)-)?(\d+))?(?:\s*\(([^)]*)\))?", cells[0]):
            lo = int(mm.group(2))
            hi = int(mm.group(3)) if mm.group(3) else lo
            for n in range(lo, hi + 1):
                ids.append((f"{mm.group(1)}-{n}", mm.group(4) or ""))
        for cid, note in ids:
            opt = re.search(r"(?i)option\s*\(?([ab])\)?", note + " " + (cells[0] if len(ids) == 1 else ""))
            out[cid] = verdict if verdict != "Approved" or not opt else f"Approved (option {opt.group(1).upper()})"
    for row in text.split("\n"):                       # deferred rows in the open-decision tables
        cells = [c.strip() for c in row.split("|")[1:-1]] if row.startswith("|") else []
        if len(cells) >= 2 and re.search(r"(?i)\bdeferred\b", cells[1] + " " + (cells[2] if len(cells) > 2 else "")):
            for mm in re.finditer(r"(?:CR|DS)-\d+", cells[0]):
                out.setdefault(mm.group(0), "Deferred")
    return out


def parse(md_text):
    """One dict per CR-n / DS-n section."""
    entries = []
    for sec in re.split(r"(?m)^(?=## )", md_text):
        head = re.match(r"## ((?:CR|DS)-\d+)", sec)
        if not head:
            continue
        fields, last = {}, None
        for line in sec.split("\n")[1:]:
            km = KEY.match(line)
            if km and not line.startswith("  "):
                last = km.group(1).strip()
                fields.setdefault(last, [])
                if km.group(2):
                    fields[last].append(km.group(2).strip())
            elif line.startswith("  - ") and last:
                fields[last].append(line.strip()[2:].strip())
        get = lambda *names: "\n".join(v for k, vs in fields.items() for v in vs if k.startswith(names))
        req = get("Requirements", "Option", "Resolution options")
        entries.append({"id": head.group(1), "fields": fields, "requirements": req,
                        "decision_line": get("Decision")})
    return entries


def load(work_root=None):
    """All candidates as Requirements Suggestions entries (same fields as the suggestions log)."""
    root = m.suites_dir(work_root or m.WORK_ROOT)
    out = []
    for folder, tab in TAB_OF.items():
        md = root / folder / "candidate-requirements.md"
        if not md.is_file():
            continue
        decided = decisions(root / folder / "decisions.md")
        for e in parse(md.read_text(encoding="utf-8")):
            f = e["fields"]
            one = lambda *n: " ".join(v for k, vs in f.items() for v in vs if k in n).strip()
            change = one("Change") or "Discrepancy"
            tabname = tab
            mm = re.search(r"to ([A-Za-z() ]+)\|", change)
            if mm:
                tabname = mm.group(1).strip()
            dl = e["decision_line"]
            verdict = decided.get(e["id"])
            if not verdict and re.search(r"Approved", dl):
                verdict = dl.strip().rstrip(".")
            decision = verdict or "Open - decision required"
            wording = one("Wording it replaces") or one("Source A")
            evidence = one("Code evidence") or one("Source B", "Conflict", "Statement")
            out.append({"id": e["id"], "requirements_sheet": tabname, "change": change,
                        "ui_area": one("UI Area"), "area_section": one("Area Section"), "item": one("Item"),
                        "secondary_item": one("Secondary Item"), "precondition": one("PreCondition"),
                        "action": one("Action"), "secondary_action": one("Secondary Action"),
                        "requirements": e["requirements"], "current_wording_replaced": wording,
                        "evidence": evidence, "decision": decision})
    return out


if __name__ == "__main__":
    entries = load()
    by = Counter((e["requirements_sheet"], e["decision"].split(" (")[0]) for e in entries)
    print(f"{len(entries)} candidates and discrepancies")
    for k, v in sorted(by.items()):
        print(f"  {k[0]}: {k[1]} {v}")
