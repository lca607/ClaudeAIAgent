# Decisions: Alarm Manager rewrite (run 2026-12-01_Updates_2747)

Branch basis: glass `Updates_2747` @ `6f47ba2d2f`, 0 ahead and 206 behind origin/main @ `3fbbba08d9` (last fetch 2026-11-17); main files were read at `37e6a6f532` (2026-10-26). The user chose to continue on the checked-out branch; main was read only for `AlarmDetailView.tsx` and `AlarmContextMap.tsx` (DS-205, DS-206).

## Run instructions in effect

- Phases 0 to 3 only: baseline read, code read, rewrite, check. No test ids assigned, no workbook or CSV built, no findings applied. Test numbers in all files are the order in `changes.json` (GLASS-AM-001 first); `test_ids.py assign` gives the same numbers if the registry has no AM id yet.
- Numbering for this suite: CR-201 to CR-214, DS-201 to DS-206, Setup-20 to Setup-24.
- Nothing was run in a browser; every test comes from reading the code.

## Result

- 76 tests (1 setup test, 2 new tests: GLASS-AM-067 and 068, 73 others).
- Status: 44 Pending approval, 25 Provisional (005, 006, 008, 023, 024, 025, 029 to 035, 042, 052 to 057, 060, 065 to 068), 7 Deferred (009, 010, 014, 041, 058, 059, 076).
- Steps: 542 old steps (including 3 filler steps per test) became 364 steps plus 46 cleanup steps.
- Checker: 0 errors, 58 warnings (the three ASK USER warnings below, 28 names over 90 characters, flags, and 6 split notices).

## Approved

| Item | Decision |
|---|---|
| CR-201, 202, 203, 205, 211, 212, 213, 214 | Approved as worded in `candidate-requirements.md`. GLASS-AM-006, 023, 030, 031, 032, 033, 035, 053, 055, 056, 057, 060, 065, 066, 067 and 068 are no longer Provisional. |
| CR-209 | Option A: every stored alarm is reachable and counted (GLASS-AM-010 is written for it and stays Deferred). |
| DS-201, DS-202, DS-203, DS-204 | Option (a): the workbook wording is updated to describe the code. GLASS-AM-005, 029, 034, 052 and 054 are no longer Provisional. |
| CR-204, CR-207, CR-208, CR-210 (option A each) | Approved under the silent-failure rule. GLASS-AM-008 and 042 are no longer Provisional. |
| CR-206 | Option A; GLASS-AM-024 stays as written and is no longer Provisional. |
| Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately. The 'AM ' prefix only shows which suite created the data. |

## Open decisions

| Item | Question | Details |
|---|---|---|
| DS-205, DS-206 | Deferred until the comparison with the latest main | Branch differences (the Map tab and the History feed) |
| Deferred tests | GLASS-AM-009 (300 alarms), 010 (5000 alarms), 014 (unrecognized severity) and 041 (alarm with no context) use the Alarm Manager API to create alarms; 058, 059, 076 are the old Deferred tests | API access is not set up. Approve as Deferred? |
| Thresholds I chose | GLASS-AM-007 and 011: 'wait up to 60 seconds'; GLASS-AM-071: 'watch 10 minutes' (the product has no time-out; record the time); GLASS-AM-020: record the debounce, do not assert 300 ms | Confirm |
| New tests | GLASS-AM-067 (Automated Resolution switch and its Save), GLASS-AM-068 (a processor whose sub-system is not added) and the setup test | Approve as new coverage? |
| Priorities | GLASS-AM-014 is Low, 026 is Low, 063 and 064 are Normal | Confirm |

## Data needed and Setup method needed flags

| Test | Flag |
|---|---|
| GLASS-AM-001 | Recordings on the 2 XProtect A cameras around the alarm times; whether a door must be closed between two events |
| GLASS-AM-002, 004, 060 | An account that has never changed the Alarm activity |
| GLASS-AM-002, 008 | Whether the Maps service is part of the environment |
| GLASS-AM-009, 010, 014, 041, 059 | Administrator access token and the external address of the Alarm Manager service (API) |
| GLASS-AM-020 | An alarm numbered between 10 and 99 (only on a young stack) |
| GLASS-AM-027 | Setup method needed: an alarm from a context with only cameras (a Simulator event cannot raise one) |
| GLASS-AM-029, 031, 034, 035, 037, 075 | XProtect A recordings around the alarm time; GLASS-AM-031 also a camera with no recording; GLASS-AM-037 also a second simulator processor that uploads media |
| GLASS-AM-036 | Setup method needed: media that names a device outside the context |
| GLASS-AM-068 | Setup method needed: a processor whose sub-system is not added, and that sub-system's connection |
| GLASS-AM-076 | The contrast tool |
