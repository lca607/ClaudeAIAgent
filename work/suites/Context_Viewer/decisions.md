# Decisions: Context Viewer pilot (run 2026-12-01_Updates_2747)

Branch basis: glass `Updates_2747` @ `6f47ba2d2f`, 0 ahead and 206 behind origin/main (last fetch 2026-11-17). The rewrite stays on this branch; the comparison with the latest main comes after approval.

## Run instructions in effect

- Master: `output/2026-12-01_Updates_2747/approved/testplan/Glass_Test_Plan.xlsx`, the only working copy: the migrated plan with the Context Viewer rewrite applied. Every suite is applied to this file; its Zephyr export is in `output/2026-12-01_Updates_2747/approved/zephyr/`. Not in glass/docs yet.

## Approved

| Item | Decision |
|---|---|
| GLASS-CV-001 to 034 | Approved in their final form (objective labels, tester read-through, unique sub-system connections). 20 are Ready for export; 11 stay Provisional until their candidate requirement or discrepancy is decided (004, 005, 006, 010, 014, 018, 022, 030, 031, 033, 034); 3 stay Deferred (009, 026, 032). |
| Discrepancy IDs | DS-n, so they are not confused with the Defects tab (D1 to D8). |
| CR-1, CR-2, CR-3, CR-4, CR-5, CR-7, CR-11 | Approved as worded in `candidate-requirements.md`. GLASS-CV-004 and GLASS-CV-018 are no longer Provisional. |
| DS-1, DS-2, DS-5, DS-6, DS-7 | Option (a): the workbook wording is updated to describe the code (DS-2: the existing behavior stays, with no "Show contexts" button when no context is selected or the context is empty). GLASS-CV-005, 014 and 022 are no longer Provisional. |
| DS-4 | Dropped: the filter counts always count the whole context (`ContextViewSelector.tsx:111, 528`), so the old claim "Counts update" is not supported by the code. No workbook change. |
| CR-9 | Not approved: keep the existing behavior. |
| CR-6 (option A), CR-8 (option A), CR-10, CR-12, CR-13 | Approved under the silent-failure rule. GLASS-CV-010, 031, 033 and 034 are no longer Provisional. |
| DS-3 | Option (b): the workbook wording stays; GLASS-CV-006 stays as written and is no longer Provisional. |
| CR-9 | Not approved. GLASS-CV-030 is rewritten to record what each row shows (title, Objectives 1 and 4, steps 2, 5, 7 and 8) and is no longer Provisional. |
| Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately, so the Context Viewer setup test deletes other contexts itself (Objective 6) and does not rely on a fresh environment. |

## Open decisions

| Item | Question | Details |
|---|---|---|
