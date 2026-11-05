---
name: test-case-design
description: >
  Write and rewrite manual test cases for Glass, in plain language, that exercise
  the code under test fully, with detailed steps, exact expected results,
  minimal repeated setup, GLS- test IDs, and full traceability.
---

# Test-Case Design

Follow `templates/test-writing-standard.md` (v1.1). It overrides the style of the existing
GlassTestingDocs tests. Existing tests are evidence of what was covered, not a model
to copy. The approved style example is the Context Viewer sample:
`output/2026-11-04_6f47ba2d/sample-context-viewer/changes.json`.

## Each test contains

- Name: `[GLS-<area>-<nnn>] <Item>: <what the test checks>`
- Objective: the numbered list of checks the test covers
- Precondition: a short setup profile (SP-xx: sign-in, browser, and which one-time setup
  test has been run) and anything extra
- Test data: concrete values, including the test-account credentials it needs
- Numbered steps: short commands, each with where, what, with what, and how to create the condition
- A declarative expected result for every step that checks something, numbered to its check
- Cleanup, if the test changes data
- Priority and test type (Label)
- Notes: explanations, caveats, internal references (D-, CR-, RS-, O- IDs), and the purpose
  of any developer-tools use
- Master-only traceability: Requirement IDs, Code exercised (`file:function`), Risk IDs,
  Replaces (old Zephyr keys), Branch basis, Export Status

Each suite also has ONE one-time setup test (Label `Setup`, title
`<Suite> setup: <what it creates> (run once)`) holding the how-to for the shared data.

## How to design the tests for a function

1. **Find the function in the code.** Use the requirement, then search the UI code in
   `Applications/glass-react/src/` and `Services/<Service>/WebComponents/src/`.
2. **List what the code does:** every state, condition, validation rule, error or empty
   message, role or permission difference, and what happens on failure or disconnect.
   Record `file:line` for each.
3. **Work out how a tester triggers each one,** in user terms: which screen, control and data,
   and how to create the condition (simulator event, stopping a container, exact input length,
   sign-in role). Prefer a manual user action; use developer tools only to verify, validate or
   simulate data, or to perform an action no manual step can. If you can't find a way, write
   "Setup method needed: …". Never guess.
4. **Group the behaviours into tests:** one function and one setup per test, several checks
   allowed. Split by the rules in the standard (§3).
5. **Write the steps and expected results in plain language.** Steps are short commands.
   Results are declarative statements that prove every part of the check, including what must
   not appear. No code words or internal references in steps or results; code references go in
   *Code exercised*, explanations in Notes.
6. **Check coverage:** every behaviour from step 2 is covered by a check, or listed as not
   covered with the reason. Propose **New** tests for gaps.
7. **When rewriting existing tests:** map every old test to its replacement(s), or mark it
   *Dropped* with the reason, so it can be archived.

## Rules

- Several checks per test are fine when they exercise the same function and share setup.
  List them in the Objective.
- Never: "works", "completes without error", "is displayed and available", "as expected".
- No separate "Navigate to", "Focus on" or "Precondition" steps.
- Use concrete test data. Never fabricate it: write "Data needed: …" instead.
- Include the test-account credentials where a test needs them. Never include system secrets
  (environment files, secret-vault values, keys, tokens, certificates, connection strings).
- A test that uses developer tools says what for in Notes: "Developer tools: verify / validate /
  simulate data / perform <action> - <why>".
- Tests that depend on an unapproved candidate requirement are provisional and are not
  exported.
- Skip anything in `_excluded_test_cases.json` or the Ignored tab.

Never modify source code.
