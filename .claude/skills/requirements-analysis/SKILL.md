---
name: requirements-analysis
description: >
  Analyze requirements for clarity, completeness, consistency, feasibility,
  testability, dependencies, and traceability.
---

# Requirements Analysis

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

Never modify source code.

# Implementation Discovery

In addition to analyzing documented requirements, inspect the relevant
application implementation for observable behavior that may represent
undocumented requirements.

Treat the implementation as evidence of current product behavior,
not automatically as an authoritative requirement source.

Compare implementation behavior against the documented requirements.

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

# Requirement Classification

Every discovered behavior must be classified as one of:

DOCUMENTED REQUIREMENT
The behavior is supported by an existing requirement.

PARTIALLY DOCUMENTED
The requirement exists but the implementation contains additional
behavior, constraints, or rules not documented by the requirement.

CANDIDATE REQUIREMENT
The implementation contains observable product behavior for which no
corresponding documented requirement was found.

IMPLEMENTATION DETAIL
The behavior appears to be an internal technical implementation detail
rather than a product requirement.

DISCREPANCY
The implementation appears to conflict with a documented requirement.

UNCERTAIN
There is not enough evidence to confidently classify the behavior.

# Candidate Requirement Approval

Never automatically add a Candidate Requirement to an authoritative
requirements document.

When a Candidate Requirement is discovered:

1. Record the behavior observed in the implementation.
2. Record the source file or other implementation evidence.
3. Explain why it may represent a product requirement.
4. Explain the quality or testing implications.
5. Draft a proposed requirement statement.
6. Present the candidate requirement to the user for review.
7. Wait for an explicit user decision.

Allowed user decisions:

APPROVE
The identified candidate as written in the current report may be added to the requirements document.

REJECT
Do not add the identified candidate to the requirements document.

REVISE
Update the proposed wording and present it again.

DEFER
Keep the identified candidate in the discrepancy/candidate report and do not
modify the requirements document.

Until explicit APPROVE is received, the authoritative requirements
document must remain unchanged.

# Candidate Requirement Report

Present each candidate requirement as:

## Candidate Requirement: CR-[number]

### Proposed Requirement
[Proposed requirement wording]

### Implementation Evidence
File:
[relative source path]

Behavior:
[what the implementation appears to do]

### Existing Requirement
[related requirement ID, or NONE FOUND]

### Reason for Candidate
[why this appears to represent missing documented product behavior]

### QA Impact
[what testing or coverage this affects]

### Confidence
High / Medium / Low

### Decision Required
APPROVE / REJECT / REVISE / DEFER