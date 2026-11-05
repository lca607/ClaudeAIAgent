# Proposed changes: test-writing standard v1.0 -> v1.1

Status: PROPOSED (not applied). `templates/test-writing-standard.md` is protected; apply
these edits yourself if you approve them. Source: user request 2026-11-05 ("one-time setup
test"; "short clear instructions over explanatory sentences"). Tried on the Context Viewer
sample (v2 of `output/2026-11-04_6f47ba2d/sample-context-viewer/changes.json`).

## 1. Section 2 (Plain language): add

- **Short over explanatory.** Steps are short commands: "Click 'Door'."
- **Results are declarative statements**, written wherever possible as full sentences that
  state an observable fact: "'Door' is highlighted. No camera tiles are shown." Not fragments
  ("Only doors."), not instructions, not "should".

## 1a. Section 5 (Expected results): add

- **The results prove the objective.** Together, the results for Check n prove every part of
  objective n. If the objective says "only", the results name what must not appear.
- **Write results to reveal defects.** Assert what must not happen as well as what must:
  the other types are absent, the old state is gone, no spinner or error message is shown,
  exactly N items are present. Include counts, labels and states that a defect would change.
- Shortening never removes an assertion; it removes explanation only.

## 1b. Section 2 (Plain language): add

- **The tester exercises Glass as an end user, not a developer.** Manual user actions in the
  Glass UI (clicks, typing, navigation) are preferred for every action under test.
- **Developer tools may be used to verify, validate or simulate data**: for example, to confirm
  that a connection closed, to read a value the UI does not show, or to create a condition
  (offline, slow network, a specific response) that cannot be produced through the UI.
- **Developer tools may also perform the action under test**, but only when a manual user
  action cannot do it, or cannot do it reliably. Say why in Notes.
- A test that uses developer tools says so in Notes: "Developer tools: verify / validate /
  simulate data / perform <action> - <what for, and why no manual action>". Steps name the
  panel in plain words, and the identifying details (for example the name a connection starts
  with) go in Test Data.
- **No internal references in tester text.** Titles, objectives, steps and results contain no
  discrepancy, candidate, risk or open-item IDs (D-n, CR-n, RS-n, O-n), no branch names, no web
  addresses or technical names. Put them in Notes. A known failure is written as an instruction:
  "If the button is not shown, record a defect and go to step 5."
- `tools/check_tests.py` warns on both.
- No reasons, background or "because" clauses in steps or results. Put explanations,
  code references and caveats in **Notes**, not in what the tester reads.
- One control per sentence. Name the control, not where to look for it, unless it is hard to find.
- Common units are fine: "Wait 10 s."

## 2. Section 6 (Preconditions and setup): replace the setup-profile bullets with

- Each suite has a **one-time setup test** (title `<Suite> setup: <what it creates> (run once)`),
  holding the step-by-step instructions that create the shared data: sub-systems, contexts,
  activities, objects. Its own precondition is sign-in only.
- A **setup profile** (SP-xx) is short: the sign-in account (user name and password), the
  browser, and "One-time setup test GLS-xx-nnn done: <what exists>". It holds no how-to.
- The Precondition field in Zephyr carries the setup profile text in full (the exporter
  writes it out).
- Run the setup test once per environment, before the suite's other tests.

## 3. Section 8 (Labels): add `Setup` (decided 2026-11-05)

Replace the list with: `Positive`, `Negative`, `Edge_Case`, `Error_Handling`, `Risk-Based`,
`Regression`, `Setup`. Add: "One-time setup tests are labelled `Setup`."
(Already supported by the tools: `TEST_TYPES` in `tools/testplan_model.py`.)

## 4. Header: version

Change the version line to `v1.1 (approved 2026-11-05)` and add a change-history line:
"v1.1: one-time setup tests and `Setup` label; short steps; declarative results that prove
the objectives; no internal references in tester text; developer-tools rules."

## 5. Related edit in `.claude/skills/test-case-design/SKILL.md` (protected)

- Line 19: `- Precondition: a setup profile (SP-xx) and anything extra` ->
  `- Precondition: a short setup profile (SP-xx: sign-in, browser, and which one-time setup test has been run)`
- After line 24, add: `- One-time setup test per suite (Label: Setup) holds the how-to for the shared data`
- In the steps rule (line 40), add: `Steps are short commands. Results are declarative statements
  that prove every part of the check, including what must not appear. Explanations go in Notes.`
