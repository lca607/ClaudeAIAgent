# Change-set format (`changes.json`)

The agent writes rewritten and new tests as a change set. It never edits the Test Plan workbook or the CSVs directly. The tools read the change set:

```
check_tests.py  ->  test_ids.py assign  ->  build_test_plan.py --apply  ->  export_zephyr_csv.py  ->  findings.py apply
```

After a review, `revise_changeset.py` applies a revision file (replaced fields or single-step updates per test) to the change set; then run the chain again.

Schema id: `glass-testplan-changes/1`. Rules for the content: `templates/test-writing-standard.md`.

```json
{
  "schema": "glass-testplan-changes/1",
  "area": "Context Viewer",
  "run_id": "YYYY-MM-DD_<Glass short sha>",
  "branch_basis": "branch <branch> @ <sha>, <n> ahead / <n> behind origin/main",

  "setup_profiles": [
    {"id": "Setup-01",
     "setup": "Sign in at https://app.localhost/ui as <user> / <password> (administrator). One System Simulator sub-system 'Simulator A' is connected.",
     "notes": ""}
  ],

  "tests": [
    {
      "id": null,
      "suite": "Context Viewer",
      "title": "Context list: select a context and see its objects",
      "objective": ["The first context is selected on opening.",
                    "Selecting another context shows its objects."],
      "test_type": "Positive",
      "priority": "High",
      "precondition": "Setup-01",
      "steps": [
        {"action": "In Context Viewer, look at the context list.", "data": "",
         "expected": "Objective 1: The first context in the list is selected."}
      ],
      "cleanup": [],
      "requirement_ids": ["Context Viewer|1"],
      "code_exercised": ["Services/Glass.WebComponents.Service/WebComponents/src/...:ContextList"],
      "risk_ids": ["R3"],
      "replaces": ["GLASS-CV-005", "GLASS-CV-007"],
      "new": false,
      "status": "Pending approval",
      "notes": ""
    }
  ],

  "retire": [
    {"ref": "GLASS-CV-009", "reason": "Duplicate of GLASS-CV-002"}
  ]
}
```

| Field | Meaning |
|---|---|
| `id` | `null` until `test_ids.py assign` fills it (`GLASS-<area>-<nnn>`). Assign writes the id back into this file, so re-runs and revisions keep it. Never change or clear an id. |
| `title` | `<Item>: <what the test checks>`, without the ID. The tools add `[<id>] ` to make the Name. |
| `objective` | List of objectives. Every objective needs at least one expected result starting `Objective <n>:`, each on its own line. The label is shown in the workbook and in Zephyr. |
| `steps` / `cleanup` | Each has `action`, `data` and `expected`. Step 1 does not refer to the setup test: the setup profile in `precondition` says it has been run, and `precondition` ends with "From the setup test: <data>." when the test uses specific items from it. The test's own setup steps come first; their expected result starts `Setup step:`. Cleanup steps are added after the steps. |
| `replaces` | GLASS ids of tests this one replaces. Apply removes those rows from the Test Plan; the Master List keeps their rows. Not a workbook column. |
| `new` | `true` for a test that adds coverage, not a rewrite. |
| `status` | `Pending approval` (default), `Provisional` (depends on an undecided candidate requirement or discrepancy), `Ready for export` (only after the user approves), `Deferred` (approved, but held back from export: every rewrite of a Deferred test, every Glass Chat test, and tests that need API access; the tools refuse `Ready for export` for these), or `Exported` (after the user confirms the Zephyr import). |
| `retire` | GLASS ids of tests dropped without a replacement, each with a reason. Apply removes those rows from the Test Plan; the Master List keeps them. Also remove the test from `tests`, or the next apply adds it back. |
