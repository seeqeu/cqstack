#!/usr/bin/env python3
"""House rules check for HQ. Blocks em-dashes and banned words in new text written by Claude.
Exit 2 = block with feedback. Exit 0 = allow."""
import sys, json, re
BANNED = ["delve","unlock","elevate","landscape","tapestry","game-changer","foster","utilize","synergy","ideate","learnings","utilise","utilize","socialise","leveraging","leveraged"]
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
problems = []
if "—" in text:
    problems.append("em-dash found: use a hyphen in titles, or a comma, colon or brackets in prose")
prose = re.sub(r"`[^`]*`", "", text)
for w in BANNED:
    if re.search(r"\b" + re.escape(w) + r"\b", prose, re.I):
        problems.append(f"banned word '{w}'" + (" (use 'findings')" if w == "learnings" else ""))
if problems:
    print("House rules: " + "; ".join(problems) + f". File: {path}", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
