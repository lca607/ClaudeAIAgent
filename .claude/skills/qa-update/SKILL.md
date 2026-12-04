---
name: qa-update
description: Update the Test Plan for one Glass branch or after new Glass code - compare the code with the approved plan, revise affected tests, add tests for new or changed behavior, and prepare the drafts for approval. Also proposes candidate requirements and discrepancies for the Glass Application Directory; nothing is added without approval.
---

# Update the tests for a branch or a code change

The scope is the text given after `/qa-update`: one suite (Home page, Alarm Manager, Context Viewer, Object Navigator, Settings or Glass Chat), several suites, or "all". If it does not match, list the suites and stop.

Follow `CLAUDE.md`, the agent rules, `templates/test-writing-standard.md`, the test-case-design skill and the requirements-analysis skill. The change-set format is in `tools/CHANGESET.md`. Working files for a suite go in `work/suites/<Suite>/` (spaces replaced by `_`). The Test Plans, Zephyr exports and `changed-tests.md` go in `output/<run-id>/approved/` and `pending/`. Approved tests are never rewritten wholesale: change only tests the code change affects, and add tests for new behavior.

At each **STOP**, present the results and wait. Approval must name the specific items.

## Phase 0: Branch, baseline and comparison

1. If this branch has no run folder yet, run `python tools/new_run.py` (it carries forward only the Test Plan workbooks). Run `python tools/extract_workbook.py`, then read `work/baseline/branch_report.md`. If it has warnings, follow "Branch awareness" in the agent file (STOP 0) before going on.
2. The master is the approved Test Plan in `output/<run-id>/approved/testplan/`.
3. List the code that changed since the last run (the files that differ between the branch and the commit in the plan's branch basis, or between the branch and main, read-only). Limit the analysis to the requirements, tests and findings that touch those files.

## Phase 1: What changed in the code

For each changed file and each test whose code evidence names it:

1. List every changed behavior: states, conditions, validation rules, exact messages and labels, empty, loading, disconnected and error cases, and role differences. Record `file:line`.
2. Work out how a tester triggers each one (screen, control, data, how to create the condition). If no method is known, record "Setup method needed".
3. If the branch report shows the file differs from main, check main read-only as well.

Update `behavior-inventory.md`: one row per new or changed behavior, with requirement ID, code evidence, trigger method and the tests that cover it. Mark each existing test as unaffected, needs revision, or obsolete.

## Phase 2: Tests

1. Revise each affected test with `python tools/revise_changeset.py work/suites/<Suite>/changes.json <revision file>`. A revision sends a changed Exported or Ready for export test back to Pending approval, so approval makes it Ready for export again.
2. Add tests for behavior no test covers (`"new": true`, with a risk ID and a short reason in `notes`). Add setup profiles only when the shared setup differs (standard §6). A new suite needs its one-time setup test; use only the documented test accounts (`CLAUDE.md`, Test credentials).
3. A test the code change makes obsolete goes in `retire` (ref = its GLASS ID) with the reason, and is removed from the `tests` list in `changes.json`, or the next apply adds it back. The Master List keeps its row and notes the retirement. Never delete a test silently.
4. Write candidate requirements and discrepancy wording to `candidate-requirements.md`, in Glass Application Directory format. Tests that depend on an undecided one are Provisional.
5. Write new risks, defects, questions and UX suggestions to `findings-additions.json` with placeholder IDs.
6. Check the Risk Analysis, Defects and UX Suggestions tabs against the changed code and update status, last checked, wording and evidence (the agent file, Test Plan workbook).

## Phase 3: Check

Run `python tools/check_tests.py work/suites/<Suite>/changes.json --report work/suites/<Suite>/check-report.md` and `python tools/apply_wording.py templates/plain-words.json`. Fix every ERROR. Present every "ASK USER:" warning to the user. Re-run until it passes, or until 3 attempts, then list what is left.

## Phase 4: Drafts

1. `python tools/test_ids.py assign work/suites/<Suite>/changes.json`
2. `python tools/merge_findings.py work`
3. `python tools/build_test_plan.py --apply work/suites/<Suite>/changes.assigned.json --master output/<run-id>/pending/testplan/Glass_Test_Plan.xlsx --out output/<run-id>/pending/testplan --no-revision`
4. `python tools/findings.py check work/findings.json`
5. `python tools/findings.py apply work/findings.json --master output/<run-id>/pending/testplan/Glass_Test_Plan.xlsx`
6. `python tools/changed_tests.py output/<run-id>/pending/testplan/Glass_Test_Plan.xlsx`
7. `python tools/selftest_testplan.py`

## Phase 5: Review (STOP 1)

Present, for the scope:

- the code changes found and the tests affected, new, revised and retired
- a before and after table for each revised test (agent file, item on suggested changes), and say whether each change appears in the Zephyr export
- a proof table for each new or changed test, from the tester read-through (agent, Test foundation rules)
- the coverage matrix for the changed behavior: requirement -> behavior -> test, and behaviors left uncovered (with reason)
- the checker result
- the Deferred tests by reason, from the "Deferred tests by reason" section of `approved/zephyr/export-report.md`, and what releases each group
- open items: "Data needed" and "Setup method needed" flags, candidate requirements and discrepancies

Ask for approval per test or group: APPROVE / REJECT / REVISE / DEFER (decide later; the test stays Pending approval, which is not the Deferred status). Record the answers in `decisions.md`. Apply revisions as in Phase 2, redo the tester read-through for each revised test, then re-run Phases 3 and 4. Record each decision with `python tools/resolve_candidates.py work <decisions.json>`. After recording approvals, ask whether the approved candidate requirements and discrepancy wording should be added to the Glass Application Directory. Add nothing until the user says yes, and then only as a draft under the draft and approval workflow.

## Phase 6: Approve (STOP 2)

1. When the user approves tests, run `python tools/approve_pending.py --all` (or `--suite "<Suite>"` or `--tests <ids>`). It sets approved tests to Ready for export (Glass Chat and Deferred tests stay Deferred, Provisional tests stay Provisional), merges them into `approved/`, applies the change sets' `retire` entries for the approved suites (a retired test keeps its Master List row with a note), adds a Revision History row that names the test IDs, rebuilds `approved/zephyr/` and `pending/`.
2. Present each file proposed for `glass/qa/glass-manual-test-plan` (`CLAUDE.md` step 3). Only two kinds of file go there: the approved master Test Plan and each Zephyr suite CSV from `approved/zephyr/sections/` (the full list for the suite; `exports/` holds only the tests to import and is not copied). Nothing else is copied. Ask for approval per file.

## Phase 7: Copy and export

Back up each current file to `work/approvals/replaced/`, copy the approved file, and log it in `work/approvals/approval-log.md`. Then tell the user the next manual steps:

1. Export `approved/zephyr/exports/TestSuite_<Suite>.csv` into Zephyr.
2. After the user confirms the export, run `python tools/approve_pending.py --all --mark-exported` (or `--suite "<Suite>"` or `--tests <ids>`) to set those tests to Exported.