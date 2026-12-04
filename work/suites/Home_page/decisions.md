# Decisions: Home page rewrite (run 2026-12-01_Updates_2747)

Branch basis: glass `Updates_2747` @ `6f47ba2d2f`, 0 ahead and 206 behind origin/main @ `3fbbba08d9` (last fetch 2026-11-17); main files were read at `37e6a6f532` (2026-10-26). The user chose to continue on the checked-out branch; main was read only for the two files that differ (AccountMenu.tsx, the event service).

## Run instructions in effect

- Phases 0 to 3 only: baseline read, code read, rewrite, check. No test ids assigned, no workbook or CSV built, no findings applied. Test ids in all files are the order in `changes.json` (GLASS-HP-001 first); `test_ids.py assign` will give the same numbers if the registry has no HP id yet.
- Numbering for this suite: CR-101 to CR-117, DS-101 to DS-104, Setup-10 to Setup-14.
- Nothing was run in a browser; every test comes from reading the code.

## Approved

| Item | Decision |
|---|---|
| Seven tests without the setup-test reference (GLASS-HP-002, 032, 036, 040, 042, 045, 052) | Leave as written: they need none of its data. |
| Shared data names | Each suite prefixes the contexts, rules and alarms its setup test creates ('HP ', 'AM ', 'ON ', 'ST ', 'GC '). |
| CR-101, 102, 104, 105, 108, 109, 110, 111, 114, 115, 116, 117 | Approved as worded in `candidate-requirements.md`. GLASS-HP-023, 024, 028, 030, 039, 041, 043, 044, 047, 048 and 056 are no longer Provisional. |
| CR-103 | Approved as worded in `candidate-requirements.md`; a risk about the delay is added to the Risk Analysis tab. |
| DS-101 | Option (a): no workbook change. |
| DS-103 | Option (a): Home page row 27 is changed to say a narrow window opens the side menu from the top bar. |
| CR-106, CR-107, CR-112, CR-113 (option A each) | Approved under the silent-failure rule. GLASS-HP-025, 053 and 055 are no longer Provisional; GLASS-HP-018 waits on DS-102. |
| DS-102 | Option (a): Home page row 19 is changed so the top bar says the count could not be read; GLASS-HP-018 stays as written and is no longer Provisional. |
| Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately. |
| Time limits | GLASS-HP-004 keeps 10 minutes. GLASS-HP-008, 011 and 012 expect "about 30 seconds" and record a defect (silent failure) beyond it. |
| Home page\|31 messages 'No component is selected' and 'This view encountered an error…' | No placeholder test; leave uncovered. |

## Open decisions

| Item | Question | Details |
|---|---|---|
| DS-104 | Deferred until the comparison with the latest main | Branch difference |
| New tests | GLASS-HP-007 (Account Locked and SSL Error labels), 023 (selection after close and reload), 039 (narrow-window drawer), 046 (removed top bar icons) and the setup test | Approve as new coverage? |
| Priorities | GLASS-HP-013 and 030 are Low; 002, 004 and 006 are High | Confirm |
