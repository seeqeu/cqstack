#!/usr/bin/env python3
"""Give Claude Code one reminder if a code change appears to lack a review.

The transcript gives us hints, not proof of approval. A malformed transcript
or a second Stop after the reminder must let Claude finish.
"""
import datetime
import json
import os
import re
import sys

CODE = r"\.(py|js|mjs|cjs|ts|tsx|jsx|css|html|swift|sh|zsh|sql|rb|go|rs)\b"
SHELL_EDIT = re.compile(
    rf">>?\s*[\"']?[^\s\"'|&;]+{CODE}|sed -i[^|;]*{CODE}|"
    rf"open\([^)]*{CODE}[^)]*[\"'][wa]|write_text"
)
BIG = re.compile(
    r"\b(money|invoice\w*|pric(e|es|ing)|pay(ment|ments|ing)?|tax|loan|customers?|"
    r"emails?|send|publish|public|go(es)? live|deploy|quotes?|contracts?|delet\w+|codex|other ai)\b",
    re.I,
)
TEMP = re.compile(r"(^|[\s\"'=])(/private)?/(tmp|var/folders)/|/scratchpad/|\$TMPDIR|mktemp")
INJECTED = re.compile(
    r"\s*(Another Claude session sent|Base directory for this skill|\[Request interrupted|"
    r"<(task-notification|agent-message|system-reminder|side-sessions-event|ci-monitor-event)|"
    r"\[SYSTEM NOTIFICATION|Stop hook feedback)"
)
STATE = os.environ.get("HQ_HANDOFF_STATE") or os.path.expanduser("~/.cqstack/handoff")


def words(content):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    return " ".join(part.get("text", "") for part in content
                    if isinstance(part, dict) and part.get("type") == "text")


def edit_location(event, name, inputs):
    """The builder's edits are in its own transcript, so use its brief."""
    if name in ("Agent", "Task") and "builder" in str(inputs.get("subagent_type")):
        return str(inputs.get("prompt") or "builder")
    path = str(inputs.get("file_path") or "")
    command = str(inputs.get("command") or "")
    if TEMP.search(path or command) and not os.environ.get("HQ_CHECKS_COUNT_TEMP"):
        return ""
    if name in ("Edit", "Write", "MultiEdit") and re.search(CODE + "$", path):
        return path
    if name == "Bash" and "/review-" not in command and SHELL_EDIT.search(command):
        return str(event.get("cwd") or "") + "/ " + command
    return ""


def look(lines):
    """Find the latest request, its edits and a subsequent reviewer call."""
    request = ""
    changed_at = None
    places = []
    reviewer = ""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("isCompactSummary") or event.get("isSidechain") or event.get("parent_tool_use_id"):
            continue
        attachment = event.get("attachment") or {}
        if attachment.get("type") == "queued_command" and not event.get("isMeta"):
            addition = words(attachment.get("prompt"))
            if not re.match(r"\s*(<|\[SYSTEM|Another Claude)", addition):
                request += "\n" + addition
            continue
        content = (event.get("message") or {}).get("content")
        parts = [item for item in content if isinstance(item, dict)] if isinstance(content, list) else []
        if event.get("type") == "user":
            results = [part for part in parts if part.get("type") == "tool_result"]
            if any(part.get("is_error") and part.get("tool_use_id") == reviewer for part in results):
                reviewer = ""
            if results or event.get("isMeta") or event.get("isSynthetic"):
                continue
            prompt = words(content)
            if prompt.strip() and not INJECTED.match(prompt):
                request = prompt
                changed_at = None
                places = []
                reviewer = ""
            continue
        if event.get("type") != "assistant":
            continue
        for part in parts:
            if part.get("type") != "tool_use":
                continue
            inputs = part.get("input") or {}
            name = part.get("name")
            if name in ("Agent", "Task") and inputs.get("subagent_type") == "reviewer":
                reviewer = part.get("id") or "called"
                continue
            place = edit_location(event, name, inputs)
            if place:
                timestamp = event.get("timestamp", "").replace("Z", "+00:00")
                try:
                    changed_at = datetime.datetime.fromisoformat(timestamp).timestamp()
                except ValueError:
                    changed_at = float("inf")
                places.append(place)
                reviewer = ""
    return request, changed_at, places, bool(reviewer)


def other_ai(changed_at, places):
    """Only a completed Codex round on this project after its last edit counts."""
    try:
        with open(os.path.join(STATE, "done.jsonl"), encoding="utf-8") as log:
            for line in log.read().splitlines()[-50:]:
                result = json.loads(line)
                root = result.get("root")
                if not root or result.get("to") != "codex" or result.get("at", 0) < changed_at:
                    continue
                for path in {root, re.sub(r"^/private(?=/)", "", root)}:
                    if any(path + "/" in p + "/" or path + " " in p + " " for p in places):
                        return True
    except (OSError, ValueError):
        return False
    return False


def need(request, changed_at, places, reviewed):
    if changed_at is None:
        return ""
    reminders = []
    if not reviewed:
        reminders.append("You changed code and no fresh `reviewer` has checked it since the last "
                         "change. Freeze a copy with .agents/review/scratch.py and run the reviewer.")
    if BIG.search(request) and not other_ai(changed_at, places):
        reminders.append("This request may require a second AI. Check AGENTS.md. If required, "
                         "wait for the current pass or load the handoff skill and run handoff.py now.")
    if reminders:
        reminders.append("Respect the user's permissions. Say which checks are still open.")
    return " ".join(reminders)


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        if not data.get("stop_hook_active") and not os.environ.get("HQ_HANDOFF"):
            with open(data["transcript_path"], encoding="utf-8") as transcript:
                reason = need(*look(transcript))
            if reason:
                print(json.dumps({"decision": "block", "reason": reason}))
    except (OSError, KeyError, ValueError, TypeError, AttributeError):
        pass
