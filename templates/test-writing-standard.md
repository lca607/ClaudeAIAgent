# Glass test-writing standard

**Status:** APPROVED v1.0 by the user on 2026-11-04 (approved wording = draft v0.1, unchanged).
Any change to this file needs the user's approval again.

Key decisions (user, 2026-11-04):
- The test ID goes at the start of the test Name.
- Old Zephyr tests are archived after the rewritten tests are imported.
- Test-account credentials are included in tests that need them.
- A test may check several things if they exercise the same function.
- Tests are written in plain language.
- Steps give detailed instructions for how to exercise the code under test.

---

## 1. Test ID and Name

- ID format: `GLS-<area>-<nnn>`, for example `GLS-AM-014`.

  | Area | Code |
  |---|---|
  | Home page | HP |
  | Alarm Manager | AM |
  | Context Viewer | CV |
  | Object Navigator | ON |
  | Settings | ST |
  | Glass Chat (Deferred) | GC |

- IDs are assigned once and never reused. A retired test keeps its ID with the status *Retired*.
- Name: `[<ID>] <Item>: <what the test checks>`, under about 90 characters.
  Example: `[GLS-AM-014] View mode: switch between List, Map and Synopsis views`
- The Zephyr `Key` column stays blank for new tests; Zephyr assigns its own key on import.

## 2. Plain language

Write for a tester who knows how to use Glass but has never seen its code.

- Use short sentences, active voice, present tense: "Click 'Map View'." not "The Map View button should be clicked."
- Use the exact on-screen labels, in quotes, taken from the code: `'Toggle Split Map'`.
- No code words in steps or expected results: no component names, no "SignalR", "state", "prop",
  "render", "API" or "backend". Describe what the user does and sees.
  Code references go only in the master workbook's *Code exercised* column.
- One idea per sentence. Avoid "verify that it works", "as expected", "correctly", "properly".
- If a technical term cannot be avoided (for example a sub-system type), use the name shown on screen.

## 3. What one test covers

A test is built around **one function** of the product (for example "switching the alarm view mode"
or "the object details pane"), done from **one setup**.

- A test **may check several things** when they exercise the same function and share the same setup.
  This avoids repeating the same setup across many small tests.
- Every check is listed, numbered, in the test's **Objective** ("Checks: 1. … 2. … 3. …"), so it is
  clear what the test covers without reading the steps.
- **Split** a test when:
  - the checks need a different setup or sign-in role
  - they exercise a different function
  - an early check failing would make the remaining, unrelated checks impossible to run
  - the test would go beyond about 12 steps
- Keep each check's steps together and in an order a tester can follow from start to finish.

## 4. Steps: how to exercise the code

Every step tells the tester exactly how to make the product do the thing being tested.
Use the code to work out what triggers each behaviour, then describe it in user terms.

Each step states:
1. **Where:** the screen and area: "In Alarm Manager › Alarm activity, …". No separate
   "Navigate to" or "Focus on" steps.
2. **What:** the control, by its exact label, and the action: click, type, select, hover, drag.
3. **With what:** the exact data to use: values, names, lengths, which object or alarm.
4. **How to create the condition**, when the behaviour depends on one:
   - how to make an alarm appear (for example, which System Simulator object and event)
   - how to reach an empty, loading, disconnected or error state (for example, the exact command
     to stop a translator container and to start it again)
   - how to hit a limit (for example, "type exactly 256 characters")
   - which role or permission to sign in with

   If the condition cannot be produced through the UI, give the exact setup method (command,
   simulator setting, configuration change). If no method is known, write
   **"Setup method needed: <what is missing>"**. Never guess.

Every branch the code has for the function (each state, each validation rule, each error
message, each empty or failure case, each role difference) is either covered by a step or
listed as *not covered*, with the reason.

## 5. Expected results

- Every step that checks something has an expected result. Steps that only set something up
  may say "(setup step)".
- Expected results are observable and exact: the text shown, which element, what changes, and
  what must not change.
- Number the expected results to match the checks in the Objective: "Check 2: …".
- Not allowed: "works", "completes without error", "is displayed and available", "as expected",
  unless that exact thing is the check, stated precisely.

## 6. Preconditions and setup

- Preconditions go in the **Precondition** field, never as a step.
- Common setups are defined once as **setup profiles** on the master workbook's *Setup* tab
  and referenced by name, for example:
  - `SP-01`: signed in as the administrator test account; one System Simulator sub-system connected.
- A setup profile lists the sign-in account (user name and password), the sub-systems, and the
  data that must exist.
- A test that changes data ends with **Cleanup** steps that restore the starting state.

## 7. Test data and credentials

- Use concrete values. If a value is not known, write **"Data needed: <what>"**. Never invent data.
- Test-account credentials for the local test environment are included where a test needs
  them: in the setup profile, or in the test's Test Data for a role-specific test.
- System secrets are never included: environment files, secret-vault values, keys, tokens,
  certificates, connection strings.

## 8. Test types (Labels)

Use the existing values: `Positive`, `Negative`, `Edge_Case`, `Error_Handling`,
`Risk-Based`, `Regression`. A test that checks several things gets the label of its main check.

## 9. Additional tests

When a code behaviour has no test, propose one. Mark it **New**, and give the behaviour it covers
(with code evidence), why it matters, and the risk ID. New tests follow this standard and need
approval like any other change.

## 10. Master workbook columns (not all exported to Zephyr)

| Column | In Zephyr CSV |
|---|---|
| Test ID, Name, Objective (checks), Precondition, Steps, Test Data, Expected Results, Priority, Test Type | Yes |
| Suite, Export Status, Requirement IDs, Code exercised (`file:function`), Risk IDs, Replaces (old Zephyr keys), Branch basis | No (master only) |

## 11. Archiving old tests

- Every old test maps to the new test(s) that replace it, or is marked *Dropped*, with the reason.
- After the new tests are imported, the old Zephyr keys in the mapping are listed for archiving.
- The mapping is kept with the Test Plan so the history can always be traced.

---

## Example (format only, not yet checked against the code or the app)

**Name:** `[GLS-ON-014] Object details: layout and copying property values`
**Objective:** Checks: 1. Every object type opens in the same details layout. 2. A type with no
special view uses the standard layout. 3. A property value can be copied.
**Precondition:** SP-02 (signed in as the administrator test account; a sub-system with objects of
at least two types).
**Test data:** Object types: *Data needed: the current test does not name them; take them from the code.*

| # | Step | Expected result |
|---|---|---|
| 1 | In Object Navigator › Sub-Systems, click an object of the first type. | Check 1: the right side shows a commands tab and a properties tab. |
| 2 | Click an object of the second type. | Check 1: the same two tabs, in the same layout. |
| 3 | Click an object of a type that has no special view. | Check 2: the same standard layout; the pane is not blank and no "unsupported view" message appears. |
| 4 | On the properties tab, point at any property row. | Check 3: a "Copy" tooltip appears. |
| 5 | Click the copy button on that row, then paste into any text box. | Check 3: the tooltip changes to "Copied!" and the pasted text is the property's value. |
