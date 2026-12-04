# Glass QA agent

This repository contains a Claude Code agent that works as a senior software QA analyst for Glass: requirements analysis, risk-based planning, test plans, test cases, coverage review and UX analysis. It produces Zephyr-ready test cases from the requirements, the code and the documentation.

## What is where

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Rules for every session: quality principles, safety, draft and approval workflow |
| `.claude/agents/senior-qa-analyst.md` | The agent: tools, guard hook, QA rules |
| `.claude/skills/` | QA skills (requirements, discrepancy, risk, test design, coverage, UX). `qa-update` updates the tests after new Glass code |
| `.claude/hooks/guard_glass.py` | Safety guard. `test_guard.py` beside it tests the guard |
| `.claude/settings.json` | Permissions and hook registration |
| `templates/test-writing-standard.md` | Approved test-writing standard |
| `templates/zephyr-import-notes.md`, `templates/zephyr-import.csv` | Zephyr CSV conventions and header |
| `tools/branch_report.py` | Branch-vs-main report for the Glass checkout |
| `tools/extract_workbook.py` | Reads the requirements workbook into `work/baseline/`, with the branch report |
| `tools/check_tests.py` | Checks a change set against the test-writing standard |
| `tools/new_run.py` | Starts the run folder of the checked-out Glass branch (one folder per branch, named with the date the branch's changes started); carries forward only the Test Plan workbooks; prints the command to delete the older run folder (never deletes) |
| `tools/approve_pending.py` | Merges approved tests (`--all`, `--suite`, `--tests`) from `pending/` into the approved Test Plan, adds a Revision History row that names the test IDs, rebuilds the approved Zephyr exports and `pending/` |
| `tools/master_list.py` | The Master List tab: one row per GLASS test ID ever issued, never removed. The tools write columns A to D only. They never write, clear or move E and F, which other users fill in, and whatever is there stays as it is and put a note in column G when an approved test is changed or retired (no note for a new test). `approve_pending.py` calls it; `sync` copies the approved list into `pending/` |
| `tools/requirement_candidates.py` | Reads every suite's candidate requirements and discrepancies with their decisions, for the Requirements Suggestions tab |
| `tools/revise_changeset.py` | Applies a reviewed revision (replaced fields or single-step updates) to a `changes.json` |
| `tools/test_ids.py` | `assign`: issues GLASS- IDs and writes them back into `changes.json` (re-runs keep them and their issue dates) |
| `tools/build_test_plan.py` | `--apply`: applies a change set. `--relayout`: brings a master to the current layout |
| `tools/findings.py` | `check` / `apply`: the Risk Analysis, Defects and UX Suggestions tabs, from `work/findings.json` |
| `tools/export_zephyr_csv.py` | Section CSVs and the export CSVs (`zephyr/exports/`, the tests to import into Zephyr) from the master, compared with the current CSVs |
| `tools/changed_tests.py` | Writes `output/<run-id>/pending/changed-tests.md`: the tests added or updated since the last approval, and whether each change shows in the Zephyr export |
| `tools/merge_findings.py` | Gives each suite's finding placeholders the next free R, D, Q and UX numbers and merges them into `findings.json` |
| `tools/resolve_candidates.py` | Records approved candidate requirements and moves their tests out of Provisional |
| `tools/retitle.py` | Changes test titles from a reviewed list |
| `tools/apply_wording.py` | Applies the plain-words rules in `plain-words.json` outside quoted on-screen labels |
| `tools/notes_review.py` | Lists, and with `--apply` removes, bookkeeping in test Notes |
| `tools/results_review.py` | Lists every result that states message behavior and the source that supports it |
| `tools/prune_decisions.py` | Removes answered items from a suite's `decisions.md` |
| `tools/selftest_testplan.py` | End-to-end self-test of the checker, ID assignment, Test Plan build and Zephyr export |
| `tools/CHANGESET.md` | Format of the `changes.json` the agent writes |
| `output/` | The deliverables, one run folder per Glass branch (`output/<date the branch's changes started>_<branch>/`; later days on the same branch update the same folder). `approved/` holds the approved Test Plan (`testplan/Glass_Test_Plan.xlsx`) and its Zephyr exports (`zephyr/exports/`, with `zephyr/export-report.md`); it changes only through `tools/approve_pending.py`. `pending/` holds the working Test Plan (approved tests plus every change since) and `changed-tests.md` (the tests added or updated). Older run folders are deleted. Nothing reaches `glass/qa/glass-manual-test-plan` without approval |
| `work/` | The latest working state, not dated and never deleted: `suites/<Suite>/` (change set, candidate requirements, decisions, behavior inventory), `findings.json`, `_test_id_registry.json`, `_requirements_suggestions_log.json` (the earlier requirement suggestions that fill the Requirements Suggestions tab), `_excluded_test_cases.json` (tests and suggestions the reviewer decided against), `baseline/`, `approvals/` (`approval-log.md`, `replaced/`), and reports. `templates/plain-words.json` holds the plain-words rules |

The files under `.claude/`, `CLAUDE.md` and `templates/test-writing-standard.md` are protected: the agent cannot change them. Edit them yourself in VS Code.

## Prerequisites

- Glass repo at `C:\Users\lca\Repos\glass`
- Python 3.12 with `openpyxl`

## How to run

1. Open `C:\Users\lca\Repos\ClaudeAIAgent` in VS Code. If asked whether you trust the folder, choose **Yes**. Without trust, the agent's hooks do not load.
2. Start a new Claude chat.
3. To update one suite's tests after new Glass code (Home page, Alarm Manager, Context Viewer, Object Navigator, Settings or Glass Chat), type:

   ```
   Use the senior-qa-analyst agent to run /qa-update Context Viewer
   ```

4. Answer each approval request (APPROVE / REJECT / REVISE / DEFER), and approve or deny each permission prompt for copies into `glass/qa/glass-manual-test-plan`.

To run only the baseline extraction:

```powershell
python tools/extract_workbook.py
```

## Check the tools and the safety guard

```powershell
python tools/selftest_testplan.py
python .claude\hooks\test_guard.py
```

Every line should read PASS: `ALL PASSED` for the self-test, `N/N passed` for the guard.

## Enabling an MCP tool later

The agent uses no MCP tools today, and the guard blocks every MCP call. To allow one MCP server:

1. Add the server to Claude Code (for example with `claude mcp add`).
2. In `.claude/hooks/guard_glass.py`, add the server name to `APPROVED_MCP`: the part between `mcp__` and the next `__` in its tool names (`jira` for `mcp__jira__get_issue`). Add any rules for its tools to `check_mcp`.
3. In `.claude/agents/senior-qa-analyst.md`, add the tool names the agent may use to the `tools:` line.
4. In `.claude/hooks/test_guard.py`, add a case for an allowed tool and one for a blocked tool, then run the guard test.

The hook matchers in `.claude/settings.json` and the agent file already include `mcp__.*`, so every MCP call goes through the guard.

## After a run

```powershell
git -C C:\Users\lca\Repos\glass status --short
```

Only files you approved should be new or changed, and only under `qa/glass-manual-test-plan/`.
