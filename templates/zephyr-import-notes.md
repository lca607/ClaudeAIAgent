# Zephyr CSV conventions

## File format

- Header: exactly the 18 columns in `zephyr-import.csv`, in that order.
- Encoding: UTF-8 **with BOM** (the existing files start with a BOM).
- One file per Test Suite: `TestSuite_<Suite>.csv`, one tab only.- The master is the Test Plan workbook's All Tests tab. `tools/export_zephyr_csv.py` generates the CSVs from it: `sections/` (full list per suite) and `exports/` (only the tests to export next, to import into Zephyr). Never edit a CSV by hand. Drafts go under `output/<run-id>/` first.

## One test = several rows

| Row | Filled columns |
|---|---|
| First row | `Name`, `Status`, `Precondition`, `Objective`, `Folder`, `Priority`, `Labels`, plus the first step. The `Key` column is left empty: tests are matched to Zephyr by their test ID |
| Each later row | Only the three `Test Script (Step-by-Step)` columns |

**Old style (tests not yet rewritten).** The first step restates the precondition (`Precondition: <text>` / `The precondition is satisfied before the test begins.`), followed by `Navigate to:` and `Focus on:` steps.

**New style (rewritten tests).** Follow `templates/test-writing-standard.md`:

- `Name`: `[GLASS-<area>-<nnn>] <Item>: <what the test checks>`. The ID always comes first.
- `Objective`: the numbered list of checks.
- `Precondition`: the setup profile, written out in full by the exporter (sign-in, browser, and which one-time setup test has been run). Not repeated as a step.
- Each suite has a one-time setup test, Label `Setup`.
- Steps start at the first real action. No `Navigate to:` / `Focus on:` / `Precondition:` steps.
- Expected Result: one result per line in the cell, each starting "Objective n:" (the objective it verifies). A test's own setup steps come first, with results starting "Setup step:".
- The Precondition of every test except the one-time setup test says that the suite's setup test has been run once, and "From the setup test: <data>." when the test uses specific items from it. Step 1 does not refer to the setup test.

## Column values

| Column | Values |
|---|---|
| Status | `Draft` |
| Priority | `High`, `Normal`, `Low` |
| Labels (test type) | The test types in `templates/test-writing-standard.md` §8 |
| Component, Owner, Estimated Time, Coverage (Issues), Coverage (Pages), Plain Text, BDD | Always blank |
| Objective | The numbered objectives of the test |

## Suite, CSV file and Zephyr folder (they differ)

| Suite (All Tests tab) | CSV file | Zephyr Folder |
|---|---|---|
| Home page | TestSuite_Home_page.csv | `/Glass/Home Page` |
| Alarm Manager | TestSuite_Alarm_Manager.csv | `/Glass/Alarm Manager` |
| Context Viewer | TestSuite_Context_Viewer.csv | `/Glass/Context Viewer` |
| Object Navigator | TestSuite_Object_Navigator.csv | `/Glass/Object Navigator` |
| Settings | TestSuite_Settings.csv | `/Glass/Settings Page` |
| Glass Chat | none: deferred, never exported | none |

## Notes

- Deferred tests (Glass Chat, accessibility, API) are never exported. There is no Glass Chat CSV.
- Requirement IDs are not in the CSVs. They are kept in the master workbook's Requirement IDs column.