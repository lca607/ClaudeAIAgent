# Decisions: Object Navigator rewrite (run 2026-12-01_Updates_2747)

Branch basis: glass `Updates_2747` @ `6f47ba2d2f`, 0 ahead and 206 behind origin/main (last fetch 2026-11-17). The user chose to continue on the checked-out branch; the comparison with the latest main comes after approval.

## Run instructions in effect

- All 56 tests are in the working Test Plan with ids GLASS-ON-001 to 056; the findings are merged and the Zephyr export is built.
- Numbering for this suite: CR-301 to CR-313, DS-301 to DS-303, Setup-30 to Setup-34.
- Nothing was run in a browser; every test comes from reading the code.
- Result: 56 tests; 40 Pending approval, 16 Provisional, 0 Deferred. Checker: 0 errors.

## Approved

| Item | Decision |
|---|---|
| CR-301 to CR-309, CR-313 | Approved as worded in `candidate-requirements.md`. GLASS-ON-006, 014, 053, 054, 055 and 056 are no longer Provisional. |
| DS-301, DS-302 | Option (a): DS-301 adds the Export Jobs exception (newest first) to Object Navigator\|1; DS-302 changes the last line of Object Navigator\|3 to require a failure message. GLASS-ON-016 and 018 are no longer Provisional. |
| CR-310, CR-312 (option A each) | Approved under the silent-failure rule. GLASS-ON-008, 017, 027, 040, 046 and 048 are no longer Provisional; GLASS-ON-021 waits on DS-303. |
| DS-303 (option a), CR-311 (option A) | GLASS-ON-021 and GLASS-ON-030 stay as written and are no longer Provisional. |
| O-ON-1 Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately. The 'ON ' prefix only shows which suite created the data. |
| Existing-versus-recommended table | Accepted: GLASS-ON-003 keeps no setup-test reference (its environment need is in the test); GLASS-ON-006 and 007 record how long filtering takes and record a defect (silent failure) after 10 seconds; GLASS-ON-033 step 4 adds a defect line for a frozen video; other timings stay; priorities confirmed (O-ON-7); no operator-role test (O-ON-8); new Provisional test GLASS-ON-056 for the kept tab, with CR-313 (O-ON-9); no test for a stopped service until the behavior is defined (O-ON-5); GLASS-ON-020 keeps its page refresh (O-ON-11). |

## Open decisions

| Item | Question | Details |
|---|---|---|
| O-ON-14 New tests | Approve as new coverage? | GLASS-ON-001 (setup), 053 (Global Service Object), 054 (reset on switch), 055 (pane dividers). |

## Checker result

`check-report.md`: 55 tests, 0 errors, 39 warnings. The warnings are: 'Data needed' / 'Setup method needed' flags (see O-ON-3), 'replaced by more than one test' (O-ON-4), no `requirement_ids` for the setup test and for GLASS-ON-055 (no workbook row describes them), and one question for you:

- ASK USER: step 1 does not refer to the suite's one-time setup test by its full name (GLASS-ON-003; O-ON-2).
