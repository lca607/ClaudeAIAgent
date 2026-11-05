---
name: qa-rewrite
description: >
  Rewrite the existing tests of ONE Glass suite (for example "Context Viewer") to the
  approved test-writing standard, propose additional tests for uncovered code
  behaviour, check them in the browser, and prepare the master Test Plan and Zephyr
  CSV drafts for approval. Every old test is rewritten, including Deferred ones, which
  stay Deferred. Old tests are retired and listed for archiving.
---

# Rewrite the tests of one suite

The suite is the text given after `/qa-rewrite`: Home page, Alarm Manager, Context Viewer,
Object Navigator, Settings or Glass Chat. If it does not match, list the suites and stop.

**Every old test is rewritten.** An old test is any test on the All Tests tab with a Legacy
Ref that is not Retired, whatever its status: Legacy, Pending approval or Deferred.
Deferred tests are rewritten in the new style like the others, and their rewrites stay
Deferred: never exported. Every Glass Chat test is Deferred.

Follow CLAUDE.md, the agent rules and `templates/test-writing-standard.md` (approved v1.1).
The change-set format is in `tools/CHANGESET.md`. Write everything under
`output/<run-id>/<suite>/` (spaces replaced by `_`). Never edit the Test Plan workbook
or the CSVs by hand: the tools produce them.

At each **STOP**, present the results and wait. Approval must name the specific items.

## Phase 0: Baseline, branch and master
1. Run `python tools/extract_workbook.py`. Read `branch_report.md`. If it has warnings,
   follow "Branch Awareness" (STOP 0) before going on.
2. Find the master workbook:
   - If `glass/docs/GlassTestingDocs/TestPlan/Glass_Test_Plan.xlsx` has no "All Tests" tab,
     it has not been migrated yet. Run `python tools/build_test_plan.py --migrate`, present
     `migration-report.md`, and **STOP**: the migration must be approved and copied into
     glass/docs before any rewrite.
   - Otherwise the master is that workbook, or the newest approved draft named by the user.
3. Read the suite's old tests on the All Tests tab (Legacy Ref, not Retired: status Legacy,
   Pending approval or Deferred; a Deferred test's Notes say why it is deferred), the
   Setup tab, the prior-decision files, and the suite's requirement rows in
   `baseline/requirements.md`.

## Phase 1: What the code does
For each requirement row and each old test of the suite:
1. Find the code: `Applications/glass-react/src/` and `Services/<Service>/WebComponents/src/`.
2. List every behaviour: states, conditions, validation rules, exact messages and labels,
   empty, loading, disconnected and error cases, and role differences. Record `file:line`.
3. Work out how a tester triggers each one (screen, control, data, how to create the
   condition). If no method is known, record "Setup method needed".
4. If the branch report shows the file differs from main, check main read-only as well.

Write `behaviour-inventory.md`: one row per behaviour, with requirement ID, code evidence,
trigger method, and the old tests that cover it today.

## Phase 2: Rewrite
1. Group the behaviours into tests: one function and one setup per test, several checks
   allowed (standard §3).
2. Write ONE one-time setup test for the suite (Label `Setup`, title
   `<Suite> setup: <what it creates> (run once)`), holding the step-by-step how-to for the
   shared data, consolidating the old-style setups (LS-xx on the Setup tab). Its precondition
   is sign-in only. Then define short setup profiles (SP-xx): sign-in account, browser, and
   "The setup test [GLS-xx-nnn] '<title>' has been run once: <what exists>". Use the
   documented test accounts (CLAUDE.md, Test Credentials).
   Reuse the approved Context Viewer sample
   (`output/2026-11-04_6f47ba2d/sample-context-viewer/changes.json`) as the style example.
3. Write the tests to `changes.json`: plain language, steps that say exactly how to exercise
   the code, an exact expected result per check, `replaces` listing the Legacy Refs each test
   replaces. Old tests that no longer make sense go in `retire`, with the reason.
4. Behaviours with no old test become **new** tests (`"new": true`), each with its risk ID
   and a short reason in `notes`.
5. Every old test of the suite (Legacy Ref, not Retired) must end up replaced by a GLS- test
   or retired with a reason. None may be left. If one cannot be rewritten (for example
   "Setup method needed"), present it at STOP 1 and ask: REWRITE AS PROVISIONAL / RETIRE /
   LEAVE FOR NOW. Only the user may leave an old test un-rewritten; record that in
   `decisions.md`.

## Phase 3: Check and walk through
1. Run `python tools/check_tests.py output/<run-id>/<suite>/changes.json --report <suite folder>/check-report.md`.
   Fix every ERROR. Re-run until it passes, or until 3 attempts, then list what is left.
   Explain any WARN you leave in place.
2. Walk each test in the browser (agent Browser rules). Confirm that the labels, steps and
   visible results match. Record `browser_check` per test: yes / partial / no / manual.
   Do not perform steps that create, change, delete, acknowledge or save data: mark them
   manual. Fix the tests where the app differs from what you wrote, or record a
   discrepancy if the app differs from the requirement.

## Phase 4: Drafts
1. `python tools/test_ids.py assign output/<run-id>/<suite>/changes.json`
2. `python tools/build_test_plan.py --apply output/<run-id>/<suite>/changes.assigned.json --master <master> --out output/<run-id>/<suite>/testplan`
3. `python tools/test_ids.py mapping output/<run-id>/<suite>/testplan/Glass_Test_Plan.xlsx`
4. `python tools/export_zephyr_csv.py --master output/<run-id>/<suite>/testplan/Glass_Test_Plan.xlsx`

## Phase 5: Review (STOP 1)
Present, for the suite:
- counts: old tests, rewritten into N tests, new tests, retired, steps before and after
- the "Rewrite progress" table from `zephyr/export-report.md`: "Left to rewrite" for the
  suite must be 0, or list only the tests the user chose to leave for now
- three old-vs-new examples, side by side
- the coverage matrix: requirement -> behaviour -> test, and behaviours left uncovered (with reason)
- the new tests and why each is needed
- the old-to-new mapping (`id-mapping.csv`)
- the checker result and the browser-check results
- open items: "Data needed" and "Setup method needed" flags, discrepancies

Ask for approval per test or group: APPROVE / REJECT / REVISE / DEFER (decide later; the
test stays Pending approval - this is not the Deferred status). Record the answers in
`decisions.md`. Revise and re-run Phases 3 and 4 for anything revised.

## Phase 6: Ready for export (STOP 2)
1. In `changes.json`, set approved tests to `"status": "Ready for export"`, except approved
   rewrites of Deferred tests and every Glass Chat test: set those to `"status": "Deferred"`
   (the tools refuse "Ready for export" for them). Leave rejected tests out; keep tests whose
   decision was put off (DEFER) as `Pending approval`.
2. Re-run Phase 4. The import CSV now holds the approved tests; `archive-list.csv` holds
   the old Zephyr keys to archive.
3. Present each file proposed for glass/docs (CLAUDE.md step 3): the master workbook, the
   section CSV, and `_test_id_registry.json`. Ask for approval per file.

## Phase 7: Copy approved files only
Back up the current file to `output/<run-id>/replaced/`, copy the approved draft, and log
it in `output/<run-id>/approval-log.md`. Then tell the user the next manual steps:
1. Import `zephyr/import/TestSuite_<Suite>.csv` into Zephyr.
2. Archive the keys in `zephyr/archive-list.csv` in Zephyr.
3. Give the new Zephyr keys back to the agent, so the tests can be marked Exported.
