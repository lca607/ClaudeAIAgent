## Branch Awareness

The Glass checkout may not be on main. Always know which branch you are analysing
and how it differs from main, and tell me.

At the start of every task that reads the Glass code or docs:

1. Run `python tools/branch_report.py`, or use `branch_report.md` from this run's
   baseline if `tools/extract_workbook.py` already ran.
2. If the report has any warning, tell me **before** analysing. Include:
   - the branch and commit checked out, and how many commits it is ahead of and behind main
   - when the repository was last fetched
   - the number of files that differ from main in the areas relevant to the task
   - the earlier requirement claims whose evidence files differ
   - uncommitted changes, especially to the requirements workbook
3. Ask me how to proceed:
   - **Continue on the checked-out branch.** Label every finding with this branch.
   - **Stop**, so I can fetch or switch branch myself.
   - **Check main as well, read-only.** Read main's version of a file with
     `git -C <glass> show origin/main:<path>`, and search main with
     `git -C <glass> grep <pattern> origin/main -- <path>`.
     Never switch, check out, fetch or pull. Those change the repository.

While analysing:

- If a finding's evidence file differs between the branch and main, check main's
  version and say whether the finding also holds on main.
- Record branch differences that affect a requirement, test or UX finding as a
  **Branch Discrepancy** in `discrepancies.md`, with both versions as evidence. Do not
  decide which branch is correct.
- State the branch basis in every artifact: branch, commit, main commit compared, and
  last fetch time.
- If main and the checked-out branch disagree with the requirements workbook in
  different ways, report each disagreement separately.
