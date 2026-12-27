"""Optional Codex Stop nudge. A transcript is a hint, never proof of review."""
import json
import os
import re
from pathlib import Path

CODE = re.compile(r"\.(py|js|mjs|cjs|ts|tsx|jsx|css|html|swift|sh|zsh|sql|rb|go|rs)$", re.I)
LIMIT = 2 * 1024 * 1024
REASON = ("A code patch may still need a review. Check the latest version against AGENTS.md. "
          "If already checked, do not repeat it. Respect the user's permissions and report open checks.")


def _pending(lines, turn):
    pending = False
    for line in lines:
        row = json.loads(line)
        data = row.get("payload", {})
        if row.get("type") == "response_item" and pending:
            if data.get("type") == "function_call" and data.get("name") == "spawn_agent":
                args = json.loads(data["arguments"])
                if args.get("agent_type") == "reviewer":
                    pending = False
            continue
        if row.get("type") != "event_msg":
            continue
        if data.get("type") in ("turn_started", "task_started"):
            pending = False
        if data.get("turn_id") != turn:
            continue
        if data.get("type") == "item_completed":
            item = data["item"]
            # Some versions omit the agent role. Avoid nudging twice in that case.
            if (item.get("type") == "CollabAgentToolCall" and item.get("tool") == "spawn_agent"
                    and item.get("status") == "completed"):
                pending = False
            if item.get("type") != "FileChange" or item.get("status") != "completed":
                continue
        elif data.get("type") == "patch_apply_end" and data.get("success") is True:
            item = data
        else:
            continue
        changes = item.get("changes")
        if isinstance(changes, dict) and any(CODE.search(name) for name in changes):
            pending = True
    return pending


def reminder(event):
    """No retry, no log, no copied transcript text. Ignore unsupported formats."""
    try:
        turn = event.get("turn_id")
        if (event.get("hook_event_name") != "Stop" or event.get("stop_hook_active") is not False
                or os.environ.get("HQ_HANDOFF") or not isinstance(turn, str) or not turn):
            return None
        path = Path(event["transcript_path"])
        if not path.is_absolute() or path.is_symlink() or not path.is_file():
            return None
        with path.open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, size - LIMIT))
            lines = stream.read(LIMIT).splitlines()
        if _pending(lines[1:] if size > LIMIT else lines, turn):
            return REASON
    except (OSError, KeyError, ValueError, TypeError, AttributeError, RecursionError):
        return None
    return None
