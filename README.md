# Glass QA Agent

This repository contains a Claude Code AI agent that functions as a
Senior Software QA Analyst.

Primary capabilities:

- Requirements analysis
- Risk-based planning
- Test plan creation
- Test case generation
- Coverage review
- UX analysis

Target use case:

Generate high quality Zephyr-ready test cases from
requirements, code, and documentation.

## What is where

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Rules for every session: quality principles, safety, Draft and Approval Workflow |
| `.claude/agents/senior-qa-analyst.md` | The agent: tools, browser (Playwright), guard hook, QA rules |
| `.claude/skills/` | QA skills (requirements, discrepancy, risk, test design, coverage, UX, qa-run) |
| `.claude/hooks/guard_glass.py` | Safety guard. `test_guard.py` beside it tests the guard |
| `.claude/settings.json` | Permissions and hook registration |
| `tools/extract_workbook.py` | Reads the requirements workbook into `output/<run-id>/baseline/` |
| `templates/` | Zephyr CSV header and the conventions seen in existing test suites |
| `output/` | All drafts. Nothing reaches `glass/docs` without approval |

The files under `.claude/` and `CLAUDE.md` are protected: the agent cannot change
them. Edit them yourself in VS Code.

## Prerequisites

- Glass repo at `C:\Users\lca\Repos\glass`
- Python 3.12 with `openpyxl`
- Node.js (for the Playwright browser), Google Chrome
- Glass running locally at `https://app.localhost/ui` (for UX review)

## How to run

1. Open `C:\Users\lca\Repos\ClaudeAIAgent` in VS Code. If asked whether you trust the
   folder, choose **Yes**. Without trust, the agent's browser and hooks do not load.
2. Start a new Claude chat.
3. Type, for one UI area at a time:

   ```
   Use the senior-qa-analyst agent to run /qa-run Alarm Manager
   ```

4. Answer each approval request (APPROVE / REJECT / REVISE / DEFER), and approve or
   deny each permission prompt for copies into `glass/docs`.

Only the baseline extraction, on its own:

```powershell
python tools/extract_workbook.py
```

## Check the safety guard

```powershell
python .claude\hooks\test_guard.py
```

Every line should read PASS, and the last line `N/N passed`.

## After a run

```powershell
git -C C:\Users\lca\Repos\glass status --short
```

Only files you approved should be new or changed, and only under `docs/`.
