# Glass test-writing standard

**Status:** APPROVED v1.2 by the user on 2026-11-05 (v1.1 2026-11-05, v1.0 2026-11-04).
Any change to this file needs the user's approval again.

Key decisions (user, 2026-11-04):
- The test ID goes at the start of the test Name.
- Old Zephyr tests are archived after the rewritten tests are imported.
- Test-account credentials are included in tests that need them.
- A test may check several things if they exercise the same function.
- Tests are written in plain language.
- Steps give detailed instructions for how to exercise the code under test.

Key decisions (user, 2026-11-05, v1.1):
- Each suite has a one-time setup test, labelled `Setup`; preconditions stay short.
- Steps are short commands; explanations go in Notes.
- Expected results are declarative statements that prove the objectives and reveal defects.
- No internal references (discrepancy, candidate or risk IDs, branch names) in tester text.
- The tester exercises Glass as an end user. Developer tools may verify, validate or simulate
  data, and may perform the action under test, but a manual user action is preferred.
- v1.2: every old test is rewritten in the new style, including Deferred tests, which stay
  Deferred.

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
- **Short over explanatory.** Steps are short commands: "Click 'Door'." No reasons, background
  or "because" clauses in steps or results. Explanations, code references and caveats go in
  **Notes**, not in what the tester reads.
- One control per sentence. Name the control, not where to look for it, unless it is hard to find.
  Common units are fine: "Wait 10 s."
- Use the exact on-screen labels, in quotes, taken from the code: `'Toggle Split Map'`.
- No code words in steps or expected results: no component names, no "SignalR", "state", "prop",
  "render", "API" or "backend". Describe what the user does and sees.
  Code references go only in the master workbook's *Code exercised* column.
- **No internal references in tester text.** Titles, objectives, steps and results contain no
  discrepancy, candidate, risk or open-item IDs (D-n, CR-n, RS-n, O-n), no branch names, and no
  web addresses or technical names. Put them in Notes. Write a known failure as an instruction:
  "If the button is not shown, record a defect and go to step 5."
- One idea per sentence. Avoid "verify that it works", "as expected", "correctly", "properly".
- If a technical term cannot be avoided (for example a sub-system type), use the name shown on screen.

### End user first; developer tools

- **The tester exercises Glass as an end user, not a developer.** Manual user actions in the
  Glass UI (clicks, typing, navigation) are preferred for every action under test.
- **Developer tools may be used to verify, validate or simulate data**: for example, to confirm
  that a connection closed, to read a value the UI does not show, or to create a condition
  (offline, slow network, a specific response) that cannot be produced through the UI.
- **Developer tools may also perform the action under test**, but only when a manual user
  action cannot do it, or cannot do it reliably. Say why in Notes.
- A test that uses developer tools says so in Notes: "Developer tools: verify / validate /
  simulate data / perform <action> - <what for, and why no manual action>". Steps name the
  panel in plain words; identifying details (for example the name a connection starts with)
  go in Test Data.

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
   simulator setting, configuration change, developer tools). If no method is known, write
   **"Setup method needed: <what is missing>"**. Never guess.

Every branch the code has for the function (each state, each validation rule, each error
message, each empty or failure case, each role difference) is either covered by a step or
listed as *not covered*, with the reason.

## 5. Expected results

- Every step that checks something has an expected result. Steps that only set something up
  may say "(setup step)".
- **Results are declarative statements**: full sentences that state an observable fact, wherever
  possible. "'Door' is highlighted. No camera tiles are shown." Not fragments ("Only doors."),
  not instructions, not "should".
- Expected results are observable and exact: the text shown, which element, what changes, and
  what must not change.
- **The results prove the objective.** Together, the results for Check n prove every part of
  objective n. If the objective says "only", the results name what must not appear.
- **Write results to reveal defects.** Assert what must not happen as well as what must: other
  types are absent, the old state is gone, no spinner or error message is shown, exactly N
  items are present. Include the counts, labels and states that a defect would change.
- Shortening never removes an assertion; it removes explanation only.
- Number the expected results to match the checks in the Objective: "Check 2: …".
- Not allowed: "works", "completes without error", "is displayed and available", "as expected",
  unless that exact thing is the check, stated precisely.

## 6. Preconditions and setup

- Preconditions go in the **Precondition** field, never as a step.
- Each suite has a **one-time setup test**, labelled `Setup`, titled
  `<Suite> setup: <what it creates> (run once)`. It holds the step-by-step instructions that
  create the shared data: sub-systems, contexts, activities, objects. Its own precondition is
  sign-in only. Run it once per environment, before the suite's other tests.
- Common preconditions are defined once as **setup profiles** on the master workbook's *Setup*
  tab and referenced by name. A setup profile is short: the sign-in account (user name and
  password), the browser, and which setup test has been run. It holds no how-to. For example:
  - `SP-01`: Sign in as the administrator test account. Chrome or Edge. The setup test
    [GLS-CV-006] 'Context Viewer setup' has been run once: 'Context A' (7 objects), 'Context B' (empty).
- The Precondition field in Zephyr carries the setup profile text in full (the exporter writes it out).
- A test that changes data ends with **Cleanup** steps that restore the starting state.

## 7. Test data and credentials

- Use concrete values. If a value is not known, write **"Data needed: <what>"**. Never invent data.
- Test-account credentials for the local test environment are included where a test needs
  them: in the setup profile, in the setup test's Test Data, or in the test's Test Data for a
  role-specific test.
- System secrets are never included: environment files, secret-vault values, keys, tokens,
  certificates, connection strings.

## 8. Test types (Labels)

Use the existing values: `Positive`, `Negative`, `Edge_Case`, `Error_Handling`,
`Risk-Based`, `Regression`, `Setup`. A test that checks several things gets the label of its
main check. One-time setup tests are labelled `Setup`.

## 9. Additional tests

When a code behaviour has no test, propose one. Mark it **New**, and give the behaviour it covers
(with code evidence), why it matters, and the risk ID. New tests follow this standard and need
approval like any other change.

## 10. Master workbook columns (not all exported to Zephyr)

| Column | In Zephyr CSV |
|---|---|
| Test ID, Name, Objective (checks), Precondition, Steps, Test Data, Expected Results, Priority, Test Type | Yes |
| Suite, Export Status, Requirement IDs, Code exercised (`file:function`), Risk IDs, Replaces (old Zephyr keys), Branch basis, Notes | No (master only) |

## 11. Rewriting and archiving old tests

- **Every old test is rewritten to this standard**: every test with a Legacy Ref that is not
  Retired, whatever its status (Legacy, Pending approval or Deferred).
- **Deferred tests** (Glass Chat, accessibility, and tests that need a direct API call) are
  rewritten like the others. Their rewrites keep the status *Deferred*: they are not exported
  until the user lifts the deferral.
- Every old test maps to the new test(s) that replace it, or is marked *Dropped*, with the reason.
- After the new tests are imported, the old Zephyr keys in the mapping are listed for archiving.
- The mapping is kept with the Test Plan so the history can always be traced.

---

## Example (approved style: Context Viewer sample, 2026-11-05)

Full sample: `output/2026-11-04_6f47ba2d/sample-context-viewer/changes.json`.

**Name:** `[GLS-CV-002] Any Context: filter the view by object type and return to All`
**Label:** Positive. **Precondition:** SP-01.
**Objective:** Checks: 1. The filter starts on 'All'. 2. A type without video shows only that
type, with commands and properties; no camera tiles. 3. 'Camera' or another single type shows
only that type. 4. 'All' shows every object again, with the cameras first.

| # | Step | Expected result |
|---|---|---|
| 1 | In Context Viewer, click 'Context A'. | Check 1: 'All' is highlighted. No other filter button is highlighted. The camera tiles and the right pane are shown. |
| 2 | Click 'Door'. | Check 2: 'Door' is highlighted; 'All' is not. No camera tiles are shown. Only the 'Door' group is shown, with the 2 doors. Each door row is open and shows 'Unlock' and 'Lock'. No 'Alarm', 'Camera' or 'Credential Holder' group is shown. |
| 3 | On the first door, click 'Properties'. | Check 2: The first door shows its properties. The second door still shows 'Unlock' and 'Lock'. |
| 4 | Click 'Camera'. | Check 3: 'Camera' is highlighted. The 2 XProtect A tiles are shown. The right pane shows only the 'Camera' group, with the Simulator A camera. No door, alarm or credential holder is shown. |
| 5 | Click 'Credential Holder'. | Check 3: 'Credential Holder' is highlighted. Only the 'Credential Holder' group is shown, with 1 credential holder. No camera tiles, doors or alarm are shown. |
| 6 | Click 'All'. | Check 4: 'All' is highlighted. The 2 camera tiles are back in the main area. The right pane lists the 'Alarm', 'Camera', 'Credential Holder' and 'Door' groups, with all 5 objects that have no video. |
