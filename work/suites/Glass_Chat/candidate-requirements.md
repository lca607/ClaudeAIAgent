# Glass Chat: candidate requirements and discrepancy rewording, in Glass Application Directory format

Every item is written as a row of the 'Glass Chat (Deferred)' tab of `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx`, with the workbook's eight columns. "Add to Glass Chat (Deferred)|n" adds the Requirements lines to the end of existing row n; the other seven columns are that row's, unchanged. Nothing is added to the workbook until a decision is APPROVE.

Branch basis: `Updates_2747` @ `6f47ba2d`, 206 behind `origin/main` @ `3fbbba08d9` (last fetch 2026-11-17). At origin/main @ `37e6a6f532` (2026-10-26) every code evidence below was unchanged on main; main has not been re-read. The chat feature is deferred: the tests that depend on these items stay Deferred and are never exported.

Decision for each item: APPROVE / REJECT / REVISE / DEFER. Where a product decision is needed, option A and option B are given.

Path shorthand: `CP` = `Applications/glass-react/src/components/ChatPanel/ChatPanel.tsx`, `CS` = `Applications/glass-react/src/services/chatService.ts`, `CC` = `Services/Glass.Chat.Service/Controllers/ChatController.cs`.

## Discrepancies

DS-501 and above: none raised. Each of the 11 requirement rows was compared with the code (behavior-inventory.md); none is contradicted. Observations that touch a requirement but do not contradict it are candidates below (CR-506 for History, CR-508 for the engine).

## CR-501

- Change: Add to Glass Chat (Deferred)|1
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Message composer
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Type a message and press Enter
- Secondary Action:
- Requirements:
  - The empty box shows the hint "Ask about Glass…".
  - While an answer is produced, the box is disabled, the "Stop" button replaces "Send", and the answer bubble reads "thinking…" until the first text, then shows a cursor until the answer ends.
  - The box grows to 6 lines and then scrolls.
- Reason: Product behavior a tester can see; the row names the buttons but not these states. Lets GLASS-GC-002, 003 and 004 state exact results.
- Code evidence: `CP:250, 854-863, 885-908, 1813-1818`
- Tests: GLASS-GC-002, GLASS-GC-003, GLASS-GC-004
- Confidence: H
- **Decision:** Approved

## CR-502

- Change: New row
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Window
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Close the window
- Secondary Action: Open it again
- Requirements:
  - "Close", the Escape key and a click outside the window close it.
  - Closing the window stops an answer that is being produced; the text received so far stays.
  - The conversation stays in the window until the page is reloaded; History keeps the turns.
  - The window is a panel over the page, so another activity is opened with the window closed.
- Reason: The code defines the behavior. Needed for GLASS-GC-033 and the Escape result of GLASS-GC-034.
- Code evidence: `CP:589-592, 131-135, 67`; `App.tsx:54`
- Tests: GLASS-GC-033, GLASS-GC-034
- Confidence: M (Escape and outside click come from the panel's default behavior; not seen in a browser)
- **Decision:** Approved

## CR-503

- Change: Add to Glass Chat (Deferred)|4
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Response
- Secondary Item: Sources
- PreCondition: A grounded answer is returned
- Action: Review the response
- Secondary Action:
- Requirements:
  - Up to 5 source lines are listed under the answer, each as "[n] <document path> — <heading>" with its distance to 2 decimals.
  - Only documents with a distance of 0.25 or less (the administrator's "Min similarity threshold") are listed.
  - Hovering a line shows an excerpt of the document.
  - A line opens the document's page in a new browser tab.
  - A citation marker such as "[1]" in the answer text is highlighted.
- Reason: Visible product behavior and limits; the row only says citations "correspond to the retrieved documents".
- Code evidence: `CP:1826-1909, 1918-1937`; `CC:197, 612-625`; `Services/Glass.Chat.Service/appsettings.json` CitationPolicy
- Tests: GLASS-GC-007
- Confidence: H
- **Decision:** Approved

## CR-504

- Change: Add to Glass Chat (Deferred)|5
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Guardrails
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Submit disallowed input
- Secondary Action:
- Requirements:
  - A question that contains a phrase from the denied-question list shows the message "This query was blocked by content filters." in a card with a shield icon, with no answer and no sources. Matching ignores capital letters, repeated spaces and invisible characters.
  - A question outside Glass shows "I can only help with questions about the Glass platform, and this appears to be outside that scope." followed by a pointer to https://www.milestonesys.com/.
  - An answer that would contain a phrase from the denied-answer list is replaced by "The generated response was blocked by content filters.".
- Reason: Exact texts and matching rules the row leaves open; needed for exact results in GLASS-GC-009, 010 and 011.
- Code evidence: `CC:127-190, 209-267, 591-620`; `CP:1759-1790`; `Services/Glass.Chat.Service/appsettings.json` Guardrails
- Tests: GLASS-GC-009, GLASS-GC-010, GLASS-GC-011
- Confidence: H
- **Decision:** Approved

## CR-505

- Change: Add to Glass Chat (Deferred)|1
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Message composer
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Type a message and press Enter
- Secondary Action:
- Requirements:
  - An answer stops at the length limit (300 pieces of text, set in the service) and ends with "[Response truncated — maximum length reached.]".
- Reason: Visible limit with a visible message; users may see long answers cut off.
- Code evidence: `CC:219-229`; `CP:304, 467-475`
- Tests: GLASS-GC-012
- Confidence: H
- **Decision:** Approved

## CR-506

- Change: Add to Glass Chat (Deferred)|6
- UI Area: Glass Chat
- Area Section: Chat window
- Item: History
- Secondary Item:
- PreCondition: Server history is enabled
- Action: Open the History tab
- Secondary Action:
- Requirements:
  - History lists only the signed-in user's own turns, newest session first. A session row shows the date, time, number of turns and the newest question.
  - One session is open at a time. A turn shows its time, question and the first 5 lines of the response; "View full turn" opens "Turn detail" with the model, the duration and the full text.
  - A page holds 20 turns; "Load more" adds the next page; "Refresh history" starts again from the first page.
  - An export file is named "glass-chat-history-<date>.txt", "glass-chat-session-<id>.txt" or "glass-chat-turn-<id>.txt" and holds each turn's time, model, duration, question and answer.
  - With no turns, History shows "No chat history yet. Start a conversation to see your turns here.".
  - If the history cannot be read, History shows a message and a "Retry" icon. If history is turned off, it shows "History is not enabled on this server." and a "Retry" icon.
  - A question blocked by the guardrails is not recorded.
  - Option A: a turn whose answer was blocked is recorded with the blocked message ("The generated response was blocked by content filters."), as the local-model mode does today.
  - Option B: a turn whose answer was blocked is recorded with the text the model wrote, as the server mode may do today.
- Reason: The row lists the features in one line. The options settle Q2: the two modes differ today (code reading only).
- Code evidence: `CP:1048-1488`; `CS:251-299`; `Services/Glass.Chat.Service/Controllers/HistoryController.cs:55-135`; `CC:230-232, 289-300`; `CP:495-502`
- Tests: GLASS-GC-010, GLASS-GC-013 to GLASS-GC-019
- Confidence: H for the first six lines, M for the blocked-answer options
- **Decision:** Approved (option A)

## CR-507

- Change: Add to Glass Chat (Deferred)|6
- UI Area: Glass Chat
- Area Section: Chat window
- Item: History
- Secondary Item:
- PreCondition: Server history is enabled
- Action: Open the History tab
- Secondary Action:
- Requirements:
  - An administrator can turn history on and off in Admin settings, and it applies at once, without a restart.
  - A window reads the setting once when the page loads; a window opened before a change keeps its tabs until the page is reloaded, and shows "History is not enabled on this server." on refresh.
  - The "Chat" and "History" icons are also hidden when the chat service cannot be reached at that first read.
  - While history is off, no turn is saved.
- Reason: Extends the last sentence of the row ("The History tab is hidden when the server disables history") with how and when it happens.
- Code evidence: `CP:144-152, 617-648, 1071`; `Services/Glass.Chat.Service/Controllers/HistoryController.cs:61-62, 87-88`; `CC:289`
- Tests: GLASS-GC-019
- Confidence: H
- **Decision:** Approved

## CR-508

- Change: Add to Glass Chat (Deferred)|7
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Chat engine
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Send a message
- Secondary Action:
- Requirements:
  - On a browser with WebGPU the header shows a "Local LLM" box, checked by default, with the tooltip "Run AI inference locally in your browser. ~1.1 GB one-time download.". Clearing it is remembered in the browser. The box is disabled while an answer is produced. On a browser without WebGPU the box is not shown.
  - The header shows a mode label: "Server" or "Local · Text".
  - The first local question shows the dialog "Enable Local AI?" with "Cancel" and "Download & Enable". "Download & Enable" sends the waiting question. "Cancel" clears the "Local LLM" box and sends the question through the server.
  - Closing the dialog with Escape or a click outside it sends the question through the server.
  - Option A: closing the dialog without choosing is the same as "Cancel": the box is cleared and the label reads "Server".
  - Option B: closing the dialog without choosing only sends this one question through the server: the box stays checked, the label keeps "Local · Text" and the next question shows the dialog again (today's behavior).
  - While the local model loads, a progress text and bar are shown, and the source lines appear before the model has loaded.
  - If the local model download fails, an error line is shown under the answer bubble and the user sends the question again; "Local LLM" stays checked.
- Reason: The row gives the consent rule in one line. Option B is what the code does; the label then names the wrong path (UX-90).
- Code evidence: `CP:85-87, 120-123, 183-193, 254-258, 413-548, 668-744, 925-971`
- Tests: GLASS-GC-020, GLASS-GC-021, GLASS-GC-022, GLASS-GC-023, GLASS-GC-026
- Confidence: H (reading only)
- **Decision:** Approved (option B)

## CR-509

- Change: Add to Glass Chat (Deferred)|7
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Chat engine
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Send a message
- Secondary Action: The chat service cannot be reached
- Requirements:
  - Option A: an error line under the answer bubble shows the technical text, for example "Chat service returned HTTP 502 Bad Gateway" (today's behavior).
  - Option B: an error line under the answer bubble says in plain words that the answer could not be produced; the status code goes only to the log.
  - In both options the box is enabled again, and the next question is answered once the service runs.
- Reason: No requirement says the message must be a clear, human-readable error with no status code. A product decision is needed (UX-91).
- Code evidence: `CS:78-80, 102-109`; `CP:564-567, 1819-1823`
- Tests: GLASS-GC-024, GLASS-GC-018 (History message)
- Confidence: H
- **Decision:** Approved (option A)

## CR-510

- Change: Add to Glass Chat (Deferred)|10
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Admin settings
- Secondary Item:
- PreCondition: User has the glass-admin role
- Action: Open admin settings
- Secondary Action:
- Requirements:
  - The "Admin settings" icon (gear) is in the chat header only for a user with the glass-admin role; the service refuses the settings, for reading and saving, to anyone else.
  - The "Admin Settings" dialog holds: History ("Enable history", "Retention period (days)": 0 keeps everything), Citation policy ("Min similarity threshold": 0 to 2), Persona ("Persona name", "Expertise domain", "Tone", "System prompt template"), and Logging ("Default log level": Trace, Debug, Information, Warning, Error or Critical; applies on the next service restart).
  - "Save" shows "Settings saved successfully."; a refused value shows the service's message in red, for example "PersonaName cannot be empty.".
  - "Retention period (days)" accepts whole numbers of 0 or more; "Min similarity threshold" accepts 0 to 2; "Persona name", "Expertise domain", "Tone" and "System prompt template" cannot be empty.
- Reason: The row says only that a dialog is available to administrators. Needed for GLASS-GC-029 and GLASS-GC-031.
- Code evidence: `CP:1518-1745`; `Services/Glass.Chat.Service/Controllers/AdminSettingsController.cs:22-75`; `Services/Glass.Chat.Service/Settings/AdminSettings.cs:166-229`
- Tests: GLASS-GC-029, GLASS-GC-030, GLASS-GC-031
- Confidence: H
- **Decision:** Approved

## CR-511

- Change: Add to Glass Chat (Deferred)|9
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Disclaimer
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Review the chat window
- Secondary Action:
- Requirements:
  - The notice "Responses are generated by AI and may be inaccurate. Verify important information." is shown under the header, on the Chat tab and the History tab, and does not scroll with the messages.
- Reason: The row names the purpose but not the wording or position; the wording is the visible check.
- Code evidence: `CP:752-776`
- Tests: GLASS-GC-028, GLASS-GC-034
- Confidence: H
- **Decision:** Approved

## CR-512

- Change: Add to Glass Chat (Deferred)|8
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Multimodal
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Look for attachment controls
- Secondary Action: Drag an image file onto the window
- Requirements:
  - Option A: dropping a file onto the chat window attaches nothing; the browser's own action applies (it may open the file and leave Glass).
  - Option B: Glass stops the browser from opening a file dropped onto the chat window; nothing happens.
- Reason: The row says attachment is compiled off; the code has no drop handler in that case (UX-94, not yet seen in a browser).
- Code evidence: `CP:59, 830-831, 874-884`
- Tests: GLASS-GC-027
- Confidence: M
- **Decision:** Approved (option A)

## CR-513

- Change: Add to Glass Chat (Deferred)|11
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Conversation context
- Secondary Item:
- PreCondition: A multi-turn conversation exists
- Action: Ask a follow-up question
- Secondary Action:
- Requirements:
  - Option A: the window says that each question is answered on its own.
  - Option B: no text is added (today's behavior).
- Reason: The row documents the limitation but the window does not tell the user (UX-99). The tests record a user-confusion issue if no text tells the user, so the decision changes the result.
- Code evidence: `CP:30-34, 550-553`; `CS:74`
- Tests: GLASS-GC-032
- Confidence: H
- **Decision:** Approved (option A)

## CR-514

- Change: Add to Glass Chat (Deferred)|2
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Message composer
- Secondary Item: Stop
- PreCondition: A response is streaming
- Action: Click Stop
- Secondary Action:
- Requirements:
  - Clicking "Stop" before the first text has arrived ends the wait: "Send" replaces "Stop", the "thinking…" text goes away and no error line is shown.
  - Option A: the stopped message shows a short notice that the answer was stopped.
  - Option B: the stopped message stays an empty box (today's behavior).
- Reason: The row covers a partial response; with no text yet, nothing is kept and the message is an empty box.
- Code evidence: `ChatPanel.tsx:576-578, 593-594, 885-894, 1813-1823`; `chatService.ts:102-107`
- Tests: GLASS-GC-035
- Confidence: H (reading only)
- **Decision:** Approved (option B)

## CR-515

- Change: Add to Glass Chat (Deferred)|7
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Chat engine
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Send a message
- Secondary Action:
- Requirements:
  - If the browser loses the GPU while the local model loads or answers, a red error line under the message reads "GPU ran out of memory and the local AI engine was reset. Local AI has been disabled — please resend your message to use the server AI instead."
  - The "Local LLM" box is cleared, the choice is remembered in the browser and the mode label reads "Server". The question is not sent again by itself; the user sends it again and it is answered through the server.
  - Option A: the box stays cleared until the user checks it again or clears the site data (today's behavior).
  - Option B: the box is checked again the next time the window opens.
- Reason: Product behavior the user sees after a GPU failure; the row says nothing about it. The message text is also the exact string the test checks.
- Code evidence: `ChatPanel.tsx:566-575`; `webllmEngine.ts:112-135, 214-240`
- Tests: GLASS-GC-036
- Confidence: H (reading only)
- **Decision:** Approved (option A)

## CR-516

- Change: Add to Glass Chat (Deferred)|7
- UI Area: Glass Chat
- Area Section: Chat window
- Item: Chat engine
- Secondary Item:
- PreCondition: Glass Chat window is open
- Action: Send a message
- Secondary Action:
- Requirements:
  - Option A: when the window has been closed for 10 minutes, the local model is released; the next local question loads it again and shows the model loading text and bar, with no consent pop-up window (today's behavior).
  - Option B: the local model is released after 10 minutes without a question, also while the window stays open.
- Reason: The code starts the 10-minute timer when the window closes and cancels it when the window opens. A window left open and unused is never unloaded.
- Code evidence: `ChatPanel.tsx:160-181, 433-470, 784-795`; `webllmEngine.ts:244-247`
- Tests: GLASS-GC-037
- Confidence: H (reading only)
- **Decision:** Approved (option A)
