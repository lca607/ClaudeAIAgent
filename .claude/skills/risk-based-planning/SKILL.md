---
name: risk-based-planning
description: Create a test plan based on feature risk, customer impact, change scope, technical complexity, integrations, and failure detectability.
---

# Risk-based test planning

For each risk, record:

- Risk statement
- Affected component or workflow
- User or business impact
- Conditions that could trigger failure
- Existing controls or coverage
- Proposed test approach
- Priority
- Remaining uncertainty

Prioritize coverage using:

- Severity of failure
- Likelihood of failure
- Detectability
- Change frequency
- Integration complexity
- Customer exposure
- Recovery difficulty

Priority and severity scale:

- C: Critical
- H: High
- M: Medium
- L: Low

## Risk Analysis and Defects tabs

- Every risk gets an R<n> ID on the Risk Analysis tab; tests list it in Risk IDs. There is no separate per-suite risk list.
- Write each risk and defect in plain language, like a test: what the user sees, why it matters, and for a defect the numbered steps to see it. Code references go only in Code evidence.
- Status: Open, Fixed, Changed, Cannot verify from code, To confirm or Accepted. Last checked: the Glass branch @ commit and the date.
- A fixed risk or defect stays on its tab with status Fixed.