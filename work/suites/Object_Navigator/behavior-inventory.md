# Behavior inventory: Object Navigator

DRAFT, for review. Nothing here is an approved requirement.

## Branch basis

- Glass checkout: branch `Updates_2747` @ `6f47ba2d2f`, 0 ahead / 206 behind `origin/main` @ `3fbbba08d9`. Last fetch 2026-11-17T14:02. Main files that differ were read at `37e6a6f532` (2026-10-26) and not re-read. The user chose to continue on the checked-out branch; main was read only for the files that differ and matter.
- Requirements baseline: `work/baseline/requirements.md`, Object Navigator tab, 38 rows (the workbook has uncommitted local changes, so the baseline is the working copy).
- Nothing was observed in a browser. Everything below comes from reading the code.

### Main-branch check for the files this suite uses

| File | Differs on main? | Effect |
|---|---|---|
| `Services/Glass.MediaAttachmentStorage.Service/.../MediaAttachmentView.tsx` | Yes (255 lines) | Main adds play/pause and seek controls for a `mediaPreview` mode; 'Unable to load media' (main line 196) and 'Preview not available' (363) are unchanged. GLASS-ON-042 holds on main. |
| `Services/Glass.WebComponents.Service/.../ObjectViewSelector.tsx` | Yes (2 lines) | Main only passes `mediaPreview` on. Tab behavior is unchanged. |
| `Services/Glass.WebComponents.Service/.../VideoBridgeView/VideoBridgeView.tsx`, `playbackFlow.ts` | Yes | Strings 'Video not available' and 'No recording available at' exist on main. Main factors the toggle's start into `resolvePlaybackToggleStartMs`: with no window and no entry time it is still now minus 60 s (`LIVE_EDGE_PLAYBACK_BACKOFF_MS`). GLASS-ON-034 to 038 hold on main. |
| All other files cited (ObjectNavigatorActivity folder, ObjectPropertiesView, DynamicCommandsView, ObjectIdentityView, GlassModernObjectList, usePagedGlassObjects, parentRelation, Configuration ContextView, translator providers, ExportJobProvider) | Not in the branch report's list of files that differ | No branch difference found. |

No Branch Discrepancy (DS) was raised: the differences above do not change any result in a test.

Path shorthand: `W` = `Services/Glass.WebComponents.Service/WebComponents/src/components/`, `ONA` = `W activities/ObjectNavigatorActivity/`, `SDK` = `TranslatorSdk/Glass.WebFramework.React/src/`, `SIM` = `Translators/SystemSimulator/Glass.Translator.SystemSimulator.Service/Providers/`, `OG` = `Translators/OnGuard/Glass.Translator.OnGuard.Service/Providers/`.

New test ids are the order in `changes.json` (GLASS-ON-001 first); `test_ids.py assign` gives the same numbers if the registry has no ON id yet.

## A. Source pane (sub-systems and services)

| # | Behavior | Evidence | Trigger | Classification | New tests |
|---|---|---|---|---|---|
| A1 | Two tabs, 'Sub-Systems' and 'Services', each with a count; the Services tab is shown only when at least one service exposes objects, and the pane falls back to Sub-Systems when none does. | `ONA/SubSystemPane.tsx:42-61, 150-212` | Open Object Navigator | DOCUMENTED (ON\|1) | 002, 004 |
| A2 | Both lists are sorted alphabetically (`localeCompare`) by the name shown. | `SubSystemPane.tsx:72-80` | Add sub-systems out of order | DOCUMENTED (ON\|1, sub-systems) | 002, 004 |
| A3 | A row shows an icon, the name and a second line: the gateway name for a sub-system, the service id for a service. The second line is hidden below a 1200 px window. | `SubSystemPane.tsx:83-146, 233-265` | Read the rows | DOCUMENTED for sub-systems; service id line: CANDIDATE (CR-301) | 002, 004 |
| A4 | 'No Sub-Systems configured' with no sub-systems; 'No services expose objects' with no services (not reachable: the Services tab is hidden when empty). | `SubSystemPane.tsx:228-252` | Empty system | DOCUMENTED (ON\|1) | 003 |
| A5 | The visible tab follows the selection; the selected row is highlighted. | `SubSystemPane.tsx:45-54, 104-112` | Select a row | IMPLEMENTATION DETAIL | seen in 002, 004 |
| A6 | The service list is read again only when the registered services change (login, token renewal about every few minutes). A stopped service is not removed by any event the code shows. | `TranslatorSdk/Glass.WebFramework/src/services/registrationService.ts:63-110`, `ONA/ObjectNavigatorActivity.tsx:282-284` | Stop a service | UNCERTAIN: no requirement says when it leaves the list | Not covered (decisions O-ON-5) |

## B. Object pane (types, search, paging, parent)

| # | Behavior | Evidence | Trigger | Classification | New tests |
|---|---|---|---|---|---|
| B1 | Before a source is chosen: 'Select a Source' / 'Choose a source to explore its objects.'; the detail pane is not shown. | `ONA/ObjectPane.tsx:105-132`, `ObjectDetailPane.tsx:111` | Open Object Navigator | DOCUMENTED (ON\|1) | 002, 003 |
| B2 | Choosing a source selects the first object type in declaration order; the drop-down lists every type A-Z by name with an 's' added. | `ONA/ObjectNavigatorActivity.tsx:301-320`, `ObjectPane.tsx:161-177` | Select a sub-system | CANDIDATE (CR-303) | 005 |
| B3 | Types offered: Simulator A 9 (Alarm, Alarm State, Badge, Camera, Credential Holder, Door, Event Type, Export Job, Web Page); OnGuard A 7 (no Camera, no Export Job); XProtect A 11. Service-scoped types are filtered out of the sub-system list. | `SIM/ObjectDefinitionsProvider.cs:84-97`, `OG/ObjectDefinitionsProvider.cs:75-87`, `Translators/XProtect/.../XProtect.Service/Providers/ObjectDefinitionsProvider.cs:21-37`, `ObjectNavigatorActivity.tsx:313` | Open the drop-down | DOCUMENTED (ON\|4, 12, 22) | 005 |
| B4 | Search box 'Search <Type>s...'; search is server-side, debounced 300 ms; count badge with the server total, hidden when the count is 0 or unknown. | `ObjectPane.tsx:178-201`, `SDK/hooks/usePagedGlassObjects.ts:84-90` | Type in the search box | DOCUMENTED (server-side, debounced: ON\|1); placeholder and badge CANDIDATE (CR-303); badge at 0 is UX-37 | 006, 007 |
| B5 | Empty list reads 'No <Type>s Found' and the detail pane is hidden; loading reads 'Loading <Type>s...'. | `SDK/.../GlassModernObjectList.tsx:160-175, 185-189`, `ObjectNavigatorActivity.tsx:368` | Search with no match | CANDIDATE (CR-305) | 006, 052 |
| B6 | 20 objects per page; scrolling to the end appends the next page; more pages only if the last page held 20; no client-side sort or filter; a newer request cancels an older one. | `ObjectNavigatorActivity.tsx:49, 149-178`, `usePagedGlassObjects.ts:100-102, 126-220` | Scroll; switch type | DOCUMENTED (ON\|1) | 007, 052 |
| B7 | A failed first page or next page is only logged: the list is empty ('No <Type>s Found') or stops growing. | `usePagedGlassObjects.ts:167-169, 215-218` | Stop the translator | **CANDIDATE CR-310** (a read failure is reported on screen); defect pending | 008, 048 |
| B8 | A required parent gates the list: header 'Select a <Parent> to view <Type>s.' with button 'Select <Parent>', list area 'Select a <Parent> to load <Type>s.'; an optional parent shows 'Showing all <Type>s. Narrow by <Parent>.' with 'Filter by <Parent>'; after a choice '<Parent>: <name>', 'Clear', 'Change <Parent>'. | `ObjectPane.tsx:149-155, 204-278`, `SDK/../parentRelation.ts` (W shared) | Badges (required), Map Overlays (optional) | DOCUMENTED (ON\|1, 31, 32, 33: gating); texts CANDIDATE (CR-308) | 009, 011, 012, 013 |
| B9 | Parent picker: titled 'Select <Parent>', search 'Search <Parent>s...', 20 per page, server search, 'Select' disabled until a choice, 'Cancel'; a parent with its own required parent opens a nested picker with the same texts. | `ONA/ParentObjectDialog.tsx:48-205` | 'Select Credential Holder' | CANDIDATE (CR-308); paging DOCUMENTED (ON\|1) | 009, 010, 012 |
| B10 | Changing the object type or the source clears the search, the parent and the selected object. | `ObjectNavigatorActivity.tsx:88-98, 116-143` | Switch type or source | CANDIDATE (CR-304) | 054 |
| B11 | The selected object comes from the list already loaded; an object deleted at the source stays listed and selectable until the list is read again (type, search or parent change). | `ObjectNavigatorActivity.tsx:187-198` | Delete at the source | UNCERTAIN (no requirement) | 047 |
| B12 | Pane dividers: left pane 120-500 px, middle pane 180-1200 px (300 and 700 at start). | `ObjectNavigatorActivity.tsx:51-52, 62-86` | Drag | CANDIDATE (CR-309) | 055 |
| B13 | 'Loading...' for the whole pane while object types load: set and cleared in the same call, so it is never shown. | `ObjectNavigatorActivity.tsx:293-299`, `ObjectPane.tsx:134-147` | - | IMPLEMENTATION DETAIL | Not covered |

## C. Detail pane

| # | Behavior | Evidence | Trigger | Classification | New tests |
|---|---|---|---|---|---|
| C1 | Header: icon, object name, then the source name and the object type name on one line (UX-28: no labels). With no object chosen: 'No <Type> Selected' / 'Select an object from the list to view details, live video, and controls.'. | `ONA/ObjectDetailPane.tsx:111-185` | Select an object | CANDIDATE (CR-306); empty text DOCUMENTED (ON\|1) | 002, 005, 014 |
| C2 | Tabs come from the discovered views: Identity (HasImage), Web Page (HasUri), Video Bridge (VideoStreaming, first), Video (WebRTC) (when enabled), Commands and Properties for every object; the tab buttons show only when 2 or more views apply; a video player is unmounted when its tab is not selected. The Location view is commented out. | `W shared/ObjectViewSelector/ObjectViewSelector.tsx:33-55, 146-169`, `Services/Glass.WebComponents.Service/WebComponents/src/webComponentMetadataProvider.ts:33-83`, `SDK/.../GlassModernObjectTileHeader.tsx:296-305` | Select objects of each type | PARTIALLY DOCUMENTED (ON\|2, 3, 25, 33); rule CANDIDATE (CR-307) | 014, 029, 033, 039 |
| C3 | Properties: all stored properties, 'id' and 'name' first then A-Z, names in PascalCase, nested values as 'Parent › Child', arrays as text; a copy button per row, tooltip 'Copy' then 'Copied!'. | `W widgets/ObjectPropertiesView/ObjectPropertiesView.tsx:22-52, 76-91`, `SDK/.../GlassModernWidget.tsx:56` | Open 'Properties' | DOCUMENTED (copy, ON\|2; names ON\|5 etc.); label format CANDIDATE (CR-302): the workbook writes 'Source > ObjectID', the screen writes 'Source › ObjectId' | 014, 019, 022-029 |
| C4 | Commands: a command without arguments is a button (icon, name); with arguments a section, open by default, collapsible, with a play button ('Execute'); while it runs the tooltip is 'Executing...' and the section button is disabled; a type without commands reads 'No commands available'. | `W widgets/DynamicCommandsView/DynamicCommandsView.tsx:332-362, 441-550` | Open 'Commands' | DOCUMENTED (ON\|3) | 015 |
| C5 | A failed command goes to the alert log only; the button returns to normal. A failed read of the command list shows 'No commands available'. | `DynamicCommandsView.tsx:359-361, 396-410, 441-455` | Stop a translator | DISCREPANCY DS-302 (ON\|3 documents 'no message'; a silent failure is a defect); command list: CANDIDATE CR-310 | 016, 017, 018 |
| C6 | 'Change State' has 'Alarm State' (picker 'Select Alarm State', 'OK', non-nullable) and 'Notes'; nothing validates the form; the Simulator and OnGuard translators ignore a missing state and return success; OnGuard 'Acknowledged' declares notes Required but the command does not check them. | `DynamicCommandsView.tsx:82-134`, `SIM/CommandsProvider.cs:41-98`, `OG/CommandsProvider.cs:28-77`, `OG/AlarmStatesProvider.cs:26-48` | Change State with no state; 'Acknowledged' with no notes | DISCREPANCY DS-303 (ON\|23); CANDIDATE CR-312; defect D6 exists | 021 |
| C7 | Alarm states: Simulator A New, In progress, On hold, Closed (notes supported); OnGuard A New, In progress, Acknowledged (notes required); XProtect A read from the server. | `SIM/AlarmStatesProvider.cs:32-55`, `OG/AlarmStatesProvider.cs:26-48` | State picker; Alarm States type | DOCUMENTED (ON\|5, 6, 13, 14, 23, 24) | 019, 022 |
| C8 | Doors: Simulator A 'Unlock' and 'Lock'; OnGuard A 'Unlock' only; header state icons Locked/Unlocked, Open/Closed, and a warning icon for Held Open and Forced Open. | `SIM/CommandsProvider.cs:23-47`, `OG/CommandsProvider.cs:20-27`, `OG/StatesProvider.cs:35-67`, `SDK/.../GlassModernObjectTileHeader.tsx:270-290` | Door commands; Live tab | DOCUMENTED (ON\|9, 18) | 028 |
| C9 | Credential Holder opens on 'Identity': photo, name ('Unknown' if blank), one label per badge, 'No badges assigned'; loading failures are swallowed; no commands; properties ID and Name. | `W widgets/ObjectIdentityView/ObjectIdentityView.tsx:60-317` (172, 312) | Credential Holders type | DOCUMENTED (ON\|8, 17); failure CANDIDATE (CR-310) | 026, 027 |
| C10 | Badges need a Credential Holder; a holder with none lists 'No Badges Found'; ParentID is the holder's id. | `ObjectPane.tsx:204-278`, `GlassModernObjectList.tsx:185-189` | Badges type | DOCUMENTED (ON\|7, 15) | 025 |
| C11 | Web Page: a page that cannot be shown inside Glass is a link with 'This page is hosted externally and opens in a new tab.'; others are embedded. The System Simulator page is served through Glass (embedded); OnGuard pages are external. | `SDK/.../GlassModernUriView.tsx:37-101` (62), `SIM/WebPagesProvider.cs:34-37` | Web Pages type | DOCUMENTED (ON\|11, 20, 27) | 024 |
| C12 | Event Type: no commands; ID and Name. | `ObjectPropertiesView.tsx`, `DynamicCommandsView.tsx:441-455` | Event Types type | DOCUMENTED (ON\|10, 19, 26) | 023 |
| C13 | Simulator camera declares ExportVideo only: no video tab; 'Export Video' with 'Start time (UTC)', 'End time (UTC)', 'Retention (seconds)'. | `SIM/ObjectDefinitionsProvider.cs:11-19`, `TranslatorSdk/Glass.Translator.ServiceImpl/Providers/ExportVideoCommand.cs:41-53` | Cameras type | DOCUMENTED (ON\|16) | 029 |
| C14 | Export Video input rules in the translator: both times required; Start earlier than End; Retention above 0 when given; End at most 1 hour ahead (job waits until the window is recorded). Glass shows no message for a refusal. | `ExportVideoCommand.cs:80-104`, `ExportJobProvider.cs:124-187` | Export Video with bad input | CANDIDATE (CR-311) | 030 |
| C15 | Export jobs: listed newest first by creation time; name 'Export <start> – <end>' (UTC); properties; jobs in memory, purged 1 hour after they finish; a failed upload ends Status Error with the reason. | `ExportJobProvider.cs:196-231, 251-325, 400`, `ExportJobProvider` options 32-60 | Export Video; stop media storage | DOCUMENTED (ON\|21, 29); ordering: DISCREPANCY DS-301 with ON\|1 'Name-ascending' | 031, 032 |
| C16 | XProtect camera tabs: Video Bridge (default), Commands, Properties; Video (WebRTC) only when `WebRtcViewer:Enabled`; properties ID, Name, Description, PtzEnabled, GeoLocation when positioned. | `Translators/XProtect/.../WebComponents/src/webComponentMetadataProvider.ts:9-21`, `XProtect.Service/Providers/ObjectDefinitionsProvider.cs:44`, `XProtectObjectDefinitions.cs:11-23` | Cameras type | DOCUMENTED (ON\|25) | 033, 039 |
| C17 | Video Bridge: controls shown on hover, keyboard focus, tap, or while the time picker or speed menu is open; PLAYBACK starts 60 s back, paused, 1x; jumps -1h to +1h; speeds 0.25x-16x; picker; snapshot PNG; copy frame; messages 'No recording available at <time>.', 'Reached the end of recording. Playback speed set to 1x.', 'End of recording.', 'No recorded video', 'Video not available' after 5 s; resumes by itself. | `VB:117-128, 626-654, 1715-1740, 2115-2150, 2123, 2240-2249, 2414-2433` | XProtect A camera | DOCUMENTED (ON\|25) | 034 to 038 |
| C18 | Video (WebRTC) toolbar, recording (.webm), live-mode tooltips; an unreachable source leaves the placeholder; a failed first connection is not retried. | `XProtect WebComponents` (CameraView) | WebRTC enabled | DOCUMENTED (ON\|25); failure CANDIDATE (CR-310); R2 and UX-4, UX-47 exist | 040 |
| C19 | PTZ Preset is a child of Camera; 'GoTo' moves the camera. | `XProtectObjectDefinitions.cs:25-31`, `Translators/XProtect/.../XProtect.Service/Providers/CommandsProvider.cs:24-31` | PTZ camera | DOCUMENTED (ON\|28) | 041 |
| C20 | Smart Map (no parent), Building (parent Smart Map, required), Level (parent Building, required), Map Overlay (parent Level, optional; opens on Identity with the image). | `XProtectObjectDefinitions.cs:76-116` | Map types | DOCUMENTED (ON\|30-33) | 011, 012, 013 |

## D. Services

| # | Behavior | Evidence | Trigger | Classification | New tests |
|---|---|---|---|---|---|
| D1 | A service is listed when it advertises the object-definitions capability and has a Service-scoped type; translators with Service-scoped types are listed too. | `ONA/ObjectNavigatorActivity.tsx:200-271` | Services tab | PARTIALLY DOCUMENTED: ON\|34 says infrastructure services only; translators are CANDIDATE (CR-301) | 004, 053 |
| D2 | Every service also has a 'Global Service Object' type with one object named after the service; a translator also has 'Sub-System'. | `TranslatorSdk/Glass.Core.Hosting/ServiceObject/ServiceObjectDefinitionsProvider.cs:12-30`, `ServiceObjectsProvider.cs:14-30`, `ProgramBootstrapper.cs:92`, `TranslatorSdk/Glass.Translator.ServiceImpl/SubSystemObjectDefinitionsProvider.cs:31` | Open any service | **CANDIDATE CR-301** | 044, 045, 053 |
| D3 | Media Attachment: type 'Media Attachment(s)'; 'Media' tab; 'Unable to load media' / 'The media attachment content could not be retrieved.'; 'Preview not available' / 'This media type (<type>) cannot be previewed.'. | `Services/Glass.MediaAttachmentStorage.Service/.../MediaAttachmentView.tsx:105-106, 150-151` (main 196, 363) | Export Video, stop media storage | DOCUMENTED (ON\|35) | 042 |
| D4 | Alarm Manager: type 'Alarm' (generic tabs). | `Services/Glass.AlarmManager.Service/Providers/ObjectDefinitionsProvider.cs:9-17` | Services tab | DOCUMENTED (ON\|36) | 043 |
| D5 | Rule Engine: type 'Rule'; rules match Settings. | `Services/Glass.RuleEngine.Service/Providers/ObjectDefinitionsProvider.cs:9-21` | Services tab | DOCUMENTED (ON\|37) | 044 |
| D6 | Configuration: type 'Context'; the Context view reuses the Context Views Selector; a context not found or unreadable returns an empty area with no message. | `Services/Glass.Configuration.Service/.../ContextView/ContextView.tsx:19-140`, `.../Providers/ObjectDefinitionsProvider.cs:13-24` | Services tab | DOCUMENTED (ON\|38); failure CANDIDATE (CR-310) | 045, 046 |

## E. Role behavior

No Object Navigator code checks the user's role. Only one account (glass / Firewall1, administrator) is documented for Object Navigator; the Home page tests also document `operator / Firewall1` (not an administrator). No role test is written (decisions O-ON-8).

## Behaviors not covered, with the reason

| Behavior | Reason |
|---|---|
| A1 'Services' tab hidden when no service exposes objects; A4 'No services expose objects' | No environment without object-exposing services; the local stack always has them. |
| A6 a stopped service leaves the list | No result defined (decisions O-ON-5). |
| B13 'Loading...' for the whole pane | Set and cleared in one call; not visible. |
| Narrow windows (below 1200 px): stacked panes, hidden subtitle | R11: phone, tablet and small windows are not tested by decision. |
| Detail tab choice kept when another object is selected | Tab index is kept by `ObjectViewSelector` (state not reset); no requirement; not asserted (decisions O-ON-9). |
| Role differences | No code difference (section E). |
| 'Unknown' name for a credential holder with a blank name | No way to create a holder with a blank name. |

## Candidate requirements

CR-301 to CR-312 and discrepancies DS-301 to DS-303, in Glass Application Directory format: `candidate-requirements.md`.

## Old-to-new mapping

| Old | Replaced by | Old | Replaced by |
|---|---|---|---|
| | 002 | | 027 |
| | 014 | | 028 |
| | 020 | | 023 |
| | 048 | | 024 |
| | 049 | | 031 |
| | 051 | | 005 |
| | 052 | | 019 |
| | 006 | | 022 |
| | 021 | | 033 |
| | 047 | | 034, 035 |
| | 050 | | 035 |
| | 005 | | 036 |
| | 007 | | 036 |
| | 008 | | 037 |
| | 009, 010, 013 | | 038 |
| | 015, 016 | | 039 |
| | 017, 018 | | 040 |
| | 005 | | 023 |
| | 019 | | 024 |
| | 022 | | 041 |
| | 025 | | 032 |
| | 026 | | 011 |
| | 028 | | 011 |
| | 023 | | 012 |
| | 024 | | 013 |
| | 005 | | 002, 003, 004 |
| | 019 | | 004 |
| | 021 | | 042 |
| | 022 | | 043 |
| | 025 | | 044 |
| | 029 | | 045 |
| | 030 | | 046 |
| | 026 | | |

New tests: 001 (setup), 053 (Global Service Object), 054 (reset on switch), 055 (pane dividers). Stopping a service is not tested (A6).
