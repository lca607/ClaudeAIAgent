# Behavior inventory: Settings

Branch basis: branch Updates_2747 @ 6f47ba2d2f, 0 ahead / 206 behind origin/main @ 3fbbba08d9, last fetch 2026-11-17T14:02. Run folder: output/2026-12-01_Updates_2747. Requirements: Glass Application Directory, Settings rows 1 to 53 (baseline/requirements.md).

Main comparison (read-only): the Settings screen files do not differ from origin/main (`git diff --name-status HEAD origin/main` over `Services/Glass.WebComponents.Service/WebComponents/src/components/settings`, `Services/Glass.RuleEngine.Service/WebComponents/src/components/settings`, `Services/Glass.AlarmManager.Service/WebComponents/src/components/settings` and `Applications/glass-react/src/components/SettingsView` lists nothing). Every UI finding below therefore holds on main as well. Service and translator files that differ on main were not read: `Translators/OnGuard/.../SubSystemProvider.cs`, `Translators/OnGuard/.../EventTypesProvider.cs`, `Translators/SystemSimulator/.../EventTypesProvider.cs`, `Services/Glass.AlarmManager.Service/Providers/AlarmsProvider.cs` and the Alarm Manager `WebComponents` Alarm activity. They may change the connection fields, event types and alarm behavior that the tests rely on.

Classification: D documented, P partially documented, C candidate (undocumented), X discrepancy, I implementation detail, U uncertain. Trigger: the way a tester causes the behavior. "Setup method needed" and "Data needed" mark open flags.

## Alarms

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|1 | Automated Resolution section above Alarm Processors, one toggle, own Save, saved independently | D | AlarmManagerSettingsView.tsx:259-334 | Settings > Alarms | Alarms tab sections; Automated Resolution toggle |
| Settings\|1 | Explanation text says False Alarm resolves "regardless of what earlier processors returned"; requirement says Unknown blocks | X (DS-402) | AlarmManagerSettingsView.tsx:272-274 | read the text | Automated Resolution toggle (objective 2) |
| Settings\|1 | Unknown blocks auto-resolve, Not applicable does not | D | Alarm Manager service (not read) | System Simulator Live tab: drag the credential holder onto 'In' of the door | Unknown blocks auto-resolve |
| Settings\|1, 53 | Non-administrator cannot reach the section; Settings shows "Settings are unavailable for this account." | D | glass-react SettingsView.tsx:46 | sign in as operator | Non-administrator cannot reach (Deferred) |
| Settings\|2 | Processors listed from translators; saved first, never-saved appended and disabled; search; drag handle | D | AlarmManagerSettingsView.tsx:343; ProcessorSequenceCard.tsx:137 | Settings > Alarms | Alarms tab sections; enable and reorder |
| Settings\|2 | Five System Simulator processors hidden when SimulatorProcessors:Enabled is false; saved entry hidden, not deleted | D | translator config (not read) | env file edit and service recreate | simulator processors hidden |
| Settings\|2 | "No alarm processors enabled" banner; "No processors match your search" | D | AlarmManagerSettingsView.tsx:310-343 | disable all and Save; search zzz | nothing enabled |
| Settings\|2 | "No alarm processors available" empty state | D | AlarmManagerSettingsView.tsx:343 | needs no translator with processors | not covered (Setup method needed) |
| Settings\|3 | Chip "Requires a configured <sub-system>..." with disabled checkbox when no sub-system instance | D | ProcessorSequenceCard.tsx:75 | delete Simulator A | processor without its sub-system |
| Settings\|3 | "Will be skipped: <sub-system> is no longer configured..." for a saved enabled processor whose sub-system was deleted | C (CR-411) | ProcessorSequenceCard.tsx:74 | enable, Save, delete Simulator A | processor without its sub-system |
| Settings\|3 | Failed configuration read shown as all disabled; next Save overwrites the saved sequence | C (CR-401) | AlarmManagerSettingsView.tsx:136, 205-222 | stop postgresql | failed load must not overwrite |
| Settings\|1, 3 | Failed Save in either section is silent | X (UX-1, D8) | AlarmManagerSettingsView.tsx:191-222 | stop alarm-manager | failed Save is reported |

## Rules

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|4 | Tab "Rules", count with "rule/rules", search, Enabled/Disabled chip, menu Edit and Delete, empty state | D | RuleEngineSettingsView.tsx:154-213 | Settings > Rules | Rule list count; empty state |
| Settings\|4 | Context chip tooltip "Triggers on objects in the "<name>" context" | D | RuleEngineSettingsView.tsx | hover | Rule list count; context is required |
| Settings\|4, 5 | "No context" chip and "No context — this rule can never fire" | D | RuleEngineSettingsView.tsx:154; RuleDetails.tsx:344 | a rule with an empty stored context | rule with no context (Setup method needed) |
| Settings\|4, 5 | "Context missing" chip and text after the context is deleted | D | RuleEngineSettingsView.tsx:172; RuleDetails.tsx:349 | delete the context | rule whose context was deleted |
| Settings\|5 | Unreadable contexts: raw context id shown, no "Context missing" chip | D | contextDisplayInfo.ts | stop configuration | unreadable contexts |
| Settings\|5 | Expanded rule: Event type, Context, Action with arguments | D | RuleDetails.tsx | expand | expanded rule |
| Settings\|4 | Rule fires for a context member, not a non-member, not another event type; alarm name, description, severity, Active | P | Rule Engine service (not read) | Live tab: drag credential holder onto 'In' of a door | enabled rule creates an alarm only for members |
| Settings\|4 | Disabled rule does not fire; two rules on one event each create an alarm | P | Rule Engine service | Live tab | Enabled setting decides |
| Settings\|4 | Empty context fires nothing; context member changes picked up live; context rename updates the chip | P | RuleEngineSettingsView.tsx:154-172 | edit context | context members decide |
| Settings\|4 | Event held while Alarm Manager or Rule Engine is stopped, processed on start | C | Alarm Manager and Rule Engine services | stop service, raise event | two tests |
| Settings\|4 | XProtect event triggers a rule; event without an event type triggers nothing | P | EventTypePicker.tsx | Setup method needed (XProtect events; no-event-type event) | two tests |
| Settings\|6 | Add Rule fields, defaults, Save gating, Saving label, reset on reopen | D | AddOrEditRuleDialog.tsx | Add Rule | dialog fields and Save gating |
| Settings\|6 | Name of 400 characters saves, 401 refused silently | C (CR-403) | AddOrEditRuleDialog.tsx | type 401 characters | Name of 400 characters |
| Settings\|6 | Failed save or delete keeps the dialog open with no message | X (UX-1, D8) | RuleEngineSettingsView.tsx:270 | stop rule-engine | failed save or delete reported |
| Settings\|4 | Unreadable rule list shown as "No rules configured" | X (CR-406) | RuleEngineSettingsView.tsx:213 | stop rule-engine, switch tab | unreadable rule list |
| Settings\|6 | Event type picker: Select Event Type, event types only, commit on OK, tooltip, name not id, selector unavailable text | D | EventTypePicker.tsx; CommandActionPicker.tsx:218; ContextPicker.tsx:113 | stop webcomponents | event type picker |
| Settings\|6 | Context required, helper text, Select Context, spinner, list loads with translator stopped | D | ContextPicker.tsx:105-113 | stop translator-xprotect | context is required |
| Settings\|6 | Create Alarm arguments Name, Description, Severity (default Medium); trigger arguments hidden; unavailable text | D | CreateAlarmActionPicker.tsx:78-142 | stop alarm-manager | Create Alarm arguments |
| Settings\|6 | Saving with the Alarm Manager stopped replaces stored alarm details | C (CR-407, D1) | CreateAlarmActionPicker.tsx:78-125 | stop alarm-manager, save | Edit Rule keeps alarm details |
| Settings\|7 | Delete Rule dialog, cancel, removal, persisted, removed from engine | D | RuleEngineSettingsView.tsx:270 | menu Delete | Delete Rule |
| Settings\|6, 7 | Two administrators: last save wins; saving or deleting a deleted rule is silent | C (CR-405) | AddOrEditRuleDialog.tsx | two windows | two administrators change the same rule |
| Settings\|6 | Stored non-Create-Alarm action keeps general pickers | D | CommandActionPicker.tsx | needs a rule created outside the UI | Deferred |
| Settings\|4 | Large number of rules | U | RuleEngineSettingsView.tsx | bulk data | Deferred |

## Sub-Systems

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|8, 9 | Add Sub-System dialog, hyphenated labels, Name 3-200 unique, button stays enabled, all messages on submit | D | AddEditSubSystemsDialog.tsx:310-346; settingsValidation.ts | Add Sub-System | dialog, Name rules, Gateway list |
| Settings\|10, 18 | Gateway list built from registered translators; placeholder; only translators | D | AddEditSubSystemsDialog.tsx:310 | open the list | dialog, Name rules, Gateway list |
| Settings\|8 | "The translator for this sub-system type is not responding..." | D | SubSystemPropertiesForm.tsx:347 | stop translator-onguard | translator that does not answer |
| Settings\|11 to 16 | Per-gateway fields, defaults, port messages, add with Save Anyway | D | SubSystemPropertiesForm.tsx | choose gateway | three fields tests |
| Settings\|12, 14, 16 | Adding a reachable sub-system lists it connected | D | AddEditSubSystemsDialog.tsx | Data needed: a second reachable server for each gateway | reachable server is added |
| Settings\|11, 15 | Port boundary 0-65535; "This field is required."; non-numeric | D | settingsValidation.ts | type values | Port boundaries |
| Settings\|13 | Simulator Port message "Enter a value of at least 0." | D | SubSystemPropertiesForm.tsx | Port -1 | Simulator fields |
| Settings\|15, 17 | Preferred ICE Servers in separate Streaming Settings group; "No ICE servers configured" | D | IceServersSelect.tsx:81 | choose XProtect | XProtect fields; Streaming empty states |
| Settings\|19 | Testing Connection dialog: success, failure, Save Anyway, Cancel, 30 s timeout | D | TestConnectionStatusDialog.tsx:251 | Add or Edit with a password | Testing Connection tests |
| Settings\|21 | Suspension: Invalid Credentials, Account Locked, tooltip text, no resume control; network, certificate failures never suspend | D | SubSystemCard.tsx; useConnectionTest.ts | wrong password | status tests, failure matrices |
| Settings\|21 | Lifted by a test that does not reject, a settings change, periodic retry or restart; saving the same settings keeps it | D | useConnectionTest.ts | network block (Setup method needed); env interval | status tests |
| Settings\|20 | Chip click refreshes; search and empty states | D | SubSystemSettingsView.tsx:241 | click | chip tests; search and empty states |
| Settings\|22 | Expand: Supported Object Types and Connection Properties, no Capabilities, several open | D | SubSystemDetails.tsx | arrow | expand |
| Settings\|23 | Edit: Save Changes gated, no Gateway list, password placeholder, re-entry on connection change | D | SubSystemPropertiesForm.tsx:416 | Edit | two Edit tests |
| Settings\|24 | Preferred ICE servers removable, saved as a set, listed by name | D | IceServersSelect.tsx | Edit XProtect | Preferred ICE servers |
| Settings\|25, 26 | Delete: Checking affected contexts, "Used in n contexts", Delete Anyway, objects removed | D | SubSystemSettingsView.tsx:276-279 | menu Delete | Delete Sub-System |
| Settings\|25 | Affected contexts read once at page load; failed read shows no warning | C (CR-402) | SubSystemSettingsView.tsx:276 | stop configuration; second window | context warning |
| Settings\|8, 25 | Same name in another session; delete in another session | C (CR-405) | SubSystemSettingsView.tsx | two windows | two administrators |
| Settings\|8, 27 | Configuration service unavailable while saving | X (CR-406, UX-1) | SubSystemSettingsView.tsx; StreamingSettingsView.tsx:168 | stop configuration | Configuration unavailable |
| Settings\|8 | Password masked and not returned | D | SubSystemPropertiesForm.tsx | developer tools | password masked |
| Settings\|11, 13, 15 | SSL validation defaults per gateway | D | SubSystemPropertiesForm.tsx | choose gateway | SSL validation defaults |
| Settings\|8 | Hostname formats (trailing slash, case, FQDN, IPv4, IPv6) | U (CR-414) | SubSystemPropertiesForm.tsx | type values | Hostname formats |
| Settings\|53 | Non-administrator connection test accepted (D5) | X | translator SubSystem controller (not read) | API | Deferred |

## Streaming

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|27 | New ICE Server dialog fields, defaults, groups, placeholders, Name 1-50 unique, Port 1-65535 | D | AddOrModifyIceServerDialog.tsx | Add ICE Server | Add ICE Server dialog |
| Settings\|28 to 31 | STUN and TURN required fields, Transport UDP/TCP, add | D | AddOrModifyIceServerDialog.tsx | choose Type | STUN and TURN |
| Settings\|27 | Hostname and Username over 50 characters fail silently | C (CR-404) | AddOrModifyIceServerDialog.tsx | type 51 characters | longer than 50 |
| Settings\|27 | Search and empty states | D | StreamingSettingsView.tsx:168 | search; delete all | Streaming search and empty |
| Settings\|32 | Card: Testing, Reachable, Auth Failed, Unreachable; properties; candidates | D | IceServerCard.tsx; useTestIceServer.tsx | expand | ICE Server card |
| Settings\|33 | Edit: Save Changes never disabled | D | AddOrModifyIceServerDialog.tsx | Edit | Edit ICE Server |
| Settings\|34 | Remove dialog; server removed from sub-system | P (CR-412) | StreamingSettingsView.tsx:195 | menu Delete | Remove ICE Server (two) |

## Logging

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|35 | Ten services listed, subtitle, Loading, search | D | LoggingSettingsView.tsx:52; LoggingSettingCard.tsx:278 | Settings > Logging | Logging services |
| Settings\|36 to 40 | Two rules per service with level and targets; defaults; None clears others; automatic save | D | LoggingSettingCard.tsx:170, 229-240 | expand | Logging tests |
| Settings\|36 | Rule names: requirement says Default and Microsoft.AspNetCore; code and the integration tests use ServiceLogs and AspNetLogs | X (DS-401) | LoggingSettingCard.tsx:170; Tests/Glass.Configuration.Service.Tests/LogRulesControllerIntegrationTests.cs:24-25 | read the card | Logging tests |
| Settings\|37 | Level change takes effect without restart | D | useLoggingClient.tsx | docker compose logs | takes effect |
| Settings\|35 | Down service shown as 0 rules; failed save reverts silently | C (CR-408) | LoggingSettingCard.tsx | stop rule-engine | service down |

## Contexts

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|41 | Add Context dialog fields, placeholders, sections | D | AddOrEditContextDialog.tsx | Add Context | dialog fields |
| Settings\|41 | Name 3-200 unique, errors on submit, deferred errors | D | settingsValidation.ts | type names | Name is required |
| Settings\|41 | Failed add, edit or delete: dialog behavior and messages | X (UX-1, D8) | ContextSettingsView.tsx | stop configuration | failed add, edit or delete |
| Settings\|41 | Name taken in another window | C (CR-405) | AddOrEditContextDialog.tsx | two windows | name taken |
| Settings\|42 | Icon picker, default mdi-group | D | AddOrEditContextDialog.tsx | Icon list | dialog fields |
| Settings\|43, 44 | Sub-system and Object Type pickers; XProtect types; Building and Level list nothing | D | AddOrEditContextDialog.tsx | pickers | pickers |
| Settings\|45 | Page of 50, server search, selection survives | D | AddOrEditContextDialog.tsx | Data needed: more than 50 objects | paging and search |
| Settings\|46 | Selected pane grouping, counts, trash, search | D | ContextObjectsTree.tsx | select objects | selected objects |
| Settings\|47, 48, 49 | Count, cards, expand one at a time, "No objects in this context.", menu | D | ContextCard.tsx:204; ContextSettingsView.tsx | list | list display |
| Settings\|50 | Edit Context | D | AddOrEditContextDialog.tsx | Edit | Edit |
| Settings\|51 | Delete Context dialog; empty state | D | ContextSettingsView.tsx:311 | Delete | Delete |
| Settings\|47 | Failed load shown as empty | X (CR-406) | ContextSettingsView.tsx:311 | stop configuration | failed load |
| Settings\|50, 51 | Edit or delete of an open context in Context Viewer | U | ContextSettingsView.tsx | Context Viewer | open in Context Viewer |
| Settings\|47, 50 | Other administrator's changes: deleted context save; list not refreshed | C (CR-405) | ContextSettingsView.tsx | two windows | another administrator |
| Settings\|52 | Search on Name and Description only | D | ContextSettingsView.tsx | search | Context search |

## Other

| Req | Behavior | Class | Code evidence | Trigger | New tests |
|---|---|---|---|---|---|
| Settings\|4, 27 | Tabs sorted alphabetically; a missing service hides its tab | U | SettingsView.tsx | stop rule-engine | tabs |
| Settings\|17, 38 | Settings kept after a stack restart | U | not read | docker compose restart | survive a restart |
| Settings\|53 | Role revoked mid-session | D | SettingsView.tsx:46 | Data needed: Keycloak administrator | role removed |
| Settings\|53 | Mutations refused without glass-admin; reads allowed; alarm processor and rule mutations not in the list | P (CR-409) | Configuration, Alarm Manager, Rule Engine services | API (Deferred) | two Deferred tests |
| - | Dialog keyboard operation and focus | U | dialogs | keyboard | keyboard (Deferred) |

## Behavior not covered

- "No alarm processors available" (Settings|2) and "No services registered" (Settings|35): need an environment with no processors or no services.
- Object Type list hidden when a sub-system has no types (Settings|41): no such sub-system is known.
- Sub-system `Hostname` stored value shown in connection properties: covered with a recorded outcome only.
- Alarms raised from XProtect events while a sub-system is suspended: Setup method needed.
