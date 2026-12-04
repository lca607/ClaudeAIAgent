# Object Navigator: candidate requirements and discrepancy rewording, in Glass Application Directory format

Every item is written as a row of the Object Navigator tab of `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx`, with the workbook's columns. "Add to Object Navigator|n" adds the Requirements lines to the end of existing row n; the other columns are that row's current values. Nothing is added to the workbook without explicit approval of the wording below.

Numbering for this suite: CR-301 to CR-313, DS-301 to DS-303. Decision for each item: APPROVE / REJECT / REVISE / DEFER. CR-310, CR-311 and CR-312 and each discrepancy also need option A or B. Branch basis: `Updates_2747` @ `6f47ba2d2f`; every item also holds on `origin/main` @ `37e6a6f532` as far as read (the files that differ are listed in `behavior-inventory.md`).

## CR-301

- **Change:** Add to Object Navigator|34
- **UI Area:** Object Navigator
- **Area Section:** Services
- **Item:** Service list
- **Secondary Item:**
- **PreCondition:**
- **Action:** Review Service list
- **Secondary Action:**
- **Requirements:**
  - The Services list also holds each translator that exposes its own service-scoped object types.
  - A service row shows the service name, with the service id below it.
  - Every listed service offers the object type "Global Service Object", with exactly one object named after the service; a translator also offers the object type "Sub-System".
- **Wording it replaces:** none (adds to "Services list is populated dynamically from infrastructure services that expose object definitions.")
- **Reason:** Product behavior seen by every user of the Services tab.- **Code evidence:** `ObjectNavigatorActivity.tsx:200-271`; `SubSystemPane.tsx:254-265`; `TranslatorSdk/Glass.Core.Hosting/ServiceObject/ServiceObjectDefinitionsProvider.cs:12-30`; `ServiceObjectsProvider.cs:14-30`; `ProgramBootstrapper.cs:92`; `TranslatorSdk/Glass.Translator.ServiceImpl/SubSystemObjectDefinitionsProvider.cs:31`
- **Tests:** GLASS-ON-004, 043, 044, 045, 053 (053 Provisional)
- **Confidence:** M (read from code; the list was not seen on screen)
- **Decision:** Approved

## CR-302

- **Change:** Add to Object Navigator|2
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Object detail
- **Secondary Item:** Properties
- **PreCondition:** Any sub-system is added and an object is selected
- **Action:** Open the Properties tab
- **Secondary Action:** Hover a property row and click the copy button
- **Requirements:**
  - The Properties tab lists every property the object holds, "Id" and "Name" first and the others in alphabetical order, each named in PascalCase (for example "AlarmStateId").
  - A property that holds an object is listed as one row per field, named "<Property> › <Field>" (for example "Source › ObjectId"); a list is shown as text.
- **Wording it replaces:** none. Rows 5, 13 and 23 write "Source > ObjectID" and "Source > Object Name", and rows 5, 13 and 23 write "Attached Objects"; the screen shows "Source › ..." and "AttachedObjects".
- **Reason:** The tab's labels are product-visible and differ from the names the rows list; the tests record the exact labels.
- **Code evidence:** `ObjectPropertiesView.tsx:22-52, 76-91`
- **Tests:** GLASS-ON-011, 012, 013, 019, 022, 023, 024, 025, 026, 028, 029, 031, 032, 033
- **Confidence:** H
- **Decision:** Approved

## CR-303

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - Choosing a source selects its first object type.
  - The object type drop-down lists the types in alphabetical order of name, each with an "s" added (for example "Credential Holders").
  - The search box reads "Search <Type>s...". A badge beside it shows the number of objects of the type; it is not shown when the count is 0.
- **Wording it replaces:** none
- **Reason:** Visible on every selection; the count badge at zero is already UX-37.
- **Code evidence:** `ObjectNavigatorActivity.tsx:301-320`; `ObjectPane.tsx:161-201`
- **Tests:** GLASS-ON-005, 006 (006 Provisional)
- **Confidence:** H
- **Decision:** Approved

## CR-304

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - Choosing another object type empties the search box and clears the parent choice and the selected object.
  - Choosing another source does the same and selects the new source's first object type.
- **Wording it replaces:** none
- **Reason:** A user switching type never carries an old search or parent over; a test needs it stated.
- **Code evidence:** `ObjectNavigatorActivity.tsx:88-98, 116-143`
- **Tests:** GLASS-ON-054 (Provisional)
- **Confidence:** H
- **Decision:** Approved

## CR-305

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - While an object list loads it reads "Loading <Type>s...". A list with no objects reads "No <Type>s Found" and the detail pane is not shown.
- **Wording it replaces:** none (row 1 lists other empty states)
- **Reason:** Visible empty and loading states with exact text.
- **Code evidence:** `GlassModernObjectList.tsx:160-175, 185-189`; `ObjectDetailPane.tsx:111`; `ObjectNavigatorActivity.tsx:368`
- **Tests:** GLASS-ON-006 (Provisional), 052
- **Confidence:** H
- **Decision:** Approved

## CR-306

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - The detail pane header shows the object's name, and beside each other the name of its sub-system or service and the name of its object type.
- **Wording it replaces:** none
- **Reason:** The header is the only place that tells the user which source an object belongs to. UX-28 already says the two lines carry no label.
- **Code evidence:** `ObjectDetailPane.tsx:144-185`
- **Tests:** GLASS-ON-005, 014 (014 Provisional), 043
- **Confidence:** H
- **Decision:** Approved

## CR-307

- **Change:** Add to Object Navigator|2
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Object detail
- **Secondary Item:** Properties
- **PreCondition:** Any sub-system is added and an object is selected
- **Action:** Open the Properties tab
- **Secondary Action:** Hover a property row and click the copy button
- **Requirements:**
  - An object offers these views, in this order: "Video Bridge" (video cameras), "Video (WebRTC)" (when enabled), "Identity" (objects with an image), "Web Page" (objects with an address), "Commands" and "Properties". "Commands" and "Properties" are offered for every object.
  - The view buttons are shown only when an object has two or more views.
- **Wording it replaces:** none (rows 25 and 33 name some views)
- **Reason:** Defines which tabs a tester expects for each object type.
- **Code evidence:** `webComponentMetadataProvider.ts:33-83`; `ObjectViewSelector.tsx:33-55`; `GlassModernObjectTileHeader.tsx:296-305`
- **Tests:** GLASS-ON-014 (Provisional), 029, 033, 039
- **Confidence:** M (the order of "Identity", "Web Page" and "Commands" was read from the declaration order, not seen)
- **Decision:** Approved

## CR-308

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - With a required parent not chosen, the header reads "Select a <Parent> to view <Type>s." with a "Select <Parent>" button, and the list area reads "Select a <Parent> to load <Type>s.".
  - With an optional parent not chosen, the header reads "Showing all <Type>s. Narrow by <Parent>." with a "Filter by <Parent>" button. After a choice it reads "<Parent>: <name>" with "Clear" and "Change <Parent>".
  - The picker dialog is titled "Select <Parent>", has a search box "Search <Parent>s..." and the buttons "Select" (available only after a choice) and "Cancel". A parent that itself needs a parent opens the same picker for it.
- **Wording it replaces:** none (row 1 describes the gating without the texts)
- **Reason:** Exact texts and controls that the tests check.
- **Code evidence:** `ObjectPane.tsx:204-278`; `ParentObjectDialog.tsx:114-205`
- **Tests:** GLASS-ON-009, 010, 011, 012, 013
- **Confidence:** H
- **Decision:** Approved

## CR-309

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements:**
  - The user can drag the two dividers between the three panes. The left pane is between 120 and 500 pixels wide and the middle pane between 180 and 1200 pixels wide; they start at 300 and 700 pixels.
- **Wording it replaces:** none
- **Reason:** Visible layout control with exact limits.
- **Code evidence:** `ObjectNavigatorActivity.tsx:51-52, 62-86`
- **Tests:** GLASS-ON-055 (Provisional)
- **Confidence:** H
- **Decision:** Approved

## CR-310

- **Change:** Add to Object Navigator|1
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Sub-System list
- **Secondary Item:**
- **PreCondition:** Any Sub-System is added
- **Action:** Review Sub-System list
- **Secondary Action:**
- **Requirements, option A (report the failure):**
  - When an object list, a command list, a credential holder's photo and badges, or a context cannot be read, the pane says so and does not show the text of an empty result ("No <Type>s Found", "No commands available", "No badges assigned").
- **Requirements, option B (accept the current behavior):**
  - A read that fails is written only to the browser's own log; the pane shows an empty result.
- **Wording it replaces:** none
- **Reason:** In every case the code swallows the failure, so an operator sees an empty or stale pane. Option A matches risk R1 and defect D8; with option B the tests record the behavior and are no longer defects.
- **Code evidence:** `usePagedGlassObjects.ts:167-169, 215-218`; `DynamicCommandsView.tsx:396-410, 441-455`; `ObjectIdentityView.tsx:60-170`; `ContextView.tsx:100-118, 139`
- **Tests:** GLASS-ON-008, 017, 027, 040, 046, 048 (all Provisional)
- **Confidence:** H (code read; none seen on screen)
- **Decision:** Approved (option A)

## CR-311

- **Change:** Add to Object Navigator|16
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** System Simulator Sub-System
- **Secondary Item:** Object: Cameras
- **PreCondition:** Simulator Sub-System is added
- **Action:** Object Type = Cameras
- **Secondary Action:**
- **Requirements, option A (report the refusal):**
  - Export Video needs a Start time and an End time, the Start time earlier than the End time, and a Retention (seconds) of at least 1 when given. When a rule is broken, Glass says which one and creates no export job.
- **Requirements, option B (accept the current behavior):**
  - The sub-system refuses an Export Video with missing or invalid arguments and Glass shows no message; no export job is created.
- **Wording it replaces:** none
- **Reason:** The translator rejects the input but the button just returns to normal. An End time more than 1 hour ahead is also refused.
- **Code evidence:** `ExportVideoCommand.cs:80-104`; `ExportJobProvider.cs:165-187`
- **Tests:** GLASS-ON-030 (Provisional)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-312

- **Change:** Add to Object Navigator|13
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** System Simulator Sub-System
- **Secondary Item:** Object: Alarms
- **PreCondition:** Simulator Sub-System is added
- **Action:** Object Type = Alarms
- **Secondary Action:** Click any Alarm
- **Requirements, option A (refuse):**
  - "Change State" is not sent without an Alarm State; the play button is unavailable or a message says that an Alarm State is required.
- **Requirements, option B (accept the current behavior):**
  - "Change State" without an Alarm State is sent; the sub-system ignores it and Glass shows no message.
- **Wording it replaces:** none
- **Reason:** The argument is declared non-nullable but nothing enforces it; the same applies to OnGuard A and XProtect A. Defect D6 already records the report of success.
- **Code evidence:** `DynamicCommandsView.tsx:332-362`; `SIM/CommandsProvider.cs:41-98`; `OG/CommandsProvider.cs:28-77`
- **Tests:** GLASS-ON-021 (Provisional)
- **Confidence:** H
- **Decision:** Approved (option A)

## CR-313

- **Change:** Add to Object Navigator|2
- **UI Area:** Object Navigator
- **Area Section:** Sub-Systems
- **Item:** Object detail
- **Secondary Item:** View buttons
- **PreCondition:** Any sub-system is added and an object is selected
- **Action:** Select another object
- **Secondary Action:**
- **Requirements:**
  - The view button selected in the detail pane (for example "Properties") stays selected when another object is selected, kept by its position in the list of view buttons.
- **Wording it replaces:** none
- **Reason:** Product behavior seen on every object change; nothing documents which tab shows after a new object is selected.
- **Code evidence:** `ObjectViewSelector.tsx:61, 194-195`
- **Tests:** GLASS-ON-056 (Provisional)
- **Confidence:** H (reading only)
- **Decision:** Approved

## DS-301

- **Source A:** Object Navigator|1: "Ordering is Name-ascending as returned by the backend, with no client-side filtering or sorting applied."
- **Source B:** `ExportJobProvider.cs:228`: export jobs are returned newest first (`OrderByDescending(CreatedAt)`); the job names begin "Export <start>", so they are not name-ascending.- **Statement:** The Export Jobs list is ordered by creation time, newest first, not by name.
- **Confidence:** H (code read)
- **Quality and testing impact:** GLASS-ON-031 expects newest first; GLASS-ON-030 and 032 find the new job at the top. If the row is right, those tests would find the new job in name order.
- **Tests affected:** GLASS-ON-031, 032
- **Option (a), add to Object Navigator|1:** "Export Jobs are the exception: they are listed newest first."
- **Option (b):** code change to sort by name; no workbook change.
- **Decision owner:** product owner. **Status:** open.

## DS-302

- **Source A:** Object Navigator|3: "When a command fails, no message is shown; the button returns to its normal state."
- **Source B:** The test standard of this repository: a command that fails with nothing on screen is a defect (silent failure); risk R1 and defect D8 cover the same pattern.
- **Statement:** The row documents the silent behavior as intended.
- **Confidence:** H (code and row agree with each other)
- **Quality and testing impact:** GLASS-ON-016 and 018 are written for a visible message and are Provisional. If the silence is accepted, Objective 1 of GLASS-ON-016 and Objective 1 of GLASS-ON-018 become a recorded observation.
- **Tests affected:** GLASS-ON-016, 018
- **Option (a), change the last line of Object Navigator|3:** "When a command fails, a message tells the user that the command failed, and the button returns to its normal state."
- **Option (b), keep the row:** no workbook change; the two tests are reduced to their recovery objectives.
- **Decision owner:** product owner. **Status:** open.

## DS-303

- **Source A:** Object Navigator|23: "Alarm Notes are supported where the target state requires them." Rows 5 and 13 show the "Change State" command with its states.
- **Source B:** `OG/AlarmStatesProvider.cs:46-48`: "Acknowledged" declares notes Required; `DynamicCommandsView.tsx:332-362` and `OG/CommandsProvider.cs:66-77` send the command without checking the notes.
- **Statement:** "Supported where required" does not say whether Glass must stop a command whose required notes are empty.
- **Confidence:** M (the row is ambiguous)
- **Quality and testing impact:** GLASS-ON-021 Objective 2 expects a refusal and is Provisional.
- **Tests affected:** GLASS-ON-021
- **Option (a), add to Object Navigator|23:** "A state that requires notes is not sent without notes; Glass says that notes are required."
- **Option (b), add to Object Navigator|23:** "Notes are passed to the sub-system, which decides whether they are required; Glass does not check them."
- **Decision owner:** product owner. **Status:** open.
