#!/usr/bin/env python3
"""House rules check. Blocks long dashes in notes Claude writes, so notes read like a person wrote them.
Add your own rules here if you want them enforced. Exit 2 = block with feedback. Exit 0 = allow."""
import sys, json
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
ti = data.get("tool_input", {}) or {}
path = ti.get("file_path", "") or ""
if not path.endswith((".md", ".mdc")) or "/_attachments/" in path or "/System/Archive/" in path:
    sys.exit(0)
texts = [ti.get("content", ""), ti.get("new_string", "")] + [e.get("new_string", "") for e in ti.get("edits", []) or []]
text = "\n".join(t for t in texts if t)
if "\u2014" in text:
    print("House rules: long dash found. Use a hyphen in titles, or a comma, colon or brackets in prose. File: " + path, file=sys.stderr)
    sys.exit(2)
sys.exit(0)
