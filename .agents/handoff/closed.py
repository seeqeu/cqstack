#!/usr/bin/env python3
"""Hook for a Claude started by a handoff. It may only touch files inside HQ, never the closed folders,
and can't change Career, the guards, hooks or skills. Career is open to read ([Owner], 24 Dec 2026). Fails closed: exit 2 is a block."""
import json, os, sys
HQ = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CLOSED = {"private", ".git", "worktrees", "__offlimits"}
if os.environ.get("HQ_CLOSED_CAREER"): CLOSED.add("career")      # timed jobs
LOCKED = ("career", ".claude", ".agents", ".codex", ".cursor", "claude.md")
def no(why):
    print("handoff lock: " + why, file=sys.stderr); sys.exit(2)
try:
    d = json.load(sys.stdin); tool = d.get("tool_name"); ti = d.get("tool_input") or {}
    if tool not in ("Read", "Write", "Edit", "Glob", "Grep"): no("%s is not allowed in a handoff" % tool)
    p = ti.get("file_path") or ti.get("path") or ""
    if tool in ("Read", "Write", "Edit") and not p: no("no file named")
    full = os.path.realpath(os.path.join(HQ, os.path.expanduser(p)))
    if full != HQ and not full.startswith(HQ + os.sep): no("that is outside HQ")
    parts = os.path.relpath(full, HQ).lower().split(os.sep)
    if CLOSED & set(parts) or parts[0] == "hq": no("that folder is closed")
    if tool in ("Write", "Edit") and (parts[0] in LOCKED or parts[-1] in ("agents.md", "agents.override.md", "claude.md")): no("handoffs can't change Career, rules, skills or guards")
    if tool in ("Write", "Edit") and "_attachments" in parts: no("handoffs can't change attachments")
    if tool in ("Write", "Edit") and parts[:2] == ["system", "handoffs"]: no("handoff notes can't be changed, your answer is added for you")
    if tool in ("Glob", "Grep"):
        if full == HQ: no("search one folder at a time, e.g. System or Life. A search of all of HQ would reach closed folders")
        def cant(e): no("a folder under there can't be checked. Search a smaller folder")
        for _, ds, _ in os.walk(full, onerror=cant):
            if CLOSED & {x.lower() for x in ds}: no("there is a closed folder somewhere under that one. Search a smaller folder")
        pat = str(ti.get("pattern") or "") if tool == "Glob" else str(ti.get("glob") or "")
        if ".." in pat or pat.startswith(("/", "~")): no("that pattern can leave the folder")
    sys.exit(0)
except SystemExit: raise
except Exception as e: no("check failed (%s)" % type(e).__name__)
