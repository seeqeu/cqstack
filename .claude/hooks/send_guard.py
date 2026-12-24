#!/usr/bin/env python3
"""Send guard, Claude Code adapter. Any connector tool that sends, posts, pays, moves or deletes stops and asks you first.
A rule in the rulebook can be skipped. This can't. Prints a PreToolUse "ask" decision; prints nothing for other tools.

The rules themselves live in .agents/guards/send_policy.py, one list shared with every other AI tool's adapter
(22 Dec 2026). It looks at the action's name and what's inside the request (25 Dec 2026). If anything can't be
read, the call asks: it fails closed, not open."""
import sys, json, os
def ask(action, why):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"cqstack send guard: '{action}' {why} Only say yes if you asked for exactly this."}}))
    sys.exit(0)
try:
    data = json.load(sys.stdin)
    name = data.get("tool_name") or ""
except Exception:
    ask("this action", "could not be read by the guard.")
if not isinstance(name, str):
    ask("this action", "has a name the guard could not read.")
if not name.lower().startswith("mcp__"):
    sys.exit(0)
action = name.split("__", 2)[-1]
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".agents", "guards"))
    from send_policy import check
    verdict = check(action, data.get("tool_input"))
except Exception:
    ask(action, "could not be checked, because the rule list or the request could not be read.")
if verdict == "ask":
    ask(action, "reaches people or can't be undone.")
sys.exit(0)
