# Zephyr CSV conventions (observed)

Derived on 2026-11-04 from the 342 test cases in
`glass/docs/GlassTestingDocs/TestPlan/csv/TestSuite_*.csv` and the
`csv_updates_20261012-140621` delta. These describe **existing practice**, not an
approved standard. Raise any change to them with the user.

## File format
- Header: exactly the 18 columns in `zephyr-import.csv`, in that order.
- Encoding: UTF-8 **with BOM** (the existing files start with a BOM).
- One file per Test Suite: `TestSuite_<Suite>.csv`, one tab only.
- New tests for export go in a dated delta folder (`csv_updates_<yyyyMMdd-HHmmss>/`)
  that contains **only** tests not already in `TestPlan/csv/`.
  Per CLAUDE.md, draft it under `output/<run-id>/` first.

## One test = several rows
| Row | Filled columns |
|---|---|
| First row | `Key` (blank for a new test; Zephyr assigns it), `Name`, `Status`, `Precondition`, `Folder`, `Priority`, `Labels`, plus the first step |
| Each later row | Only the three `Test Script (Step-by-Step)` columns |

- The first step restates the precondition. Step: `Precondition: <text>`.
  Test Data: the setup needed, e.g. `Setup: 1. Sign in at https://app.localhost/ui as <account>`.
  Expected Result: `The precondition is satisfied before the test begins.`
  Use the existing test account already named in the CSVs. Never copy credentials into
  reports, summaries, or chat.
- Later steps follow the pattern `Navigate to: <UI Area> - <Area Section>`, then
  `Focus on: <Item> - <Secondary Item>`, then the action(s).
- `Name` format: `<Item>[ - <Secondary Item>]: <short summary of the requirement>`.

## Column values seen
| Column | Values in use |
|---|---|
| Status | `Draft` (all 342) |
| Priority | `High` (192), `Normal` (124), `Low` (26) |
| Labels (test type) | `Positive` (150), `Edge_Case` (61), `Error_Handling` (51), `Negative` (21), `Risk-Based` (21), `Regression` (9) |
| Objective, Component, Owner, Estimated Time, Coverage (Issues), Coverage (Pages), Plain Text, BDD | Always blank |

## Folder vs workbook tab names (they differ)
| Workbook tab | CSV file | Zephyr Folder |
|---|---|---|
| Home page | TestSuite_Home_page.csv | `/Glass/Home Page` |
| Alarm Manager | TestSuite_Alarm_Manager.csv | `/Glass/Alarm Manager` |
| Context Viewer | TestSuite_Context_Viewer.csv | `/Glass/Context Viewer` |
| Object Navigator | TestSuite_Object_Navigator.csv | `/Glass/Object Navigator` |
| Settings | TestSuite_Settings.csv | `/Glass/Settings Page` |
| Glass Chat (Deferred) | TestSuite_Glass_Chat.csv: **deleted in the Glass working tree** | Open question, see below |

## Open questions (do not resolve without the user)
- `_excluded_test_cases.json` says `TestSuite_Glass_Chat.csv` is RETAINED so the Zephyr
  record survives, but the file shows as deleted (uncommitted) in the Glass working tree.
- 152 of the 342 tests have no `Key`. It is unknown whether they were never imported or
  were imported and the keys were not copied back.
- Requirement IDs are not stored in the CSVs. Traceability to `<Tab>|<n>` ids must be
  kept in `output/<run-id>/traceability.csv`.
