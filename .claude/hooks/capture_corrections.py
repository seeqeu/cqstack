#!/usr/bin/env python3
"""UserPromptSubmit hook: when [Owner] pushes back, log a short line for the Upgrade Lab.

Only [Owner]'s own typed words count. Anything the harness injects (task
notifications, system reminders, slash-command output, pasted blocks) is
skipped: on 23 Nov 2026 four of eight logged entries were subagent
notifications whose text happened to contain a cue word, which fed the
Upgrade Lab noise it then read as feedback. Never blocks.
"""
import sys, json, re, os, datetime

# Blocks the harness injects. None of these are [Owner] typing.
SYSTEM_TAGS = ("task-notification", "system-reminder", "side-sessions-event",
               "ci-monitor-event", "local-command-stdout", "local-command-stderr",
               "command-name", "command-message", "command-args", "bash-stdout",
               "bash-stderr", "user-memory-input", "pasted_content",
               "function_results", "tool_use_error", "artifact comment sent to claude")

CUES = (r"\b(no[,.!]|nah|wrong|not what i|i said|i meant|too long|too much|stop|"
        r"don'?t|wtf|jesus|fuck|why did you|you missed|that's not|thats not|again\?)")



try:
    d = json.load(sys.stdin)
    t = (d.get("prompt") or "").strip()

    # 1. Drop whole system blocks, closed ones first, so a paste's contents
    #    can't trigger a cue while [Owner]'s own words around it still can.
    for tag in SYSTEM_TAGS:
        t = re.sub(rf"<{re.escape(tag)}\b[^>]*>.*?</{re.escape(tag)}>", " ", t,
                   flags=re.I | re.S)
    t = t.strip()

    # 2. Any system tag still present means an unclosed or truncated injected
    #    block. [Owner] does not type these, so the whole prompt is skipped.
    if any(f"<{tag}" in t.lower() for tag in SYSTEM_TAGS):
        sys.exit(0)

    # 3. Real pushback is short and typed. A wall of text is machine output or
    #    a dump, not feedback.
    if not t or len(t) > 2000:
        sys.exit(0)

    if re.search(CUES, t, re.I):
        t = re.sub(r"\d[\d -]{6,}\d", "[number]", t)   # never keep long numbers
        t = re.sub(r"\s+", " ", t)[:200]
        root = os.environ.get("CLAUDE_PROJECT_DIR", ".")
        p = os.path.join(root, "System/Findings/corrections.md")
        if os.path.isdir(os.path.dirname(p)):
            new = not os.path.exists(p)
            with open(p, "a") as f:
                if new:
                    f.write("# corrections\n\n**Type:** log · **Written by:** a hook, "
                            "automatically · **Read by:** the Upgrade Lab\n\n[Owner]'s "
                            "pushback, captured as it happens (first 200 characters, "
                            "long numbers removed).\n\n")
                f.write(f"- {datetime.date.today().isoformat()}: {t}\n")
except Exception:
    pass
sys.exit(0)
