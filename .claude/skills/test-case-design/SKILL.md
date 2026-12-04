---
name: test-case-design
description: Write and rewrite manual test cases for Glass, in plain language, that exercise the code under test fully, with detailed steps, exact expected results, minimal repeated setup, GLASS- test IDs, and full traceability.
---

# Test case design

Follow `templates/test-writing-standard.md` for the content, style and structure of every test: name, objective, precondition and setup, test data, steps, expected results, cleanup, label, notes and master-only columns.

## How to design the tests for a function

1. **Find the function in the code.** Use the requirement, then search the UI code in `Applications/glass-react/src/` and `Services/<Service>/WebComponents/src/`.
2. **List what the code does:** every state, condition, validation rule, error or empty message, role or permission difference, and what happens on failure or disconnect. Record `file:line` for each.
3. **Work out how a tester triggers each one,** in user terms: which screen, control and data, and how to create the condition (simulator event, stopping a container, exact input length, sign-in role). Prefer a manual user action; use developer tools only to verify, validate or simulate data, or to perform an action no manual step can. If you can't find a way, write "Setup method needed: …". Never guess.
4. **Group the behaviors into tests:** one function and one setup per test, several objectives allowed (standard §3).
5. **Write the steps and expected results** to the standard (§2, §4, §5).
6. **Check coverage and alignment:** every behavior from step 2 is covered by an objective. Read each test as a tester would (agent, Test foundation rules). Propose **New** tests for gaps.
7. **When revising existing tests:** keep the test ID, change only what the code change affects, and retire a test with the reason when it is obsolete.

## Rules

- Tests that depend on an unapproved candidate requirement are provisional and are not exported.
- Do not write a test or objective that only checks that removed functionality is gone, for example an icon the product no longer has (my rule of 2026-10-05). An absence that follows from how existing behavior works, such as "no longer listed after a delete", is fine.
- Objectives state what the user should see; never restate current code behavior that would confuse a user as an objective or a pass result. The result records a defect or a user-confusion issue instead.
- Silent failure is a defect. For every action that can fail (a command, save, export or load), the result adds: "If <it> fails and nothing on screen says so, record a defect (silent failure)." "(silent failure)" is the only defect label.
- Never set up a test so it hides a defect: no retry or reload before recording a defect, no "or" result that passes either way, no limit that avoids a known bad case (window width, "do not scroll", a time window, data chosen to dodge a case), no exit that skips later checks, no fixed wait in place of recording how long something takes.
- Call out user confusion and inconsistent behavior with one line: "If <it happens>, record a user-confusion issue", followed by a short reason when it helps the tester (": <why it confuses>"). Add each one to the ux list in `work/findings.json`.
- A result that needs feedback no requirement asks for is written as a condition ("If nothing shows ..., record ..."), not as the pass condition.
- A test that needs a large amount of data set up by hand, which an API can create, uses the API where possible: the step names the API calls (route, body, number of requests) in Test Data, with the manual way as the alternative. The Precondition says "Deferred: this test uses the Glass API to set up its data, and API access is not set up in the test environment yet." The test is Deferred. Notes: "Deferred: bulk data (<what>)". One-time setup tests stay manual.
- Run `python tools/check_tests.py`. Resolve every error and every "may hide a defect" and "silent failure" warning. Warnings marked "ASK USER:" (long result lines, extra "If" lines, undefined labels, setup steps after checked steps, a step 1 that refers to the setup test) are questions: present each one to the user and ask how to resolve it; do not rewrite a test only to silence one. Apply review changes with `python tools/revise_changeset.py`.