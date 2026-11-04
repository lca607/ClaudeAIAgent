# Paste-in changes for protected files

The changes below support: plain-language tests, detailed exercise steps, tests with several
checks, IDs at the start of the Name, archiving old tests, and credentials in tests.

---

## 1. CLAUDE.md, line 13

**Replace:**
```
- Never expose credentials, secrets, tokens, private keys, or protected configuration.
```
**With:**
```
- Never expose system secrets: environment files, secret-vault values, private keys,
  tokens, certificates, connection strings, or protected configuration.
- Test-account credentials for the local Glass test environment are test data. Include
  them in the tests and setup profiles that need them (see "Test Credentials").
```

**And add this section** after "## Draft and Approval Workflow" (before "This QA Agent must NEVER:"):
```
## Test Credentials

- Tests that sign in include the test account's user name and password, in the setup
  profile or the test data.
- Use only the test accounts already documented for the local test environment in
  glass\docs\GlassTestingDocs (existing tests and environment docs). If a needed role
  has no documented account, ask me. Do not take credentials from environment files,
  the secret vault, or configuration files.
- Do not put credentials in file names, screenshot names, or chat summaries.
```

---

## 2. .claude/agents/senior-qa-analyst.md: Browser rules (about lines 306–307)

**Replace:**
```
- Ask me for login credentials at the start of a UX session. Never write
  credentials into any output file, screenshot name, or report.
```
**With:**
```
- Sign in with the documented test accounts (see "Test Credentials" in CLAUDE.md).
  If no account exists for the role you need, ask me. Do not put credentials in
  screenshot names or UX findings.
```

## 3. .claude/agents/senior-qa-analyst.md: "## Test Case Design" section (about line 276)

**Replace the bullet list under "Used to:" with:**
```
- Write and rewrite tests by following templates/test-writing-standard.md
- Write in plain language, with detailed steps that tell the tester exactly how to
  exercise the code under test
- Group checks that exercise the same function into one test, to avoid repeated setup,
  and list every check in the Objective
- Translate requirements, code behaviour and risks into coverage, and propose new
  tests for gaps
- Give every test a GLS- ID at the start of its Name, and map old tests to their
  replacements so they can be archived
- Maintain requirement and code traceability
```

---

## 4. .claude/skills/qa-run/SKILL.md: Phase 5, line 90

**Replace:**
```
- Ask the user for login credentials. Never write them anywhere.
```
**With:**
```
- Sign in with the documented test account (CLAUDE.md, "Test Credentials").
```

## 5. .claude/skills/qa-run/SKILL.md: Phase 3

**Replace the line:**
```
Use the test-case-design skill and `templates/zephyr-import-notes.md`.
```
**With:**
```
Use the test-case-design skill, `templates/test-writing-standard.md` and
`templates/zephyr-import-notes.md`.
```

---

## 6. .claude/skills/test-case-design/SKILL.md

Replace the whole file with `output/proposed/skills/test-case-design/SKILL.md`.
