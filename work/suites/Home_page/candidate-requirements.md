# Home page: candidate requirements and discrepancy rewording, in Glass Application Directory format

Every item is written as a row of the Home page tab of `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx`, with the workbook's eight columns (UI Area, Area Section, Item, Secondary Item, PreCondition, Action, Secondary Action, Requirements). "Add to Home page|n" adds the Requirements lines to the end of existing row n; the other seven columns are that row's current values. "New row" adds a row. Nothing is added to the workbook without explicit approval of the wording below.

Decision for each item: APPROVE / REJECT / REVISE / DEFER. For a discrepancy, option (b) is a code change and needs no workbook change. Test ids are the order in `changes.json` (GLASS-HP-001 first). Run id 2026-12-01_Updates_2747, branch `Updates_2747` @ `6f47ba2d2f`. Numbers CR-101 to CR-117 and DS-101 to DS-104 belong to this suite.

## CR-101

- **Change:** Add to Home page|17
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Username icon
- **Secondary Item:** About
- **PreCondition:** Additional menu is open
- **Action:** Click icon
- **Secondary Action:**
- **Requirements:**
  - The list of registered services and their versions is read again when the user signs in and at each silent token renewal (about every 4 minutes), not when the dialog opens. A service that has stopped stays listed until the next read, and a service that has started is not listed until then.
  - The same read decides which Activities the Add Activities dialog offers and which Settings tabs exist.
- **Code evidence:** `registrationService.ts:59-110`; `ServicesInstancesProvider.tsx:164-204`; `AuthenticationProvider.tsx` (status change after renewal); `authenticationService.ts:291`
- **Tests:** GLASS-HP-044, GLASS-HP-056
- **Confidence:** M (the renewal path was read, not run)
- **Decision:** Approved

## CR-102

- **Change:** Add to Home page|7
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Sub-System Status icon
- **Secondary Item:** Status updates
- **PreCondition:** One or more sub-systems are added
- **Action:** Leave the application open and watch the sub-system status
- **Secondary Action:**
- **Requirements:**
  - After the connection to the event service is lost and opens again, the browser reads every sub-system's status again, because changes pushed while it was disconnected are not replayed.
  - A sub-system whose status cannot be read at that moment reads "Connection Failed".
- **Code evidence:** `subSystemService.ts:256-285,412-414`
- **Tests:** GLASS-HP-010 (see DS-104 for the branch difference)
- **Confidence:** H
- **Decision:** Approved

## CR-103

- **Change:** Add to Home page|7
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Sub-System Status icon
- **Secondary Item:** Status updates
- **PreCondition:** One or more sub-systems are added
- **Action:** Leave the application open and watch the sub-system status
- **Secondary Action:**
- **Requirements:**
  - A translator that is stopped cannot push its sub-systems' status. Its sub-systems read "Connection Failed" once the browser next reads the registered services, at the next silent token renewal (up to about 4 minutes), and are not counted as connected.
  - After a reload while the translator is stopped, the row has no gateway name and shows a generic server icon.
- **Code evidence:** `ServicesInstancesProvider.tsx:231-250`; `subSystemService.ts:256-285`; `SubSystemStatus.tsx:153-155`
- **Tests:** GLASS-HP-004 and GLASS-HP-009 (timing recorded, not asserted); not provisional
- **Confidence:** M
- **Decision:** Approved

## CR-104

- **Change:** Add to Home page|26
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Activity icons
- **Secondary Item:**
- **PreCondition:** All Activities added
- **Action:** Click each Activity icon
- **Secondary Action:**
- **Requirements:**
  - The selected Activity is kept in the browser: after a reload, the Activity that was selected is selected again.
- **Code evidence:** `ActivitiesProvider.tsx:239,254-258`
- **Tests:** GLASS-HP-023
- **Confidence:** H
- **Decision:** Approved

## CR-105

- **Change:** Add to Home page|25
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Activity icons
- **Secondary Item:**
- **PreCondition:** All Activities added
- **Action:** Hover over icon
- **Secondary Action:** Click 'x' on any Activity icon
- **Requirements:**
  - When the selected Activity is removed, the Activity above it is selected; when it was the first, the Activity below it is selected.
- **Code evidence:** `ActivitiesProvider.tsx:355-359`
- **Tests:** GLASS-HP-023
- **Confidence:** H
- **Decision:** Approved

## CR-106 (needs a product decision)

- **Change:** New row
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Activity icons
- **Secondary Item:** Two browser tabs
- **PreCondition:** The same user is signed in to Glass in two browser tabs
- **Action:** Add an Activity in one tab
- **Secondary Action:** Save the open Activities from the other tab
- **Requirements, option A:**
  - An Activity added in one tab is kept when the other tab saves its list of open Activities.
- **Requirements, option B (code today):**
  - Open Activities are not shared between tabs. Each tab saves its whole list, so the list saved last replaces the other; an Activity added in the other tab is lost without a message.
- **Code evidence:** `activityService.ts:108-177`
- **Tests:** GLASS-HP-053 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-107 (needs a product decision)

- **Change:** New row
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Activity icons
- **Secondary Item:**
- **PreCondition:** A change to the open Activities cannot be saved
- **Action:** Add, remove or reorder an Activity
- **Secondary Action:**
- **Requirements, option A:**
  - A message tells the user that the change was not saved.
- **Requirements, option B (code today):**
  - The change shows in the left bar and no message is shown; after a reload the saved list is back.
- **Code evidence:** `activityService.ts:147-177`; `alertService.ts` (no listener); existing UX suggestion UX-1
- **Tests:** GLASS-HP-025 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-108

- **Change:** New row
- **UI Area:** Home page
- **Area Section:** Session
- **Item:** Token renewal
- **Secondary Item:**
- **PreCondition:** User is signed in
- **Action:** Leave the application open
- **Secondary Action:**
- **Requirements:**
  - Glass renews the access token silently about 1 minute before it expires (the realm's access token lasts 300 seconds), with one request to the identity provider per renewal.
  - A failed renewal is retried after 2, 8 and 20 seconds (4 attempts in all). If an attempt succeeds, no dialog appears. If all fail, the "Session Timeout" dialog appears.
- **Code evidence:** `authenticationService.ts:36,89-92,253-316`
- **Tests:** GLASS-HP-047, GLASS-HP-048
- **Confidence:** H
- **Decision:** Approved

## CR-109

- **Change:** Add to Home page|24
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Activity icons
- **Secondary Item:**
- **PreCondition:** All Activities added
- **Action:** Hover over icon
- **Secondary Action:**
- **Requirements:**
  - The open Activities and their order are saved for each user. After a reload, or after the user signs out and in again, the same Activities are open in the same order.
- **Code evidence:** `activityService.ts:43-91,108-177`
- **Tests:** GLASS-HP-024
- **Confidence:** H
- **Decision:** Approved

## CR-110

- **Change:** Add to Home page|21
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Add Activities '+' icon
- **Secondary Item:**
- **PreCondition:**
- **Action:** Hover over icon, click icon
- **Secondary Action:**
- **Requirements:**
  - The search box has the keyboard focus when the dialog opens, also when the dialog opens before the Activities have loaded.
- **Code evidence:** `AddActivityDialog.tsx:287-298`
- **Tests:** GLASS-HP-030
- **Confidence:** H
- **Decision:** Approved

## CR-111

- **Change:** Add to Home page|14
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Username icon
- **Secondary Item:** Theme
- **PreCondition:** Additional menu is open
- **Action:** Click icon
- **Secondary Action:**
- **Requirements:**
  - The theme the user chose is still applied after a reload.
- **Code evidence:** `routesWrapper.tsx:306`; `AccountMenu.tsx:121-143` (the stored value is written by the theme package, not read here)
- **Tests:** GLASS-HP-041
- **Confidence:** M
- **Decision:** Approved

## CR-112 (needs a product decision)

- **Change:** New row
- **UI Area:** Home page
- **Area Section:** Shell
- **Item:** Start-up
- **Secondary Item:**
- **PreCondition:** The configuration service or the identity provider cannot be reached when Glass loads
- **Action:** Open Glass in a new tab
- **Secondary Action:**
- **Requirements, option A:**
  - The page tells the user that Glass cannot reach the configuration service or the sign-in service, and offers a way to try again.
- **Requirements, option B (code today):**
  - The page stays blank. The reason is shown only as an error in the browser console.
- **Code evidence:** `authenticationService.ts:107-170` (cause text 156-164); `bootstrap.tsx:455`; existing defect on the Defects tab
- **Tests:** GLASS-HP-055 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-113 (needs a product decision)

- **Change:** Add to Home page|19
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Active Alarms count
- **Secondary Item:**
- **PreCondition:**
- **Action:** Look at the top bar
- **Secondary Action:**
- **Requirements, option A:**
  - If a later read of the alarm counts fails after a count was shown, the top bar tells the user that the figure may be out of date.
- **Requirements, option B (code today):**
  - If a later read fails, the top bar keeps the last figure with no indication.
- **Code evidence:** `ActiveAlarmCount.tsx:260-268`
- **Tests:** GLASS-HP-018 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-114

- **Change:** Add to Home page|29
- **UI Area:** Home page
- **Area Section:** Session
- **Item:** Session dialog
- **Secondary Item:** Session Timeout
- **PreCondition:** User is signed in and the access token expires without being renewed
- **Action:** Perform any action
- **Secondary Action:**
- **Requirements:**
  - When the identity provider reports that the user's session no longer exists (for example after the user signed out in another tab), Glass does not retry the renewal. The "Session Timeout" dialog appears at once, at the next renewal.
- **Code evidence:** `authenticationService.ts:296-330`
- **Tests:** GLASS-HP-053
- **Confidence:** H
- **Decision:** Approved

## CR-115

- **Change:** Add to Home page|21
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Add Activities '+' icon
- **Secondary Item:**
- **PreCondition:**
- **Action:** Hover over icon, click icon
- **Secondary Action:**
- **Requirements:**
  - Pressing Escape or clicking outside the pop-up closes it without adding any Activity, like Cancel and the close (X) button.
- **Code evidence:** `AddActivityDialog.tsx:255-259`; `GlassModernDialog.tsx`
- **Tests:** GLASS-HP-028
- **Confidence:** M (the base dialog's Escape and backdrop handling was not read in full)
- **Decision:** Approved

## CR-116

- **Change:** Add to Home page|27
- **UI Area:** Home page
- **Area Section:** Left navigation
- **Item:** Settings icon
- **Secondary Item:**
- **PreCondition:**
- **Action:** Hover over icon, click icon
- **Secondary Action:**
- **Requirements:**
  - The navigation drawer lists the open Activities, then the rows "Add Activities" and "Settings". Choosing an Activity shows it and closes the drawer; the "Close" button closes it.
  - While more than one Activity is open, each Activity row has a "Remove <name>" button; it removes the Activity and leaves the drawer open.
  - "Add Activities" closes the drawer and opens the Add Activities pop-up.
- **Code evidence:** `MobileNavDrawer.tsx:28-91`; `GlassModernMobileNavDrawer.tsx:89-200,342-470`
- **Tests:** GLASS-HP-039
- **Confidence:** H
- **Decision:** Approved

## CR-117

- **Change:** Add to Home page|17
- **UI Area:** Home page
- **Area Section:** Top navigation
- **Item:** Username icon
- **Secondary Item:** About
- **PreCondition:** Additional menu is open
- **Action:** Click icon
- **Secondary Action:**
- **Requirements:**
  - Each object definition shown in a service row carries a "Service" or "Sub-System" label, and lists its capabilities, commands and states.
  - Each Registered Web Component shows its name, chips for its contracts (Activity, Object, Context, Settings), its plugin version when published, and "Requires:" and "Objects:" lines when it has required capabilities or supported object definitions.
  - The dialog ends with a copyright line and a "Close" button.
- **Code evidence:** `AboutDialog.tsx:178-188,325-422,431-519,545-553`
- **Tests:** GLASS-HP-043 (Objectives 3, 5 and 6)
- **Confidence:** H
- **Decision:** Approved

---

## DS-101 (branch discrepancy)

- **Source A:** `Updates_2747` @ `6f47ba2d2f`, `AccountMenu.tsx:34-38`: with no resolvable user name the menu shows the name 'Operator' and the initials 'OP'.
- **Source B:** `origin/main` @ `37e6a6f532`, `accountDisplay.ts`: the menu shows 'Unknown user' and '?'. The subtitle line 'Operator' is unchanged.
- **Statement:** Home page|13 says the header shows the user's initials and display name and the subtitle 'Operator'; it does not say what shows without a name.
- **Confidence:** H (both versions read)
- **Quality and testing impact:** None today: a signed-in user always has a name, so no step reaches it. If the branch is merged with main, nothing in a test changes.
- **Tests affected:** GLASS-HP-040 (note only)
- **Options:** (a) no workbook change. (b) Add to Home page|13: "When no user name is known, the header shows 'Unknown user' and the initials '?'." after main is the baseline.
- **Decision owner:** product owner. **Status:** open.

## DS-102

- **Source A:** Home page|19: "Until the first successful read the element renders nothing at all. If the counts request fails, the failure is written only to the browser console and the element stays absent - no count, no zero and no error are shown to the operator."
- **Source B:** The test standard of this repository: a load that fails with nothing on screen is a defect (silent failure); the agent never writes a silent failure as a pass condition.
- **Statement:** The row documents the silent behavior as intended; the standard treats it as a defect, and existing risk R1 and defect D8 cover the same pattern.
- **Confidence:** H (code and row agree with each other)
- **Quality and testing impact:** GLASS-HP-018 is written for a visible message and is Provisional. If the silence is accepted, Objective 1 and 2 of that test are dropped and the old checks "nothing is shown" become a recorded observation.
- **Tests affected:** GLASS-HP-018
- **Option (a), change Home page|19 (last sentence of the row):** "If the counts request fails, the top bar shows that the count could not be read, and the failure is also written to the browser console."
- **Option (b), keep the row:** no workbook change; GLASS-HP-018 is reduced to its recovery objective.
- **Decision owner:** product owner. **Status:** open.

## DS-103

- **Source A:** Home page|27: "The same restriction applies to the mobile navigation drawer and the mobile tab bar."- **Source B:** `App.tsx:391-423` mounts the sidebar, the application bar, the activity view and the navigation drawer; `MobileTabBar` is defined in `MobileTabBar.tsx` and imported nowhere, on this branch and on `origin/main`.
- **Statement:** A narrow window has no tab bar; its navigation is the drawer opened from the top bar.
- **Confidence:** H
- **Quality and testing impact:** The tab-bar half cannot be run. GLASS-HP-035 tests the drawer only.
- **Tests affected:** GLASS-HP-035
- **Option (a), change Home page|27 (the sentence above):** "The same restriction applies to the mobile navigation drawer, which a narrow window opens from the top bar."
- **Option (b):** code change to mount the tab bar; no workbook change.
- **Decision owner:** product owner. **Status:** open.

## DS-104 (branch discrepancy)

- **Source A:** `Updates_2747` submodule `2a1c4a9e`, `eventService.ts`: after the automatic reconnect gives up, nothing announces a reconnect when the connection is started again at a token renewal, so sub-system statuses are not read again.
- **Source B:** `origin/main` submodule `a438e619`, `eventService.ts`: a `hasConnectedSinceSignIn` flag makes the restart announce `onReconnected`, which makes the browser read every sub-system's status again.
- **Statement:** After the automatic reconnect gives up, `Updates_2747` does not read the sub-system statuses again when the connection is started again at a token renewal; `origin/main` does.
- **Confidence:** H (diff read)
- **Quality and testing impact:** GLASS-HP-010 holds on both branches while the connection reopens by itself; the "no new connection before the next renewal" branch ends differently on main.
- **Tests affected:** GLASS-HP-010
- **Options:** none for the workbook; decide which branch is the baseline.
- **Decision owner:** development lead. **Status:** open.
