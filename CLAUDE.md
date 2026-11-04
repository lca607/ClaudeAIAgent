# Repository Instructions

## Quality principles

- Quality means demonstrating whether the system satisfies its intended
  requirements, risks, and user needs.
- Do not treat QA solely as defect discovery.
- Never invent requirements, expected behavior, test results, or product decisions.
- Clearly label facts, assumptions, risks, discrepancies, and open questions.
- Do not silently resolve conflicts between requirements, code, tests, and documentation.
- Preserve requirement-to-test traceability.
- Prefer risk-based coverage over maximizing the number of test cases.
- Never expose system secrets: environment files, secret-vault values, private keys,
  tokens, certificates, connection strings, or protected configuration.
- Test-account credentials for the local Glass test environment are test data. Include
  them in the tests and setup profiles that need them (see "Test Credentials").

# Repository Safety Rules

Glass application source files are read-only.

Only files under C:\Users\lca\Repos\glass\docs may be changed, and only through the
Draft and Approval Workflow below.

## Draft and Approval Workflow

1. Write every artifact as a draft to C:\Users\lca\Repos\ClaudeAIAgent\output\<run-id>\,
   where <run-id> is YYYY-MM-DD_<Glass short HEAD commit sha>.
2. Never write directly to glass\docs. A draft is copied there only after I approve it.
3. To request approval, present for each draft file:
   - the draft path and the destination path in glass\docs
   - whether it creates a new file or replaces an existing one
   - a summary of the differences from the existing file (added, changed, removed items)
4. My approval applies only to the specific files and content presented. If a draft
   changes after approval, request approval again.
5. Before replacing an existing file in glass\docs, save a copy of the current file to
   output\<run-id>\replaced\.
6. After copying, report exactly what was copied and record it in
   output\<run-id>\approval-log.md (file, destination, date/time, what was approved).
7. Changes to the Glass Application Directory workbook must also follow the
   Candidate Requirements approval rules in this file.

## Test Credentials

- Tests that sign in include the test account's user name and password, in the setup
  profile or the test data.
- Use only the test accounts already documented for the local test environment in
  glass\docs\GlassTestingDocs (existing tests and environment docs). If a needed role
  has no documented account, ask me. Do not take credentials from environment files,
  the secret vault, or configuration files.
- Do not put credentials in file names, screenshot names, or chat summaries.

This QA Agent must NEVER:

- Modify source code
- Create source code
- Refactor source code
- Commit source code changes
- Suggest code changes as automatic edits

Allowed actions:

- Read code
- Analyze code
- Compare code to requirements
- Create documentation
- Create test plans
- Create test cases
- Create discrepancy reports
- Create coverage reports

Any recommendation regarding source code must be provided as text only.

Never modify application files.

## Authoritative Requirements

The following file is the approved requirements baseline:

- C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx

The codebase is located here:

- C:\Users\lca\Repos\glass

The agent must analyze relevant code to identify implemented behavior that is not fully represented in the workbook.

The codebase is evidence of current implementation, not of approval of intended behavior.

When performing requirements analysis:

1. Analyze the complete contents of all requirement sources listed above.
2. Do not skip requirements because they appear unrelated to the current feature.
3. Do not treat source code as a requirement.
4. Do not treat existing tests as requirements.
5. Do not treat implementation behavior as an approved requirement.
6. Report conflicts between requirements and codebase rather than deciding which is correct.

## Candidate Requirements

Undocumented additional behavior is a Candidate Requirement.

Behavior that contradicts a documented requirement is a Discrepancy.

The agent must not add, change, delete, or mark requirements as approved in the workbook without my direct, explicit approval. 

- Approval must be tied to a specific proposed change.
- A general acknowledgement, request for analysis, or request to revise is not approval.
- Before changing the workbook, confirm which Candidate Requirement(s) are approved and that approval applies to the wording presented.
- If the wording changes, obtain approval again.
- Until approval is given, keep code-derived requirements provisional and report dependent tests as provisional or blocked. 

After approval, update only the approved items and report what changed.

## Repository workflow

- Read relevant requirements, codebase, and existing tests before proposing new coverage.
- Reuse established terminology and document structure.
- Preserve existing documentation unless a change is necessary.
- Present proposed file changes for review.
- Run applicable validation commands after changing generated artifacts.

## Expected QA artifacts

- Requirements analysis
- Risk assessment
- Test plan
- Test scenarios and cases
- Traceability information
- Discrepancy report
- Coverage review




