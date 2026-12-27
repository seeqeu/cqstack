#!/usr/bin/env python3
"""UserPromptSubmit hook. If the owner might be correcting something, asks for one written lesson. Saves none of their words.
The filter, the words and the log live in .agents/guards/lessons.py, shared with Codex. Never blocks."""
import json, os, sys
try:
    sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".agents", "guards"))
    from lessons import hook
    said = hook(json.load(sys.stdin))
    if said: print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": said}}))
except Exception: pass
sys.exit(0)
