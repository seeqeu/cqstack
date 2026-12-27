"""Project-only adapter. No global config, saved prompts or approval grants."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / p) for p in (".codex", ".claude/hooks", ".agents/guards")]


def context(event, message):
    if message:
        return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
    return {}


def guard(data):
    # Only registered for MCP tools. Never return an allow decision.
    from send_policy import check
    name = data["tool_name"]
    args = data["tool_input"]
    parts = name.split("__", 2)
    if len(parts) != 3 or parts[0] != "mcp" or not all(parts) or not isinstance(args, dict):
        raise ValueError("Unexpected MCP payload")
    if check(parts[-1], args) == "allow":
        return {}
    return deny("cqstack blocked a connected action that may send or change something. Leave it for the owner.")


def deny(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
            "permissionDecision": "deny", "permissionDecisionReason": reason}}


def run(event, data):
    if data.get("hook_event_name") != event:
        raise ValueError("Unexpected hook event")
    if event == "PreToolUse":
        if data.get("tool_name") == "apply_patch":
            from note_checks import check_patch
            problem = check_patch(ROOT, data)
            return deny(problem) if problem else {}
        return guard(data)
    if os.getenv("HQ_HANDOFF") or data.get("agent_type") or data.get("agent_id"):
        return {}
    if event == "SessionStart":
        for file in ("corrections.md", "upgrades.md", "_index.md"):
            path = ROOT / "System" / "Findings" / file
            if path.resolve() != path:
                return {}
        os.environ["CLAUDE_PROJECT_DIR"] = str(ROOT)
        from session_start import show_lessons
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            show_lessons()
        return context(event, out.getvalue().strip())
    if event == "UserPromptSubmit":
        from loop_trigger import asked
        modes = asked(data.get("prompt", ""))
        said = []
        try:
            from lessons import hook
            said.append(hook(data))
        except Exception:
            pass  # A lesson must never suppress the requested workflow.
        if modes:
            said.append("Read the project file .claude/skills/cq-mode/SKILL.md "
                        "and follow the requested section before answering: " + ", ".join(modes))
        return context(event, "\n".join(s for s in said if s))
    if event == "Stop" and not data.get("stop_hook_active"):
        from review_reminder import reminder
        reason = reminder(data)
        if reason:
            return {"decision": "block", "reason": reason}
    return {}


if __name__ == "__main__":
    event = sys.argv[1]
    try:
        result = run(event, json.load(sys.stdin))
    except Exception:
        if event != "PreToolUse":
            raise
        result = deny("cqstack could not check this action. Leave it for the owner.")
    print(json.dumps(result))
