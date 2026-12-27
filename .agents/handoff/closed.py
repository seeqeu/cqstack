#!/usr/bin/env python3
"""Hook for a Claude started by a handoff or a timed job. It can only read, only inside HQ and the one build copy the round was given,
and never the closed folders. Career is open to read. Fails closed: exit 2 is a block."""
import json, os, sys
HQ = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CLOSED = {"private", ".git", "worktrees", "__offlimits"}
if os.environ.get("HQ_CLOSED_CAREER"): CLOSED.add("career")      # timed jobs
COPY = os.environ.get("HQ_HANDOFF_COPY")      # set by handoff.py --copy, after it checked the folder
def no(why):
    print("handoff lock: " + why, file=sys.stderr); sys.exit(2)
try:
    d = json.load(sys.stdin); tool = d.get("tool_name"); ti = d.get("tool_input") or {}
    if tool not in ("Read", "Glob", "Grep"): no("%s is not allowed. This is read only" % tool)
    p = ti.get("file_path") or ti.get("path") or ""
    if tool == "Read" and not p: no("no file named")
    full = os.path.realpath(os.path.join(HQ, os.path.expanduser(p)))
    pat = str(ti.get("pattern") or "") if tool == "Glob" else str(ti.get("glob") or "") if tool == "Grep" else ""
    if ".." in pat or pat.startswith(("/", "~")): no("that pattern can leave the folder")
    if COPY and (full == COPY or full.startswith(COPY + os.sep)): sys.exit(0)
    if full != HQ and not full.startswith(HQ + os.sep): no("that is outside HQ")
    parts = os.path.relpath(full, HQ).lower().split(os.sep)
    if CLOSED & set(parts) or parts[0] == "hq": no("that folder is closed")
    if tool in ("Glob", "Grep"):
        if full == HQ: no("search one folder at a time, e.g. System or Life. A search of all of HQ would reach closed folders")
        def cant(e): no("a folder under there can't be checked. Search a smaller folder")
        for _, ds, _ in os.walk(full, onerror=cant):
            if CLOSED & {x.lower() for x in ds}: no("there is a closed folder somewhere under that one. Search a smaller folder")
    sys.exit(0)
except SystemExit: raise
except Exception as e: no("check failed (%s)" % type(e).__name__)
