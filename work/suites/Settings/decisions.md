# Decisions and open questions: Settings

Branch basis: branch Updates_2747 @ 6f47ba2d2f, 0 ahead / 206 behind origin/main @ 3fbbba08d9, last fetch 2026-11-17T14:02. The user chose to continue on this branch; the comparison with the latest main comes after approval. All 104 tests are in the working Test Plan with ids GLASS-ST-001 to 104; the findings are merged and the Zephyr export is built.

## Approved

| Item | Decision |
|---|---|
| CR-411 | Approved as worded in `candidate-requirements.md`. GLASS-ST-004 is no longer Provisional. |
| CR-412 | Option A (the window names the sub-systems that use the server); GLASS-ST-077 stays as written. |
| DS-401 | Option A: the requirement is changed to the rule names in the code, "ServiceLogs" and "AspNetLogs". GLASS-ST-080, 081 and 082 are no longer Provisional. |
| CR-401 to CR-408 (option A each) | Approved under the silent-failure rule. 14 tests are no longer Provisional. |
| DS-402 (option A), CR-409 (option A), CR-410 (option A) | GLASS-ST-008, 010, 102 and 070 stay as written. |
| Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately. The 'ST ' prefix only shows which suite created the data. |

## Open decisions

| Item | Question |
|---|---|
| CR-413 | Deferred until the code is read. |
| CR-414 | Deferred. GLASS-ST-104 stays Provisional. |

## Open questions


## Drafting notes for the reviewer

- Splits recorded as "new": 'Edit Sub-System: a failed or canceled test changes nothing', 'Sub-System status: a test that does not reject lifts the suspension', 'Add Sub-System: a reachable server is added and listed as connected', 'Context list - Edit' and 'Context list - Delete'.
- "CURRENT BEHAVIOUR - RECORD AS A DEFECT" lines became expected behavior plus a "record a defect (silent failure)" line, or a "record a user-confusion issue" line where the problem is a missing explanation.
- Sub-system uniqueness. Every sub-system a test adds has its own connection: the Simulator uses no-such-host.qa.invalid, the XProtect and OnGuard additions use users 'ST-user', 'wrong-user' or 'no-such-user' or hosts under qa.invalid, and each is deleted before the next. 'OnGuard A' and 'XProtect A' are edited, never added twice. 10.255.255.1 is not used anywhere; tests that need an unreachable address say "Data needed: an address that does not answer (not 10.255.255.1)" or use no-such-host.qa.invalid. The tests use the shared sub-systems and 'ST Offline Edit' and 'ST Offline Add' on hosts under qa.invalid.
- Wording kept because every word adds value: the exact suspension tooltip text in 'Add Sub-System: wrong credentials give...' (62 words).

## Files to delete

- work/suites/Settings/parts/ (seven part files; the user deletes them).
