# Behavior inventory: Context Viewer

DRAFT, for review. Nothing here is an approved requirement.

## Branch basis

- Glass checkout: branch `Updates_2747` @ `6f47ba2d2f`, 0 ahead / 206 behind `origin/main` @ `3fbbba08d9`. Last fetch 2026-11-17T14:02. Main files that differ were read at `37e6a6f532` (2026-10-26) and not re-read. TranslatorSdk submodule: `2a1c4a9e` (branch), `a438e619` (main).
- Requirements baseline: `baseline/requirements.md`, Context Viewer tab, 12 rows. The workbook has uncommitted local changes, so the baseline is the working copy. No requirement rows changed since the last snapshot.
- Master used (read-only): `output/2026-12-01_Updates_2747/approved/testplan/Glass_Test_Plan.xlsx` (approved migration draft).
- Nothing was observed in a browser. Everything below comes from reading the code.
- Sections A to E (context list, center-pane states, layout and grouping, object rows, camera tiles) and CR-1 to CR-7 are in the approved sample inventory, `work/suites/Context_Viewer/behavior-inventory-sample.md`; they still hold and are not repeated. This file adds sections F to K and the new items.
- The earlier derivation (`_req_derivation_2026-09-02.json`, basis `e9d1f975`) predates the current Context Viewer code (it cites `ObjectTypeGroupCard` and line numbers that no longer exist). Every claim used here was re-verified in the current code; none was reused unchanged.

### Main-branch check for the files this pilot adds

| File | Differs on main? | Effect |
|---|---|---|
| `Services/Glass.AlarmManager.Service/.../Alarm/AlarmDetailView.tsx` | Yes | The context button and `openInContextViewer` exist on main (1206-1207). GLASS-CV-008/009 hold on main. |
| `Translators/SystemSimulator/.../Providers/EventTypesProvider.cs` | Yes | Main only sorts event types by name. No effect on the tests. |
| `TranslatorSdk/Glass.Translator.ServiceImpl/Providers/ExportJobProvider.cs` | Yes (submodule) | Main adds a start delay (window end + 5 s) and request validation. The 1-hour purge (DS-5) is unchanged. GLASS-CV-020 uses an end time 5 minutes ago, so it holds on main. |
| `VideoBridgeView.tsx`, `ObjectViewSelector.tsx` | Yes | Checked in the sample: close on unmount, spinner and visibility gate unchanged. |
| All other files cited (ContextViewSelector, ContextSelector, ContextViewerActivity, DynamicCommandsView, ObjectIdentityView, WebPageView, webComponentMetadataProvider, settings views, SystemSimulator CommandsProvider/StatesProvider/ObjectDefinitionsProvider/WebPagesProvider, XProtect CommandsProvider/ObjectDefinitions, Configuration store, GlassModernCameraGrid, GlassModernUriView, GlassModernObjectGroupPanel, GlassModernObjectRow, useObjectStates, contextPresentation, GenericCommandsProvider, ExportVideoCommand) | No | - |

No Branch Discrepancy was found: every finding below holds on main as far as read.

Path shorthand: `W` = `Services/Glass.WebComponents.Service/WebComponents/src/`, `SDK` = `TranslatorSdk/Glass.WebFramework.React/src/components/GlassComponents/`, `SIM` = `Translators/SystemSimulator/Glass.Translator.SystemSimulator.Service/Providers/`.

---

## F. Context list: reload, deep link, paging, failures

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| F1 | A reload starts with no selection, so the first context is selected. | `W/components/activities/ContextViewerActivity/ContextViewerActivity.tsx:32`, `W/components/shared/ContextSelector/ContextSelector.tsx:120-130` | F5 | DOCUMENTED (CV\|1) | GLASS-CV-007 |
| F2 | A context opened from an alarm is selected instead of the first; the sidebar switches to controlled mode (no auto-select). | `ContextViewerActivity.tsx:44-53`, `ContextSelector.tsx:50-51, 121-122`, `AlarmDetailView.tsx:1114-1123` | Alarm details, context-name button | DOCUMENTED (CV\|1) | GLASS-CV-008 check 1 |
| F3 | A target that no longer exists: "Select a context", nothing selected, no fallback. | `ContextViewerActivity.tsx:87-98`, `resolveContextViewerContext.ts:51-52`, `ContextViewSelector.tsx:398-416` | Delete the context, then follow the alarm | DOCUMENTED (CV\|1) | GLASS-CV-008 checks 2-3 |
| F4 | The list loads 50 per page, sorted by name; an opened target outside the page is pinned to the top while the search is blank or spaces only; spaces do not refetch. | `ContextSelector.tsx:46, 54-58, 132-172`, `computeDisplayedContexts.ts:9-25`, `PostgreSqlConfigurationStore.cs:365-367` | 51+ contexts sorting before the target | DOCUMENTED (CV\|1) | GLASS-CV-009 |
| F5 | List empty texts "No matches found." / "No contexts found.". | `ContextSelector.tsx:265-280` | Search for an unknown name | DOCUMENTED (CV\|1) | GLASS-CV-009 check 5 ("No contexts found." with a whitespace search: not reachable while pinned) |
| F6 | If the first page of contexts cannot be read, no error branch runs: the spinner stays and no panel or message is shown. | `ContextSelector.tsx:139-165` (try/finally, no catch; `onListChanged` not called), `ContextViewerActivity.tsx:126-142` | `docker compose stop configuration`, open Context Viewer | **CANDIDATE CR-8** (no requirement) | GLASS-CV-010 check 1 (provisional) |
| F7 | If one context's objects cannot be read: "Select a context", console error only. | `ContextViewerActivity.tsx:100-104` | Block `*/api/Contexts/*/Objects*` in developer tools | CANDIDATE CR-6 (sample) | GLASS-CV-010 check 3 (provisional) |
| F8 | "No contexts found" / "Please configure at least one context to continue." when no context exists. | `ContextViewerActivity.tsx:112-121` | Delete every context | DOCUMENTED (CV\|1) | **Not covered**: needs every shared context deleted; destructive for the suite. Candidate for a later Settings-side test. |

## G. View state and refresh

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| G1 | Filter, search and pane widths are kept when the same context is re-read (rename, membership change, sub-system change); reset only on a switch (remount by key). | `ContextViewerActivity.tsx:55-71, 166-170`, `ContextViewSelector.tsx:49-59, 72-86` | Edit the open context in a second tab | DOCUMENTED (CV\|1) | GLASS-CV-011 |
| G2 | List refresh on context events with a 300 ms debounce. | `ContextSelector.tsx:29, 76-83` | Rename in a second tab | DOCUMENTED (CV\|1) | GLASS-CV-011 check 1 (rename visible) |
| G3 | The context name is not shown in the center pane; only the list shows it. | `ContextViewSelector.tsx:439-770` (no title) | - | IMPLEMENTATION DETAIL | Noted in GLASS-CV-011 |

## H. Layout controls

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| H1 | "Hide contexts" / "Show contexts" on a context with objects. | `ContextSelector.tsx:229-253`, `ContextViewSelector.tsx:463-501` | Click | DOCUMENTED (CV\|2-9) | GLASS-CV-012 checks 1-2 |
| H2 | Pane boundary drag: 160 to 520 px on desktop. | `ContextViewSelector.tsx:279-299, 689-694` | Drag | DOCUMENTED (CV\|2-9; limits undocumented) | GLASS-CV-012 checks 3-4 |
| H3 | Scroll buttons for the filter row; below 900 px window width they are always shown (disabled when nothing to scroll). | `ContextViewSelector.tsx:324-395, 545-601` | Narrow window | DOCUMENTED (overflow case, CV\|1); IMPLEMENTATION DETAIL (always shown below 900 px) | GLASS-CV-013 (900 px and wider only) |
| H4 | Type group header toggles its list. | `SDK/GlassModernObjectGroupPanel.tsx:118, 131-136, 218` | Click the header | DISCREPANCY DS-1 (sample) | GLASS-CV-014 (provisional, blocked) |

## I. Object types (Context C)

Views per type come from `W/webComponentMetadataProvider.ts:33-83` (declared order Identity, Web Page, Commands, Properties; filters by capability) and the System Simulator definitions `SIM/ObjectDefinitionsProvider.cs:12-97`.

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| I1 | Group header "for all" view buttons when a type has 2+ views; a row's own choice clears the header selection; clicking the active header button again closes every row. | `ContextViewSelector.tsx:170-277`, `SDK/GlassModernObjectGroupPanel.tsx:196-214`, `SDK/GlassModernObjectRow.tsx:240-254` | Header buttons | DOCUMENTED (CV\|2-4, 7-9 "for all ... or individually"); the close-all on a second click is undocumented | GLASS-CV-015, 016, 017, 019 |
| I2 | Alarm: "Change State" with "Alarm State" (picker "Select Alarm State", OK) and "Notes", play button "Execute". | `SIM/CommandsProvider.cs:41-85`, `W/.../DynamicCommandsView.tsx:67-139, 501-557` | Alarm row | DOCUMENTED (CV\|2) | GLASS-CV-015 |
| I3 | Alarm State, Badge, Event Type, Credential Holder, Web Page, Export Job: no System Simulator command; the commands view reads "No commands available". | `SIM/CommandsProvider.cs:23-72`, `DynamicCommandsView.tsx:376-394, 443-453` | Open "Commands" | DOCUMENTED (default tab, CV\|3, 4, 9); the wording is undocumented and is not asserted | GLASS-CV-016, 017, 020 |
| I4 | Credential Holder opens on "Identity": photo, bold name, badge labels; person outline if no photo or the photo fails; "No badges assigned"; "Unknown" for a blank name. | `W/.../ObjectIdentityView.tsx:60-317` | Credential Holder row; block `*/image` | DOCUMENTED (CV\|7) for photo/name/badges; **CANDIDATE CR-11** for the placeholder | GLASS-CV-017; GLASS-CV-018 (provisional) |
| I5 | Door states: Locked/Unlocked (padlock), Open/Closed (door), Held Open and Forced Open (warning icon, only while active). Forced = open, locked, not held; Held = open, locked, held. | `SIM/StatesProvider.cs:21-121`, `TranslatorSdk/.../hooks/useObjectStates.ts:33-109`, `SDK/GlassModernObjectRow.tsx:359-384` | Door row; open/hold needs a method | DOCUMENTED (CV\|8) | GLASS-CV-019 (steps 5-7: Setup method needed) |
| I6 | Export Job: generic views; jobs live in memory and are purged 1 hour after they finish, and are lost on translator restart. | `TranslatorSdk/Glass.Translator.ServiceImpl/Providers/ExportJobProvider.cs:39-46`, `WellknownObjectDefinitions.cs:17-23` | "Export Video" on a Simulator camera | DOCUMENTED (CV\|10); lifetime: **DISCREPANCY DS-5** | GLASS-CV-020 |
| I7 | PTZ Preset: own type group; command "GoTo"; not nested under the camera. | `Translators/XProtect/Glass.Translator.XProtect.Client/XProtectObjectDefinitions.cs:25-31`, `.../XProtect.Service/Providers/CommandsProvider.cs:24-31`, `contextPresentation.ts:134-167` | XProtect PTZ camera (Data needed) | DOCUMENTED (CV\|11) | GLASS-CV-021 |
| I8 | Web Page: a page served through Glass (proxy route) is embedded in a frame; only an external page is shown as a link. The System Simulator page is a proxy route. | `SIM/WebPagesProvider.cs:34-37`, `SDK/GlassModernUriView.tsx:37-101`, `TranslatorSdk/Glass.WebFramework/src/helpers/glassUriHelper.ts:70-72` | Web Page row | **DISCREPANCY DS-6** with CV\|12 "renders the page link" | GLASS-CV-022 (provisional) |

## J. Cameras

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| J1 | Column cap by camera-area width (600/900/1200 px), best 16:9 fit within it using height too; one camera fills the area. | `SDK/GlassModernCameraGrid.tsx:59-103` | Video contexts | DOCUMENTED (CV\|5, 6) | GLASS-CV-023 |
| J2 | Window narrower than 900 px (md breakpoint): always one column, whatever the camera area width. | `ContextViewSelector.tsx:68, 665`, `GlassModernCameraGrid.tsx:61` | Window 700-899 px | **DISCREPANCY DS-7** with CV\|5 ("2 from 600px") | Not covered until DS-7 is decided |
| J3 | Tile scrolled out of view closes its connection; back in view reconnects. | `W/.../VideoBridgeView.tsx:251-263` | Scroll Video 13 | DOCUMENTED (CV\|5, 6) | GLASS-CV-024 |
| J4 | Long-running 12-tile wall; switching contexts remounts tiles. | `ContextViewerActivity.tsx:166-170` | 60 min | DOCUMENTED (CV\|5, 6; no limits given) | GLASS-CV-025 |
| J5 | "Video (WebRTC)" tab only when enabled on the translator. | `Translators/XProtect/.../WebComponents/src/webComponentMetadataProvider.ts:9-21` | Configuration change | DOCUMENTED (CV\|5) | GLASS-CV-021 check 4 (default: absent); enabled case not covered (configuration change) |

## K. Several sub-systems, deletion, disconnection, failures, scale

| # | Behavior | Evidence | Trigger | Classification | Covered by |
|---|---|---|---|---|---|
| K1 | Each row shows its sub-system icon with the sub-system name as tooltip; same-named objects are not merged. | `SDK/GlassModernObjectRow.tsx:210-232, 317-329`, `contextPresentation.ts:143-146` | Context D | DOCUMENTED (CV\|1 grouping); the tooltip is undocumented and is the only way to tell sources apart | GLASS-CV-027 |
| K2 | Commands are sent with the object's own sub-system; states update live. | `DynamicCommandsView.tsx:344-365`, `GenericCommandsProvider.cs:CanExecuteCommand`, `useObjectStates.ts:62-109` | Two tabs, Context D | DOCUMENTED (CV\|1, 8) | GLASS-CV-028 |
| K3 | Deleting a sub-system drops its members from the open view and from Object Navigator's context view (same selector). | `ContextViewerActivity.tsx:55-61`, `contextPresentation.ts:189-197`, `Services/Glass.Configuration.Service/WebComponents/src/components/widgets/ContextView/ContextView.tsx:19, 105` | Delete Simulator C | DOCUMENTED (CV\|1) | GLASS-CV-029 |
| K4 | A stopped translator: objects keep their last state with no mark; after a reload, unregistered types are named by their technical identifier with no icon. | `useObjectStates.ts` (no unavailable state), `contextPresentation.ts:143-146` | `docker compose stop translator-systemsimulator` | **CANDIDATE CR-9** | GLASS-CV-030 (provisional) |
| K5 | A failed command goes to the alert service only; the button returns to normal. | `DynamicCommandsView.tsx:344-365, 486` | Stop the translator, send a command | **CANDIDATE CR-10** | GLASS-CV-031 (provisional) |
| K6 | All context objects are read in one request (no page limit). With no camera tile every row opens itself, so every object loads its first view at once. | `PostgreSqlConfigurationStore.cs:451-473`, `TranslatorSdk/Glass.Core.Hosting/Sql/SqlQueryBuilder.cs:178-189`, `ContextViewSelector.tsx:756` | 500 objects (Setup method needed) | DOCUMENTED (counts, CV\|1); performance: no requirement | GLASS-CV-026 |
| K7 | No role difference: Context Viewer code has no permission checks; only Settings > Contexts limits editing to administrators. Only one test account (administrator) is documented. | `ContextSettingsView.tsx:300-303, 328-329` | - | IMPLEMENTATION DETAIL | No role test (no role difference; no second account) |

---

## Candidate requirements

CR-1 to CR-13, in Glass Application Directory format: candidate-requirements.md.

## New discrepancies (beyond the sample's DS-1 to DS-4)

| ID | Source A (requirement) | Source B (code) | Evidence | Impact / tests | Options | Status |
|---|---|---|---|---|---|---|
| DS-5 | CV\|10 "Export Job objects are listed with their properties." | Export jobs are in memory, purged 1 hour after they finish and lost on translator restart; the context keeps the member, so later it has no properties to show. | `ExportJobProvider.cs:39-46` (branch and main) | GLASS-CV-020 must run within 1 hour; Export Job cannot be shared setup data. | (a) Add "for as long as the export job exists" to CV\|10; (b) treat the stale member as a defect; (c) define what a context shows for an expired job. | Open |
| DS-6 | CV\|12 "A Web Page view is implemented and renders the page link." | Pages served through Glass are embedded in a frame; only external pages show a link. The System Simulator page is embedded. | `SIM/WebPagesProvider.cs:34-37`, `SDK/GlassModernUriView.tsx:44-101` | GLASS-CV-022 checks 3-4 expected to fail; provisional. | (a) Reword CV\|12 to "embeds the page, or shows a link for an external page"; (b) code change. | Open |
| DS-7 | CV\|5 "1 column below 600px, 2 from 600px ... of the camera pane". | Below a 900 px window the grid is forced to one column regardless of pane width. | `ContextViewSelector.tsx:68, 665`, `GlassModernCameraGrid.tsx:61` | GLASS-CV-023 avoids windows under 900 px; the narrow case is untested. | (a) Add the small-screen rule to CV\|5; (b) code change. | Open |

All three are labeled with branch `Updates_2747`; each also holds on origin/main (files unchanged there, or the relevant part unchanged).

## Risks

R1 to R35 are on the Risk Analysis tab (work/findings.json).

## Coverage matrix (requirement -> tests)

| Requirement | Tests |
|---|---|
| CV\|1 Any Context | 002, 003, 005, 006, 007, 008, 009, 010, 011, 013, 026, 027, 028, 029, 030, 031 |
| CV\|2 Alarm | 015, 012, 014, 005, 028 |
| CV\|3 Alarm State | 016, 012, 014, 005 |
| CV\|4 Badge | 016, 012, 014, 005 |
| CV\|5 Camera | 002, 004, 021, 023, 024, 025 |
| CV\|6 Camera 12+ | 023, 024, 025, 012, 014, 005 |
| CV\|7 Credential Holder | 017, 018, 012, 014, 005 |
| CV\|8 Door | 019, 002, 028, 030, 012, 014, 005 |
| CV\|9 Event Type | 016, 012, 014, 005 |
| CV\|10 Export Job | 020 |
| CV\|11 PTZ Preset | 021 |
| CV\|12 Web Page | 022 |

Behaviors not covered, with the reason: F8 (destructive), J2 (DS-7 open), J5 enabled case (configuration change), CV\|6 "no combined properties list" (absence; implied by 023 check 4), sample A5/CR-7 selection after returning from another activity.

## Old-to-new mapping

| Old | Replaced by | Old | Replaced by |
|---|---|---|---|
| | 002, 003 | | 012 |
| | 005 | | 013 |
| | 003, 004 | | 015 (+ 012, 014 for the shared clause) |
| | 026 | | 016 |
| | 031 | | 016 |
| | 029 | | 023 (+ 004) |
| | 027 | | 025 |
| | 016 | | 024 |
| | 007 | | 017 |
| | 030 | | 018 |
| | 002, 027 | | 019 |
| | 028 | | 016 |
| | 028 | | 020 |
| | 008, 010 | | 021 |
| | 010 | | 022 |
| | 009 | | 032 (Deferred) |
| | 011 | | |

New tests: 001 (setup), 006 (object search, sample), 014 (group cannot be collapsed).
