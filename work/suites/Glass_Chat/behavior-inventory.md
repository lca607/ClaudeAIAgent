# Behavior inventory: Glass Chat

DRAFT, for review. Nothing here is an approved requirement.

## Branch basis

- Glass checkout: branch `Updates_2747` @ `6f47ba2d2f`, 0 ahead / 206 behind `origin/main` @ `3fbbba08d9`. Last fetch 2026-11-17T14:02. Main files that differ were read at `37e6a6f532` (2026-10-26) and not re-read. The user chose to continue on the checked-out branch.
- Requirements baseline: `work/baseline/requirements.md`, tab 'Glass Chat (Deferred)', 11 rows (`Glass Chat (Deferred)|1` to `|11`). The workbook has uncommitted local changes, so the baseline is the working copy.
- Master used (read-only): `output/2026-12-01_Updates_2747/approved/testplan/Glass_Test_Plan.xlsx`.- Nothing was observed in a browser. Everything below comes from reading the code. The feature cannot be opened on this branch (see A0).

### Main-branch check

| File | Differs on main? | Effect |
|---|---|---|
| `Applications/glass-react/src/components/ChatPanel/ChatPanel.tsx`, `services/chatService.ts` | No | Every finding holds on main. |
| `Services/Glass.Chat.Service/Controllers/*.cs`, `Settings/AdminSettings.cs`, `appsettings.json` | No | Every finding holds on main. |
| `Applications/glass-react/src/App.tsx`, `ApplicationBar/ApplicationBar.tsx` (chat lines) | No for the chat lines | The panel and its button are commented out on main too (App.tsx:10,54; ApplicationBar.tsx:74-77). `ApplicationBar/AccountMenu.tsx` differs (unrelated). |
| `Services/Glass.Chat.Service/Dockerfile`, `.csproj`, `DEV_NOTES.md`, `CHAT_UI_TEST_INSTRUCTIONS.md` | Yes | Runtime version and packages only; no effect on the tests. |

No Branch Discrepancy (DS) was found.

Path shorthand: `CP` = `Applications/glass-react/src/components/ChatPanel/ChatPanel.tsx`, `CS` = `Applications/glass-react/src/services/chatService.ts`, `CC` = `Services/Glass.Chat.Service/Controllers/ChatController.cs`, `HC` = `HistoryController.cs`, `AC` = `AdminSettingsController.cs` (same folder), `CFG` = `Services/Glass.Chat.Service/appsettings.json`.

Existing automated tests (evidence only, not requirements): `Tests/Glass.Chat.Service.Tests` (ChatStreamTests, GuardrailNormalizationTests, IngestTests, HealthTests). No automated test covers the window (`ChatPanel.tsx`).

Classification: DOCUMENTED = supported by a requirement row; PARTIAL = row exists, code adds detail; CANDIDATE = observable behavior with no requirement (CR-5nn); DETAIL = implementation detail.

---

## A. Message composer and message list (GC|1, GC|2, GC|3)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| A0 | The panel (`ChatPanel`) and its 'Glass Chat' button are commented out, so the window cannot be opened. | `App.tsx:10,54`; `ApplicationBar.tsx:73-77` | - | DOCUMENTED (Home page\|11, deferred) | Setup method needed (Setup-50) |
| A1 | Hint 'Ask about Glass…'; 'Send' (tooltip 'Send') is disabled while the box is empty or only spaces. | `CP:859, 898-905` | Open the window | PARTIAL (GC\|1 item 3, 5) | GLASS-GC-002, 003 |
| A2 | Enter sends; Shift+Enter inserts a new line; the box grows to 6 lines then scrolls. | `CP:580-585, 854-857` | Keyboard | PARTIAL (GC\|1 item 4); 6 lines = CANDIDATE CR-501 | GLASS-GC-003 |
| A3 | Spaces or new lines only: nothing sent; the spaces stay in the box. | `CP:249-250` | Type spaces, Enter | DOCUMENTED (GC\|1 item 5) | GLASS-GC-003 |
| A4 | While an answer is produced the box is disabled, 'Send' becomes 'Stop' (tooltip 'Stop'); a second message cannot be sent. | `CP:250, 863, 885-894` | Send, then try to type | CANDIDATE CR-501 (GC\|1 item 3 says 'Send/Stop available') | GLASS-GC-004 |
| A5 | 'thinking…' then text with a cursor '▍' until the end. | `CP:1813-1818` | Send | CANDIDATE CR-501 | GLASS-GC-002 |
| A6 | No length limit on a question in the window or the service (none found). Long text wraps (`pre-wrap`, `break-word`). | `CP:1799-1811`; `CC:117-125` | Paste 5,000 characters | DETAIL (no limit documented) | GLASS-GC-004 |
| A7 | Stop: the stream is aborted, abort is treated as done, text so far stays, no error. Stop before the first text leaves an empty bubble. | `CP:576-578`; `CS:102-107` | Click Stop | DOCUMENTED (GC\|2). Empty bubble: not covered (timing; decisions O-GC-4) | GLASS-GC-005 |
| A8 | Message list: empty text 'Ask a question about Glass to get started.'; bubbles right (user) and left (reply); auto-scroll on every change, also on each streamed token. | `CP:810-817, 126-129, 1793-1824` | Open, send | DOCUMENTED (GC\|3); scroll detail UX-96 | GLASS-GC-006 |
| A9 | Answer cut at 300 tokens with '[Response truncated — maximum length reached.]'. | `CC:219-229`; `CP:304, 467-475`; `CFG` MaxResponseTokens 300 | Long answer | CANDIDATE CR-505 | GLASS-GC-012 (new) |

## B. Sources (GC|4)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| B1 | Up to 5 source lines '[n] path — heading  distance (2 decimals)'; distance limit 0.25 (admin-changeable); tooltip = excerpt up to 240 characters. | `CP:1826-1909`; `CC:197`; `CFG` CitationPolicy | Ask a grounded question | PARTIAL (GC\|4); detail = CANDIDATE CR-503 | GLASS-GC-007 |
| B2 | A line links to `<host>/ui/docs/GlassContent/<file stem>.html` in a new tab, when the forwarded host header is present; otherwise plain text. | `CC:612-625`; `CP:1838-1876` | Click a line | CANDIDATE CR-503 | GLASS-GC-007 (Data needed: docs site reachable) |
| B3 | Inline markers '[n]' are highlighted. | `CP:1918-1937` | Answer with markers | CANDIDATE CR-503 | GLASS-GC-007 |
| B4 | Instructions inside a retrieved document are not followed (model behavior). | `CC` prompt build; `Ingestion/DocumentIngestionService.cs` | Index a test file, ask | DOCUMENTED (GC\|4 implied only) | GLASS-GC-008 |
| B5 | 'Citations do not expose content the user is not entitled to see': no entitlement model in code or requirements. | - | - | UNCERTAIN | not carried (O-GC-5) |

## C. Guardrails (GC|5)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| C1 | A question with a denied phrase gets the card 'This query was blocked by content filters.' (shield icon); no sources; not saved to History. Matching ignores case, repeated spaces and format characters. | `CC:127-162, 591-620`; `CP:1759-1790`; `CFG` DeniedInputKeywords | Send 'weather', 'JAILBREAK' | DOCUMENTED (GC\|5); matching = CANDIDATE CR-504 | GLASS-GC-009 |
| C2 | Out-of-scope: every retrieved chunk farther than 0.75 gives the out-of-scope message; with no chunk the model answers. | `CC:164-190`; `CFG` OutOfScopeMessage | Off-topic question (Data needed) | CANDIDATE CR-504 | GLASS-GC-009 |
| C3 | A denied phrase in the answer: streaming stops, the card 'The generated response was blocked by content filters.' replaces the text. No prompt is known that triggers it. | `CC:209-267` | Setup method needed | DOCUMENTED (GC\|5) | GLASS-GC-010 |
| C4 | The blocked text is added to the saved turn before the check, and the turn is saved after the guardrail event: History may hold the blocked text. Local path saves the blocked message. | `CC:230-232, 289-300`; `CP:495-502` | After C3, open the turn | CANDIDATE CR-506 (option A/B); question Q2 | GLASS-GC-010 objective 2 |
| C5 | Local path: retrieval answers 'guardrailReason' for a denied question before any download; the generated text is posted to the output check before it is accepted; denied replaces it. | `CC:347-440`; `CP:413-548`; `CS:229-249` | Local mode | DOCUMENTED (GC\|5, GC\|7) | GLASS-GC-011 |

## D. History (GC|6, GC|11)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| D1 | The 'Chat' and 'History' icons show only when the first history read succeeds; the result is kept for the life of the page. A failed read (service down) also hides them. | `CP:144-152, 617-648` | Open the window | PARTIAL (GC\|6 last sentence); CR-507; UX-93 | GLASS-GC-013, 019 |
| D2 | Sessions grouped by session id, newest first (order of the newest turn); row = date, time, 'n turn(s)', newest question. | `CP:1060-1063, 1217-1265, 1491-1499` | History | DOCUMENTED (GC\|6); newest question UX-92 | GLASS-GC-013 |
| D3 | One session open at a time; open shows tick box, download icon, turns newest first with time, question, response cut at 5 lines, duration. | `CP:1054, 1218-1373` | Click a row | DOCUMENTED (GC\|6 'expand/collapse') | GLASS-GC-013 |
| D4 | 'View full turn' opens 'Turn detail' (time, model, duration, Query, Response, 'Export', 'Close'). | `CP:1403-1485` | Click the eye icon | DOCUMENTED (GC\|6 'view a turn') | GLASS-GC-013 |
| D5 | Ticks counted across sessions; bar '<n> turn(s) selected' with 'Export', 'Clear selection'; file `glass-chat-history-<date>.txt`; turn and session export icons; the file has no session name. | `CP:1087-1138, 1179-1214, 1267-1369` | Tick, export | DOCUMENTED (GC\|6 'multi-select and export'); UX-98 | GLASS-GC-014 |
| D6 | Page size 20; 'Load more' (button reads 'Loading…' while loading); 'Refresh history' restarts at page 1. | `CP:1065-1085, 1379-1400` | 22 turns | DOCUMENTED (GC\|6 'load-more pagination') | GLASS-GC-015 |
| D7 | Empty state text 'No chat history yet. Start a conversation to see your turns here.'; no refresh icon in it. | `CP:1164-1172` | Account with no history | CANDIDATE CR-506; UX-97 | GLASS-GC-017 |
| D8 | Failed read: message 'History fetch failed: HTTP <status> ...' with 'Retry'; history disabled: 'History is not enabled on this server.' with 'Retry'. | `CP:1071-1074, 1151-1162`; `CS:295-297` | Stop the service; disable history | CANDIDATE CR-506; UX-91 | GLASS-GC-018 (new), 019 |
| D9 | History is per user (the JWT user id); disabled history returns 404 and saves nothing. | `HC:55-75, 87-135, 61-62` | Two accounts; admin toggle | DOCUMENTED (GC\|6 implied) | GLASS-GC-013 obj 5, 019 |
| D10 | Local-model turns are saved by the browser; failures only log. | `CS:318-337` | Local mode | IMPLEMENTATION DETAIL | GLASS-GC-020 obj 5 |
| D11 | Admin history endpoints (list all, delete by id, session or user) exist; no window control. | `HC:145-211` | - | IMPLEMENTATION DETAIL (no UI) | not covered |
| D12 | Retention purge runs daily. | `History/ChatHistoryCleanupService.cs` | Wait a day | IMPLEMENTATION DETAIL | not covered (Setup method needed: time) |

## E. Chat engine (GC|7)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| E1 | 'Local LLM' box shown only when WebGPU is not known to be unsupported; on by default; opt-out kept in the browser; disabled while sending; tooltip text; mode label 'Server' / 'Local · Text'. | `CP:85-87, 120-123, 183-193, 668-744` | Open the window | DOCUMENTED (GC\|7); detail = CANDIDATE CR-508 | GLASS-GC-020, 021 |
| E2 | First local question: dialog 'Enable Local AI?' ('Cancel', 'Download & Enable'); consent stored in the browser; the pending question is sent by itself. | `CP:274-279, 923-989, 195-207` | Send with a fresh browser | DOCUMENTED (GC\|7) | GLASS-GC-020 |
| E3 | 'Cancel': opt-out saved, question sent through the server. Escape or outside click: question sent through the server once; box stays checked, label stays 'Local · Text'. | `CP:955-971, 925-934, 254-258` | Cancel / Escape | DOCUMENTED (Cancel); Escape = CANDIDATE CR-508; UX-90 | GLASS-GC-022, 023 (new) |
| E4 | Local path: retrieval first, sources shown before the model loads, progress text and bar, truncation, output check. | `CP:413-548` | Local mode | DOCUMENTED (GC\|7) | GLASS-GC-020, 011 |
| E5 | Service unreachable: red error line under the bubble ('Chat service returned HTTP <status> ...'); box enabled again. | `CS:78-80, 102-109`; `CP:564-567, 1819-1823` | `docker compose stop chat` | CANDIDATE CR-509; UX-91 | GLASS-GC-024 |
| E6 | Local download failure: error line from the exception text; no fallback or retry control; 'Local LLM' stays checked. | `CP:531-548` | Offline during download | CANDIDATE CR-508 | GLASS-GC-026 |
| E7 | GPU device lost: the box is cleared, opt-out saved, message 'GPU ran out of memory and the local AI engine was reset...'. | `CP:534-541` | Setup method needed (cannot force a lost GPU) | CANDIDATE CR-508 | not covered (O-GC-2) |
| E8 | Time to first text (server path); the local path logs it to the browser log only. | `CP:476-480, 520-528` | Stopwatch | no requirement; Data needed (budget) | GLASS-GC-025 |
| E9 | Idle unload of the local model 10 minutes after the window closes. | `CP:160-181` | Wait 10 min | IMPLEMENTATION DETAIL | not covered |
| E10 | Stop during the local model download is not passed to the download. | `CP:440-449` | Click Stop during download | UNCERTAIN; Q3 | not covered (O-GC-3) |

## F. Multimodal, disclaimer, admin settings, session and window (GC|8, 9, 10, 11)

| # | Behavior | Evidence | Trigger | Class | New tests |
|---|---|---|---|---|---|
| F1 | `MULTIMODAL_ENABLED = false`: no paperclip, no attachment chips, no drop handlers. The browser's own drop action applies. | `CP:59, 830-831, 874-884` | Look; drop a file | DOCUMENTED (GC\|8); drop = UX-94, CR-512 | GLASS-GC-027 |
| F2 | The multimodal consent dialog and attachment checks exist but are unreachable. | `CP:991-1029`; `services/attachmentValidation.ts` | - | IMPLEMENTATION DETAIL | not covered |
| F3 | Disclaimer strip under the header: 'Responses are generated by AI and may be inaccurate. Verify important information.'; `role="note"`, name 'AI-generated content disclaimer'; on both tabs. | `CP:752-776` | Look | DOCUMENTED (GC\|9); wording CR-511 | GLASS-GC-028, 034 |
| F4 | Gear icon 'Admin settings' only when the token has the 'glass-admin' scope; the service allows the settings only for that scope. | `CP:154-158, 650-660`; `CS:389-412`; `AC:22-23` | Sign in as 'glass' / 'operator' | DOCUMENTED (GC\|10) | GLASS-GC-029, 030 |
| F5 | Dialog 'Admin Settings': History (switch, retention days), Citation policy (threshold 0 to 2), Persona (name, domain, tone, template), Logging (level, restart note); 'Save' / 'Saving…'; green 'Settings saved successfully.'; red error text; server rules (retention >= 0, threshold 0 to 2, log level in list, text fields not empty). | `CP:1518-1745`; `AC:49-75` | Open, edit, save | PARTIAL (GC\|10); CANDIDATE CR-510 | GLASS-GC-029, 031 (new) |
| F6 | Typed values outside the range are ignored without a message. | `CP:1614-1617, 1636-1639` | Type -5, 3 | CANDIDATE CR-510; UX-95 | GLASS-GC-031 |
| F7 | Each request is independent: only the message and the session id are sent. New session id on every opening. | `CP:77-79, 137-142, 550-553`; `CS:74` | Follow-up question | DOCUMENTED (GC\|11) | GLASS-GC-032 |
| F8 | No hint in the window that earlier turns are not used. | `CP:30-34` | Read the window | CANDIDATE CR-513; UX-99 | GLASS-GC-032 |
| F9 | Window is a modal drawer kept in the page: close by 'Close', Escape or outside click; closing aborts a running stream; conversation list kept until a reload. | `CP:589-592, 131-135, 67` | Close, reopen, reload | CANDIDATE CR-502 | GLASS-GC-033, 034 |
| F10 | Keyboard: header controls and the box are focusable; the session row is a plain box with a click handler. | `CP:617-744, 1228-1240` | Tab | CANDIDATE (accessibility); UX-89 | GLASS-GC-034 |
| F11 | No live region in the window code read. | `CP` (no `aria-live`) | Screen reader | UNCERTAIN (not inferred) | GLASS-GC-034 (Data needed: screen reader) |

## Behaviors left uncovered

| Behavior | Reason |
|---|---|
| A7 stop before the first text | Needs 'thinking…' on screen at the moment of the click (timing); candidate for a later test. |
| D11, D12 | No window control, or needs a day to pass. |
| E7 GPU lost | Setup method needed: no way to make the browser lose the GPU on demand. |
| E9, E10 | Idle unload takes 10 minutes; Stop during download is unclear from code (O-GC-3). |
| F2 | Unreachable code. |
| B2 (docs link target) | Covered with Data needed: docs site reachable. |
