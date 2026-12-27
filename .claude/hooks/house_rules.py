#!/usr/bin/env python3
"""Shared note style check. Exit 2 blocks a Claude Code or Cursor edit."""
import json
import sys


def check(path, text):
    if (path.lower().endswith((".md", ".mdc")) and "/_attachments/" not in path
            and "/System/Archive/" not in path and "\u2014" in text):
        return "House rules: long dash found. Use a hyphen in titles or a comma in prose. File: " + path


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    ti = data.get("tool_input", {}) or {}
    texts = [ti.get("content", ""), ti.get("new_string", "")]
    texts += [e.get("new_string", "") for e in ti.get("edits", []) or []]
    issue = check(ti.get("file_path") or "", "\n".join(t for t in texts if t))
    if issue:
        print(issue, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
