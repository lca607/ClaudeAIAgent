# Context Viewer: candidate requirements and discrepancy rewording, in Glass Application Directory format

Every item is written as a row of the Context Viewer tab of `C:\Users\lca\Repos\glass\docs\GlassTestingDocs\Glass Application Directory.xlsx`, with the workbook's eight columns. "Add to Context Viewer|n" adds the Requirements lines to the end of existing row n; the other seven columns are that row's current values. "New row" adds a row. Nothing is added to the workbook without explicit approval of the wording below.

Decision for each item: APPROVE / REJECT / REVISE / DEFER. For a discrepancy, option (b) is a code change and needs no workbook change.

## CR-1

- **Change:** Add to Context Viewer|5
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:** Camera
- **PreCondition:** Context(s) created with all available object types
- **Action:** View Context
- **Secondary Action:** Select Cameras
- **Requirements:**
  - While a camera tile has no video, it displays a loading spinner.
  - If no video arrives within 5 seconds of the tile opening, or of its video stopping, "Video not available" displays above the spinner.
- **Code evidence:** `VideoBridgeView.tsx:412-416, 739-741, 2416-2433`; `playbackFlow.ts:228` (5000 ms)
- **Tests:** none provisional

## CR-2

- **Change:** Add to Context Viewer|5
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:** Camera
- **PreCondition:** Context(s) created with all available object types
- **Action:** View Context
- **Secondary Action:** Select Cameras
- **Requirements:**
  - A tile hidden by the object filter disconnects its stream and reconnects when the filter shows it again.
- **Code evidence:** `ContextViewSelector.tsx:650-683`; `VideoBridgeView.tsx:1925-1945`; `ObjectViewSelector.tsx:202-206`
- **Tests:** GLASS-CV-004

## CR-3

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - The object search box reads "Search object" and lists only the objects, cameras included, whose name contains the typed text, ignoring capital and small letters and leading or trailing spaces.
  - The object search combines with the selected object filter pill.
- **Code evidence:** `ContextViewSelector.tsx:128-137, 613-634`
- **Tests:** GLASS-CV-006

## CR-4

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - Clicking the selected object filter pill again returns the filter to "All".
- **Code evidence:** `ContextViewSelector.tsx:210-215`
- **Tests:** GLASS-CV-006

## CR-5

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - While camera tiles display, object rows start collapsed.
  - While no camera tile displays, each object row expands automatically the first time it displays.
- **Code evidence:** `ContextViewSelector.tsx:756`; `GlassModernObjectRow.tsx:235-238`
- **Tests:** none provisional

## CR-6 (needs a product decision)

- **Change:** New row
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** The selected Context's objects cannot be read
- **Action:** View Context
- **Secondary Action:**
- **Requirements, option A:**
  - A message displays that the Context's objects could not be loaded.
- **Requirements, option B (code today):**
  - The pane displays "Select a context" and no error message.
- **Code evidence:** `ContextViewerActivity.tsx:100-104`
- **Tests:** GLASS-CV-010 (written for option A)

## CR-7

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - Leaving Context Viewer for another activity and returning counts as a normal open: the context panel displays, even if it was hidden, and the first Context in the list is selected.
- **Code evidence:** `GlassModernSidebarPageLayout.tsx:206`; `ContextViewerActivity.tsx:14-22, 32`; `ContextSelector.tsx:120-130`
- **Tests:** GLASS-CV-005

## CR-8 (needs a product decision)

- **Change:** New row
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** The context list cannot be loaded
- **Action:** Open Context Viewer
- **Secondary Action:**
- **Requirements, option A:**
  - A message displays that the contexts could not be loaded, and the loading spinner stops.
- **Requirements, option B (code today):**
  - The loading spinner displays until the list loads; no message displays.
- **Code evidence:** `ContextSelector.tsx:139-165`; `ContextViewerActivity.tsx:126-142`
- **Tests:** GLASS-CV-010 (written for option A)

## CR-9 (needs a product decision)

- **Change:** New row
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems; one sub-system's translator is unreachable
- **Action:** View Context
- **Secondary Action:** Reload the page
- **Requirements:**
  - The unreachable sub-system's objects stay listed and are marked as unavailable.
  - After a reload, the objects keep their type names and icons.
- **Code evidence:** `useObjectStates.ts` (no unavailable state); `contextPresentation.ts:143-146`
- **Tests:** GLASS-CV-030

## CR-10 (needs a product decision)

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - When a command sent from Context View fails, a message displays that it failed.
- **Code evidence:** `DynamicCommandsView.tsx:344-365` (alert service only); HARM-8403
- **Tests:** GLASS-CV-031

## CR-11

- **Change:** Add to Context Viewer|7
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:** Credential Holder
- **PreCondition:** Context(s) created with all available object types
- **Action:** View Context
- **Secondary Action:** Select Credential Holder
- **Requirements:**
  - If a Credential Holder has no picture, or the picture cannot be loaded, a person outline displays in its place; the name and badge type still display.
- **Code evidence:** `ObjectIdentityView.tsx:172-174, 236-252`
- **Tests:** GLASS-CV-018

## CR-12 (needs a product decision)

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - If the context search cannot be completed, a message displays that the search failed.
- **Code evidence:** `ContextSelector.tsx:139-165` (no error branch)
- **Tests:** GLASS-CV-033

## CR-13 (needs a product decision)

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - When the Context being viewed is deleted, a message tells the user that it no longer exists.
- **Related wording:** CV|1 already says "A Context that no longer exists resolves to an empty pane with nothing selected; no other Context is selected in its place."
- **Code evidence:** `ContextViewerActivity.tsx:93-104`
- **Tests:** GLASS-CV-034

## DS-1, option (a)

- **Change:** Change Context Viewer|2, 3, 4, 6, 7, 8 and 9
- **Wording it replaces:** "The per-object-type lists cannot be collapsed. What can be hidden is the context panel on the left"
- **Requirements (start of the line; the rest of the line is unchanged):**
  - Each per-object-type list can be collapsed and expanded by clicking its header, and starts expanded. The context panel on the left can also be hidden
- **Code evidence:** `GlassModernObjectGroupPanel.tsx:110, 118, 131-136, 154-160, 219`
- **Tests:** GLASS-CV-014

## DS-2, option (a)

- **Change:** Add to Context Viewer|1
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:**
- **PreCondition:** Context(s) created with objects from multiple sub-systems
- **Action:** View Context
- **Secondary Action:**
- **Requirements:**
  - With no context selected, or with a context that has no objects, there is no "Show contexts" button; the hidden context panel returns when another activity is opened and Context Viewer is opened again.
- **Code evidence:** `ContextViewSelector.tsx:398-436, 468-501`
- **Tests:** GLASS-CV-005
- **Note:** option (b), adding the button to those states, matches the current CV|2-9 wording.

## DS-3, option (a)

- **Change:** Change Context Viewer|1
- **Wording it replaces:** "a filter that matches no non-camera objects, "No objects to display"."
- **Requirements (end of the line):**
  - a filter or search that matches no objects at all, "No objects to display"; when only cameras match, the object pane is removed and no message displays.
- **Code evidence:** `ContextViewSelector.tsx:158-161, 699, 727-732`
- **Tests:** GLASS-CV-006

## DS-4

No workbook wording: DS-4 concerns the filter counts, which always count the whole context. No requirement row covers it.

## DS-5, option (a)

- **Change:** Change Context Viewer|10
- **Wording it replaces:** "Export Job objects are listed with their properties."
- **Requirements:**
  - Export Job objects are listed with their properties for as long as the export job exists (up to 1 hour after it finishes, and until the translator restarts).
- **Code evidence:** `ExportJobProvider.cs:39-46`
- **Tests:** GLASS-CV-020

## DS-6, option (a)

- **Change:** Change Context Viewer|12
- **Wording it replaces:** "A Web Page view is implemented and renders the page link"
- **Requirements:**
  - A Web Page served through Glass is embedded in the view.
  - An external Web Page displays as a link.
- **Code evidence:** `WebPagesProvider.cs:34-37`; `GlassModernUriView.tsx:44-101`
- **Tests:** GLASS-CV-022

## DS-7, option (a)

- **Change:** Add to Context Viewer|5
- **UI Area:** Context Viewer
- **Area Section:** Context
- **Item:** Any Context
- **Secondary Item:** Camera
- **PreCondition:** Context(s) created with all available object types
- **Action:** View Context
- **Secondary Action:** Select Cameras
- **Requirements:**
  - In a browser window narrower than 900px, the camera grid uses 1 column whatever the width of the camera pane.
- **Code evidence:** `ContextViewSelector.tsx:68, 665`; `GlassModernCameraGrid.tsx:61`
- **Tests:** GLASS-CV-023
