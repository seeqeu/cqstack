#!/usr/bin/env python3
"""Cursor adapter for the send guard. Runs before any connector (MCP) call.
Fails closed: if anything here goes wrong, the call is denied.
With nobody there to answer, "ask" is no use, so headless runs get a plain deny."""
import json, os, sys
def out(p, why=""):
    print(json.dumps({"permission": p, "user_message": why, "agent_message": why})); sys.exit(0)
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".agents", "guards"))
    from send_policy import check
    d = json.load(sys.stdin)
    name = (d.get("tool_name") or "").split(":")[-1]
    if not name: out("deny", "send guard: no tool name, so refused")
    if check(name, d.get("tool_input")) == "ask":
        out("deny", "send guard: '%s' reaches people or can't be undone. It needs the owner's yes, in chat." % name)
    out("allow")
except SystemExit: raise
except Exception as e:
    out("deny", "send guard failed (%s), so the call is refused" % type(e).__name__)
