"""PreToolUse guard for the Glass repo.

Policy
  * READ: the entire Glass repo may be read by any tool. No read restrictions.
  * WRITE: changes are allowed ONLY under  <glass>/docs/ , and every such
    write requires the user's approval (a permission prompt is forced).
    Nothing else in the Glass repo (source, config, build output, git
    history/branches) may be changed by any tool.
  * SELF-PROTECTION: the agent may never change its own instructions, settings
    or hooks:  ClaudeAIAgent/.claude/**  and  ClaudeAIAgent/CLAUDE.md .
  * BROWSER (Playwright MCP): the browser may only open the local Glass app
    (https://app.localhost); files it saves (screenshots etc.) may only go
    under ClaudeAIAgent/output/; tools that run arbitrary JavaScript or read
    local files are blocked.

Exit 0 = allow, exit 0 + "ask" JSON = prompt the user, exit 2 = block
(stderr is shown to Claude).
"""
import json
import posixpath
import re
import sys

GLASS = "c:/users/lca/repos/glass"
DOCS = GLASS + "/docs"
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
                block(f"{tool} to '{t}' is outside glass/docs. Only glass/docs "
                      "may be changed.")
            if in_docs(p):
                ask(f"{tool} will change '{t}' in glass/docs. Approve only if you "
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
              "use absolute paths under glass/docs.")
    if bad:
        block(f"write/build command touches '{bad[0]}', outside glass/docs. "
              "Only glass/docs may be changed.")
    ask("this command writes into glass/docs. Approve only if you have reviewed "
        "the draft being copied.")


# ---------------------------------------------------------------- browser (Playwright MCP)
PW_PREFIX = "mcp__playwright__"
OUTPUT = AGENT + "/output"
ALLOWED_URL = re.compile(r"^(?:https?://app\.localhost(?::\d+)?(?:[/?#]|$)|about:blank$)", re.I)
# run arbitrary JavaScript, or read files from the local disk into the browser
PW_BLOCKED = {"browser_evaluate", "browser_run_code_unsafe", "browser_file_upload",
              "browser_drop", "browser_set_storage_state", "browser_install"}
PW_FILE_KEYS = ("filename", "path", "paths", "outputPath", "output_path", "file")


def check_playwright(tool, tin, cwd):
    name = tool[len(PW_PREFIX):]
    if name in PW_BLOCKED:
        block(f"browser tool '{name}' is not allowed for UX review (it runs arbitrary "
              "code or reads local files).")
    for key in ("url",):
        url = tin.get(key)
        if url and not ALLOWED_URL.match(str(url).strip()):
            block(f"the browser may only open the local Glass app (https://app.localhost), "
                  f"not '{url}'.")
    for key in PW_FILE_KEYS:
        vals = tin.get(key)
        if not vals:
            continue
        for v in (vals if isinstance(vals, list) else [vals]):
            s = str(v).replace("\\", "/")
            absolute = re.match(r"^(?:[a-zA-Z]:/|/|~|\$|%)", s) is not None
            if ".." in s.split("/") or (absolute and not norm(s, cwd).startswith(OUTPUT + "/")):
                block(f"browser files may only be saved under ClaudeAIAgent/output, not '{v}'.")
    sys.exit(0)


def main():
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tin = data.get("tool_input", {}) or {}
    cwd = data.get("cwd", "") or ""
    if tool.startswith(PW_PREFIX):
        check_playwright(tool, tin, cwd)
    elif tool.startswith("mcp__"):
        block(f"MCP tool '{tool}' is not approved for this agent.")
    elif tool in ("Bash", "PowerShell"):
        check_shell(tin, cwd)
    else:
        check_file_tool(tool, tin, cwd)
    sys.exit(0)


if __name__ == "__main__":
    main()
