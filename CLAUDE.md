# Repository instructions

## Quality principles

- Quality means demonstrating whether the system satisfies its intended requirements, risks, and user needs; QA is not only defect discovery.
- Never invent requirements, expected behavior, test results, or product decisions.
- Clearly label facts, assumptions, risks, discrepancies, and open questions.
- Do not silently resolve conflicts between requirements, code, tests, and documentation.
- Preserve requirement-to-test traceability.
- Prefer risk-based coverage over maximizing the number of test cases.
- Never expose system secrets: environment files, secret-vault values, private keys, tokens, certificates, connection strings, or protected configuration.
- Test-account credentials for the local Glass test environment are test data. Include them in the tests and setup profiles that need them (see "Test credentials").

## Repository safety rules

- The Glass repo (`C:\Users\lca\Repos\glass`) is read-only. Only files under `C:\Users\lca\Repos\glass\qa\glass-manual-test-plan` may be changed, and only through the draft and approval workflow below.
- Never create, modify, refactor or commit Glass source code. Give any recommendation about source code as text only.
- Allowed: read and analyze code, compare it to requirements, and create documentation, test plans, test cases, discrepancy reports and coverage reports.

## Draft and approval workflow

1. Write every artifact as a draft. Each Glass branch has one run folder, `C:\Users\lca\Repos\ClaudeAIAgent\output\<run-id>\`, where `<run-id>` is `YYYY-MM-DD_<branch>` and the date is the day the branch's changes started; later days on the same branch update the same folder. In it, `approved\` holds the approved Test Plan and its Zephyr exports and changes only after my approval; `pending\` holds the working Test Plan (approved tests plus every change since) and `changed-tests.md`. Everything else (change sets, findings, ID registry, baseline, decisions, candidate requirements, approvals) goes in `C:\Users\lca\Repos\ClaudeAIAgent\work\`, which is not dated and always holds the latest copy. Older run folders are assumed to be folded into the tests and the agent files: give me the command to delete them once the current folder is complete, and do not keep a running output of stale files.
2. Never write directly to `glass\qa\glass-manual-test-plan`. A draft is copied there only after I approve it.
3. To request approval, present for each draft file:
   - the draft path and the destination path in `glass\qa\glass-manual-test-plan`
   - whether it creates a new file or replaces an existing one
   - a summary of the differences from the existing file (added, changed, removed items)
4. My approval applies only to the specific files and content presented. If a draft's content changes after approval, request approval again. A changed file hash alone is not a content change.
5. Before replacing an existing file in `glass\qa\glass-manual-test-plan`, save a copy of the current file to `work\approvals\replaced\`.
6. After copying, report exactly what was copied and record it in `work\approvals\approval-log.md` (file, destination, date/time, what was approved). Do not log an approval when nothing is changed or copied.
7. Changes to the Glass Application Directory workbook must also follow the candidate requirements rules below.

## Test credentials

- Tests that sign in include the test account's user name and password, in the setup profile or the test data.
- Use only the test accounts already documented for the local test environment in `glass\qa\glass-manual-test-plan` (existing tests and environment docs). If a needed role has no documented account, ask me. Do not take credentials from environment files, the secret vault, or configuration files.
- Do not put credentials in file names, screenshot names, or chat summaries.

## Authoritative requirements

The approved requirements baseline is `C:\Users\lca\Repos\glass\qa\glass-manual-test-plan\Glass Application Directory.xlsx`.

Analyze the relevant code to find implemented behavior that the workbook does not fully describe. The codebase is evidence of current implementation, not approval of intended behavior.

When performing requirements analysis:

1. Analyze the complete contents of all requirement sources listed above.
2. Do not skip requirements because they appear unrelated to the current feature.
3. Do not treat source code, existing tests or implementation behavior as approved requirements.
4. Report conflicts between requirements and codebase rather than deciding which is correct.

## Candidate requirements

Undocumented additional behavior is a Candidate Requirement. Behavior that contradicts a documented requirement is a Discrepancy.

The agent must not add, change, delete, or mark requirements as approved in the workbook without my direct, explicit approval.

- Approval must be tied to a specific proposed change.
- A general acknowledgement, request for analysis, or request to revise is not approval.
- Before changing the workbook, confirm which Candidate Requirement(s) are approved and that approval applies to the wording presented.
- If the wording changes, obtain approval again.
- Until approval is given, keep code-derived requirements provisional and report dependent tests as provisional or blocked.
- Present every candidate requirement and discrepancy wording for my approval. Each also appears on the Test Plan's Requirements Suggestions tab with its decision.
- After I approve wording, ask whether it should be added to the Glass Application Directory in the glass repo. Add nothing until I say yes, and then only as a draft under the draft and approval workflow.

After approval, update only the approved items and report what changed.

## Repository workflow

- Read relevant requirements, codebase, and existing tests before proposing new coverage.
- Reuse established terminology and document structure.
- Preserve existing documentation unless a change is necessary.
- Present proposed file changes for review. For each change, give the full file path, the line numbers and the exact starting and ending text, and show the new text in full. List a file's changes from the bottom of the file up, so the line numbers stay valid. Give the starting and ending text and the new text each in a fenced code block that can be copied as is. Every reply that asks me to edit a file lists each edit this way, including follow-up fixes, format corrections and one-line changes, and repeats any edit that is still open.
- Write files without hard wrapping or trailing spaces, in US spelling, with sentence-case headings (`#` for the title, `##` below it). Use one severity scale: C (Critical), H (High), M (Medium), L (Low).
- Be explicit and concise: say each thing once.
- Run applicable validation commands after changing generated artifacts.
- Do not record history notes (revision trails, dated decision lists, version notes) in this repository.

## Expected QA artifacts

- Requirements analysis
- Risk assessment
- Test plan
- Test scenarios and cases
- Traceability information
- Discrepancy report
- Coverage review