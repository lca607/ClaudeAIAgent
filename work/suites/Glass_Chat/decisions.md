# Decisions: Glass Chat rewrite (run 2026-12-01_Updates_2747)

Branch basis: glass `Updates_2747` @ `6f47ba2d2f`, 0 ahead and 206 behind origin/main (last fetch 2026-11-17). The user chose to continue on the checked-out branch; the comparison with the latest main comes after approval.

## Run instructions in effect

- Every rewritten and new test keeps the status Deferred and is never exported: the chat window and its button are commented out on this branch (`App.tsx:10,54`, `ApplicationBar.tsx:74`).
- Numbering: candidate requirements CR-501 to CR-516, discrepancies DS-501 and up (none raised), setup profiles Setup-50 to Setup-55, findings placeholders R-GC-n, Q-GC-n, UX-GC-n.

## Approved

| Item | Decision |
|---|---|
| Opening the chat window (O-GC-1) | No setup method is asked for. Every test and Setup-50 note that Glass Chat is not currently enabled in Glass: the button and window are commented out. |
| GLASS-GC-029 step 3 (69-word result) | Keep as written. |
| CR-501 to CR-505, CR-507, CR-510, CR-511 | Approved as worded in `candidate-requirements.md`. All Glass Chat tests stay Deferred. |
| CR-514 (option B), CR-515 (option A), CR-516 (option A) | Approved; GLASS-GC-035, 036 and 037 stay as written. |
| CR-506 (option A), CR-508 (option B) | Approved with those options; GLASS-GC-010 and GLASS-GC-023 stay as written. |
| CR-509 | Option A (today's behavior): a status code in the error text is acceptable technical text, for all tests. GLASS-GC-018 and GLASS-GC-024 no longer record a user-confusion issue for it. |
| CR-512 | Option A (today's behavior): the browser's own drop action applies. GLASS-GC-027 records what the browser does and notes it as existing behavior. |
| CR-513 | Option A: the window says each question is answered on its own. GLASS-GC-032 Objective 2 checks for that text. |
| Shared environment | Each suite can stand alone. The user may run the suites together in one environment or separately. |
| Uncovered behaviors (O-GC-2, O-GC-4) | Add three tests: Stop before the first text arrives, the browser losing the GPU, and the 10-minute idle unload of the local model. |
| Existing-versus-recommended table | Accepted: options B (CR-514), A (CR-515), A (CR-516); GLASS-GC-020 Objective 6 reads "No pop-up window is shown. The progress bar for the model download does not appear."; GLASS-GC-004 stays as written (no limit in the code); the citations check (O-GC-5) stays dropped; GLASS-GC-001 stays manual (O-GC-10); a 'Stop' during the download (O-GC-3) waits for a defined behavior; O-GC-2 and O-GC-6 stay "Data needed" flags. |

## Open decisions

| Item | Question | Details |
|---|---|---|
| GLASS-GC-001 to 034 | APPROVE / REJECT / REVISE / DEFER per test or group. After approval each stays Deferred. | `proof-tables.md` |
| Setup-50 to Setup-55 | Approve the six setup profiles. Setup-55 needs a documented account. | `changes.json` |

## Open questions

| ID | Question | Why |
|---|---|---|

