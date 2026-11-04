---
name: coverage-review
description: >
  Review a QA plan or test suite for missing risk, requirement, negative,
  boundary, integration, state, permission, and recovery coverage.
---

# QA Coverage Review

Review the proposed work independently.

Check:

- In-scope requirements without tests
- Tests without requirement or risk rationale
- Missing negative paths
- Missing boundary analysis
- Missing role or permission permutations
- Missing integration failure behavior
- Missing state-transition coverage
- Missing recovery and persistence checks
- Ambiguous expected results
- Duplicate or low-value tests
- Unstated test data or environment requirements
- Unsupported claims about execution or behavior

Return:

- Blocking issues
- Important gaps
- Optional improvements
- Suggested revised or additional tests
- Coverage that is intentionally excluded

Distinguish between coverage of approved requirements and provisional candidate requirements.

# Repository Restrictions

Do not modify source code.
