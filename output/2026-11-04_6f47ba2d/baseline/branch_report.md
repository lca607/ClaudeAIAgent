# Branch report: checked-out Glass branch vs main

- Generated: 2026-11-04T14:12:19
- Checked out: `Updates_2747` at `6f47ba2d2f`
- Compared with: `origin/main` at `37e6a6f532` (merge base `6f47ba2d2f`)
- Commits: **0 ahead**, **96 behind**
- Last fetch: 2026-10-26T12:20
- Local `main` vs `origin/main`: 0 ahead, 294 behind

## Warnings
- ⚠️ Checked out 'Updates_2747', not main.
- ⚠️ 'Updates_2747' is 96 commit(s) behind origin/main: behaviour on main may differ from what is analysed.
- ⚠️ Last fetch: 2026-10-26T12:20. origin/main may be out of date; the user should fetch before relying on this report.
- ⚠️ 14 uncommitted change(s) in the Glass working tree (14 under docs/GlassTestingDocs).
- ⚠️ The requirements workbook has uncommitted local changes: the baseline is the working copy, not a committed version.
- ⚠️ 71 earlier derivation claim(s) cite files that differ between 'Updates_2747' and origin/main.

## Differences by area

| Area | Changed on main since branching | Changed on this branch since branching |
|---|---|---|
| `Applications/glass-react/src` | 3 | 0 |
| `Services` | 48 | 0 |
| `Translators` | 7 | 0 |
| `Libraries` | 0 | 0 |
| `SharedComponents` | 12 | 0 |
| `docs/GlassTestingDocs` | 4 | 0 |

### `Applications/glass-react/src`: changed on main only (3)
- `M	Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `A	Applications/glass-react/src/components/ApplicationBar/__tests__/accountDisplay.test.ts`
- `A	Applications/glass-react/src/components/ApplicationBar/accountDisplay.ts`

### `Services`: changed on main only (48)
- `M	Services/Glass.AlarmManager.Service/Providers/AlarmsProvider.cs`
- `M	Services/Glass.AlarmManager.Service/WebComponents/AlarmFeatureDocumentation.md`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmAIStatusComponents.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraCell.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraFeedSizing.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraFocusButton.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraSidePane.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraSynopsis.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraTileGestures.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraVideo.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmContextMap.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmLayoutTokens.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmMap.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmModel.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmPlaybackWindow.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/ReparentableSlot.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmActivity.sizing.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmCameraFeedSizing.test.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmCameraSidePane.focus.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmCameraSidePane.loop.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmCameraSynopsis.preview.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmDetailView.history.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmDetailView.noteOwnership.test.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmDetailView.notesLimit.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/AlarmPlaybackWindow.test.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/ReparentableSlot.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/useAlarmCameraSideViews.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/useAlarmExportWindow.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/useAlarmHistory.test.tsx`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/__tests__/useAlarmNotes.test.tsx`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmCameraSideViews.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmExportWindow.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmHistory.ts`
- `M	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmNotes.ts`
- `A	Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useLiveResync.ts`
- `M	Services/Glass.AlarmManager.Service/appsettings.json`
- `M	Services/Glass.MediaAttachmentStorage.Service/WebComponents/README.md`
- `M	Services/Glass.MediaAttachmentStorage.Service/WebComponents/src/components/widgets/MediaAttachmentView/MediaAttachmentView.tsx`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectsCarouselView/ObjectsCarouselView.tsx`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/AGENTS.md`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/README.md`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/VideoBridgeView.tsx`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/playbackFlow.test.ts`
- `M	Services/Glass.WebComponents.Service/WebComponents/src/components/widgets/VideoBridgeView/playbackFlow.ts`

### `Translators`: changed on main only (7)
- `M	Translators/OnGuard/Glass.Translator.OnGuard.Service/Providers/EventTypesProvider.cs`
- `M	Translators/SystemSimulator/Glass.Translator.SystemSimulator.Service/Providers/EventTypesProvider.cs`
- `M	Translators/XProtect/Glass.Translator.XProtect.Service/ConversionExtensions.cs`
- `M	Translators/XProtect/Glass.Translator.XProtect.Service/Dockerfile`
- `M	Translators/XProtect/Glass.Translator.XProtect.Service/Providers/EventTypesProvider.cs`
- `M	Translators/XProtect/Glass.Translator.XProtect.Service/Providers/VideoExporter.cs`
- `A	Translators/XProtect/Glass.Translator.XProtect.Service/entrypoint.sh`

### `SharedComponents`: changed on main only (12)
- `A	SharedComponents/Glass.AlarmManager.ServiceImpl/Contracts/AlarmWriteResults.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Contracts/IAlarmStore.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Contracts/IAlarmsProvider.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Controllers/AlarmProcessingController.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Controllers/AlarmsController.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Orchestration/AlarmExportOptions.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Orchestration/AlarmVerificationOrchestrator.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Providers/PostgreSqlAlarmStore.cs`
- `M	SharedComponents/Glass.AlarmManager.ServiceImpl/Sql/Migrations/R__routines.sql`
- `A	SharedComponents/Glass.AlarmManager.ServiceImpl/Sql/Migrations/V0004__add_alarm_history_and_note_author_id.sql`
- `M	SharedComponents/Glass.Client/Glass.Client.cs`
- `M	SharedComponents/Glass.OpenApiGeneration/Glass.OpenApiGeneration.json`

### `docs/GlassTestingDocs`: changed on main only (4)
- `A	docs/GlassTestingDocs/BackupRestoreGlassConfig.md`
- `A	docs/GlassTestingDocs/ConfigureGlassConnectionFromLaptop.ps1`
- `A	docs/GlassTestingDocs/LinuxInstallProcess.md`
- `A	docs/GlassTestingDocs/LocalDockerInstallProcess.md`

## Earlier derivation claims citing files that differ (_req_derivation_2026-09-02.json)
- `Home page|13|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Home page|14|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Home page|15|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Home page|16|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Home page|17|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Home page|18|1`: `Applications/glass-react/src/components/ApplicationBar/AccountMenu.tsx`
- `Alarm Manager|1|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|2|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|2|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|2|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|2|3`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|2|4`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmAIStatusComponents.tsx`
- `Alarm Manager|2|5`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmAIStatusComponents.tsx`
- `Alarm Manager|2|6`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|2|6`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmModel.ts`
- `Alarm Manager|3|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|3|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmModel.ts`
- `Alarm Manager|4|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|4|3`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|4|4`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|5|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|6|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|6|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|6|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmActivity.tsx`
- `Alarm Manager|7|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `Alarm Manager|7|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `Alarm Manager|7|2`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraSynopsis.tsx`
- `Alarm Manager|7|3`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `Alarm Manager|7|3`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmModel.ts`
- `Alarm Manager|7|4`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|7|4`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmCameraSynopsis.tsx`
- `Alarm Manager|8|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|8|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `Alarm Manager|8|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmModel.ts`
- `Alarm Manager|9|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/useAlarmData.ts`
- `Alarm Manager|11|1`: `Services/Glass.AlarmManager.Service/WebComponents/src/components/activities/Alarm/AlarmDetailView.tsx`
- `Context Viewer|1|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|1|9`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|2|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|2|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|2|6`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|3|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|3|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|3|5`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|4|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|4|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|4|5`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|5|8`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|6|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|6|5`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|7|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|7|5`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|7|6`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|8|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|8|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|8|6`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|8|7`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|9|3`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|9|4`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`
- `Context Viewer|9|5`: `Services/Glass.WebComponents.Service/WebComponents/src/components/shared/ObjectViewSelector/ObjectViewSelector.tsx`

## Uncommitted changes under docs/GlassTestingDocs
- `M "docs/GlassTestingDocs/Glass Application Directory.xlsx"`
- ` M "docs/GlassTestingDocs/Glass Test Prompt.txt"`
- ` M docs/GlassTestingDocs/TestPlan/GlassUXSuggestions.xlsx`
- ` M docs/GlassTestingDocs/TestPlan/Glass_Test_Plan.xlsx`
- ` M docs/GlassTestingDocs/TestPlan/_excluded_test_cases.json`
- ` M docs/GlassTestingDocs/TestPlan/_req_snapshot_latest.json`
- ` M docs/GlassTestingDocs/TestPlan/_requirements_suggestions_log.json`
- ` M docs/GlassTestingDocs/TestPlan/csv/TestSuite_Alarm_Manager.csv`
- ` M docs/GlassTestingDocs/TestPlan/csv/TestSuite_Context_Viewer.csv`
- ` D docs/GlassTestingDocs/TestPlan/csv/TestSuite_Glass_Chat.csv`
- ` M docs/GlassTestingDocs/TestPlan/csv/TestSuite_Home_page.csv`
- ` M docs/GlassTestingDocs/TestPlan/csv/TestSuite_Object_Navigator.csv`
- ` M docs/GlassTestingDocs/TestPlan/csv/TestSuite_Settings.csv`
- `?? docs/GlassTestingDocs/TestPlan/csv_updates_20261012-140621/`

Status codes: A added, M modified, D deleted, R renamed.
