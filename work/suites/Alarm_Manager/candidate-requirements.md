# Alarm Manager: candidate requirements and discrepancy rewording, in Glass Application Directory format

Every item is written as a row of the Alarm Manager tab of `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx`, with the workbook's eight columns. "Add to Alarm Manager|n" adds the Requirements lines to the end of existing row n; the other seven columns are that row's current values. "Change Alarm Manager|n" replaces the quoted wording. "New row" adds a row. Nothing is added to the workbook without explicit approval of the wording below.

Decision for each item: APPROVE / REJECT / REVISE / DEFER. For a discrepancy, option (b) is a code change and needs no workbook change. Test numbers are the order in `changes.json` (GLASS-AM-001 first). Run id 2026-12-01_Updates_2747, branch `Updates_2747` @ `6f47ba2d2f`. Numbers CR-201 to CR-214 and DS-201 to DS-206 belong to this suite. Evidence paths start under `Services/Glass.AlarmManager.Service/WebComponents/src/components/` (`A` = `activities/Alarm/`, `S` = `settings/AlarmManagerSettingsView/`) unless a full path is given.

## CR-201

- **Change:** Add to Alarm Manager|9
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm detail
- **Secondary Item:** Tabs
- **PreCondition:** An alarm is selected
- **Action:** Open each detail tab
- **Secondary Action:**
- **Requirements:**
  - Beside each camera's player, a pane with "Synopsis" and "Loop" buttons shows either the synopsis media or a looping recording of the alarm window with no controls.
  - The pane opens on "Loop" and changes to "Synopsis" when processor media arrives for that camera. A view the operator chose is kept while the panel stays open and is not kept after a reload.
  - "Synopsis" with no media reads "NO SYNOPSIS" and the camera's name.
  - In the right-hand layout, and in the bottom layout of a window narrower than 1200 px, the pane stacks beneath the player.
- **Code evidence:** `A/AlarmCameraSidePane.tsx:75, 156-176`; `A/AlarmDetailView.tsx:204-206, 235, 305-321`
- **Tests:** GLASS-AM-030, 032, 033, 034, 035, 065
- **Confidence:** H
- **Decision:** Approved

## CR-202

- **Change:** Add to Alarm Manager|16
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Notes
- **Secondary Item:**
- **PreCondition:** An alarm is selected
- **Action:** Add a comment, then reload
- **Secondary Action:**
- **Requirements:**
  - A note holds up to 2000 characters, counted without leading and trailing spaces. A counter ("n / 2000") shows under the box and turns red above 2000. "Note is too long. The maximum length is 2000 characters." shows under the box when a longer note is added or an edit is saved, and the text is kept.
  - A user can edit only their own notes. While a note is being edited the note box reads "Finish editing the note above to add a new one…" and cannot be used.
  - A note shows its author and time, and "edited <time>" after an edit. Notes added or edited in another session show without a reload.
  - If another session saved a newer edit first, "This note was changed by someone else. The latest version is now shown — edit again if needed." shows and the newer text is kept.
  - "Unable to save the note. Please try again." shows when a note cannot be saved, and "Unable to load notes." when the notes cannot be loaded.
- **Code evidence:** `A/alarmNoteLimits.ts:12-29`; `A/AlarmDetailView.tsx:744-852, 1264, 1419, 1252-1255`; `A/useAlarmNotes.ts:55-62, 123-130, 178-195`
- **Tests:** GLASS-AM-053, 054, 055, 056, 057
- **Confidence:** H
- **Decision:** Approved

## CR-203

- **Change:** Add to Alarm Manager|8
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Advanced filters
- **Secondary Item:**
- **PreCondition:** Alarms are present
- **Action:** Open the advanced filter panel
- **Secondary Action:**
- **Requirements:**
  - The Filters button is also highlighted while the advanced filter panel is open.
  - "Clear All" also clears the severity and state quick filters.
  - The SEVERITY and SOURCE lists hold only the severities and sources present in the alarms read; SOURCE is dimmed when there are none.
  - A time preset chip reads "Last 15 min", "Last 1 h", "Last 4 h", "Last 8 h", "Last 24 h" or "Last 7 days"; a Custom range chip reads "From: <date> To: <date>".
- **Code evidence:** `A/AlarmActivity.tsx:663-667, 738`; `A/AlarmAdvancedFilterPanel.tsx:250, 288-296, 383-399`; `A/AlarmFilterLogic.ts:56-63`
- **Tests:** GLASS-AM-022, 023
- **Confidence:** H
- **Decision:** Approved

## CR-204 (needs a product decision)

- **Change:** New row
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm list
- **Secondary Item:**
- **PreCondition:** The alarms cannot be loaded
- **Action:** Open the Alarm activity
- **Secondary Action:** Select Map View
- **Requirements, option A:**
  - A message displays that the alarms could not be loaded, in List View and in Map View.
- **Requirements, option B (code today):**
  - List View reads "No alarms" and "No alarms match your current filters." and shows no message. Only the map receives "Unable to load the complete alarm list. Please reopen the map to retry."
- **Code evidence:** `A/useAlarmData.ts:348-358`; `A/AlarmActivity.tsx:1029-1054`
- **Tests:** GLASS-AM-008 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-205

- **Change:** Add to Alarm Manager|19
- **UI Area:** Alarm Manager
- **Area Section:** Settings
- **Item:** Alarms
- **Secondary Item:**
- **PreCondition:**
- **Action:** Open Alarm Manager settings
- **Secondary Action:**
- **Requirements:**
  - An "Automated Resolution" section above the "Alarm Processors" section holds the switch "Automatically resolve alarms confirmed as false by verification". Each section has its own "Save" button, enabled only after a change.
  - Enabled processors show "Step n" in run order. "Search processors…" filters the list; with no match the list reads "No processors match your search".
  - With no processor enabled and saved, a banner reads "No alarm processors enabled".
  - A processor with no matching sub-system reads "Requires a configured <sub-system>. Add one in Sub-Systems settings to enable this." and cannot be enabled. An enabled processor whose sub-system was removed reads "Will be skipped: <sub-system> is no longer configured. Disable it, or add the sub-system back." and can still be disabled.
  - A user without administrator rights sees the switches dimmed and the message "Reordering and saving are disabled because you do not have the necessary permissions."
- **Code evidence:** `S/AlarmManagerSettingsView.tsx:191-224, 231-239, 244-291, 310-346`; `S/ProcessorSequenceCard.tsx:71-75, 137, 160-171`
- **Tests:** GLASS-AM-066, 067, 068
- **Confidence:** H
- **Decision:** Approved

## CR-206 (needs a product decision)

- **Change:** Add to Alarm Manager|8
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Advanced filters
- **Secondary Item:**
- **PreCondition:** Alarms are present
- **Action:** Open the advanced filter panel
- **Secondary Action:** Enter a Custom range that starts after it ends
- **Requirements, option A:**
  - A Custom range whose FROM is later than its TO is rejected with a message, or the two values are corrected.
- **Requirements, option B (code today):**
  - The range is applied as typed: the list reads "No alarms" and FROM and TO keep the typed values.
- **Code evidence:** `A/AlarmFilterLogic.ts:196-206`
- **Tests:** GLASS-AM-024 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-207 (needs a product decision)

- **Change:** Add to Alarm Manager|11
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm detail - Context
- **Secondary Item:**
- **PreCondition:** Select an alarm that belongs to a Context
- **Action:** Look at the identity row
- **Secondary Action:** Click the context
- **Requirements, option A:**
  - When the alarm's context cannot be read, the detail says the context could not be loaded and offers a retry. When the context has been deleted, the detail says so. Neither reads as an alarm with no context.
- **Requirements, option B (code today):**
  - An unreadable or deleted context reads like an alarm with no context: no context button, "No context available for this alarm." and "No related objects for this context.".
- **Code evidence:** `A/useAlarmContext.ts:33-37, 96-100`; `A/AlarmDetailView.tsx:1156-1162`
- **Tests:** GLASS-AM-042 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-208 (needs a product decision)

- **Change:** Add to Alarm Manager|14
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Status transition
- **Secondary Item:**
- **PreCondition:** An active alarm exists
- **Action:** Change the alarm status
- **Secondary Action:**
- **Requirements, option A:**
  - When the service rejects a status change, the row returns to its previous status and a message says the change failed.
- **Requirements, option B (code today):**
  - The row returns to its previous status and nothing on screen says so.
- **Code evidence:** `A/useAlarmData.ts:463-485`
- **Tests:** GLASS-AM-050 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-209 (needs a product decision)

- **Change:** Add to Alarm Manager|3
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm list
- **Secondary Item:**
- **PreCondition:** A sub-system producing alarms is connected
- **Action:** Review the alarm list
- **Secondary Action:**
- **Requirements, option A:**
  - Every stored alarm can be reached in List View, and the filter counts and time filters include every stored alarm.
- **Requirements, option B (code today):**
  - List View reads only the newest 1000 alarms in one request. Older alarms, the filter counts and the time filters see only those 1000. Searching reads from the server and can find older alarms.
- **Code evidence:** `A/useAlarmData.ts:280-300` (page size 1000, no page index in List View)
- **Tests:** GLASS-AM-010 (Deferred, written for option A)
- **Confidence:** H (main's `AlarmsProvider.cs` differs; not compared)
- **Decision:** Approved (option A)

## CR-210 (needs a product decision)

- **Change:** Add to Alarm Manager|3
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm list
- **Secondary Item:**
- **PreCondition:** A sub-system producing alarms is connected
- **Action:** Review the alarm list
- **Secondary Action:**
- **Requirements, option A:**
  - When live updates stop, the screen says so. When they return, the alarm list is read again so alarms raised during the outage are listed.
- **Requirements, option B (code today):**
  - Nothing says live updates stopped, and the list is read again only when the activity opens or the search or verification filter changes.
- **Code evidence:** `A/useAlarmData.ts:270-345, 442-452`
- **Tests:** GLASS-AM-011 (written for option A)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-211

- **Change:** Add to Alarm Manager|13
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm detail - Focus this camera
- **Secondary Item:**
- **PreCondition:** An alarm whose context has cameras is selected
- **Action:** Click "Focus this camera" on a camera tile
- **Secondary Action:** Click "Exit focus mode"
- **Requirements:**
  - "Focus this camera" is a keyboard stop that shows a focus ring. Enter focuses the camera and puts keyboard focus on "Exit focus mode"; exiting returns keyboard focus to the button that opened the focus view.
  - A focused camera shows one pane at a time: the player, or the "Synopsis"/"Loop" pane on the view it had in the row.
  - A focused camera is still focused after a reload.
- **Code evidence:** `A/AlarmCameraFocusButton.tsx:24-34`; `A/AlarmDetailView.tsx:209-221, 339-344`; `A/AlarmActivity.tsx:222-224, 432`
- **Tests:** GLASS-AM-065
- **Confidence:** H
- **Decision:** Approved

## CR-212

- **Change:** Add to Alarm Manager|9
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm detail
- **Secondary Item:** Tabs
- **PreCondition:** An alarm is selected
- **Action:** Open each detail tab
- **Secondary Action:**
- **Requirements:**
  - While a camera's playback has no recording in the alarm window, the tile reads "No recorded video" on a black background and shows no video from outside the window.
  - While no video arrives, the tile shows a spinner and, after 5 seconds, "Video not available".
- **Code evidence:** `Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/VideoBridgeView.tsx:85-100, 2395-2433`
- **Tests:** GLASS-AM-031, 033
- **Confidence:** H
- **Decision:** Approved

## CR-213

- **Change:** Add to Alarm Manager|17
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** UI preferences
- **Secondary Item:**
- **PreCondition:** Alarm activity is added
- **Action:** Adjust filters/layout/columns/sort, then reload
- **Secondary Action:**
- **Requirements:**
  - The search text, the "Verifying" toggle, whether the Advanced Filters panel is open, the open detail tab, the sizes of the detail panel and whether its details are collapsed, and the focused camera are kept per user as well.
  - If the saved preferences cannot be read, the activity opens on its defaults and the saved preferences are not changed.
- **Code evidence:** `A/AlarmActivity.tsx:451-484`; `A/AlarmActivityStateService.ts:184-210`
- **Tests:** GLASS-AM-025, 060, 061
- **Confidence:** H
- **Decision:** Approved

## CR-214

- **Change:** Add to Alarm Manager|3
- **UI Area:** Alarm Manager
- **Area Section:** Alarm activity
- **Item:** Alarm list
- **Secondary Item:**
- **PreCondition:** A sub-system producing alarms is connected
- **Action:** Review the alarm list
- **Secondary Action:**
- **Requirements:**
  - An alarm created by a rule whose Create Alarm Name is empty is titled "Alarm". One with no severity chosen has the severity Medium.
- **Code evidence:** `Services/Glass.AlarmManager.Service/Providers/CommandsProvider.cs:98-100, 120`
- **Tests:** GLASS-AM-006
- **Confidence:** H
- **Decision:** Approved

## DS-201, option (a)

- **Change:** Change Alarm Manager|16
- **Wording it replaces:** "Operator comments can be added but are currently in-memory only (not persisted across reload); a Comments persistence API is pending.<br>The section is headed "Notes". The comment box reads "Add a comment…  (Ctrl+Enter to submit)"; Ctrl+Enter or the "Add Comment" button adds the comment, and "Add Comment" is disabled while the box is empty or contains only spaces.<br>An operator's own comments show an "Edit comment" button on hover." Row 14 also names "Add Comment" as the style the action buttons share.
- **Requirements:**
  - Notes are saved and kept after a reload.
  - The section is headed "Notes". The note box reads "Add a note…  (Ctrl+Enter to submit)"; Ctrl+Enter or the "Add Note" button adds the note, and "Add Note" is disabled while the box is empty or contains only spaces.
  - A user's own notes show an "Edit note" button on hover and on keyboard focus.
  - Row 14: "The action buttons use the purple accent style shared with "Add Note" and ..."
- **Code evidence:** `A/useAlarmNotes.ts:1-12, 130-180`; `A/AlarmDetailView.tsx:1235-1450`
- **Tests:** GLASS-AM-052, 054
- **Note:** option (b), changing the code to keep notes in memory only, is not proposed: R5 and UX-5 are already marked Fixed.

## DS-202, option (a)

- **Change:** Change Alarm Manager|9
- **Wording it replaces:** "For the selected alarm, each Video Bridge camera tile plays the recording in a loop from 15 seconds before to 15 seconds after the alarm's trigger time, starting by itself; switching the tile to LIVE shows live video, and switching back to PLAYBACK restarts the loop."
- **Requirements (replacement line):**
  - For the selected alarm, each Video Bridge camera player opens on LIVE; switching it to PLAYBACK plays the recording in a loop from 15 seconds before to 15 seconds after the alarm's trigger time, starting by itself; switching back to LIVE shows live video, and switching to PLAYBACK again restarts the loop.
- **Code evidence:** `A/AlarmDetailView.tsx:289-304` (`startLive`); `Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/VideoBridgeView.tsx:107-113, 1964`
- **Tests:** GLASS-AM-029

## DS-203, option (a)

- **Change:** Change Alarm Manager|13
- **Wording it replaces:** "A focused camera is shown alone, with its synopsis media beside it when there is one."
- **Requirements (replacement line):**
  - A focused camera shows one pane at a time: its player, or its "Synopsis"/"Loop" pane.
- **Code evidence:** `A/AlarmDetailView.tsx:351-385`
- **Tests:** GLASS-AM-034, 064, 065

## DS-204, option (a)

- **Change:** Change Alarm Manager|9
- **Wording it replaces:** "The Details tab shows ID, Date / Time and Severity, plus Sub-System and Source when the alarm has them."
- **Requirements (replacement line):**
  - The Details tab shows ID, Date / Time and Severity, plus Source when the alarm has one.
- **Code evidence:** `A/useAlarmData.ts:97-106` (the live mapping sets the sub-system name to empty); `A/AlarmDetailView.tsx:1216`
- **Tests:** GLASS-AM-005, 027
- **Note:** option (b), reading the sub-system name from the alarm's source object, is a code change.

## DS-205 (branch discrepancy)

No workbook wording: a conflict between the two branches, not between a branch and the workbook. Alarm Manager|9 says the Map tab shows "Not implemented yet" / "This tab is not available in the current release."

- **This branch (`Updates_2747` @ `6f47ba2d2f`):** the Map tab reads "Not implemented yet" and "This tab is not available in the current release." (`A/AlarmDetailView.tsx:1455-1462`).
- **origin/main @ `37e6a6f532`:** the Map tab renders the Alarm Map component, or "The Alarm Map component is not available." (`AlarmContextMap.tsx`, `AlarmDetailView.tsx:1552`, read with `git show`).
- **Tests:** GLASS-AM-025 (written for this branch).
- **Decision required:** which branch is the baseline? Do not change the workbook until decided.

## DS-206 (branch discrepancy)

No workbook wording: Alarm Manager|14 says History shows "Manually resolved by <user>" / "Dismissed by <user>".

- **This branch:** History is derived from the alarm's current resolution only (`A/AlarmModel.ts:533-580`); the 'Note added' and 'Note edited' kinds exist but are not produced.
- **origin/main:** `AlarmDetailView.tsx:1006-1007` reads a History feed (`useAlarmHistory`, with a new migration `V0004__add_alarm_history_and_note_author_id.sql` in the changed-file list), so re-opening an alarm may keep earlier entries and note events may appear.
- **Tests:** GLASS-AM-049 (written for this branch; its last step records whether earlier entries stay).
- **Decision required:** which branch is the baseline? The main version was not read beyond these lines.
