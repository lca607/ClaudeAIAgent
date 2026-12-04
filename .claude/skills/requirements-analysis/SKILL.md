---
name: requirements-analysis
description: Analyze requirements for clarity, completeness, consistency, feasibility, testability, dependencies, and traceability.
---

# Requirements analysis

For each requirement:

1. Assign or preserve a unique requirement ID.
2. Identify the actor, trigger, preconditions, behavior, and observable outcome.
3. Identify business rules and data constraints.
4. Identify roles and permissions.
5. Identify integrations and dependent components.
6. Evaluate whether the expected behavior is objectively testable.
7. Record ambiguity, missing information, or contradictions.
8. Compare the requirement with relevant implementation evidence.
9. Classify the result as:
   - Supported
   - Partially supported
   - Not supported
   - Implemented but undocumented
   - Ambiguous
   - Conflicting
   - Not yet evaluated

Never convert inferred behavior into an approved requirement.

## Implementation discovery

Also inspect the implementation for observable behavior that may represent undocumented requirements, and compare it with the documented requirements. Treat it as evidence of current behavior, not as an authoritative requirement source.

Look for:

- User-visible functionality not represented in requirements
- Business rules implemented in code but absent from requirements
- Validation rules
- Default values
- Limits and boundaries
- Role and permission behavior
- State transitions
- Error handling
- Recovery behavior
- Integration behavior
- Configuration-dependent behavior
- Data persistence behavior
- UI behavior
- API behavior
- Logging or audit behavior when relevant to product requirements

## Requirement classification

Every discovered behavior must be classified as one of:

- **DOCUMENTED REQUIREMENT:** The behavior is supported by an existing requirement.
- **PARTIALLY DOCUMENTED:** The requirement exists but the implementation contains additional behavior, constraints, or rules not documented by the requirement.
- **CANDIDATE REQUIREMENT:** The implementation contains observable product behavior for which no corresponding documented requirement was found.
- **IMPLEMENTATION DETAIL:** The behavior appears to be an internal technical implementation detail rather than a product requirement.
- **DISCREPANCY:** The implementation appears to conflict with a documented requirement.
- **UNCERTAIN:** There is not enough evidence to confidently classify the behavior.

## Candidate requirement approval

Never add a Candidate Requirement to the requirements document automatically. Present it in the report below and wait for an explicit decision:

- **APPROVE:** the candidate, as worded in the current report, may be added to the requirements document.
- **REJECT:** do not add it.
- **REVISE:** update the wording and present it again.
- **DEFER:** keep it in the candidate report; do not change the requirements document.

## Candidate requirement report

Write each candidate requirement as a row of the Glass Application Directory, in its eight columns and wording style:

```
## CR-[number]

- Change: New row / Add to <tab>|<row> / Change <tab>|<row>
- UI Area:
- Area Section:
- Item:
- Secondary Item:
- PreCondition:
- Action:
- Secondary Action:
- Requirements: [one short declarative line per requirement]
- Wording it replaces: [for a change, the current text]
- Reason: [why this is product behavior, and what it means for testing]
- Code evidence: [file:line]
- Tests: [affected test IDs]
- Confidence: H / M / L
- Decision required: APPROVE / REJECT / REVISE / DEFER
```

For an addition to an existing row, copy that row's other seven columns unchanged. When the behavior needs a product decision, give option A and option B Requirements. Write discrepancy rewording options the same way.

## Requirements suggestions

- Record every requirement suggestion in `glass/qa/glass-manual-test-plan/TestPlan/_requirements_suggestions_log.json` (draft first, copied after approval), with the next free RQ-<nnn> ID, in the eight Glass Application Directory columns: the change, the wording it replaces, the evidence, the decision, and "Added <date>" when it is applied to the Glass Application Directory.
- A candidate requirement keeps its CR-n ID. Only once its wording has been added to the Glass Application Directory does it also get the next free RQ-<nnn> ID and a log entry; both IDs are kept.
- The Test Plan's Requirements Suggestions tab is rebuilt from that log on every build.