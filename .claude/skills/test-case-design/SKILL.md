---
name: test-case-design
description: >
  Generate maintainable manual test cases with clear preconditions, data,
  actions, expected results, and traceability.
---

# Test-Case Design

Each test must contain:

- Test ID
- Name
- Objective
- Risk references
- Requirement IDs
- Priority
- Test type
- Preconditions
- Test data
- Numbered steps
- Observable expected result for each meaningful step
- Cleanup or restoration
- Notes or open questions

## Design rules

- Follow the existing structure and style of test cases.
- One principal purpose per test.
- Use precise user actions and observable results.
- Avoid vague results such as "works correctly."
- Do not combine unrelated validation into one long test.
- Use parameterization when behavior is identical across data variations.
- Keep materially different workflows separate.
- Include only meaningful negative and boundary coverage.

Tests dependent on unapproved candidate requirements are provisional or blocked.

Never fabricate test data.

Never modify source code.