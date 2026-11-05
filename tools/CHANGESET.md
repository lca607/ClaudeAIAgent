# Change-set format (`changes.json`)

The agent writes rewritten and new tests as a change set. It never edits the Test Plan
workbook or the CSVs directly. The tools read the change set:

```
check_tests.py  ->  test_ids.py assign  ->  build_test_plan.py --apply  ->  export_zephyr_csv.py
```

Schema id: `glass-testplan-changes/1`. Rules for the content: `templates/test-writing-standard.md`.

```json
{
  "schema": "glass-testplan-changes/1",
  "area": "Context Viewer",
  "run_id": "2026-11-04_6f47ba2d",
  "branch_basis": "branch Updates_2747 @ 6f47ba2d, 0 ahead / 96 behind origin/main",

  "setup_profiles": [
    {"id": "SP-01",
     "setup": "Sign in at https://app.localhost/ui as <user> / <password> (administrator). One System Simulator sub-system 'Simulator A' is connected.",
     "notes": "Replaces LS-03, LS-07"}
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
      "precondition": "SP-01",
      "steps": [
        {"action": "In Context Viewer, look at the context list.", "data": "",
         "expected": "Check 1: the first context in the list is selected."}
      ],
      "cleanup": [],
      "requirement_ids": ["Context Viewer|1"],
      "code_exercised": ["Services/Glass.WebComponents.Service/WebComponents/src/...:ContextList"],
      "risk_ids": ["R3"],
      "replaces": ["L-CV-001", "L-CV-004"],
      "new": false,
      "status": "Pending approval",
      "browser_check": "yes",
      "notes": ""
    }
  ],

  "retire": [
    {"ref": "L-CV-009", "reason": "Duplicate of L-CV-002", "replaced_by": []}
  ]
}
```

| Field | Meaning |
|---|---|
| `id` | `null` until `test_ids.py assign` fills it (`GLS-<area>-<nnn>`). Keep the id when updating an existing GLS test. |
| `title` | `<Item>: <what the test checks>`, without the ID. The tools add `[<id>] ` to make the Name. |
| `objective` | List of checks. Every check needs at least one expected result starting `Check <n>:`. |
| `steps` / `cleanup` | Each has `action`, `data` and `expected`. Cleanup steps are added after the steps. |
| `replaces` | Legacy Refs (`L-CV-001`) or GLS ids of tests this one replaces. Those become *Retired*. |
| `new` | `true` for a test that adds coverage, not a rewrite. |
| `status` | `Pending approval` (default), `Provisional` (depends on an unapproved candidate requirement), `Ready for export` (only after the user approves), or `Deferred` (approved, but held back from export: every rewrite of a Deferred test and every Glass Chat test; the tools refuse `Ready for export` for these). |
| `browser_check` | `yes`, `partial`, `no`, or `manual` (steps that change data, not walked). |
| `retire` | Tests dropped without a replacement, each with a reason. |
