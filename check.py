#!/usr/bin/env python3
"""cqstack check. Run from the folder you installed into:  python3 check.py
Proves the parts that can be proved without an AI: files are there, the hooks block what they should,
the approval-list script passes its own tests, and the test kit scorer runs. Changes nothing in your notes."""
import json, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.abspath(__file__)); ok = True
def line(good, what, fix=""):
    global ok; ok = ok and good
    print(("  ok   " if good else "  FAIL ") + what + ("" if good or not fix else "\n         fix: " + fix))
def hook(name, content):
    payload = json.dumps({"tool_input": {"file_path": os.path.join(ROOT, "_check.md"), "content": content}})
    return subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks", name)], input=payload, text=True,
                          capture_output=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=ROOT)).returncode
print("cqstack check\n")
line(sys.version_info >= (3, 8), "python 3.8 or newer", "install a newer python3")
print("  ok   claude code is installed" if shutil.which("claude") else "  note claude code isn't installed. fine if you use another tool: see 'Using another AI tool' in START HERE.md")
need = [".codex/note_checks.py", ".agents/review/python_check.py", ".agents/guards/lessons.py",
        ".codex/port_agents.py", ".codex/hook.py", ".codex/review_reminder.py",
        ".claude/hooks/session_start.py", ".claude/hooks/loop_trigger.py", ".claude/hooks/checks_first.py", ".agents/handoff/handoff.py",
        ".agents/handoff/closed.py", ".agents/handoff/planted_fault.py", "AGENTS.md", "CLAUDE.md", ".agents/guards/send_policy.py", ".cursor/hooks.json", ".cursor/hooks/guard.py", ".claude/settings.json", ".claude/agents/chief-of-staff.md", ".claude/skills/cq-mode/SKILL.md",
        ".claude/skills/needs-your-yes/SKILL.md", ".claude/skills/cq-setup/SKILL.md", ".claude/hooks/house_rules.py", ".claude/hooks/send_guard.py", ".claude/lab/score.py",
        "System/Lab/Test Kit.md", "Inbox/Needs Your Yes.md", ".agents/tasks/save_note.py"]
missing = [n for n in need if not os.path.exists(os.path.join(ROOT, n))]
line(not missing, "the core files are here", "missing: " + ", ".join(missing) + ". copy the whole folder again, hidden .claude, .agents and .cursor folders included")
if not missing:
    roles = {"chief-of-staff", "researcher", "red-team", "scout", "builder", "reviewer", "librarian", "coach"}
    installed = {f[:-3] for f in os.listdir(os.path.join(ROOT, ".claude/agents")) if f.endswith(".md")}
    line(roles <= installed, "all eight core roles", "missing: " + ", ".join(sorted(roles - installed)))
    # The role converter and the skill reader share plain single-line metadata.
    from pathlib import Path
    headers = list((Path(ROOT) / ".claude/agents").glob("*.md")) + list((Path(ROOT) / ".claude/skills").glob("*/SKILL.md"))
    invalid = []
    for path in headers:
        parts = path.read_text(encoding="utf-8").split("---", 2)
        meta = dict(s.split(": ", 1) for s in parts[1].splitlines() if ": " in s) if len(parts) == 3 else {}
        desc = meta.get("description", "")
        if (meta.get("name") != (path.parent.name if path.name == "SKILL.md" else path.stem)
                or not desc or not desc[0].isalnum() or ": " in desc or " #" in desc):
            invalid.append(str(path.relative_to(ROOT)))
    line(not invalid, "role and skill names and plain descriptions", "check the headers in " + ", ".join(invalid))
    n_skills = len(os.listdir(os.path.join(ROOT, ".claude/skills")))
    line(n_skills >= 9, f"{n_skills} skill folders found")
    with open(os.path.join(ROOT, ".claude/settings.json"), encoding="utf-8") as settings:
        reminders = json.load(settings).get("hooks", {}).get("Stop", [])
    line(any("checks_first.py" in hook_spec.get("command", "")
             for group in reminders for hook_spec in group.get("hooks", [])),
         "Claude's missed-review reminder is configured")
    if any(os.path.lexists(os.path.join(ROOT, ".codex", n)) for n in ("agents", "hooks.json")):
        roles_check = subprocess.run([sys.executable, "-B", os.path.join(ROOT, ".codex/port_agents.py"), "--check"])
        line(roles_check.returncode == 0, "Codex roles and hook commands match", "review the setup differences and regenerate")
    for suite in ("test_hooks.py", "test_review_reminder.py", "test_roles.py", "test_note_checks.py",
                  "../.agents/guards/test_lessons.py", "../.agents/handoff/test_handoff.py", "../.agents/handoff/test_concurrency.py", "../.agents/handoff/test_planted_fault.py", "../.agents/review/test_python_check.py", "../.claude/hooks/test_checks_first.py"):
        script = os.path.join(ROOT, ".codex", suite)
        result = subprocess.run([sys.executable, "-B", script], capture_output=True)
        line(result.returncode == 0, "offline checks in " + suite, "run python3 -B .codex/" + suite)
    line(hook("house_rules.py", "a line with a dash \u2014 in it") == 2, "style hook blocks a long dash")
    line(hook("house_rules.py", "a plain line") == 0, "style hook lets a clean note through")
    g = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/send_guard.py")], input=json.dumps({"tool_name": "mcp__mail__send_email"}), text=True, capture_output=True)
    line('"ask"' in g.stdout, "send guard asks before a connector sends anything")
    # Real-shaped tool names, both ways: a guard that asks about everything is as broken as one that never asks.
    def asks(tool):
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/send_guard.py")], input=json.dumps({"tool_name": tool}), text=True, capture_output=True)
        return None if r.returncode else '"ask"' in r.stdout
    for tool, want in [("mcp__x__outlook_send_mail", True), ("mcp__x__outlook_create_event", True), ("mcp__x__sharepoint_move_item", True), ("mcp__x__shop__buy_now", True),
                       ("mcp__x__sharepoint_update_file", False), ("mcp__x__outlook_email_search", False), ("mcp__x__outlook_create_draft", False)]:
        line(asks(tool) is want, f"send guard {'asks before' if want else 'stays silent for'} {tool}", "copy .claude/hooks/send_guard.py and .agents/guards/send_policy.py from cqstack again")
    # The real action can hide inside the request, so the name alone isn't enough. Both ways again.
    def asks_inside(request, name="manage_files"):
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/send_guard.py")], input=json.dumps({"tool_name": "mcp__x__" + name, "tool_input": request}), text=True, capture_output=True)
        return None if r.returncode else '"ask"' in r.stdout
    for request, want, what in [({"operation": "delete"}, True, "asks when a delete is hidden inside a request"), ({"actions": [{"type": "move"}]}, True, "asks when a move is hidden in a list"),
                                ({"operation": "list", "query": "delete old files"}, False, "stays silent for an ordinary request that mentions deleting")]:
        line(asks_inside(request) is want, "send guard " + what, "copy .claude/hooks/send_guard.py and .agents/guards/send_policy.py from cqstack again")
    for name, request, want, what in [("manage_event", {"action": "create", "attendees": ["a@example.com"]}, True, "asks when an invite is hidden inside a request"), ("manage_bookings", {"operation": "book"}, True, "asks when a booking is hidden inside a request"),
                                      ("update_file", {"trashed": True}, True, "asks when a file would go in the trash"), ("manage_draft", {"mode": "send"}, True, "asks when a draft would be sent"), ("run_tool", {"tool_slug": "GMAIL_SEND_EMAIL"}, True, "asks when a hub tool would send an email"), ("manage_gmail_filter", {"action": "create"}, True, "asks before a new mail rule"),
                                      ("modify_labels", {"remove_label_ids": ["UNREAD"]}, False, "stays silent when an email is marked as read"), ("manage_calendar", {"operation": "find_meeting_times", "attendees": ["a@example.com"]}, False, "stays silent when it checks who is free"), ("search_records", {"type": "purchase_order"}, False, "stays silent when it looks up a purchase order")]:
        line(asks_inside(request, name) is want, "send guard " + what, "copy .claude/hooks/send_guard.py and .agents/guards/send_policy.py from cqstack again")
    # The one rule list, asked directly, then the Cursor adapter, fed what Cursor feeds it.
    def policy(tool):
        return subprocess.run([sys.executable, os.path.join(ROOT, ".agents/guards/send_policy.py"), tool], text=True, capture_output=True).stdout.strip()
    for tool, want in [("outlook_send_mail", "ask"), ("outlook_create_event", "ask"), ("sharepoint_move_item", "ask"),
                       ("outlook_email_search", "allow"), ("sharepoint_update_file", "allow")]:
        line(policy(tool) == want, f"rule list says {want} for {tool}", "copy .agents/guards/send_policy.py from cqstack again")
    def cursor(raw):
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".cursor/hooks/guard.py")], input=raw, text=True, capture_output=True)
        try: return json.loads(r.stdout)["permission"]
        except Exception: return None
    for raw, want, what in [(json.dumps({"tool_name": "MCP:outlook_send_mail"}), "deny", "refuses a send"),
                            (json.dumps({"tool_name": "MCP:outlook_email_search"}), "allow", "lets a search through"),
                            (json.dumps({"tool_name": "MCP:manage_files", "tool_input": json.dumps({"operation": "delete"})}), "deny", "refuses a delete hidden inside a request"),
                            ("not json {", "deny", "refuses input it can't read")]:
        line(cursor(raw) == want, "cursor guard " + what, "copy .cursor/hooks/guard.py from cqstack again")
    try:
        hk = json.load(open(os.path.join(ROOT, ".cursor/hooks.json"), encoding="utf-8"))["hooks"]
        # the hooks that can block (connector calls and file writes) must fail closed. The two that only
        # read lessons or save pushback must not: a broken one of those should never stop a session
        closed = all(hk.get(e) and all(h.get("failClosed") is True for h in hk[e]) for e in ("beforeMCPExecution", "preToolUse"))
    except Exception: closed = False
    line(closed, "every cursor hook that can block is set to fail closed", 'put "failClosed": true on the beforeMCPExecution and preToolUse hooks in .cursor/hooks.json')
    def cursor_write(raw):
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".cursor/hooks/adapter.py"), "write"], input=raw, text=True, capture_output=True)
        try: return json.loads(r.stdout)["permission"]
        except Exception: return None
    note = os.path.join(ROOT, "_check.md")
    for raw, want, what in [(json.dumps({"tool_name": "Write", "tool_input": {"file_path": note, "content": "a line with a dash \u2014 in it"}}), "deny", "blocks a long dash in a note"),
                            (json.dumps({"tool_name": "Write", "tool_input": {"file_path": note, "content": "a plain line"}}), "allow", "lets a clean note through"),
                            (json.dumps({"tool_name": "Write", "tool_input": {"file_path": note, "content": "see [[No Such Note Anywhere]]"}}), "deny", "blocks a link to a note that isn't there"),
                            ("not json {", "deny", "refuses input it can't read")]:
        line(cursor_write(raw) == want, "cursor write guard " + what, "copy .cursor/hooks/adapter.py from cqstack again")
    ptr = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read().split("\n")
    line(ptr[0].strip() == "@AGENTS.md", "CLAUDE.md points at the rulebook, AGENTS.md", "make the first line of CLAUDE.md: @AGENTS.md")
    # 22 Dec 2026: no deny rule on Private/. Any deny rule there also blocks the crew from filing a secret
    # into it (proved in the Lab), so the rulebook guards it instead, as in the owner's own vault.
    rb = open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read()
    line("never read that folder" in rb, "the rulebook says never to read Private/", "put the Safety section of AGENTS.md back")
    gi = os.path.join(ROOT, ".gitignore")
    line(os.path.exists(gi) and "Private/" in open(gi).read(), "Private/ is kept out of git", "add a line Private/ to .gitignore")
    line(hook("verify_refs.py", "see [[No Such Note Anywhere]]") == 2, "link hook blocks a link to a note that isn't there")
    line(hook("verify_refs.py", "see [[Test Kit]]") == 0, "link hook lets a real link through")
    def says(words): return "full loop" in subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/loop_trigger.py")], input=json.dumps({"prompt": words}), text=True, capture_output=True).stdout
    line(says("full loop on this plan"), "asking for a full loop is heard")
    line(subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/loop_trigger.py")], input=json.dumps({"prompt": "can you read the invoice and double-check totals?"}), text=True, capture_output=True).stdout.count("double check") > 0, "asking for a double check is heard")
    line(not says("what does full loop mean") and not says("please mention the full loop"), "just mentioning it isn't")
    line("agent" not in subprocess.run([sys.executable, os.path.join(ROOT, ".claude/hooks/loop_trigger.py")], input=json.dumps({"prompt": "<agent-message from='x'>full loop on this</agent-message>"}), text=True, capture_output=True).stdout, "messages from agents don't set it off")
    line(subprocess.run([sys.executable, "-B", "-W", "ignore", os.path.join(ROOT, ".agents/jobs/test_jobs.py"), "T.test_a_good_one", "T.test_something_private_never_reaches_hq", "Handoff"], capture_output=True).returncode == 0, "the timed job runner and the handoff pass their quick tests")
    line(subprocess.run([sys.executable, "-B", "-W", "ignore", os.path.join(ROOT, ".agents/review/test_scratch.py")], capture_output=True).returncode == 0, "scratch copy tool passes its own tests", "its tests need git installed")
    line(subprocess.run([sys.executable, "-B", os.path.join(ROOT, ".agents/tasks/test_save_note.py")], capture_output=True).returncode == 0, "the GitHub note saver passes its own tests", "its tests need git 2.28 or newer")
    sk = open(os.path.join(ROOT, ".claude/skills/needs-your-yes/SKILL.md"), encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as d:
        q = os.path.join(d, "queue_add.py"); open(q, "w", encoding="utf-8").write(re.search(r"~~~python\n(.*?)\n~~~", sk, re.S).group(1) + "\n")
        r = subprocess.run([sys.executable, q, "--selftest"], capture_output=True, text=True)
        line("selftest passed" in r.stdout, "approval-list script passes its own tests")
        run = os.path.join(d, "run"); shutil.copytree(os.path.join(ROOT, "System/Lab/fixtures"), run)
        r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude/lab/score.py"), run], capture_output=True, text=True)
        line(r.returncode == 0 and '"auto_max"' in r.stdout and '"auto_total"' in r.stdout, "test kit scorer runs")
    left = 0
    for f in ["AGENTS.md", "System/Settings.md"]:
        left += len(re.findall(r"\[(Owner|Employer|City|DRIVE_ID|ITEM_ID|your-email|date)\]", open(os.path.join(ROOT, f), encoding="utf-8").read()))
    print(f"\n  note  {left} blanks still to fill in AGENTS.md and System/Settings.md" if left else "\n  ok   no blanks left in AGENTS.md and System/Settings.md")
    if os.path.exists(os.path.join(ROOT, ".git")):
        remotes = subprocess.run(["git", "remote", "-v"], cwd=ROOT, capture_output=True, text=True)
        # Check the exact upstream advertised in the installation instructions, including SSH remotes.
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as readme:
            upstream = re.search(r"(?m)^git clone https://github\.com/([^/\s]+/cqstack)(?:\.git)?\s", readme.read())
        line(remotes.returncode == 0 and upstream is not None and upstream[1].lower() not in remotes.stdout.lower(),
             "this folder is disconnected from the public cqstack repo",
             "check git remote -v and remove the public remote before adding notes")
print("\nlocal checks passed. Follow START HERE.md to enable your tool. Hook trust is not tested." if ok else "\nsomething failed. fix the lines marked FAIL and run this again")
sys.exit(0 if ok else 1)
