# Behavior inventory: Home page

DRAFT, for review. Nothing here is an approved requirement.

## Branch basis

- Glass checkout: branch `Updates_2747` @ `6f47ba2d2f`, 0 ahead / 206 behind `origin/main` @ `3fbbba08d9`. Last fetch 2026-11-17T14:02. Main files that differ were read at `37e6a6f532` (2026-10-26) and not re-read. TranslatorSdk submodule: `2a1c4a9e` (branch), `a438e619` (main).
- Requirements baseline: `work/baseline/requirements.md`, Home page tab, 32 rows. The workbook has uncommitted local changes, so the baseline is the working copy.
- Master used (read-only): `output/2026-12-01_Updates_2747/approved/testplan/Glass_Test_Plan.xlsx`.- Nothing was observed in a browser. Everything below comes from reading the code. Test ids are the order in `changes.json` (GLASS-HP-001 first).
- Names of Settings tabs ('Alarms', 'Contexts', 'Logging', 'Rules', 'Streaming', 'Sub-Systems') and of services in About come from the registered services at run time and were not checked against a running stack (Not yet evaluated).

### Main-branch check of the files this suite uses

| File | Differs on main? | Effect |
|---|---|---|
| `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx` (+ new `accountDisplay.ts`) | Yes | Main shows 'Unknown user' and '?' when no user name resolves; this branch shows 'Operator' and 'OP'. The 'Operator' subtitle line is the same. Recorded as DS-101; no test step reaches it. |
| `TranslatorSdk/Glass.WebFramework/src/services/eventService.ts` | Yes (submodule) | Main announces a reconnect when the event connection is restarted at a token renewal after the automatic reconnect gave up, so sub-system statuses are read again then. This branch does not. Recorded as DS-104; affects GLASS-HP-010. |
| `MobileTabBar.tsx`, `App.tsx` | No | `MobileTabBar` is not mounted on either branch (DS-103). |
| All other files cited (Sidebar, SubSystemStatus, ActiveAlarmCount, AddActivityDialog, filterActivities, SettingsView, SessionDialog, sessionDialogReason, routesWrapper, ActivitiesProvider, activityService, openActivityByComponentId, AboutDialog, MobileNavDrawer, GlassModernMobileNavDrawer, authenticationService, registrationService, subSystemService, connectionStatusPresentation, ServicesInstancesProvider, WebComponentsProvider, translator SubSystemProviders) | No | - |

Path shorthand: `G` = `Applications/glass-react/src/`, `SDK` = `TranslatorSdk/Glass.WebFramework/src/`, `SDKR` = `TranslatorSdk/Glass.WebFramework.React/src/components/GlassComponents/`.

Classification: DOC = documented requirement; PART = partially documented; CAND = candidate requirement (CR-n); IMPL = implementation detail; DISC = discrepancy (DS-n).

---

## A. Left navigation

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| A1 | Collapsed bar (52 px) shows icons only; starts collapsed on every load (state is not stored). | `G components/Sidebar/Sidebar.tsx:79,108` | Open Glass; F5 | DOC (Home page\|28) | GLASS-HP-021 |
| A2 | Collapse/expand icon: sidebar-expand while collapsed (tooltip 'Expand'), sidebar-collapse while expanded (tooltip 'Collapse'); expanded bar shows names. | `Sidebar.tsx:271-287,200-204` | Click the last icon | DOC (\|28) | GLASS-HP-021 |
| A3 | Expanded bar stays expanded when another Activity or Settings is selected. | `Sidebar.tsx:79` (local state, no reset) | Click Activities, Settings | DOC (\|28) | GLASS-HP-021 |
| A4 | Glass icon (collapsed) tooltip 'Glass'; expanded shows the 'Glass' logo; both select the first Activity. | `Sidebar.tsx:139-151` | Hover, click | DOC (\|1) | GLASS-HP-021 |
| A5 | Activity icon: tooltip with the name while collapsed; names shown while expanded. | `Sidebar.tsx:169,200-204` | Hover | DOC (\|24) | GLASS-HP-022 |
| A6 | 'x' on an Activity appears on hover, only when more than one Activity is open. | `Sidebar.tsx:166,191,207-231` | Hover | DOC (\|24) | GLASS-HP-022 |
| A7 | Drag an Activity icon onto another to reorder; saved. | `Sidebar.tsx:86-106`; `activityService.ts:168-177` | Drag | DOC (\|24) | GLASS-HP-022 |
| A8 | Click an Activity icon selects it and shows its Activity. | `ActivitiesProvider.tsx:254-258` | Click | DOC (\|26) | GLASS-HP-022 |
| A9 | Remove an Activity: it leaves the bar; the last Activity cannot be removed. | `ActivitiesProvider.tsx:350-367`; `activityService.ts:158-166` | Click 'x' | DOC (\|25, \|24) | GLASS-HP-022 |
| A10 | Closing the selected Activity selects the one above it, or the one below when it was first. | `ActivitiesProvider.tsx:355-359` | Close the selected Activity | CAND (CR-105) | GLASS-HP-023 (new) |
| A11 | The selected Activity is kept in the browser and selected again after a reload. | `ActivitiesProvider.tsx:239,254-258` | F5 | CAND (CR-104) | GLASS-HP-023 (new) |
| A12 | Open Activities and their order are saved per user and restored after a reload and a new sign-in. | `activityService.ts:43-91,108-177` | F5; log out and in | CAND (CR-109) | GLASS-HP-024 |
| A13 | A change to the open Activities that cannot be saved raises no message; a failed read of the saved Activities on first load opens the default 'Alarm'; the next successful read restores the saved list. | `activityService.ts:43-62,147-177`; `alertService.ts` (no listener) | Block the saved-Activities request | PART (\|32 covers the read; the save is CAND CR-107, silent failure) | GLASS-HP-025 |
| A14 | Two tabs of one user: each tab saves its whole list, the last save wins, tabs do not sync. | `activityService.ts:147-177` | Two tabs | CAND (CR-106) | GLASS-HP-053 |
| A15 | A user with no saved Activities is seeded with 'Alarm' (or the first Activity view if 'Alarm' is absent); saved state with no usable Activity is treated the same; legacy Settings entries are dropped. | `activityService.ts:65-89,93-106` | First sign-in of a new user | DOC (\|21, \|32) | GLASS-HP-032 (Setup method needed) |

## B. Add Activities

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| B1 | Tooltip 'Add Activities' (collapsed bar only); dialog titled 'Add Activities' with close button 'Close Add Activities dialog', search box 'Search activities…', Cancel, and a disabled 'Add Activities' button when nothing is selected. | `Sidebar.tsx:42,240-250`; `AddActivityDialog.tsx:72-91,255-313`; `addActivityStrings.ts:423-441`; `GlassModernDialog.tsx:139` | Hover, click '+' | DOC (\|21) | GLASS-HP-026 |
| B2 | Only the Activities the services offer are listed (Alarm, Object Navigator, Context Viewer); Dashboard is not offered. | `WebComponentsProvider.tsx:37-39`; `AddActivityDialog.tsx:53-56` | Open the dialog | DOC (\|21, \|20) | GLASS-HP-026 |
| B3 | Already open: ticked, disabled checkbox, open-row background, 'Already Added' badge; click does nothing. | `AddActivityDialog.tsx:151-154,165,189,241-247`; `filterActivities.ts:404-414` | Click an open row | DOC (\|21) | GLASS-HP-026 |
| B4 | Selected row shows an accent ring; confirm reads 'Add 1 Activity' / 'Add <n> Activities'. | `AddActivityDialog.tsx:180`; `addActivityStrings.ts:437-441` | Click rows | DOC (\|21) | GLASS-HP-027 |
| B5 | Add one or several: dialog closes and icons are added. | `AddActivityDialog.tsx:62-68`; `activityService.ts:108-145` | Click confirm | DOC (\|22, \|23) | GLASS-HP-027 |
| B6 | Cancel and the close button close the dialog without adding; selection resets on the next open. | `AddActivityDialog.tsx:42-47,74` | Click | DOC (\|21) | GLASS-HP-028 |
| B7 | Escape and a click outside close the dialog without adding. | `AddActivityDialog.tsx:257` (dialog onClose) | Escape; click outside | CAND (CR-115) | GLASS-HP-028 |
| B8 | Search matches name or description, trimmed, case-insensitive; matches under one 'Results' heading; no match: No activities match "<term>"; spaces only: full grouped list. | `filterActivities.ts:359-394`; `addActivityStrings.ts:450-453` | Type | DOC (\|21) | GLASS-HP-029 |
| B9 | The search box has focus when the dialog opens (also when it opens before the list loads). | `AddActivityDialog.tsx:293-298` | Open, type | CAND (CR-110) | GLASS-HP-030 |
| B10 | Loading: spinner and 'Loading available activities…', no search box, no Cancel or Add. | `AddActivityDialog.tsx:96-114,279-280` | Slow 3G, F5, open | DOC (\|21) | GLASS-HP-031 |
| B11 | Empty catalogue: 'No activities available'. | `AddActivityDialog.tsx:115-118`; `addActivityStrings.ts:429,450-453` | Stop the services, F5, open | DOC (\|21) | GLASS-HP-038 (objective 4) |
| B12 | The dialog uses the active theme; selection ring, badge and open-row background. | `AddActivityDialog.tsx:165,180,241-247` | Open in Dark and Light | PART (\|14 says every screen) | GLASS-HP-041 |
| B13 | Groups by `metadata.group` (fallback 'Other') when the search is empty. | `filterActivities.ts:384-393` | Open | IMPL | GLASS-HP-029 objective 3 (headings shown) |

## C. Settings

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| C1 | Settings icon tooltip 'Settings' (collapsed); click opens the full-page Settings view; icon is highlighted while open; the open state is not stored. | `Sidebar.tsx:257-268`; `ActivitiesProvider.tsx:369-377` | Hover, click | DOC (\|27) | GLASS-HP-033 |
| C2 | Tabs are built from the registered services, sorted by name (localeCompare). | `WebComponentsProvider.tsx:41-47`; `SettingsView.tsx:107-117` | Open Settings | DOC (\|27) | GLASS-HP-033 (names Not yet evaluated) |
| C3 | Non-administrator: Settings row at 0.45 opacity, 'not-allowed' cursor, tooltip 'Administrator access required.' collapsed and expanded, click does nothing. | `Sidebar.tsx:37-71,266-267`; `AuthenticationProvider.tsx:274` | Sign in as operator | DOC (\|27) | GLASS-HP-034 |
| C4 | Narrow window (below `sm`, 600 px): the left bar is hidden; a top-bar 'Open navigation' button (tooltip 'Navigation') opens a drawer; its 'Settings' row is disabled with the same tooltip for a non-administrator. | `Sidebar.tsx:119`; `ApplicationBar.tsx:223-236`; `MobileNavDrawer.tsx:62-78`; `SDKR GlassModernMobileNavDrawer.tsx:204-285` | Narrow the window | DOC (\|27) | GLASS-HP-035 |
| C5 | A mobile tab bar with a Settings cog exists in code but is not mounted. | `G components/MobileTabBar/MobileTabBar.tsx`; `App.tsx:391-423` (not imported) | - | DISC (DS-103) | GLASS-HP-035 (drawer only) |
| C6 | The drawer: 'Close' button (aria-label 'Close navigation'), Activity rows with 'Remove <name>' (only when more than one), 'Add Activities' and 'Settings' rows; choosing an Activity closes it, removing leaves it open, 'Add Activities' closes it and opens the dialog. | `MobileNavDrawer.tsx:28-91`; `SDKR GlassModernMobileNavDrawer.tsx:89-200,342-470` | Narrow window | PART (\|27 names only the open and close buttons; CR-116) | GLASS-HP-039 (new) |
| C7 | The Settings view reached by any other route shows 'Settings are unavailable for this account.' and no tabs. | `SettingsView.tsx:43-49` | Setup method needed | DOC (\|27) | GLASS-HP-036 |
| C8 | A window-level open-by-component-id request for a Settings component is ignored for a non-administrator; other components open or focus; administrators can open Settings components. | `openActivityByComponentId.ts:211-241`; `ActivitiesProvider.tsx:279-311` | Browser console command | PART (\|27) | GLASS-HP-037 |
| C9 | The resolver denies a Settings request when the administrator flag is absent (default false). | `openActivityByComponentId.ts:218-229` | Unit level only | IMPL | |
| C10 | 'Loading settings…' while discovery runs; 'No settings are available' / 'No components were discovered for this environment.' with 'Retry' ('Retrying...') and 'Reload page'. | `SettingsView.tsx:54-100`; `WebComponentsProvider.tsx:55-72` | Slow 3G; stop services | DOC (\|27) | GLASS-HP-038 |
| C11 | Setting the tab selected: auto-select the first tab when none is valid. | `SettingsView.tsx:32-38` | Open Settings | IMPL | GLASS-HP-033 (tab shown) |

## D. Sub-System Status icon

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| D1 | No sub-systems: gray icon (muted), no badge, tooltip 'Sub-System Status', drop-down 'No Sub-Systems configured'. | `SubSystemStatus.tsx:73-81,88,106,142-145` | Empty system | DOC (\|2, \|6) | GLASS-HP-002 |
| D2 | All connected: icon and badge in the neutral text colour, badge 'n/n', tooltip 'Sub-System Status: n/n connected'. | `SubSystemStatus.tsx:70-81,88,105-106` | Connected system | DOC (\|3) | GLASS-HP-003 |
| D3 | Some connected: amber icon and badge; none connected: red. Unknown and failed statuses are not counted as connected. | `SubSystemStatus.tsx:70-81` | Stop a host / translators | DOC (\|4, \|5) | GLASS-HP-004 |
| D4 | Drop-down rows: icon, name, gateway name, status label with a dot; 'Manage Sub-Systems →' footer. | `SubSystemStatus.tsx:147-237` | Click the icon | DOC (\|6) | GLASS-HP-003 |
| D5 | Row labels and colours: Connected neutral; Connection Failed, SSL Error, Connection Error amber; Invalid Credentials, Account Locked red; suspended red; Unknown grey (absent entry). | `connectionStatusPresentation.ts:27-74`; `SubSystemStatus.tsx:54-65,150-152` | Failures of each kind | DOC (\|4, \|5) | GLASS-HP-005 (failed), 006 (Invalid Credentials), 007 (Account Locked, SSL Error, Setup method needed), 009 (Unknown) |
| D6 | The Settings chip repeats the label; tooltip 'Testing connection to <name>…' before the first result; for a suspended sub-system the tooltip explains the suspension. | `useConnectionTest.ts:91-103`; `connectionStatusPresentation.ts:82-97` | Settings > Sub-Systems | PART (Settings tab) | GLASS-HP-006, 009 |
| D7 | A translator checks its sub-systems about every 15 s and pushes the result; the icon, count and rows update without a reload when a sub-system drops or recovers. | `SSV subSystemService.ts:412-413 (push handler), applyPushedStates`; translator probes (OnGuard `SubSystemProvider.cs:38-66`) | Stop a host | DOC (\|7) | GLASS-HP-008, 011, 012 |
| D8 | A stopped translator is noticed only when Glass next reads the registered services (next silent renewal, up to about 4 minutes), then its sub-systems read 'Connection Failed'; after a reload with it stopped the row has no gateway name and a generic server icon. | `ServicesInstancesProvider.tsx:231-250`; `subSystemService.ts:256-285`; `registrationService.ts:59-110`; `SubSystemStatus.tsx:153-155` | Stop a translator | CAND (CR-103) + UX | GLASS-HP-009, 004 |
| D9 | After the event connection reconnects, every sub-system's status is read again; a status that cannot be read is 'Connection Failed'. | `subSystemService.ts:412-414,256-285` | Restart the event hub | CAND (CR-102); branch difference DS-104 | GLASS-HP-010 |
| D10 | A sub-system that never answers delays only its own result (read has a timeout, cancelled on supersede). | `subSystemService.ts:238-295` | Hanging server | DOC (\|7) | GLASS-HP-013 (Data needed) |
| D11 | 'Manage Sub-Systems →' closes the drop-down and opens Settings on the tab whose name contains 'sub' or 'translator'; disabled with 'Administrator access required.' for a non-administrator. | `SubSystemStatus.tsx:217-237` | Click | DOC (\|8) | GLASS-HP-014, 015 |
| D12 | Non-administrators can read the drop-down. | `SubSystemStatus.tsx` (no role check on the list) | Sign in as operator | PART (\|8) | GLASS-HP-015 |

## E. Active Alarms count

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| E1 | Top bar reads 'Active Alarms: <n>', n = alarms in status Active, from the alarm counts read, unaffected by Alarm activity filters. | `ActiveAlarmCount.tsx:260-268,291-299` | Look at the top bar | DOC (\|19) | GLASS-HP-016, 017 |
| E2 | Shown on every Activity. | `ApplicationBar.tsx:244` | Switch Activities | DOC (\|19) | GLASS-HP-016 |
| E3 | A missing 'Active' entry reads 0. | `ActiveAlarmCount.tsx:264` | No Active alarm | DOC (\|19, implied) | GLASS-HP-016 objective 4 |
| E4 | Refreshes on alarm changes; a burst is collapsed to one read per 500 ms window (first event starts the timer; later events in the window are ignored). | `ActiveAlarmCount.tsx:249,274-282` | Many alarm changes | DOC (\|19) | GLASS-HP-019 (Deferred, bulk) |
| E5 | Renders nothing until the first successful read; a failed read is only a console error. | `ActiveAlarmCount.tsx:265-267,291` | Stop Alarm Manager, reload | DOC (\|19) but DS-102 | GLASS-HP-018 (Provisional) |
| E6 | After a count was shown, a later failed read keeps the old figure with no indication. | `ActiveAlarmCount.tsx:265-267` | Block the counts request | CAND (CR-113) | GLASS-HP-018 |
| E7 | The pending refresh timer is cleared when the component leaves (sign-out). | `ActiveAlarmCount.tsx:284-289` | Sign out within 500 ms | IMPL | GLASS-HP-020 |
| E8 | Alarms still being verified are hidden from the Alarm activity but may be counted by the top bar (existing risk). | Alarm activity `showVerifying`; `ActiveAlarmCount.tsx:263` | Verification in progress | UNCERTAIN | GLASS-HP-016 note |

## F. Username menu

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| F1 | Menu entries in order: Theme, Help, Send feedback, About, Log out. | `AccountMenu.tsx:103-176` | Click the user icon | DOC (\|13) | GLASS-HP-040 |
| F2 | Header: initials (first letter of each word, capitals, at most 2) and the user name; subtitle 'Operator' for every user. | `AccountMenu.tsx:34-38,84-100` | Open the menu | DOC (\|13) + UX-48 | GLASS-HP-040 |
| F3 | No resolvable name: 'Operator' / 'OP' on this branch; 'Unknown user' / '?' on main. | `AccountMenu.tsx:34-38`; main `accountDisplay.ts` | Not reachable | DISC (DS-101, branch) | none |
| F4 | Theme row: Light and Dark buttons; choosing the other toggles the theme for the whole shell. | `AccountMenu.tsx:121-143` | Click | DOC (\|14) | GLASS-HP-041 |
| F5 | The chosen theme is read again after a reload. | `routesWrapper.tsx:306` | F5 | CAND (CR-111) | GLASS-HP-041 |
| F6 | 'Help' opens the Glass user guide in a new tab (`/ui/docs/`); 'Send feedback' opens the Milestone AHA page in a new tab; the menu closes. | `AccountMenu.tsx:151-152` | Click | DOC (\|15, \|16) | GLASS-HP-042 |
| F7 | About dialog: 'About Glass', 'GLASS', 'Physical Security Information Management'; sections 'Registered Translator Services' and 'Registered Infrastructure Services'; each row icon, name, version or em dash; expandable details; copyright line; 'Close'. | `AboutDialog.tsx:103-190,194-535` | Click 'About' | PART (\|17; chips, 'Requires:'/'Objects:' lines and copyright are CR-117) | GLASS-HP-043 |
| F8 | Infrastructure object definitions are fetched on first expand; a service with nothing shows the empty message. | `AboutDialog.tsx:210-226,526-530` | Expand a row | DOC (\|17) | GLASS-HP-043 |
| F9 | The service list and versions are read at sign-in and at each silent renewal; a stopped service stays listed until then. | `registrationService.ts:59-110`; `ServicesInstancesProvider.tsx:164-204` | Stop a service, reopen About | CAND (CR-101) | GLASS-HP-044 |
| F10 | Log out signs out and returns to the sign-in page; Back and the Glass address do not reopen an authenticated page. | `AccountMenu.tsx:169-176`; `AuthenticationProvider.tsx:321-324` | Click, Back | DOC (\|18) | GLASS-HP-045 |
| F11 | The Logs, Chat and Notifications buttons are commented out of the top bar; no 'Application Logs', 'Glass Chat' or 'Notifications' control. | `ApplicationBar.tsx:247-268` | Look at the top bar | DOC (\|9-12) | Not tested: removed functionality (reviewer rule 2026-10-05); GLASS-HP-046 checks the top bar order only |

## G. Session and sign-in

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| G1 | The access token is renewed silently about 1 minute before it expires; one request per renewal; logs 'Glass Token will expire soon. Renewing token...' and 'Glass Token was renewed!'. | `authenticationService.ts:89-92,253-316` | Wait | CAND (CR-108) | GLASS-HP-047 |
| G2 | A failed renewal is retried after 2, 8 and 20 seconds (4 attempts); a later success needs no dialog. | `authenticationService.ts:36,253-316` | Block the identity provider briefly | CAND (CR-108) | GLASS-HP-048 |
| G3 | When the identity provider reports the session gone (invalid_grant), the renewal is not retried and the dialog shows at once. | `authenticationService.ts:296-330` | Log out in another tab | CAND (CR-114) | GLASS-HP-053 |
| G4 | 'Session Timeout' dialog: title, body 'Your session has expired requiring you to sign in again.'; no close button, Escape and backdrop ignored; single 'Sign in'; raised when renewal is exhausted or the token expires; no automatic redirect. | `SessionDialog.tsx:22-33,97-137`; `sessionDialogReason.ts:164-194`; `routesWrapper.tsx:320-337`; `authenticationService.ts:94-103,305-312` | Block the identity provider | DOC (\|29) | GLASS-HP-049 |
| G5 | Focus is on 'Sign in'; Enter signs in. | `SessionDialog.tsx:65-73` | Press Enter | PART (\|29) | GLASS-HP-050 |
| G6 | Back from the identity provider re-enables 'Sign in' with no error; the dialog closes itself after sign-in. | `SessionDialog.tsx:76-91`; `sessionDialogReason.ts:174` | Back; sign in | DOC (\|29) | GLASS-HP-050 |
| G7 | If the sign-in service cannot be reached when 'Sign in' is clicked, 'Could not reach the sign-in service. Check your connection and try again.' and the button is enabled. | `SessionDialog.tsx:87-90,123-127` | Block, click | DOC (\|29, \|30) | GLASS-HP-051, 052 |
| G8 | 'Sign-in Failed' dialog for a failed callback; outranks 'Session Timeout'; not dismissable; single 'Sign in'. | `OidcLoginRedirect.tsx:30-33`; `sessionDialogReason.ts:177-192`; `SessionDialog.tsx:28-32` | Setup method needed | DOC (\|30) | GLASS-HP-052 |
| G9 | The same user in two tabs: the other tab is not signed out when one logs out. | `authenticationService.ts` (no cross-tab signal) | Two tabs | CAND (CR-106, CR-114) | GLASS-HP-053 |
| G10 | The renewal also re-reads the saved Activities, the registered services, the discovered components and the sub-system list. | `activityService.ts:33-35`; `registrationService.ts:59-110`; `subSystemService.ts:420-433` | Wait | PART (\|32) | GLASS-HP-054 |

## H. Shell

| # | Behavior | Evidence | Trigger | Class | Covered by |
|---|---|---|---|---|---|
| H1 | If the Glass server is unreachable while the identity provider is reachable, open Activities and discovered components are kept; Settings does not fall back to 'No components were discovered'. | `activityService.ts:43-62`; `registrationService.ts:59-110` | Block the Glass server | DOC (\|32) | GLASS-HP-054 (Setup method needed for patterns) |
| H2 | Start-up with the configuration service or identity provider stopped: the page stays blank and the reason is only a console error; a tab with a valid sign-in loads without the identity provider. | `authenticationService.ts:107-170`; `bootstrap.tsx:455` | Stop a service, open a tab | CAND (CR-112); existing defect | GLASS-HP-055 |
| H3 | A service that provides an Activity is stopped: the shell loads; its Activity is not offered; after the next read it is offered again. | `registrationService.ts:59-110`; `WebComponentsProvider.tsx:37-39` | Stop Alarm Manager | CAND (CR-101) | GLASS-HP-056 |
| H4 | A component that cannot be loaded shows 'Failed to load this component' with 'Retry' (reloads the page); switching Activities does not retry. | `ActivityView.tsx:280-286`; `GlassModernErrorBoundary.tsx` | Stop a service | DOC (\|31) + UX-49 | GLASS-HP-057 |
| H5 | 'No component is selected' and 'This view encountered an error and could not be displayed.' messages. | `GlassModernErrorBoundary.tsx`, `DynamicComponent` | Setup method needed | DOC (\|31) | not covered (Setup method needed; see decisions) |
| H6 | After an upgrade a normal load shows the new version. | browser cache; build output | Upgrade | UNCERTAIN | GLASS-HP-058 (Setup method needed) |
| H7 | Supported desktop browsers render the shell. | - | Chrome, Edge, Firefox, Safari | UNCERTAIN | GLASS-HP-059 (Data needed) |
| H8 | Console errors and theme regressions across the main entry points. | - | Sweep | UNCERTAIN | GLASS-HP-060 |
| H9 | Keyboard and screen-reader access of the top bar. | UX-9 | Keyboard | UNCERTAIN | GLASS-HP-061 (Deferred) |

## Coverage of the requirement rows

| Row | Covered by | Gaps |
|---|---|---|
| \|1 | 021 | - |
| \|2 | 002 | - |
| \|3 | 003 | - |
| \|4 | 002, 004, 005, 009 | - |
| \|5 | 004, 005, 006, 007, 011, 012 | 007 needs a lockable account and an untrusted certificate (flags) |
| \|6 | 002, 003, 015 | - |
| \|7 | 008, 009, 011, 012, 013 | 011, 012, 013 need firewall access, event raising and a second OnGuard server (flags) |
| \|8 | 014, 015 | - |
| \|9 to \|12 | 046 | - |
| \|13 | 040 | - |
| \|14 | 041 | - |
| \|15, \|16 | 042 | - |
| \|17 | 043, 044 | - |
| \|18 | 045 | - |
| \|19 | 016, 017, 018, 019, 020 | 018 is Provisional (DS-102); 019 is Deferred (bulk) |
| \|20 | 026 | - |
| \|21 | 026 to 032, 038 | 032 needs a user with no saved layout (flag) |
| \|22, \|23 | 027 | - |
| \|24 to \|26 | 022 | - |
| \|27 | 033 to 039 | 036 needs a way to reach Settings as a non-administrator; mobile tab bar not mounted (DS-103) |
| \|28 | 021 | - |
| \|29 | 049, 050, 051, 052 | - |
| \|30 | 051, 052 | the callback-failure method is a flag |
| \|31 | 056, 057, 058 | 'No component is selected' and 'This view encountered an error' have no method (H5) |
| \|32 | 025, 054, 055 | the URL patterns of the Glass server requests are a flag |

## Setup method needed or Data needed

| Flag | Test |
|---|---|
| A second OnGuard server with three accounts, firewall access, right to stop its service | GLASS-HP-013 |
| Firewall access on the XProtect and OnGuard servers; a way to raise an XProtect and an OnGuard event; the source objects and event types | GLASS-HP-011, 012 |
| A lockable OnGuard account; whether the XProtect certificate is untrusted | GLASS-HP-007 |
| A user with no saved Activity layout | GLASS-HP-032 |
| A way to show the Settings view to a non-administrator | GLASS-HP-036 |
| A way to end the identity provider's own session | GLASS-HP-050 |
| A confirmed way to make the sign-in callback fail | GLASS-HP-052 |
| The Glass server URL patterns to block | GLASS-HP-054 |
| An upgrade procedure and a newer build | GLASS-HP-058 |
| Firefox and Safari machines | GLASS-HP-059 |
| An infrastructure service that exposes objects, and one that exposes nothing | GLASS-HP-043 |
| Whether the three services stopped provide every Activity and Settings tab | GLASS-HP-038 |
| Whether each forced-open event raises a new alarm; the System Simulator route and event body | GLASS-HP-001, 016, 019 |
