# Glass test-writing standard

## 1. IDs and names

| ID | Meaning |
|---|---|
| `GLASS-<area>-<nnn>` | A new-style test. Assigned once and never reused, even after the test is removed (the ID registry records every ID issued). |
| `<area>` | HP Home page, AM Alarm Manager, CV Context Viewer, ON Object Navigator, ST Settings, GC Glass Chat (Deferred) |
| `Setup-nn` | Setup profile (Setup tab) |
| `R<n>` | Risk (Risk Analysis tab) |
| `D<n>`, `Q<n>` | Defect, open question for the Glass team (Defects tab) |
| `UX-<n>` | UX suggestion (UX Suggestions tab) |
| `RQ-<nnn>` | Requirement suggestion (Requirements Suggestions tab) |
| `CR-n` | Candidate requirement |
| `DS-n` | Discrepancy |
| `O-n` | Open item waiting for a decision |
| `<tab>\|<row>` | Requirement ID in the Glass Application Directory, for example `Context Viewer\|1` |
| `HARM-<n>` | Jira ticket, in code evidence |

- Name: `[<ID>] <Item>: <what the test checks>`, at most 90 characters including the `[<ID>] ` prefix, so at most 75 characters after the prefix. Example: `[GLASS-AM-014] View mode: switch between List, Map and Synopsis views`
- Severity: C (Critical), H (High), M (Medium), L (Low).

## 2. Plain language

Write for a tester who knows how to use Glass but has never seen its code.

- Use short sentences, active voice, present tense: "Click 'Map View'." not "The Map View button should be clicked."
- **Short over explanatory.** Steps are short commands: "Click 'Door'." Steps give no reasons or background. A result may include a short reason when it helps the tester judge the result (§5). Longer explanations, code references and caveats go in **Notes**.
- One control per sentence. Name the control, not where to look for it, unless it is hard to find. Common units are fine: "Wait 10 s."
- Use the exact on-screen labels, in quotes, taken from the code: `'Toggle Split Map'`.
- No code words in steps or expected results: no component names, no "SignalR", "state", "prop", "render" or "backend". Describe what the user does and sees. Code references go only in the master workbook's *Code exercised* column.
- HTTP or HTTPS status codes (for example 200, 401, 403, 502) and the error text shown in F12 Console are acceptable in steps and results. They are not code words, and no user-confusion issue is recorded for them.
- **No internal references in tester text.** Titles, objectives, steps and results contain no discrepancy, candidate, risk or open-item IDs (DS-n, CR-n, R<n>, O-n), no branch names, and no web addresses or technical names. Put them in Notes. Write a known failure as an instruction: "If the button is not shown, record a defect and go to step 5."
- One idea per sentence.
- If a technical term cannot be avoided (for example a sub-system type), use the name shown on screen.
- **Plain words.** Outside quoted on-screen labels, use words a non-technical tester knows: "entry" or "box" (not "card"), "side menu" (not "drawer"), "status label" (not "chip" or "pill"), "count" (not "badge", for a number beside an icon), "pop-up window" (not "dialog"), "loading circle" (not "spinner"), "list of contexts" (not "context panel"), "refresh the page" (not "reload"). Quoted labels keep the exact on-screen text, and the 'Badge' credential object keeps its name.

### End user first; developer tools

- **The tester exercises Glass as an end user, not a developer.** Manual user actions in the Glass UI (clicks, typing, navigation) are preferred for every action under test.
- **Developer tools may be used to verify, validate or simulate data**: for example, to confirm that a connection closed, to read a value the UI does not show, or to create a condition (offline, slow network, a specific response) that cannot be produced through the UI.
- **Developer tools may also perform the action under test**, but only when a manual user action cannot do it, or cannot do it reliably. Say why in Notes.
- A test that uses developer tools says so in Notes: "Developer tools: verify / validate / simulate data / perform <action> - <what for, and why no manual action>". Steps name the panel in plain words; identifying details (for example the name a connection starts with) go in Test Data.

## 3. What one test covers

A test is built around **one function** of the product (for example "switching the alarm view mode" or "the object details pane"), done from **one setup**.

- A test **may check several things** when they exercise the same function and share the same setup. This avoids repeating the same setup across many small tests.
- Every objective is listed, numbered, in the test's **Objective** ("Objectives: 1. … 2. … 3. …"), so it is clear what the test covers without reading the steps. Objectives state what the user should see; current behavior that would confuse a user is never restated as an objective.
- **Split** a test when:
  - the checks need a different setup or sign-in role
  - they exercise a different function
  - an early check failing would make the remaining, unrelated checks impossible to run
  - the test would go beyond about 12 steps
- Keep each check's steps together and in an order a tester can follow from start to finish.

## 4. Steps: how to exercise the code

Every step tells the tester exactly how to make the product do the thing being tested. Use the code to work out what triggers each behavior, then describe it in user terms.

Each step states:

1. **Where:** the screen and area: "In Alarm Manager › Alarm activity, …". No separate "Navigate to" or "Focus on" steps.
2. **What:** the control, by its exact label, and the action: click, type, select, hover, drag.
3. **With what:** the exact data to use: values, names, lengths, which object or alarm.
4. **How to create the condition**, when the behavior depends on one:
   - how to make an alarm appear (for example, which System Simulator object and event)
   - how to reach an empty, loading, disconnected or error state (for example, the exact command to stop a translator container and to start it again)
   - how to hit a limit (for example, "type exactly 256 characters")
   - which role or permission to sign in with

If the condition cannot be produced through the UI, give the exact setup method (command, simulator setting, configuration change, developer tools). If no method is known, write **"Setup method needed: <what is missing>"**. Never guess.

Every branch the code has for the function (each state, each validation rule, each error message, each empty or failure case, each role difference) is covered by a step.

## 5. Expected results

- Every step that checks something has an expected result. A test's own setup steps (data only that test uses) come first; their result starts "Setup step:" and says what now exists.
- A test that needs the suite's shared data does not refer to the setup test in step 1. Its Precondition says the setup test has been run once (§6), and ends "From the setup test: <the specific items it uses>." Leave general phrases such as "the sub-systems" out.
- **Results are declarative statements**: full sentences that state an observable fact, wherever possible. "Only 'Door' is highlighted. Only the 'Door' group is shown." Not fragments ("Only doors."), not instructions, not "should".
- **One result per line, labeled with its objective.** Every result starts with "Objective n:", matching objective n, on its own line in the Expected Result cell. The label is shown in the workbook and in Zephyr, so each objective can be traced to the results that verify it.
- Expected results are observable and exact: the text shown, which element, what changes, and what stays the same.
- **The results prove the objective.** Together, the results labeled "Objective n:" prove every part of objective n: each count, name, state and condition it states. A result that only shows something appeared does not prove an objective about its contents. Where the objective says "only", the result says what is shown: "Only the 'Door' group is shown, with the 2 doors."
- **The steps produce what the objective describes.** If an objective depends on a state (for example a hidden panel), a step creates that state before the result checks it.
- **Cleanup never proves an objective.** Results of cleanup steps carry no "Objective n:" label. A check an objective needs is a numbered step.
- **State what should happen, not what must not.** Name exactly what is shown: the counts, labels and states a defect would change. Do not list what is absent unless it was removed as part of that specific test or the objective names it.
- **Concise results.** One statement of what should happen, then at most one line, on its own line, "If <it does not happen>, record a defect (silent failure)." or "…, record a user-confusion issue." Data to note starts "Record …". A short reason stays in the result when it helps the tester judge it ("…record a user-confusion issue: disabled buttons with nothing to scroll look broken."); remove only words that add no value. "(silent failure)" is the only label.
- Shortening never removes an assertion; it removes explanation that adds no value.
- **Times.** Where no requirement gives a time, write "Record how long …" instead of a fixed wait. Where a time is expected, write "within about <time>" and add "If it takes longer than about <time>, or nothing changes until the page is refreshed, record a defect (silent failure)."
- Not allowed: "works", "completes without error", "is displayed and available", "as expected", "correctly", "properly", unless that exact thing is the check, stated precisely.

## 6. Preconditions and setup

- Preconditions go in the **Precondition** field, never as a step.
- Preconditions go in the **Precondition** field. A test's own setup steps (data only that test uses) are its first steps, not preconditions (§5).
- Common preconditions are defined once as **setup profiles** on the master workbook's *Setup* tab and referenced by name. A setup profile is short: which setup test has been run, and only what a test needs beyond it (a different account, a PowerShell window, a second session, camera recordings, the window width). The sign-in and browser belong to the setup test's own profile. It holds no how-to except where a test depends on it. For example:
  - `Setup-01`: The setup test [GLASS-CV-001] 'Context Viewer setup: sub-systems and test contexts (run once)' has been run once.
- The Precondition field in Zephyr carries the setup profile text in full, without the profile ID (the exporter writes it out). A profile that builds on another is written as a bullet under "Also needed:".
- A test that changes data ends with **Cleanup** steps that restore the starting state.
- **Each suite stands alone.** A suite's setup test creates all the data its tests use, and its tests do not rely on another suite having been run or not run.
- A test that deletes or breaks shared data says in its Precondition to run after the other tests of the suite and why (for example "it deletes 'Simulator A', which the other tests use, until its cleanup restores it"), and ends with a cleanup that restores the data.

## 7. Test data and credentials

- Use concrete values. If a value is not known, write **"Data needed: <what>"**. Never invent data.
- Pending data never blocks a test: testers provide it outside this agent. "Data needed" stays in Test Data; it is not a status and not a "blocked" note.
- Very large data sets (for example several thousand objects) are inserted through the API, which is deferred. A test or objective that needs them is a separate Deferred test.
- Each sub-system a test adds, together with the suite's shared data, has its own connection: two sub-systems of the same type never use the same hostname, port and user name, unless testing duplication is one of the test's objectives. Glass rejects only a duplicate name, so a duplicate connection would add the same server twice. A sub-system that must never connect uses a reserved '.invalid' hostname, such as `no-such-host.qa.invalid`. Never use 10.255.255.1: it is a gateway in the test network, not an unused address.
- Test-account credentials for the local test environment are included where a test needs them: in the setup profile, in the setup test's Test Data, or in the test's Test Data for a role-specific test.
- System secrets are never included: environment files, secret-vault values, keys, tokens, certificates, connection strings.

## 8. Test types (labels)

Use the existing values: `Positive`, `Negative`, `Edge_Case`, `Error_Handling`, `Risk-Based`, `Regression`, `Setup`, `Accessibility`. A test that checks several things gets the label of its main objective. One-time setup tests are labeled `Setup`.

## 9. Additional tests

When a code behavior has no test, propose one. Mark it **New**, and give the behavior it covers (with code evidence), why it matters, and the risk ID. New tests follow this standard and need approval like any other change.

## 10. Master workbook columns (not all exported to Zephyr)

| Column | In Zephyr CSV |
|---|---|
| Name (starts with the Test ID), Objective (numbered objectives), Precondition, Steps, Test Data, Expected Results, Priority, Test Type | Yes |
| Suite, Status, Requirement IDs, Code exercised (`file:function`), Risk IDs, Branch basis, Notes | No (master only) |

---

## Example

- **Name:** `[GLASS-CV-003] Any Context: filter the view by object type and return to All`
- **Label:** Positive. **Precondition:** Setup-01.
- **Objective:** Objectives: 1. The filter starts on 'All'. 2. A type without video shows only that type, with commands and properties; no camera tiles. 3. 'Camera' or another single type shows only that type. 4. 'All' shows every object again, with the cameras first.

| # | Step | Expected result |
|---|---|---|
| 1 | In Context Viewer, click 'Context A'. | Objective 1: 'All' is highlighted. The camera tiles and the right pane are shown. |
| 2 | Click 'Door'. | Objective 2: Only the 'Door' group is shown, with the 2 doors, and no camera tiles. Each door row is open and shows 'Unlock' and 'Lock'. |
| 3 | On the first door, click 'Properties'. | Objective 2: Only the first door shows its properties. |
| 4 | Click 'Camera'. | Objective 3: 'Camera' is highlighted. The 2 XProtect A tiles are shown. The right pane shows only the 'Camera' group, with the Simulator A camera. |
| 5 | Click 'Credential Holder'. | Objective 3: 'Credential Holder' is highlighted. Only the 'Credential Holder' group is shown, with 1 credential holder. |
| 6 | Click 'All'. | Objective 4: 'All' is highlighted. The 2 camera tiles are back in the main area. The right pane lists the 'Alarm', 'Camera', 'Credential Holder' and 'Door' groups, with all 5 objects that have no video. |