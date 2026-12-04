# Behavior inventory: Alarm Manager

DRAFT, for review. Nothing here is an approved requirement.

## Branch basis

- Glass checkout: branch `Updates_2747` @ `6f47ba2d2f`, 0 ahead / 206 behind `origin/main` @ `3fbbba08d9`. Last fetch 2026-11-17T14:02. Main files that differ were read at `37e6a6f532` (2026-10-26) and not re-read. The user chose to continue on the checked-out branch.
- Requirements baseline: `work/baseline/requirements.md`, Alarm Manager tab, 20 rows (`Alarm Manager|1` to `|20`). The workbook has uncommitted local changes, so the baseline is the working copy.
- Master used (read-only): `output/2026-12-01_Updates_2747/approved/testplan/Glass_Test_Plan.xlsx`.- Nothing was observed in a browser. Everything below comes from reading the code. Test numbers are the order in `changes.json` (GLASS-AM-001 first).

### Main-branch check

The branch report lists about 45 Alarm Manager files that differ on main (new History feed, Alarm Map component, note author ids, camera feed sizing, tile gestures, live resync). I read main only where it changes a finding:

| File | Differs on main? | Effect |
|---|---|---|
| `AlarmDetailView.tsx` | Yes | Map tab renders the Alarm Map component (DS-205); History reads a feed (DS-206). Everything else in the detail view was not compared line by line. |
| `AlarmContextMap.tsx`, `useAlarmHistory.ts`, `useLiveResync.ts`, `useAlarmCameraSideViews.ts`, `useAlarmExportWindow.ts` | New on main | Not on this branch. `useLiveResync` may change GLASS-AM-011 (list read again after a reconnect); not read. `useAlarmCameraSideViews` may change GLASS-AM-035 (side-pane view kept); not read. |
| `useAlarmNotes.ts`, `AlarmsController.cs`, `PostgreSqlAlarmStore.cs` | Yes | Main adds a note author id (migration V0004). Notes tests may differ on main; not read. |
| `AlarmVerificationOrchestrator.cs` | Yes | Main adds a start delay and request validation. The in-memory export gate (GLASS-AM-075) and the missing time-out (GLASS-AM-071) were not re-checked there. |
| `AlarmsProvider.cs` | Yes | The newest-1000 limit (GLASS-AM-010) was not re-checked on main. |
| `AlarmActivity.tsx`, `AlarmCameraSidePane.tsx`, `AlarmCameraCell.tsx`, `AlarmCameraVideo.tsx`, `AlarmCameraFocusButton.tsx`, `AlarmCameraSynopsis.tsx`, `useAlarmData.ts`, `AlarmModel.ts`, `AlarmPlaybackWindow.ts`, `AlarmLayoutTokens.ts`, `AlarmMap.tsx`, `AlarmAIStatusComponents.tsx` | Yes | Not compared. Findings below hold on this branch only. |
| `AlarmList.tsx`, `AlarmFilterLogic.ts`, `AlarmAdvancedFilterPanel.tsx`, `AlarmFilterCluster.tsx`, `AlarmLayoutButtons.tsx`, `AlarmReportExport.ts`, `useAlarmContext.ts`, `AlarmManagerSettingsView.tsx`, `ProcessorSequenceCard.tsx`, `alarmNoteLimits.ts`, `AlarmActivityStateService.ts` | No | - |

Path shorthand: `A` = `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/`, `S` = `Services/Glass.AlarmManager.Service/WebComponents/src/components/settings/AlarmManagerSettingsView/`, `ORC` = `SharedComponents/Glass.AlarmManager.ServiceImpl/Orchestration/AlarmVerificationOrchestrator.cs`, `VB` = `Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/VideoBridgeView.tsx`.

Classification: DOCUMENTED (Alarm Manager|n), PARTIAL (documented, with extra behavior), CANDIDATE (CR-n), DISCREPANCY (DS-n), UNCERTAIN.

Alarms: the only way to make an alarm is a rule's Create Alarm action (a rule needs a context and an event type; `AddOrEditRuleDialog.tsx:50`) or the Alarm Manager's API (`AlarmsController.cs:85-109`, access not set up). Glass has no way to remove an alarm. The setup test creates 4 rules on one 'Door Forced' event, so one event gives 4 alarms of 4 severities.

---

## A. View mode and layout

| # | Behavior | Evidence | Trigger | Class. | New tests |
|---|---|---|---|---|---|
| A1 | Opens in List View; buttons 'List View', 'Map View', 'Synopsis View'; saved per user | `A/AlarmActivity.tsx:103-107, 177-179, 890-896` | First open of an account with no saved preferences (Data needed) | DOCUMENTED (AM\|1) | 002 |
| A2 | Map View and Synopsis View (and Toggle Split Map) show the Maps service's alarm map, or "The alarm map is not available." | `A/AlarmMap.tsx:40-42`; `A/AlarmActivity.tsx:183, 1046-1054` | Click the buttons (Maps service presence is Data needed) | DOCUMENTED (AM\|1) | 002, 003 |
| A3 | Below 600 px the buttons become a 'View mode' drop-down | `A/AlarmActivity.tsx:141, 877-888` | Narrow the window | DOCUMENTED (AM\|1.4) | 002 |
| A4 | Details layout button: disabled with tooltip until an alarm is selected; tooltips name the target layout; never highlighted; only from 900 px | `A/AlarmLayoutButtons.tsx:72-92`; `A/AlarmActivity.tsx:139, 906` | Hover and click | DOCUMENTED (AM\|2) | 003 |
| A5 | 'Toggle Split Map': own box, never disabled, only in List and Synopsis View | `A/AlarmLayoutButtons.tsx:55-70` | Click in each view | DOCUMENTED (AM\|2, 1) | 003 |
| A6 | Synopsis View shows the map, not synopses (name suggests video) | `A/AlarmActivity.tsx:103-107, 183, 1046` | Click 'Synopsis View' | DOCUMENTED; UX-34 | 002 |

## B. Alarm list, columns, filters, search

| # | Behavior | Evidence | Trigger | Class. | New tests |
|---|---|---|---|---|---|
| B1 | Columns ID, Date/Time, Severity, Title, Source, State, Verification; ID, Date/Time, Severity, Title, State sortable; opens newest first | `A/AlarmList.tsx:38-102, 306-307` | Open, click headers | DOCUMENTED (AM\|4) | 004 |
| B2 | 'Show/hide columns' | `A/AlarmActivity.tsx:528-530`; data table | Click | DOCUMENTED (AM\|4) | 004, 046, 060 |
| B3 | Empty text 'No alarms' / 'No alarms match your current filters.'; counts 0 | `A/AlarmList.tsx:332-333`; `A/AlarmFilterLogic.ts:214-259` | Search with no match | DOCUMENTED (AM\|4) | 004, 017, 021 |
| B4 | Rule alarm: title, description, severity from the rule; state Active; source name and icons | `A/AlarmList.tsx:202-245`; `CommandsProvider.cs:94-127` | Raise a Door Forced event | DOCUMENTED (AM\|3) | 005 |
| B5 | Empty Name gives 'Alarm'; no severity gives Medium | `CommandsProvider.cs:98-100, 120` | Rule with empty Name | CANDIDATE (CR-214) | 006 |
| B6 | Live Added/Updated events; no duplicate rows; Removed not producible | `A/useAlarmData.ts:120-143, 442-452` | Raise events; change state in a second session | DOCUMENTED (AM\|3) | 007 |
| B7 | A failed list read sets an error passed only to the map; List View reads 'No alarms' | `A/useAlarmData.ts:348-358`; `A/AlarmActivity.tsx:1029-1054` | Stop the Alarm Manager | CANDIDATE (CR-204, needs decision); R1, UX-44 | 008 |
| B8 | Live batching (100 ms); burst handling | `A/useAlarmData.ts:150-160` | Several hundred alarms (API) | DOCUMENTED (AM\|3) | 009 (Deferred) |
| B9 | List reads one page of 1000 (newest); counts and time filters see only those | `A/useAlarmData.ts:280-300` | More than 1000 alarms (API) | CANDIDATE (CR-209, needs decision) | 010 (Deferred) |
| B10 | List is read on open and on search or verification-filter change only; nothing shows that live updates stopped | `A/useAlarmData.ts:270-345, 442-452` | Stop the event bridge | CANDIDATE (CR-210); R6 | 011 |
| B11 | Selected alarm kept when filters hide it | `A/AlarmActivity.tsx:225-228` | Filter | DOCUMENTED (AM\|3) | 012 |
| B12 | State is not coloured; severity coloured; History coloured | `A/AlarmVisualStyles.ts:21-51`; `A/AlarmList.tsx:149`; `A/AlarmDetailView.tsx:521-533` | Look | DOCUMENTED (AM\|3); UX-39 | 013 |
| B13 | Unrecognized severity shown 'Unknown'; no Unknown filter | `A/AlarmModel.ts:362-368, 590-593` | API-created alarm | DOCUMENTED (AM\|5 lists four) | 014 (Deferred) |
| B14 | Severity and state quick filters with counts; Resolved split button (Auto, Manual); labels 'Auto Resolved', 'Manual Resolved' | `A/AlarmActivity.tsx:743-834, 942-971` | Click | DOCUMENTED (AM\|5) | 016 |
| B15 | Facet-aware counts; zero-count filter selectable | `A/AlarmFilterLogic.ts:214-259` | Combine filters | DOCUMENTED (AM\|5) | 017 |
| B16 | 'Verifying' toggle hides Pending and Processing alarms; count; persists; hidden below 900 px | `A/AlarmFilterLogic.ts:151-155`; `A/AlarmActivity.tsx:580-586, 973-986` | Processors on | DOCUMENTED (AM\|6); R3, UX-32 (narrow part not covered) | 018 |
| B17 | Search: hint, 300 ms debounce, name and number only, no zero-padding | `A/AlarmActivity.tsx:167, 915-928`; `A/AlarmFilterLogic.ts:158-164` | Type | DOCUMENTED (AM\|7) | 020, 021 |
| B18 | TIME RANGE presets, rolling at filter time; Custom enables FROM/TO; chip labels | `A/AlarmAdvancedFilterPanel.tsx:191-237, 383-399`; `A/AlarmFilterLogic.ts:45-63, 189-206` | Click | DOCUMENTED (AM\|8); chips CANDIDATE (CR-203) | 022 |
| B19 | SOURCE, SEVERITY, STATE, VERIFICATION; VERIFICATION lists six values; chips; Clear All also clears quick filters; Filters button highlighted while panel open; no Context filter | `A/AlarmAdvancedFilterPanel.tsx:243-435`; `A/AlarmActivity.tsx:663-667, 738` | Use the panel | PARTIAL (AM\|8); CR-203 | 023 |
| B20 | Reversed Custom range applied as typed, no message | `A/AlarmFilterLogic.ts:196-206` | FROM after TO | CANDIDATE (CR-206, needs decision) | 024 |

## C. Detail panel

| # | Behavior | Evidence | Trigger | Class. | New tests |
|---|---|---|---|---|---|
| C1 | Five tabs; Map tab placeholder; selected tab kept across alarms and (undocumented) reload | `A/AlarmDetailView.tsx:97-103, 1455-1462`; `A/AlarmActivity.tsx:295-297, 435` | Click | DOCUMENTED (AM\|9); reload CR-213; main differs (DS-205) | 025 |
| C2 | Tabs collapse to icons with tooltips; panel at least 320 px | `A/AlarmDetailView.tsx:105-115`; `A/AlarmLayoutTokens.ts:51` | Narrow the panel | DOCUMENTED (AM\|9) | 026 |
| C3 | Details tab: ID, Date / Time, Severity, Source; Sub-System never shown for a live alarm; ID shows the alarm's id | `A/AlarmDetailView.tsx:1212-1233`; `A/useAlarmData.ts:97-106` | Open the tab | PARTIAL; DS-204; UX-73 | 005, 027 |
| C4 | Loading and empty messages ('Loading context…', 'No context available for this alarm.', 'Loading related objects…', 'No related objects for this context.', 'No verification data available for this alarm.', 'No further history events recorded.') | `A/AlarmDetailView.tsx:1156-1172, 1485-1510, 1551-1555` | Slow network; alarm without data | DOCUMENTED (AM\|9) | 027, 041 |
| C5 | Camera = object with an applicable media player in its own service; other 'Camera' objects under Related Objects; groups by display name, sorted, translator icon | `A/AlarmDetailView.tsx:867-872, 1084-1110` | Add a Simulator camera to a context | DOCUMENTED (AM\|9) | 028 |
| C6 | Player opens on LIVE; PLAYBACK loops 15 s before to 15 s after; controls on hover | `A/AlarmDetailView.tsx:289-304`; `A/AlarmPlaybackWindow.ts:1-22`; `VB:85-113` | Select an alarm | DISCREPANCY (DS-202) | 029 |
| C7 | Side pane: 'Synopsis' and 'Loop' buttons; Loop has no controls and is not a keyboard stop; 'NO SYNOPSIS'; default Loop, Synopsis when media arrives | `A/AlarmCameraSidePane.tsx:75, 116-176`; `VB:107, 2365-2377` | Select an alarm | CANDIDATE (CR-201) | 030, 035 |
| C8 | 'No recorded video'; 'Video not available' after 5 s; resumes by itself | `VB:2395-2433` | Camera without a recording; stop the translator | CANDIDATE (CR-212) | 031, 033 |
| C9 | Pane stacks beneath the player in the right layout and below 1200 px | `A/AlarmDetailView.tsx:235, 619-623` | Resize | CANDIDATE (CR-201) | 032 |
| C10 | Processor media beside its camera; unmatched media in a row of its own; accumulates; no carousel for one | `A/AlarmDetailView.tsx:228-231, 260-270`; `A/AlarmModel.ts:194-278`; `A/AlarmCameraSynopsis.tsx` | Processors on (XProtect recordings Data needed) | DOCUMENTED (AM\|9); badge wording CR-201 | 034, 036, 037 |
| C11 | Context button: icon and name, tooltip, 'Go to <name>', truncated; re-targets Context Viewer; no button without a context | `A/AlarmDetailView.tsx:888-911, 1118-1153` | Click | DOCUMENTED (AM\|11) | 038, 040, 041 |
| C12 | Context Viewer unavailable: nothing happens, no message | `A/AlarmDetailView.tsx:888-911`; UX-42 | Stop the web components service | DOCUMENTED (AM\|11); UX-42 | 039 |
| C13 | Unreadable or deleted context reads as no context | `A/useAlarmContext.ts:33-37, 96-100`; `A/AlarmDetailView.tsx:1156-1162` | Stop the configuration service; delete the context | CANDIDATE (CR-207, needs decision) | 042 |
| C14 | Bottom panel: at least 2 alarm rows above, one video row inside; measured from the live layout; Advanced Filters clamps without losing the size | `A/AlarmActivity.tsx:328-376, 689-711` | Drag | DOCUMENTED (AM\|15) | 043, 044, 045 |
| C15 | Right panel: never forces the grid to scroll; hiding columns allows more; re-measure on resize and zoom | `A/AlarmActivity.tsx:384-404, 713-735` | Drag, resize | DOCUMENTED (AM\|15) | 046, 047 |
| C16 | 'Hide details'/'Show details' toggle; kept after reload | `A/AlarmDetailView.tsx:1716-1732, 1839-1847` | Click | DOCUMENTED (AM\|12) | 063 |
| C17 | 'Focus this camera' / 'Exit focus mode', tooltips, double-click; one pane at a time; keyboard focus handling; focus kept after reload | `A/AlarmCameraFocusButton.tsx:24-34`; `A/AlarmDetailView.tsx:209-221, 339-385` | Click, keys | PARTIAL (AM\|13); DS-203; CR-211 | 064, 065 |

## D. Status, notes, preferences, report

| # | Behavior | Evidence | Trigger | Class. | New tests |
|---|---|---|---|---|---|
| D1 | Transitions per status (Unknown has none); Snoozed has no period; optimistic update | `A/AlarmModel.ts:440-446`; `A/AlarmList.tsx:117-222`; `A/useAlarmData.ts:463-485` | State menu | DOCUMENTED (AM\|14) | 048 |
| D2 | 'Resolve' label; closed alarm header shows 'Download Report'; History 'Manually resolved by' / 'Dismissed by'; re-open clears | `A/AlarmDetailView.tsx:124-129, 535-548, 1692-1701`; `A/AlarmModel.ts:533-580` | Resolve, dismiss | DOCUMENTED (AM\|14); UX-45; DS-206 | 049 |
| D3 | Rejected change rolls back to the status captured at click time; silent | `A/useAlarmData.ts:474-482` | Stop the Alarm Manager | DOCUMENTED (AM\|14 rollback); CR-208; D14 | 050 |
| D4 | Two sessions: last update wins | `A/useAlarmData.ts:128-132` | Two sessions | DOCUMENTED (AM\|3 real time) | 051 |
| D5 | Notes persisted with author and time; 'Add Note', 'Add a note…', 'Edit note' (own only); live in other sessions | `A/useAlarmNotes.ts`; `A/AlarmDetailView.tsx:744-852, 1235-1450` | Type notes | DISCREPANCY (DS-201); CR-202 | 052, 054, 055 |
| D6 | 2000-character limit, counter, messages | `A/alarmNoteLimits.ts`; `A/AlarmDetailView.tsx:750, 809` | Type 2001 characters | CANDIDATE (CR-202) | 053 |
| D7 | Stale edit refused: message, newer text kept | `A/useAlarmNotes.ts:178-195`; `A/AlarmDetailView.tsx:841` | Two sessions as one user | CANDIDATE (CR-202) | 056 |
| D8 | 'Unable to save the note…' / 'Unable to load notes.' | `A/AlarmDetailView.tsx:779, 1252-1255` | Stop the Alarm Manager | CANDIDATE (CR-202) | 057 |
| D9 | Notes keyboard use; Notes service rules (400, 403, 404, 409) | `A/AlarmDetailView.tsx:1339-1416`; `AlarmsController.cs:193-300` | Keys; API | CANDIDATE (CR-202) | 058, 059 (Deferred) |
| D10 | Preferences saved per user and read on open | `A/AlarmActivityStateService.ts:184-210`; `A/AlarmActivity.tsx:410-484` | Reload; second profile | DOCUMENTED (AM\|17); extra fields CR-213 | 060 |
| D11 | A failed preference read returns nothing, so defaults are saved over the stored values | `A/AlarmActivityStateService.ts:190-195`; `A/AlarmActivity.tsx:442, 451-484` | Block the read | CANDIDATE (CR-213); D12 | 061 |
| D12 | Investigation Report: fields, footer, pop-up fallback file name | `A/AlarmReportExport.ts` | Click | DOCUMENTED (AM\|18) | 062 |

## E. Settings and verification

| # | Behavior | Evidence | Trigger | Class. | New tests |
|---|---|---|---|---|---|
| E1 | Processor list from translators; Enabled box; 'Step n'; drag to reorder; Save; search; 'No alarm processors enabled' banner | `S/AlarmManagerSettingsView.tsx:160-224, 231-239, 310-346`; `S/ProcessorSequenceCard.tsx:157-173` | Settings > Alarms | DOCUMENTED (AM\|19); CR-205 | 066 |
| E2 | Automated Resolution switch and Save (failure logged only) | `S/AlarmManagerSettingsView.tsx:185-203, 244-291` | Settings > Alarms | PARTIAL (AM\|19); CR-205; UX-1 | 067 (new) |
| E3 | Unavailable processor chips; non-administrator message | `S/ProcessorSequenceCard.tsx:71-75`; `S/AlarmManagerSettingsView.tsx:324` | Missing sub-system (Setup method needed); non-administrator (no documented account) | DOCUMENTED (AM\|19); CR-205 | 068 (new) |
| E4 | Translator-backed processors cannot be targeted | requirement AM\|20 | - | EXCLUDED by the requirement: no verdict from a real translator is asserted | none |
| E5 | Verification column: one icon per processor, spinning running one, tooltip, verdict icon; Cancelled, Processing error, Skipped, Unknown, Not applicable | `A/AlarmAIStatusComponents.tsx:57-250` | Processors on | DOCUMENTED (AM\|3, 10) | 015 |
| E6 | Verification tab live progress; verdicts; Unknown and Not applicable; details toggles | `A/AlarmAIStatusComponents.tsx:263-514`; `A/useAlarmData.ts:455-470`; simulator `SystemSimulatorAlarmProcessor.cs:115-227` | Processors on | DOCUMENTED (AM\|10) | 069, 070, 074 |
| E7 | Auto-resolve rules: False alarm cancels the rest; Failed or Unknown blocks; operator status kept | `ORC:352-371, 540-551, 559-568` | Processors on; switch on | DOCUMENTED (AM\|10, 14) | 019, 072, 073 |
| E8 | A stalled processor has no time-out | `ORC:355-400`; D7 | Stop the simulator translator | UNCERTAIN on main; D7 | 071 |
| E9 | Outstanding camera exports held in memory | `ORC:33`; D15 | Restart the Alarm Manager | UNCERTAIN on main | 075 |
| E10 | Keyboard and contrast of rows, tabs, state and severity | `A/AlarmVisualStyles.ts` | Keys; contrast tool | DOCUMENTED (AM\|3) | 076 (Deferred) |

## F. Not covered

| Behavior | Reason |
|---|---|
| 'Removed' live operation | Glass has no screen or call that removes an alarm. |
| Source brand icon when the service registers none (AM\|3 last line) | Setup method needed: an alarm whose source service has no icon; only the icon next to Door 1 is recorded (GLASS-AM-005). |
| Objects of a deleted sub-system disappear without a reload (AM\|9) | Deleting a sub-system breaks the shared environment; needs a second disposable sub-system (Data needed). |
| Non-administrator view of the Alarms settings (AM\|19 message, D4) | The documented 'operator' account cannot open Settings; no account or procedure is documented (decisions.md). |
| 'Related Objects' empty message with a context of cameras only | Setup method needed: a System Simulator event cannot raise such an alarm; flagged in GLASS-AM-027. |
| Quick filters and 'Verifying' toggle below 900 px (UX-32) | Small-viewport behavior is not covered by any suite (R11 Accepted). |
| History 'Snoozed' entry and note events | Not produced on this branch (DS-206). |
