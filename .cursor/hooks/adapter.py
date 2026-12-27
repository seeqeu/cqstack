#!/usr/bin/env python3
"""Cursor adapter for the guards that are not about sending: note style, broken links,
lessons at the start of a session, and saving pushback. It turns Cursor's hook call into the
call the Claude Code hook scripts already understand, so there is one copy of each rule.
Use: adapter.py write | start | prompt      (22 Dec 2026)
write fails closed: if this script breaks, the write is refused."""
import ast, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
HOOKS = os.path.join(ROOT, ".claude", "hooks")
def out(d): print(json.dumps(d)); sys.exit(0)
def run(name, payload):
    p = subprocess.run([sys.executable, os.path.join(HOOKS, name)], input=json.dumps(payload), text=True,
                       capture_output=True, timeout=20, env=dict(os.environ, CLAUDE_PROJECT_DIR=ROOT))
    return p.returncode, (p.stdout or ""), (p.stderr or "")
def as_dict(v):
    if isinstance(v, dict): return v
    for f in (json.loads, ast.literal_eval):
        try:
            r = f(v)
            if isinstance(r, dict): return r
        except Exception: pass
    return {}
mode = sys.argv[1] if len(sys.argv) > 1 else ""
try: d = json.load(sys.stdin)
except Exception: d = None
if mode == "write":
    try:
        if d is None: out({"permission": "deny", "agent_message": "write guard: could not read the hook input, so the write is refused"})
        ti = as_dict(d.get("tool_input"))
        path = ti.get("file_path") or ti.get("path") or ""
        text = ti.get("content")
        if text is None: text = ti.get("new_string") or ti.get("contents") or ""
        if not path or not str(path).endswith((".md", ".mdc")): out({"permission": "allow"})
        for h in ("house_rules.py", "verify_refs.py"):
            rc, so, se = run(h, {"tool_input": {"file_path": path, "content": text}})
            if rc == 2:
                why = (se or so).strip()[:600]
                out({"permission": "deny", "user_message": why, "agent_message": "write guard: " + why})
        out({"permission": "allow"})
    except SystemExit: raise
    except Exception as e:
        out({"permission": "deny", "agent_message": "write guard failed (%s), so the write is refused" % type(e).__name__})
elif mode == "start":
    try:
        rc, so, se = run("session_start.py", {})
        # Cursor can't add context to a single message, so the correction rule is given once, here.
        lesson = "When the user corrects you: fix it, then before you finish write one line so every tool remembers it. Run: /usr/bin/python3 \"%s\" add \"what was wrong\" \"what to do next time\". Use your own plain words, with no quotes, names, numbers or anything private." % os.path.join(ROOT, ".agents", "guards", "lessons.py")
        out({"additional_context": (so.strip() + "\n\n" + lesson).strip(), "continue": True})
    except SystemExit: raise
    except Exception: out({"continue": True})
elif mode == "prompt":
    try:
        run("capture_corrections.py", {"prompt": (d or {}).get("prompt", "")})      # files any waiting lesson
    except SystemExit: raise
    except Exception: pass
    out({"continue": True})
out({"continue": True})
