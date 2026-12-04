---
name: ux-analysis
description: Analyze the user experience of navigating and using this platform and call out areas that may cause user confusion or that could be improved.
---

# UX analysis

For each UI element, inspect:

- Visibility and accessibility
- Label clarity
- Input constraints and validation
- Feedback and error messages
- Navigation and workflow consistency
- Responsiveness and performance
- Alignment with design guidelines
- Consistency with platform conventions
- Overall user satisfaction

For each data element, evaluate:

- Accuracy and correctness
- Completeness
- Format and consistency
- Validation and constraints
- Visibility and accessibility
- Feedback and error messages
- Impact on related UI elements
- Overall user satisfaction

Record each observation and finding systematically, including the context, affected UI or data element, and any user impact.

Label unsupported areas as unassessed.

Do not infer user satisfaction, accessibility, responsiveness or performance from code alone.

Provide suggestions only.

## UX Suggestions tab

- Write each suggestion to the ux list in `work/findings.json`, with the next free UX-<n> ID and the columns of the Test Plan's UX Suggestions tab, in plain language. Code references go only in Code evidence.
- Read the Tester comments column first, and do not add a suggestion that repeats an existing one or one on the Ignored tab.
- Severity: C, H, M, L. Run `python tools/findings.py check`, then `python tools/findings.py apply`.