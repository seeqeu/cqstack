#!/usr/bin/env python3
"""Send guard. Any connector tool that sends, posts, pays or deletes stops and asks you first, every time.
A rule in CLAUDE.md can be skipped. This can't. Prints a PreToolUse "ask" decision; prints nothing for other tools."""
import sys, json, re
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
name = (data.get("tool_name") or "").lower()
if not name.startswith("mcp__"):
    sys.exit(0)
action = name.split("__", 2)[-1]
RISKY = {"send", "reply", "forward", "post", "publish", "respond", "accept", "decline", "delete",
         "trash", "remove", "pay", "purchase", "transfer", "invite", "share", "submit", "order"}
words = {w.rstrip("s") if w.endswith("s") and w[:-1] in RISKY else w for w in re.split(r"[^a-z]+", action)}
if words & RISKY:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"cqstack send guard: '{action}' reaches people or can't be undone. Only say yes if you asked for exactly this."}}))
sys.exit(0)
