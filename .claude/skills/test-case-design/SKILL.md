---
name: test-case-design
description: >
  Write and rewrite manual test cases for Glass, in plain language, that exercise
  the code under test fully, with detailed steps, exact expected results,
  minimal repeated setup, GLS- test IDs, and full traceability.
---

# Test-Case Design

Follow `templates/test-writing-standard.md`. It overrides the style of the existing
GlassTestingDocs tests. Existing tests are evidence of what was covered, not a model
to copy.

## Each test contains

- Name: `[GLS-<area>-<nnn>] <Item>: <what the test checks>`
- Objective: the numbered list of checks the test covers
- Precondition: a setup profile (SP-xx) and anything extra
- Test data: concrete values, including the test-account credentials it needs
- Numbered steps, each with where, what, with what, and how to create the condition
- An exact expected result for every step that checks something, numbered to its check
- Cleanup, if the test changes data
- Priority and test type (Label)
- Master-only traceability: Requirement IDs, Code exercised (`file:function`), Risk IDs,
  Replaces (old Zephyr keys), Branch basis, Export Status

## How to design the tests for a function

1. **Find the function in the code.** Use the requirement, then search the UI code in
   `Applications/glass-react/src/` and `Services/<Service>/WebComponents/src/`.
2. **List what the code does:** every state, condition, validation rule, error or empty
   message, role or permission difference, and what happens on failure or disconnect.
   Record `file:line` for each.
3. **Work out how a tester triggers each one,** in user terms: which screen, control and data,
   and how to create the condition (simulator event, stopping a container, exact input length,
   sign-in role). If you can't find a way, write "Setup method needed: …". Never guess.
4. **Group the behaviours into tests:** one function and one setup per test, several checks
   allowed. Split by the rules in the standard (§3).
5. **Write the steps and expected results in plain language.** No code words in steps or
   results; code references go in *Code exercised* only.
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
- Tests that depend on an unapproved candidate requirement are provisional and are not
  exported.
- Skip anything in `_excluded_test_cases.json` or the Ignored tab.

Never modify source code.
