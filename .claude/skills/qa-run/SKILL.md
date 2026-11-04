---
name: qa-run
description: >
  Run the full QA workflow for ONE Glass UI Area (for example "Alarm Manager"):
  baseline extraction, requirements and discrepancy analysis, approval gate,
  risk analysis, test-case drafting, coverage self-check, UX review in the
  browser, and an approval gate before anything is copied into glass/docs.
---

# QA Run for one UI Area

The UI Area is the text given after `/qa-run`. It must match a workbook tab:
Home page, Alarm Manager, Context Viewer, Object Navigator, Settings
(Glass Chat (Deferred) only if the user explicitly asks).
If it does not match, list the tabs and stop.

Follow CLAUDE.md and the senior-qa-analyst agent rules throughout. Every artifact
is a draft under `output/<run-id>/<area>/`, where `<area>` is the tab name with
spaces replaced by `_`. Nothing is written to glass/docs except through Phase 7.

Work through the phases in order. At each **STOP** gate, present the results
and wait for the user's reply. Do not continue on silence, general
acknowledgement, or "looks good". Approval must name the specific items.

## Phase 0: Baseline and context
1. Run `python tools/extract_workbook.py`. Note the run id and any WARNING lines it prints.
2. Read `output/<run-id>/baseline/branch_report.md`. Follow "Branch Awareness" in the
   agent file.

**STOP 0 (only if the branch report has warnings).** Before any analysis, tell the user:
the branch checked out and how far it is from main, the last fetch time, how many files
differ from main for this area (including `Services/*/WebComponents/` for this area), the
earlier derivation claims for this area whose evidence differs, and any uncommitted
workbook changes. Ask: continue on this branch, stop so the user can fetch or switch,
or also check main read-only. Record the answer in `decisions.md`.

3. Read `output/<run-id>/baseline/requirements.md` (your area's tab) and
   `changes_since_snapshot.md`.
4. Read the prior-decision files listed in the agent's "Prior Decisions" section.
   Collect every excluded, deferred or decided item for this area.
5. Read the area's existing tests: `glass/docs/GlassTestingDocs/TestPlan/csv/TestSuite_<Suite>.csv`
   (see `templates/zephyr-import-notes.md` for the name mapping).
6. Read the area's claims in the latest `_req_derivation_*.json`. Run
   `git -C C:/Users/lca/Repos/glass diff --stat <codebase_basis> HEAD` to see which
   evidence files changed since that derivation.
7. Write `run-manifest.md`: run id, Glass branch and HEAD, main commit compared, ahead and
   behind counts, last fetch time, workbook SHA-256, files read, and what was excluded
   and why.

## Phase 1: Requirements and discrepancy analysis
Use the requirements-analysis and discrepancy-analysis skills.
- Check every requirement row of this area against the code. UI code is in two places:
  the shell app under `Applications/glass-react/src/`, and each service's own screens
  under `Services/<Service>/WebComponents/src/` (for example
  `Services/Glass.AlarmManager.Service/WebComponents/`). Search both with Grep/Glob.
- Re-verify derivation claims whose evidence changed. Reuse unchanged CONFIRMED claims,
  saying that you reused them.
- For every claim whose evidence file differs from main (see `branch_report.md`), also
  check main's version read-only if the user chose that at STOP 0. Record any
  difference as a Branch Discrepancy.
- Write `requirements-analysis.md` (one line per requirement ID with classification and
  evidence `file:line`), `candidates.md` (CR-n format from the skill) and
  `discrepancies.md`.
- Skip anything already excluded or decided (Phase 0, step 3).

**STOP 1.** Present a summary table of candidates and discrepancies. For each, ask for
APPROVE / REJECT / REVISE / DEFER. Record every answer in `decisions.md` with the exact
wording approved. Approved candidates become drafts of workbook changes, not workbook edits.

## Phase 2: Risk analysis
Use the risk-based-planning skill. Write `risk-register.md` (R-n IDs, C/H/M/L priority).
Include the risks from open discrepancies and deferred candidates.

## Phase 3: Test cases
Use the test-case-design skill, `templates/test-writing-standard.md` and
`templates/zephyr-import-notes.md`.
- Write new tests only to `test-cases/TestSuite_<Suite>.csv` (template header, UTF-8 with BOM).
- Do not duplicate a test already in the existing CSV. Do not create excluded tests.
- Tests that depend on an unapproved candidate go in `test-cases/provisional.md`,
  not in the CSV.
- Write `traceability.csv` with the columns: Test Name, Requirement IDs, CR IDs, Risk IDs, Status
  (approved-basis / provisional).

## Phase 4: Coverage self-check
Use the coverage-review skill on your own output and write `coverage-review.md`.
Tell the user that an independent review is stronger: in a fresh chat, run the
coverage-review skill against `output/<run-id>/<area>/` without this run's reasoning.

## Phase 5: UX review in the browser
Use the ux-analysis skill and follow "Browser rules for UX review" in the agent file.
- Sign in with the documented test account (CLAUDE.md, "Test Credentials").
- Walk the area's items in the order of the workbook rows. Screenshot each finding to
  `output/<run-id>/<area>/ux/`.
- Do not create, change, delete, acknowledge or save anything without asking first.
- Write `ux-suggestions.md` using the GlassUXSuggestions columns: ID, UI Area, Item,
  Field affected, Steps to see it, Severity, What happens now, Why it is a problem,
  What to do, Where in the code, Covered by, Verified against.
- Do not repeat findings already in GlassUXSuggestions.xlsx. For existing findings of
  this area that have "Tester comments", propose one action per finding.

## Phase 6: Summary
Write `summary.md`: what was produced, counts, open questions, blocked/provisional items,
and what was not assessed and why.

**STOP 2.** Present each draft file that is proposed for glass/docs, as CLAUDE.md
step 3 requires: draft path, destination, new or replacing, and a summary of the
differences. Ask for approval per file.

## Phase 7: Copy approved drafts only
For each approved file only: back up the current file to `output/<run-id>/replaced/`,
copy the draft, and log it in `output/<run-id>/approval-log.md`. Each copy will
trigger a permission prompt. Report exactly what was copied, then stop.
