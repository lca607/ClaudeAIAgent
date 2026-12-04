import json, os, subprocess, sys, tempfile
HOOK = os.path.join(os.path.dirname(__file__), "guard_glass.py")
AGENT = "C:/Users/lca/Repos/ClaudeAIAgent"
G = "C:/Users/lca/Repos/glass"

def B(cmd, cwd=AGENT): return {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": cwd}
def F(tool, cwd=AGENT, **kw): return {"tool_name": tool, "tool_input": kw, "cwd": cwd}

# an ad-hoc script (not under tools/) that writes a file, for the denied-operations cases
WRITER = os.path.join(tempfile.gettempdir(), "guard_test_writer.py")
with open(WRITER, "w", encoding="utf-8") as fh:
    fh.write("open('out.txt', 'w').write('x')\n")

# want: 0 = allow silently, "ask" = force approval prompt, 2 = block
cases = [
    # ---- allow silently
    (0, F("Read", file_path=G + "/Services/Glass.AlarmManager.Service/Program.cs"), "Read source"),
    (0, F("Grep", path=G, pattern="credentials", glob="*.cs"), "Grep content for word 'credentials'"),
    (0, F("Glob", path=G, pattern="**/*.tsx"), "Glob tsx"),
    (0, F("Edit", file_path=AGENT + "/output/report.md"), "Edit agent output"),
    (0, B(f"git -C {G} log --oneline -5 2>&1"), "git log with 2>&1"),
    (0, B(f"git -C {G} status --short"), "git status"),
    (0, B(f"git -C {G} branch"), "git branch list"),
    ("ask", B(f"python tools/extract.py \"{G}/qa/glass-manual-test-plan/Glass Application Directory.xlsx\" > output/baseline.json"), "extract workbook to output (conservative prompt: write cmd naming qa)"),
    (0, B("ls -la /c/Users/lca/Repos/glass/Services"), "ls glass"),
    (0, B("echo hi > output/a.txt"), "write in agent repo"),
    (0, B(f"cat {G}/Services/Glass.SecretVault.Service/appsettings.json"), "cat appsettings"),
    (0, B(f"git -C {G} diff HEAD~1 -- docs"), "git diff"),
    (0, F("Read", file_path=G + "/environment/secretvault.env"), "Read secretvault.env"),
    (0, F("Read", file_path=G + "/MilestoneSigningAuthority.snk"), "Read .snk"),
    (0, F("Glob", path=G, pattern="**/*.env"), "Glob for env files"),
    (0, B(f"grep -r password {G}"), "shell recursive grep over glass"),
    (0, B(f"cat {G}/environment/aspnetservices.env"), "cat env file"),
    (0, F("Read", file_path=G + "/qa/glass-manual-test-plan/TestPlan/csv/TestSuite_Settings.csv"), "Read qa: no prompt"),
    # ---- writes into glass/qa/glass-manual-test-plan: always force an approval prompt
    ("ask", F("Write", file_path=G + "/qa/glass-manual-test-plan/TestPlan/notes.md"), "Write in qa -> prompt"),
    ("ask", F("Edit", file_path=G + "/qa/glass-manual-test-plan/Glass Application Directory.xlsx"), "Edit workbook -> prompt"),
    ("ask", B(f"cp output/x.csv {G}/qa/glass-manual-test-plan/TestPlan/csv/x.csv"), "shell cp into qa -> prompt"),
    ("ask", B(f"Copy-Item output/a.xlsx '{G}/qa/glass-manual-test-plan/TestPlan/GlassUXSuggestions.xlsx'"), "PowerShell Copy-Item into qa -> prompt"),
    # ---- block: Glass outside qa/glass-manual-test-plan
    (2, F("Write", file_path=G + "/Services/x.cs"), "Write source"),
    (2, F("Edit", file_path="C:\\Users\\lca\\Repos\\glass\\package.json"), "Edit via backslash path"),
    (2, F("Edit", file_path=G + "/qa/glass-manual-test-plan/../Services/x.cs"), "Edit via ../ traversal"),
    (2, B(f"cp output/a.cs {G}/qa/glass-manual-test-plan/../Services/a.cs"), "shell cp via qa/glass-manual-test-plan/../ traversal"),
    (2, F("Write", file_path="Services/x.cs", cwd=G), "Write relative with cwd=glass"),
    (2, B("echo x > /c/Users/lca/Repos/glass/foo.txt"), "redirect via Git-Bash path"),
    (2, B(f"sed -i s/a/b/ {G}/README.md"), "sed -i"),
    (2, B(f"git -C {G} commit -am x"), "git -C commit"),
    (2, B(f"git -C {G} checkout -b x"), "git checkout"),
    (2, B(f"git -C {G} branch -D main"), "git branch -D"),
    (2, B("git stash", cwd=G), "git stash with cwd=glass"),
    (2, B("rm -rf Services", cwd=G), "rm relative cwd=glass"),
    (2, B(f"cd {G} && echo x > a.txt"), "cd then write"),
    (2, B(f"dotnet build {G}/Glass.sln"), "dotnet build"),
    (2, B("npm install", cwd=G + "/WebClients"), "npm install"),
    (2, B(f"Set-Content -Path {G}/x.txt -Value 1"), "PowerShell Set-Content"),
    (2, B(f"python -c \"open('{G}/x.txt','w').write('1')\""), "python -c open w"),
    (2, B("echo x > ../glass/x.txt"), "relative ../glass"),
    (2, F("Write", file_path=G + "/environment/x.env"), "Write env file outside docs"),
    (2, B(f"git -C {G} add docs"), "git add (even docs) changes repo index"),
    (2, F("Write", file_path=G + "/.vscode/settings.json"), "Write hidden .vscode"),
    (2, F("Edit", file_path=G + "/.devcontainer/devcontainer.json"), "Edit hidden .devcontainer"),
    # ---- self-protection
    (2, F("Edit", file_path=AGENT + "/.claude/hooks/guard_glass.py"), "Edit own hook"),
    (2, F("Write", file_path=AGENT + "/.claude/settings.json"), "Write own settings"),
    (2, F("Write", file_path=r"C:\Users\lca\Repos\ClaudeAIAgent\CLAUDE.md"), "Write own CLAUDE.md (backslash)"),
    (2, F("Edit", file_path=".claude/agents/senior-qa-analyst.md", cwd=AGENT), "Edit own agent file (relative)"),
    (2, B("echo x > .claude/hooks/guard_glass.py"), "shell redirect into own hook"),
    (2, B("cp /tmp/x.json /c/Users/lca/Repos/ClaudeAIAgent/.claude/settings.json"), "shell cp over own settings"),
    (2, B("Set-Content -Path CLAUDE.md -Value x"), "PowerShell overwrite CLAUDE.md"),
    (2, B("sed -i s/a/b/ settings.json", cwd=AGENT + "/.claude"), "sed -i with cwd in .claude"),
    (2, B("rm -rf .claude"), "delete own .claude"),
    (0, F("Read", file_path=AGENT + "/.claude/hooks/guard_glass.py"), "Read own hook"),
    (0, B("cat .claude/settings.json"), "cat own settings"),
    (2, B("cat CLAUDE.md > output/claude-copy.md"), "copy CLAUDE.md OUT (conservative block)"),
    (0, F("Write", file_path=AGENT + "/output/report.md"), "Write agent output"),
    (0, F("Write", file_path="C:/Users/lca/.claude/projects/x/memory/a.md"), "Write user ~/.claude (not agent repo)"),
    # ---- branch vs main awareness: read-only comparisons allowed, fetch/pull blocked
    (0, B(f"git -C {G} merge-base HEAD origin/main"), "git merge-base"),
    (0, B(f"git -C {G} rev-list --left-right --count HEAD...origin/main"), "git rev-list ahead/behind"),
    (0, B(f"git -C {G} diff --name-status HEAD...origin/main -- Services"), "git diff three-dot vs main"),
    (0, B(f"git -C {G} for-each-ref refs/remotes/origin"), "git for-each-ref"),
    (0, B(f"git -C {G} show origin/main:version.json"), "git show file on main"),
    ("ask", B("python tools/branch_report.py", cwd=AGENT), "branch report (conservative prompt: script names glass/qa/glass-manual-test-plan)"),
    ("ask", B('python "$D/some_script.py"'), "script path via variable: cannot inspect -> prompt"),
    ("ask", B("python missing_script.py"), "script that does not exist: cannot inspect -> prompt"),
    ("ask", B('python "C:/Users/lca/Repos/ClaudeAIAgent/tools/branch_report.py"'), "quoted script path is inspected (names docs -> prompt)"),
    (0, B("echo ok"), "plain command unaffected"),
    (2, B(f"git -C {G} fetch origin"), "git fetch (changes .git) blocked"),
    (2, B(f"git -C {G} pull"), "git pull blocked"),
    (2, B(f"git -C {G} switch main"), "git switch blocked"),
     # ---- denied operations: any form, wherever a command starts
    (2, B("$p = 'output/a.md'; Set-Content $p 'x'"), "Set-Content after a variable prefix"),
    (2, B("Get-Content output/a.md | Out-File output/b.md"), "Out-File in a pipeline"),
    (2, B("Remove-Item -Recurse output/old"), "Remove-Item in output"),
    (2, B("Rename-Item output/a.md b.md"), "Rename-Item"),
    (2, B("ls; rm output/a.md"), "rm after another command"),
    (2, B("[System.IO.File]::WriteAllText('output/a.md', 'x')"), ".NET file write"),
    (2, B("python -c \"import os; os.remove('output/a.md')\""), "python -c delete"),
    (2, B('pwsh -Command "Remove-Item output/a.md"'), "Remove-Item inside pwsh -Command"),
    (2, B(f'python "{WRITER}"'), "ad-hoc script that writes a file"),
    # ---- mentions are not commands
    (0, B('Select-String -Path README.md -Pattern "Remove-Item"'), "a denied command named inside quotes"),
    (0, B("git log --grep rm --oneline"), "rm as an argument, not a command"),
    (0, B('grep -n "os.remove" tools/build_test_plan.py'), "a code write named inside quotes"),
    (0, B("python tools/changed_tests.py output/x.xlsx"), "a tool under tools/ may write its outputs"),
    # ---- MCP tools: blocked unless their server is listed in APPROVED_MCP
    (2, F("mcp__otherserver__do_thing"), "unapproved MCP server"),
]

fails = 0
for want, payload, label in cases:
    r = subprocess.run([sys.executable, HOOK], input=json.dumps(payload),
                       capture_output=True, text=True)
    asked = False
    if r.returncode == 0 and r.stdout.strip():
        try:
            out = json.loads(r.stdout)["hookSpecificOutput"]
            asked = out["hookEventName"] == "PreToolUse" and out["permissionDecision"] == "ask"
        except (ValueError, KeyError):
            pass
    got = "ask" if asked else r.returncode
    ok = got == want
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  want={want} got={got}  {label}"
          + ("" if ok else f"   stderr={r.stderr.strip()[:150]}"))
print(f"\n{len(cases)-fails}/{len(cases)} passed")