# Zephyr export report

- Master: `C:\Users\lca\Repos\ClaudeAIAgent\output\2026-12-01_Updates_2747\approved\testplan\Glass_Test_Plan.xlsx`
- Compared with: `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\TestPlan\csv`
- Output: `C:\Users\lca\Repos\ClaudeAIAgent\output\2026-12-01_Updates_2747\approved\zephyr`

| Section | In section CSV | To export | Added vs current | Removed vs current | Changed vs current |
|---|---|---|---|---|---|
| Home page | 58 | 0 | 1 | 1 | 0 |
| Alarm Manager | 68 | 0 | 0 | 0 | 0 |
| Context Viewer | 31 | 0 | 0 | 0 | 0 |
| Object Navigator | 56 | 0 | 0 | 0 | 0 |
| Settings | 94 | 0 | 0 | 0 | 0 |

## Home page
- ADDED: [GLASS-HP-046] Top bar: the controls and their order
- REMOVED: [GLASS-HP-046] Top bar: the Logs, Chat and Notifications icons are not offered

Not exported: Pending approval, Provisional, Retired and Deferred tests, and the Glass Chat suite (deferred).

## Deferred tests by reason (59 tests, not in Zephyr)

| Reason | Tests | Released when | Test IDs |
|---|---|---|---|
| Glass Chat is not enabled | 37 | the user says Glass Chat is enabled | GLASS-GC-001, GLASS-GC-002, GLASS-GC-003, GLASS-GC-004, GLASS-GC-005, GLASS-GC-006, GLASS-GC-007, GLASS-GC-008, GLASS-GC-009, GLASS-GC-010, GLASS-GC-011, GLASS-GC-012, GLASS-GC-013, GLASS-GC-014, GLASS-GC-015, GLASS-GC-016, GLASS-GC-017, GLASS-GC-018, GLASS-GC-019, GLASS-GC-020, GLASS-GC-021, GLASS-GC-022, GLASS-GC-023, GLASS-GC-024, GLASS-GC-025, GLASS-GC-026, GLASS-GC-027, GLASS-GC-028, GLASS-GC-029, GLASS-GC-030, GLASS-GC-031, GLASS-GC-032, GLASS-GC-033, GLASS-GC-034, GLASS-GC-035, GLASS-GC-036, GLASS-GC-037 |
| Needs the Glass API (API access is not set up in the test environment) | 17 | the user says API access is enabled | GLASS-AM-009, GLASS-AM-010, GLASS-AM-014, GLASS-AM-041, GLASS-AM-059, GLASS-CV-009, GLASS-CV-026, GLASS-HP-019, GLASS-ST-011, GLASS-ST-035, GLASS-ST-036, GLASS-ST-068, GLASS-ST-069, GLASS-ST-070, GLASS-ST-102, GLASS-ST-103, GLASS-ST-105 |
| Keyboard and screen-reader (accessibility) testing is not enabled | 5 | the user says accessibility testing is enabled | GLASS-AM-058, GLASS-AM-076, GLASS-CV-032, GLASS-HP-061, GLASS-ST-101 |

