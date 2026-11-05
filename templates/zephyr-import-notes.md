# Zephyr CSV conventions (observed)

Derived on 2026-11-04 from the 342 test cases in
`glass/docs/GlassTestingDocs/TestPlan/csv/TestSuite_*.csv` and the
`csv_updates_20261012-140621` delta. These describe **existing practice**, not an
approved standard. Raise any change to them with the user.

## File format
- Header: exactly the 18 columns in `zephyr-import.csv`, in that order.
- Encoding: UTF-8 **with BOM** (the existing files start with a BOM).
- One file per Test Suite: `TestSuite_<Suite>.csv`, one tab only.
- The master is the Test Plan workbook's All Tests tab. The CSVs are generated from it by
  `tools/export_zephyr_csv.py`: `sections/` (full list per suite) and `import/` (only the
  tests to import next). Never edit a CSV by hand. Drafts go under `output/<run-id>/` first.
- The older practice was a dated delta folder (`csv_updates_<yyyyMMdd-HHmmss>/`) holding
  only tests not yet in `TestPlan/csv/`; the `import/` CSV replaces it.

## One test = several rows
| Row | Filled columns |
|---|---|
| First row | `Key` (blank for a new test; Zephyr assigns it), `Name`, `Status`, `Precondition`, `Folder`, `Priority`, `Labels`, plus the first step |
| Each later row | Only the three `Test Script (Step-by-Step)` columns |

**Old style (existing tests, being replaced).** The first step restated the precondition
(`Precondition: <text>` / `The precondition is satisfied before the test begins.`), followed
by `Navigate to:` and `Focus on:` steps. 47% of all steps were these filler rows.

**New style (rewritten tests).** Follow `templates/test-writing-standard.md`:
- `Name`: `[GLS-<area>-<nnn>] <Item>: <what the test checks>`. The ID always comes first.
- `Objective`: the numbered list of checks (previously always blank).
- `Precondition`: the setup profile, written out in full by the exporter (sign-in, browser, and
  which one-time setup test has been run). Not repeated as a step.
- Each suite has a one-time setup test, Label `Setup`.
- Steps start at the first real action. No `Navigate to:` / `Focus on:` / `Precondition:` steps.
- `Key`: blank for rewritten tests. The old tests' keys are listed for archiving after import.

## Column values seen
| Column | Values in use |
|---|---|
| Status | `Draft` (all 342) |
| Priority | `High` (192), `Normal` (124), `Low` (26) |
| Labels (test type) | `Positive` (150), `Edge_Case` (61), `Error_Handling` (51), `Negative` (21), `Risk-Based` (21), `Regression` (9) |
| Component, Owner, Estimated Time, Coverage (Issues), Coverage (Pages), Plain Text, BDD | Always blank |
| Objective | Blank in all old tests. Rewritten tests list their numbered checks here |

## Suite, CSV file and Zephyr folder (they differ)
| Suite (All Tests tab) | CSV file | Zephyr Folder |
|---|---|---|
| Home page | TestSuite_Home_page.csv | `/Glass/Home Page` |
| Alarm Manager | TestSuite_Alarm_Manager.csv | `/Glass/Alarm Manager` |
| Context Viewer | TestSuite_Context_Viewer.csv | `/Glass/Context Viewer` |
| Object Navigator | TestSuite_Object_Navigator.csv | `/Glass/Object Navigator` |
| Settings | TestSuite_Settings.csv | `/Glass/Settings Page` |
| Glass Chat | none: deferred, never exported | none |

## Open questions (do not resolve without the user)
- (Resolved) `TestSuite_Glass_Chat.csv`: `_excluded_test_cases.json` was updated on 2026-10-12
  (Rev 38): the file was removed from `TestPlan/csv/` at the reviewer's direction. The deletion
  is still uncommitted in the Glass working tree. Deferred tests (Glass Chat, accessibility,
  API) are never exported.
- 152 of the 342 tests have no `Key`. It is unknown whether they were never imported or
  were imported and the keys were not copied back.
- Requirement IDs are not stored in the CSVs. Traceability to `<Tab>|<n>` ids must be
  kept in `output/<run-id>/traceability.csv`.
