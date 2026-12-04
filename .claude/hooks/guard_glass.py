"""PreToolUse guard for the Glass repo.

Policy
  * READ: the entire Glass repo may be read by any tool. No read restrictions.
  * WRITE: changes are allowed ONLY under  <glass>/qa/glass-manual-test-plan/ , and every such write requires the user's  approval (a permission prompt is forced).
    Nothing else in the Glass repo (source, config, build output, git
    history/branches) may be changed by any tool.
  * SELF-PROTECTION: the agent may never change its own instructions, settings
    or hooks:  ClaudeAIAgent/.claude/**  and  ClaudeAIAgent/CLAUDE.md .
  * DENIED OPERATIONS (any repo): shell commands may not write, delete, move or
    rename files (Set-Content, Out-File, Remove-Item, Move-Item, Rename-Item, rm,
    mv, del, .NET or Python file writes) wherever a command starts. Text inside
    quotes is a mention, unless it is code run by pwsh -Command, bash -c or
    python -c. Files are changed with the Edit and Write tools; the user deletes,
    moves and renames. Scripts under ClaudeAIAgent/tools/ may write their outputs.
  * MCP TOOLS: blocked unless their server is listed in APPROVED_MCP below.

Exit 0 = allow, exit 0 + "ask" JSON = prompt the user, exit 2 = block
(stderr is shown to Claude).
"""
import json
import posixpath
import re
import sys

GLASS = "c:/users/lca/repos/glass"
DOCS = GLASS + "/qa/glass-manual-test-plan"
AGENT = "c:/users/lca/repos/claudeaiagent"
AGENT_PROTECTED = (AGENT + "/.claude", AGENT + "/claude.md")


def block(msg):
    print(f"Blocked by guard_glass: {msg}", file=sys.stderr)
    sys.exit(2)


def ask(msg):
    """Force a permission prompt so the user must approve this action."""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"guard_glass: {msg}"}}))
    sys.exit(0)


def norm(p, cwd=""):
    """Normalise Windows / Git-Bash / ~ / relative paths to c:/lower/case form."""
    if not p:
        return ""
    p = p.strip().strip("'\"").replace("\\", "/")
    p = re.sub(r"^//?([a-zA-Z])/", r"\1:/", p)            # /c/... or //c/... -> c:/...
    p = re.sub(r"^(~|\$home|\$env:userprofile|%userprofile%)/",
               "c:/users/lca/", p, flags=re.I)
    if not re.match(r"^[a-zA-Z]:/", p) and cwd:            # relative -> absolute
        p = norm(cwd) + "/" + p
    return posixpath.normpath(p).lower()                  # collapses ../ tricks


def in_glass(p):
    return p == GLASS or p.startswith(GLASS + "/")


def in_docs(p):
    return p == DOCS or p.startswith(DOCS + "/")


def is_agent_protected(p):
    return any(p == x or p.startswith(x + "/") for x in AGENT_PROTECTED)


# ---------------------------------------------------------------- file tools
WRITE_TOOLS = ("Edit", "Write", "NotebookEdit", "MultiEdit")


def check_file_tool(tool, tin, cwd):
    if tool not in WRITE_TOOLS:          # Read / Grep / Glob: always allowed
        sys.exit(0)
    for key in ("file_path", "notebook_path", "path"):
        t = tin.get(key, "")
        if t:
            p = norm(t, cwd)
            if is_agent_protected(p):
                block(f"{tool} to '{t}' would change the agent's own instructions, "
                      "settings or hooks. Only the user may change these files.")
            if in_glass(p) and not in_docs(p):
                block(f"{tool} to '{t}' is outside glass/qa/glass-manual-test-plan. Only glass/qa/glass-manual-test-plan "
                      "may be changed.")
            if in_docs(p):
                ask(f"{tool} will change '{t}' in glass/qa/glass-manual-test-plan. Approve only if you "
                    "have reviewed this draft.")
    sys.exit(0)


# ---------------------------------------------------------------- shell tools
GLASS_REF = re.compile(
    r"(?:[a-z]:/users/lca/repos|/c/users/lca/repos|~/repos|\$home/repos|"
    r"\$env:userprofile/repos|%userprofile%/repos|(?:\.\./)+)/?glass(?:/[^\s'\";|&)]*)?",
    re.I)

# git verbs that never change the repo
GIT_READ_VERBS = {"log", "diff", "show", "status", "blame", "rev-parse", "ls-files",
                  "ls-tree", "grep", "describe", "cat-file", "shortlog", "branch",
                  "tag", "remote", "config", "reflog", "rev-list", "name-rev",
                  # branch-vs-main comparison (read-only)
                  "merge-base", "for-each-ref", "show-ref", "show-branch", "cherry",
                  "range-diff"}
GIT_LIST_ONLY = {"branch", "tag", "remote", "config"}   # read-only only when listing

WRITE_CMDS = re.compile(
    r"(?:^|[\s;|&(])(?:rm|rmdir|del|erase|mv|move|cp|copy|xcopy|robocopy|touch|mkdir|md|"
    r"tee|truncate|dd|chmod|chown|ln|install|unzip|7z|patch|rsync|"
    r"dotnet|msbuild|npm|npx|yarn|pnpm|nuget|docker|"
    r"set-content|add-content|clear-content|out-file|new-item|remove-item|"
    r"move-item|copy-item|rename-item|expand-archive|export-csv)(?=[\s;|&)]|$)",
    re.I)
INPLACE = re.compile(r"(?:^|\s)(?:sed|perl)\s[^|;&]*-[a-z]*i", re.I)
API_WRITES = re.compile(
    r"\[(?:system\.)?io\.file\]::|writealltext|open\([^)]*['\"][wax+]|"
    r"\.save\(|to_excel|to_csv|write_text|write_bytes|shutil\.|os\.remove|os\.rename",
    re.I)
_EXT = r"\.(?:py|js|mjs|ps1|sh)"
SCRIPT_RUN = re.compile(r"(?:^|[\s;|&])(?:python3?|py|node|pwsh|powershell|bash|sh)"
                        r"(?:\.exe)?\s+(?:-\S+\s+)*"
                        rf"(?:\"([^\"]+{_EXT})\"|'([^']+{_EXT})'|([^\s;|&'\"]+{_EXT}))",
                        re.I)
AGENT_CFG_TOKEN = re.compile(r"[^\s'\";|&()<>]*(?:\.claude(?=/|$|[\s'\";|&)])|claude\.md)"
                             r"[^\s'\";|&()<>]*", re.I)


# ---------------------------------------------------------------- denied operations (any repo)
# The settings deny list matches only the start of a command. This check finds the same
# operations wherever a command starts (at the beginning, or after ; | & ( a quote or a new
# line), and file writes done through code. Text inside quotes is a mention, not a command,
# unless it is code handed to a shell or an interpreter (pwsh -Command, bash -c, python -c).
CMD_START = r"(?:^|&&|\|\||[;|&(\n\"'])\s*"
DENIED_CMDS = re.compile(
    CMD_START + r"(set-content|add-content|clear-content|out-file|remove-item|move-item|"
    r"rename-item|rm|rmdir|del|erase|mv)(?=[\s;|&)\"']|$)",
    re.I | re.M)
SHELL_CODE = re.compile(r"(?:^|[\s;|&(])(?:pwsh|powershell|bash|sh|cmd)(?:\.exe)?\s+"
                        r"(?:-\S+\s+)*?(?:-c|-command|/c)(?=\s)", re.I)
CODE_RUN = re.compile(r"(?:^|[\s;|&(])(?:python3?|py|node)(?:\.exe)?\s+(?:-\S+\s+)*?-c(?=\s)",
                      re.I)
QUOTED = re.compile(r"\"[^\"]*\"|'[^']*'")
TOOLS_DIR = AGENT + "/tools/"


def check_denied(cmd, cwd):
    """Block file writes, deletes, moves and renames done by shell commands. Files are changed
    with the Edit and Write tools; deletes, moves and renames are left to the user.
    Scripts under ClaudeAIAgent/tools/ may write their own outputs."""
    text = cmd.replace("\\", "/")
    bare = QUOTED.sub('""', text)                 # quoted text is a mention, not a command
    shell_code = SHELL_CODE.search(text)
    m = DENIED_CMDS.search(text if shell_code else bare)
    if m:
        block(f"'{m.group(1)}' is not allowed in any form. Change files with the Edit or "
              "Write tool; ask the user to delete, move or rename files.")
    if API_WRITES.search(text if (shell_code or CODE_RUN.search(text)) else bare):
        block("this command writes, deletes or moves files through code. Use the Edit or "
              "Write tool instead.")
    for sm in SCRIPT_RUN.finditer(text):
        script = next(g for g in sm.groups() if g)
        path = norm(script, cwd)
        if path.startswith(TOOLS_DIR):
            continue                      # the repo's own tools may write their outputs
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                body = fh.read().replace("\\", "/")
        except OSError:
            continue                      # check_shell asks about scripts it cannot read
        shell_script = path.endswith((".ps1", ".sh"))
        if API_WRITES.search(body) or (shell_script and DENIED_CMDS.search(body)):
            block(f"the script '{script}' writes, deletes or moves files. Only the tools in "
                  "ClaudeAIAgent/tools/ may write files; use the Edit or Write tool.")


def has_redirect_write(cmd):
    c = re.sub(r"\d*>&\d", " ", cmd)                                    # 2>&1
    c = re.sub(r"\d*>>?\s*(?:/dev/null|nul|\$null)\b", " ", c, flags=re.I)
    return ">" in c


def check_git(cmd):
    for m in re.finditer(r"(?:^|[\s;|&(])git(?:\.exe)?((?:\s+(?:-C\s+\S+|-c\s+\S+|--\S+))*)"
                         r"\s+([\w-]+)(.*?)(?=$|[;|&])", cmd, re.I):
        verb, rest = m.group(2).lower(), m.group(3)
        if verb not in GIT_READ_VERBS:
            block(f"'git {verb}' changes the Glass repository. Only read-only git "
                  "commands are allowed.")
        if verb in GIT_LIST_ONLY and re.search(
                r"\s(?:-d|-D|-m|-M|--delete|--move|add|remove|rm|set-url|rename|"
                r"--unset|--add|--replace-all)\b|\s[\w.]+\s+\S+", rest):
            block(f"'git {verb}' with these arguments may change the Glass repository.")


def check_shell(tin, cwd):
    cmd = tin.get("command", "") or ""
    text = cmd.replace("\\", "/")
    check_denied(cmd, cwd)

    # include the contents of any script being run, so its paths are checked too
    uninspected = []
    for m in list(SCRIPT_RUN.finditer(text)):
        script = next(g for g in m.groups() if g)
        try:
            if "$" in script or "%" in script:
                raise OSError("path uses a variable")
            with open(norm(script, cwd), encoding="utf-8", errors="ignore") as fh:
                text += "\n" + fh.read().replace("\\", "/")
        except OSError:
            uninspected.append(script)         # e.g. path built from a shell variable

    def done():
        """Allow, unless a script could not be inspected: then ask the user."""
        if uninspected:
            ask(f"the script '{uninspected[0]}' could not be inspected by the guard "
                "(its path may use a variable). Approve only if you know what it does.")
        sys.exit(0)

    cwd_n = norm(cwd)
    is_write = (has_redirect_write(text) or WRITE_CMDS.search(text)
                or INPLACE.search(text) or API_WRITES.search(text))

    # self-protection: no shell writes to the agent's own config
    if is_write:
        hits = [norm(m.group(0), cwd) for m in AGENT_CFG_TOKEN.finditer(text)]
        if is_agent_protected(cwd_n) or any(is_agent_protected(p) for p in hits):
            block("this command would change the agent's own instructions, settings "
                  "or hooks (.claude/ or CLAUDE.md). Only the user may change these files.")

    refs = [norm(m.group(0), cwd) for m in GLASS_REF.finditer(text)]
    if not refs and not in_glass(cwd_n):
        done()                            # command doesn't involve Glass

    check_git(text)

    if not is_write:
        done()                            # pure read: allowed

    locations = refs + ([cwd_n] if in_glass(cwd_n) else [])
    bad = [p for p in locations if not in_docs(p)]
    if bad and re.search(r"(?:^|[\s;&|])(?:cd|pushd|set-location|sl)\s", text, re.I):
        block("changing directory and then writing is not allowed against Glass; "
              "use absolute paths under glass/qa/glass-manual-test-plan.")
    if bad:
        block(f"write/build command touches '{bad[0]}', outside glass/qa/glass-manual-test-plan. "
            "Only glass/qa/glass-manual-test-plan may be changed.")
    ask("this command writes into glass/qa/glass-manual-test-plan. Approve only if you have reviewed "
        "the draft being copied.")


# ---------------------------------------------------------------- MCP tools
# No MCP server is approved today. To approve one later, add its server name (the part
# between "mcp__" and the next "__" in the tool name, for example "jira" for
# "mcp__jira__get_issue") to APPROVED_MCP, and add any rules for its tools to check_mcp.
APPROVED_MCP = set()


def check_mcp(tool, tin, cwd):
    parts = tool.split("__")
    server = parts[1] if len(parts) >= 3 else ""
    if server not in APPROVED_MCP:
        block(f"MCP tool '{tool}' is not approved for this agent. Approved MCP servers are "
              "listed in APPROVED_MCP in guard_glass.py.")
    sys.exit(0)


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tin = data.get("tool_input", {}) or {}
    cwd = data.get("cwd", "") or ""
    if tool.startswith("mcp__"):
        check_mcp(tool, tin, cwd)
    elif tool in ("Bash", "PowerShell"):
        check_shell(tin, cwd)
    else:
        check_file_tool(tool, tin, cwd)
    sys.exit(0)


if __name__ == "__main__":
    main()