# Candidate requirements and discrepancies: Settings

Branch basis: branch Updates_2747 @ 6f47ba2d2f, 0 ahead / 206 behind origin/main @ 3fbbba08d9, last fetch 2026-11-17T14:02. The Settings screen files do not differ from origin/main, so each finding holds on main too. Nothing here is added to the Glass Application Directory until you approve it. Dependent tests are Provisional. Confidence: H / M / L.

## CR-401

- Change: Add to Settings|3
- UI Area: Settings
- Area Section: Alarms
- Item: Alarm Processors
- Secondary Item: Sequence
- PreCondition: Two or more alarm processors are listed
- Action: Enable, disable or reorder a processor
- Secondary Action: Open the tab while the saved configuration cannot be read
- Requirements: Option A: When the saved processor configuration cannot be loaded, the tab says so and does not present the processors as disabled.
- Requirements: Option A: A Save made after a failed load cannot replace the saved configuration.
- Requirements: Option B: No change; a failed load shows every processor as disabled and a Save replaces the saved configuration.
- Wording it replaces: none (new lines)
- Reason: Product behavior with data-loss risk: a read failure looks like an empty configuration and the next Save overwrites the saved order. Needs a product decision.
- Code evidence: Services/Glass.AlarmManager.Service/WebComponents/src/components/settings/AlarmManagerSettingsView/AlarmManagerSettingsView.tsx:136, 205-222
- Tests: Alarm Processors: a failed load must not let Save overwrite the saved order
- Confidence: H
- **Decision:** Approved (option A)

## CR-402

- Change: Add to Settings|25
- UI Area: Settings
- Area Section: Sub-Systems
- Item: Delete Sub-System
- Secondary Item: (empty)
- PreCondition: Any Sub-System is added
- Action: Click Delete
- Secondary Action: Delete while the Contexts cannot be read, or after a context was added in another session
- Requirements: Option A: When the affected contexts cannot be read, the dialog says so instead of showing no warning.
- Requirements: Option A: The dialog lists the contexts that use the sub-system at the time it is opened, including contexts added since the Sub-Systems page was opened.
- Requirements: Option B: No change; the affected contexts are read once when the page opens and a failed read shows no warning.
- Wording it replaces: none (new lines)
- Reason: The warning is the only protection before objects are removed from contexts.
- Code evidence: Services/Glass.WebComponents.Service/WebComponents/src/components/settings/SubSystemSettingsView/SubSystemSettingsView.tsx:276-279
- Tests: Delete Sub-System: the context warning when unreadable or stale
- Confidence: H
- **Decision:** Approved (option A)

## CR-403

- Change: Add to Settings|6
- UI Area: Settings
- Area Section: Rules
- Item: Add Rule
- Secondary Item: (empty)
- PreCondition: Rules settings tab is open
- Action: Enter a rule Name longer than 400 characters
- Secondary Action: Click Save
- Requirements: Option A: The rule Name is limited to 400 characters, or a message says it is too long; no rule is saved with a longer name.
- Requirements: Option B: No change; a Name over 400 characters leaves the dialog open with no message.
- Wording it replaces: none (new line)
- Reason: A stored rule Name holds at most 400 characters; the dialog accepts more and the save fails with no message.
- Code evidence: Services/Glass.RuleEngine.Service/WebComponents/src/components/settings/RuleEngineSettings/AddOrEditRuleDialog.tsx (limit not re-read in this run)
- Tests: Add Rule: a Name of 400 characters is saved and 401 is refused with a message
- Confidence: M
- **Decision:** Approved (option A)

## CR-404

- Change: Add to Settings|27
- UI Area: Settings
- Area Section: Streaming
- Item: Add ICE Server
- Secondary Item: (empty)
- PreCondition: (empty)
- Action: Enter a Hostname or TURN Username longer than 50 characters
- Secondary Action: Click Add ICE Server or Save Changes
- Requirements: Option A: Hostname and TURN Username are limited to 50 characters, with a message when a longer value is entered.
- Requirements: Option B: No change; a value over 50 characters closes the dialog and is not saved.
- Wording it replaces: none (the requirement states only the 50-character Name limit)
- Reason: The database column holds 50 characters; Name has a message, Hostname and Username have none.
- Code evidence: Services/Glass.WebComponents.Service/WebComponents/src/components/settings/StreamingSettingsView/AddOrModifyIceServerDialog.tsx (not re-read in this run)
- Tests: Add ICE Server: Hostname and Username longer than 50 characters
- Confidence: M
- **Decision:** Approved (option A)

## CR-405

- Change: New row
- UI Area: Settings
- Area Section: Administrator access
- Item: Two administrators
- Secondary Item: (empty)
- PreCondition: Two administrator sessions are open on the same Settings data
- Action: Save, rename or delete an item that another session changed or deleted
- Secondary Action: (empty)
- Requirements: Option A: A save or delete for an item that no longer exists tells the user that it no longer exists.
- Requirements: Option A: A name already used in another session is refused with a message that the name is already in use.
- Requirements: Option A: A change to a context made in another session appears in the open Contexts list without leaving the tab.
- Requirements: Option B: No change; the later save wins and failures show no message.
- Wording it replaces: none (new row)
- Reason: Covers rules, sub-systems, contexts and ICE servers; silent failures and lost changes.
- Code evidence: AddOrEditRuleDialog.tsx; SubSystemSettingsView.tsx; ContextSettingsView.tsx; AddOrEditContextDialog.tsx (not re-read in this run)
- Tests: Edit Rule: two administrators change the same rule; Sub-System list: two administrators add, edit and delete the same sub-system; Add Context: a name taken in another browser window; Context list: changes made by another administrator
- Confidence: M
- **Decision:** Approved (option A)

## CR-406

- Change: New row
- UI Area: Settings
- Area Section: Cross-cutting
- Item: Failed load or save
- Secondary Item: (empty)
- PreCondition: A Settings service is unavailable
- Action: Open or save in a Settings tab
- Secondary Action: (empty)
- Requirements: Option A: A list that cannot be loaded says it could not be loaded; it is never shown as "No <items> configured".
- Requirements: Option A: A failed save shows a message and keeps the entered values.
- Requirements: Option B: No change; a failed load looks like an empty configuration and a failed save is silent.
- Wording it replaces: none (new row)
- Reason: Operators cannot tell an outage from an empty configuration. See UX-1 and defect D8.
- Code evidence: ContextSettingsView.tsx:311; RuleEngineSettingsView.tsx:213; StreamingSettingsView.tsx:168; Services/Glass.AlarmManager.Service/WebComponents/src/components/settings/AlarmManagerSettingsView/AlarmManagerSettingsView.tsx:136
- Tests: Rule list: an unreadable rule list is not shown as 'No rules configured'; Rule list: unreadable contexts do not flag rules as broken; Context list: a failed load is not shown as an empty configuration; Settings: the Configuration service unavailable while saving; Add Rule: a Name of 400 characters; Add ICE Server: Hostname and Username longer than 50 characters
- Confidence: H
- **Decision:** Approved (option A)

## CR-407

- Change: Add to Settings|6
- UI Area: Settings
- Area Section: Rules
- Item: Add Rule
- Secondary Item: Edit Rule
- PreCondition: A rule with a Create Alarm action exists and the Alarm Manager is unavailable
- Action: Edit the rule and click Save
- Secondary Action: (empty)
- Requirements: Option A: Saving a rule while the alarm details are unavailable keeps the stored alarm Name, Description and Severity.
- Requirements: Option B: No change; the save replaces the stored alarm details with none.
- Wording it replaces: none (the line "the alarm will be created with its defaults" is in the dialog but not in the requirement)
- Reason: A change to Enabled alone loses the alarm details. Known defect D1 (status Changed on this branch).
- Code evidence: Services/Glass.RuleEngine.Service/WebComponents/src/components/settings/RuleEngineSettings/CreateAlarmActionPicker.tsx:78-142
- Tests: Edit Rule: saving while the Alarm Manager is stopped keeps the alarm details
- Confidence: H
- **Decision:** Approved (option A)

## CR-408

- Change: Add to Settings|35
- UI Area: Settings
- Area Section: Logging
- Item: Service list
- Secondary Item: (empty)
- PreCondition: A service does not answer
- Action: Open Settings > Logging
- Secondary Action: Change a log level while the service is stopped
- Requirements: Option A: A service whose logging settings cannot be loaded shows that they could not be loaded, not "0 rules".
- Requirements: Option A: A log level or target change that fails shows a message.
- Requirements: Option B: No change.
- Wording it replaces: none (new lines)
- Reason: A service that cannot be reached looks like one with no rules, and a failed change reverts with no message.
- Code evidence: Services/Glass.WebComponents.Service/WebComponents/src/components/settings/LoggingSettingsView/LoggingSettingCard.tsx (not re-read in this run)
- Tests: Logging: a service that is down or stops answering
- Confidence: M
- **Decision:** Approved (option A)

## CR-409

- Change: Change Settings|53
- UI Area: Settings
- Area Section: Administrator access
- Item: Settings mutation APIs
- Secondary Item: (empty)
- PreCondition: Signed in as a user without the glass-admin scope
- Action: Call a Settings mutation endpoint directly
- Secondary Action: (empty)
- Requirements: Option A: The gated operations also include replacing the alarm processor configuration and adding, updating and deleting Rules.
- Requirements: Option B: No change.
- Wording it replaces: "...and replacing the alarm workflow configuration."
- Reason: The alarm processor configuration accepts a non-administrator (defect D4).
- Code evidence: not re-read in this run (Alarm Manager and Rule Engine controllers)
- Tests: Settings mutation APIs: changes are refused without administrator scope (Deferred)
- Confidence: M
- **Decision:** Approved (option A)

## CR-410

- Change: Add to Settings|53
- UI Area: Settings
- Area Section: Administrator access
- Item: Settings mutation APIs
- Secondary Item: Connection test
- PreCondition: A non-administrator token
- Action: Call the translator's connection test directly
- Secondary Action: (empty)
- Requirements: Option A: The connection test of a stored sub-system requires the glass-admin scope.
- Requirements: Option B: No change; a non-administrator can retry a suspended sub-system's login. Known defect D5.
- Wording it replaces: none (new lines)
- Reason: Without the scope a login is attempted from Glass and a suspension can be lifted.
- Code evidence: not re-read in this run (translator SubSystem controller)
- Tests: Sub-System list: a non-administrator cannot run a connection test (API) (Deferred)
- Confidence: M
- **Decision:** Approved (option A)

## CR-411

- Change: Add to Settings|3
- UI Area: Settings
- Area Section: Alarms
- Item: Alarm Processors
- Secondary Item: Sequence
- PreCondition: A processor is saved as enabled and its sub-system is then deleted
- Action: Open the Alarms settings tab
- Secondary Action: (empty)
- Requirements: The processor stays enabled and shows "Will be skipped: <sub-system> is no longer configured. Disable it, or add the sub-system back."
- Requirements: Its "Enabled" checkbox can still be cleared and saved.
- Wording it replaces: none (new lines)
- Reason: Implemented behavior beyond the documented warning chip.
- Code evidence: Services/Glass.AlarmManager.Service/WebComponents/src/components/settings/AlarmManagerSettingsView/ProcessorSequenceCard.tsx:74-75
- Tests: Alarm Processors: a processor without its sub-system is flagged
- Confidence: H
- **Decision:** Approved

## CR-412

- Change: Add to Settings|34
- UI Area: Settings
- Area Section: Streaming
- Item: Remove ICE Server
- Secondary Item: (empty)
- PreCondition: An ICE server is selected on a sub-system
- Action: Click Delete
- Secondary Action: (empty)
- Requirements: Option A: The dialog says which sub-systems use the ICE server, and removing it removes it from them.
- Requirements: Option B: Removing it removes it from the sub-systems and the dialog does not say so.
- Wording it replaces: none (new lines)
- Reason: The server is removed from the sub-system's Preferred ICE Servers, with no warning.- Code evidence: Services/Glass.WebComponents.Service/WebComponents/src/components/settings/StreamingSettingsView/StreamingSettingsView.tsx:195
- Tests: Remove ICE Server: confirmation, cancel and removal from the sub-system; Remove ICE Server: an ICE server used by live video
- Confidence: M
- **Decision:** Approved (option A)

## CR-413

- Change: Add to Settings|4
- UI Area: Settings
- Area Section: Rules
- Item: Rule list
- Secondary Item: (empty)
- PreCondition: A rule is enabled and the Alarm Manager or the Rule Engine is stopped
- Action: Raise the rule's event
- Secondary Action: Start the service
- Requirements: Option A: An event raised while the Alarm Manager or the Rule Engine is stopped creates its alarm once, after the service starts.
- Requirements: Option B: Such an event creates no alarm.
- Wording it replaces: none (new line)
- Reason: Not in the requirements and not read in code in this run.
- Code evidence: not re-read in this run (Rule Engine and Alarm Manager services)
- Tests: Rules: an alarm triggered while the Alarm Manager is stopped is kept; Rules: rules survive a Rule Engine restart and a late event is processed
- Confidence: L
- Decision required: APPROVE / REJECT / REVISE / DEFER

## CR-414

- Change: Add to Settings|8
- UI Area: Settings
- Area Section: Sub-Systems
- Item: Add Sub-System
- Secondary Item: Hostname
- PreCondition: Add Sub-System pop-up window is open
- Action: Enter a Hostname with a trailing slash, in mixed case, as a fully qualified name, as an IPv4 literal or as an IPv6 literal
- Secondary Action: (empty)
- Requirements: Option A: Each of these hostnames is accepted as typed or normalized, with the same result for every gateway, and the stored value is shown in the connection properties.
- Requirements: Option B: Rules to be decided by the product owner (for example an IPv6 literal is rejected with a message).
- Wording it replaces: none (new lines)
- Reason: No requirement says what is right.
- Code evidence: Services/Glass.WebComponents.Service/WebComponents/src/components/settings/AddEditSubSystemsDialog/SubSystemPropertiesForm.tsx (not re-read in this run)
- Tests: Add Sub-System: Hostname formats are handled the same for every gateway
- Confidence: L
- Decision required: APPROVE / REJECT / REVISE / DEFER

## DS-401

- Source A: Glass Application Directory, Settings|36, 37, 39 ("Default" and "Microsoft.AspNetCore" rules)
- Source B: LoggingSettingCard.tsx:170 shows `Rule: {rule.name}`; Tests/Glass.Configuration.Service.Tests/LogRulesControllerIntegrationTests.cs:24-25 names the rules "ServiceLogs" and "AspNetLogs"- Conflict: The requirement names the two rules "Default" and "Microsoft.AspNetCore". The card shows the rule's own name, and the rules in the code are "ServiceLogs" and "AspNetLogs". "Default" is only the fallback shown when a rule has no name.
- Confidence: M (the names on a running stack were not seen in this run)
- Impact: Logging tests use the code names and are Provisional.
- Tests: the four Logging tests that name a rule
- Resolution options: A: change the requirement to "ServiceLogs" and "AspNetLogs". B: change the rule names in the product.
- Decision owner: product owner (not known)
- Status: Open

## DS-402

- Source A: Glass Application Directory, Settings|1 ("no processor returned Unknown")
- Source B: AlarmManagerSettingsView.tsx:272-274 (the text beside the toggle says the first False Alarm resolves the alarm "regardless of what earlier processors returned")
- Conflict: The requirement says an earlier Unknown result prevents auto-resolution. The on-screen text says earlier results do not matter.
- Confidence: H
- Impact: Objective 2 of the Automated Resolution toggle test asks for a user-confusion issue when the text is shown.
- Tests: Automated Resolution: toggle, text and the section's own Save; Automated Resolution: Unknown blocks auto-resolve, Not applicable does not
- Resolution options: A: change the on-screen text to match the requirement. B: change the requirement.
- Decision owner: product owner (not known)
- Status: Open
