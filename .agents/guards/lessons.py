#!/usr/bin/env python3
"""One way to learn from a correction, shared by Claude Code and Codex.

A hook hears that the owner might be correcting something. It never saves their words. It asks the lead to fix the thing and
write one plain line: what was wrong, and what to do next time. Both tools read those lines at the start of a session.
  lessons.py add "what was wrong" "what to do next time" [--where "every job"]
The line goes in System/Findings/corrections.md. If the tool's sandbox can't write there, the line waits in a private temp folder and goes in,
checked again, at the next message or session.
Tests: test_lessons.py next to this file."""
import datetime, fcntl, hashlib, json, os, re, stat, sys

HQ = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WAIT = os.environ.get("HQ_LESSONS_WAIT") or "/tmp/cqstack-lessons-%d-%s" % (os.getuid(), hashlib.sha256(HQ.encode()).hexdigest()[:8])
ARROW = " \u2192 next time: "
# Wide on purpose. A wrong guess costs one line of context, because nothing they typed is saved.
CUE = re.compile(r"\b(no[,.!](?! thank)|nah\b|(?<!what's )(?<!what is )wrong|can we (just )?(not|stop)\b|incorrect|not (what|how|right|true)|(i|we) (already )?(said|meant|told|asked)|too (long|short|much|big|small|formal|proper|wordy|many)|"
                 r"stop \w+ing|(^|[.,!?] ?|please )stop\b|nope\b|try again|that'?s not|not it\b|still (\w+ )?(sh+i+t+\w*|crap|rubbish|bad|wrong|off|broken|too|not)|sh+i+t+(ty|e)?\b|rubbish|crap\b|don'?t (?!know|worry|think|mind|have)|do not|from now on|wtf|jesus|fuck\w*|why (did|are|do) you|you('ve| have)? (missed|forgot|made|ignored|misunderstood)|"
                 r"consider the|looks? like (it'?s )?(a sales|an ad|ai)\b|looks? (cheap|bad|off|wrong)|confusing|makes no sense)", re.I)
MACHINE = re.compile(r"<(agent-message|cross-session-message|task-notification|side-sessions-event|ci-monitor-event|scheduled-task)\b|^\s*\[SYSTEM NOTIFICATION|^\s*Another Claude session sent|^\s*Permission granted for this exact command", re.I)
PASTE = re.compile(r"<(pasted_content|system-reminder|task-notification|local-command-\w+|command-\w+|bash-\w+)\b.*?</\1[^>]*>", re.I | re.S)
# A lesson never needs any of these. It says what to do, not whose number it was.
PRIVATE = re.compile(r"pass(word|code|phrase|key)|secret|api.?key|\b(access|api|auth|login) token|credential|\botp\b|\bpin\b|\btfn\b|\babn\b|\bbsb\b|account number|card number|recovery|seed phrase|\b(door|gate|alarm|access|entry) code|"
                     r"doctor|medic\w*|diagnos\w*|surgery|therap\w*|illness|pregnan\w*|cancer|anxiety|depress\w*|disease|hospital|\bhealth\b(?! check)|divorc\w*|\b(mum|dad|wife|husband)\b|mortgage|savings|home address|miscarr\w*|wi-?fi|salary|\bbalance\b(?! (the|between|of))|redundan\w*|employer|"
                     r"\b\d+\w? (\w+ ){1,2}(street|st|road|rd|avenue|ave|lane|crescent)\b|[\w.+-]+@[\w-]+|https?://|\$|(?<!\d)(?!20\d\d(?!\d))\d{3,}|\b(?=\w*\d)(?=\w*[a-z])\w{12,}\b|\d[ ,.-]\d", re.I)
# Any other capital inside a line is probably a name, so it's refused. This is a guess, not a promise.
KNOWN = {"Claude", "Code", "Codex", "Cursor", "HQ", "AI", "I", "README", "START", "HERE", "Todo", "Mac", "GitHub", "Git", "OneDrive", "Obsidian", "Python", "Node", "Chrome", "Full", "Loop", "Double", "Check", "Red", "Team", "Markdown", "PDF", "CSS", "HTML", "URL", "Australian", "English", "Sunday", "Monday", "Word", "Excel", "UX", "UI", "PM", "PMs", "SVG", "JSON", "API", "Figma", "British", "Owner"}
def named(s): return any(w not in KNOWN for w in re.findall(r"(?<=[^.!?:] )[A-Z][A-Za-z']*", s))

def heard(prompt):
    """True if a person's own words look like a correction."""
    if not isinstance(prompt, str) or os.environ.get("HQ_HANDOFF") or MACHINE.search(prompt): return False
    t = PASTE.sub(" ", prompt).replace("\u2019", "'").strip()
    return 0 < len(t) <= 2000 and bool(CUE.search(t))

def nudge():
    # The rule itself is in the rulebook. This is a reminder, so a miss here doesn't lose the lesson.
    me = os.path.join(HQ, ".agents", "guards", "lessons.py")
    return ("This message might be the owner correcting something. If it is: fix it, then before you finish write one line so both Claude and Codex remember it. "
            "Run: /usr/bin/python3 \"%s\" add \"what was wrong\" \"what to do next time\". Put it in your own plain words. Never quote them, and leave out names, numbers and anything private. Show them the line in your answer. "
            "If it isn't a correction, ignore this and don't mention it." % me)

def bad(s):
    if not isinstance(s, str) or not 8 <= len(s.strip()) <= 200: return "each part is one line, 8 to 200 characters"
    if any(ord(c) < 32 for c in s) or "\u2014" in s or "\u2013" in s or "\u2192" in s: return "one line each, with no long dashes or arrows"
    if PRIVATE.search(s) or named(s): return "that looks private, or has a name in it. Say what to do without the detail, and with no capitals after the first word"
    return ""

def add(wrong, nxt, where="every job", hq=HQ, waited=False):
    for s in (wrong, nxt, where + " " * 8):
        if bad(s): return False, "NOT SAVED: " + bad(s)
    p = os.path.join(hq, "System", "Findings", "corrections.md")
    if os.path.islink(p) or os.path.exists(p) and not os.path.isfile(p): return False, "NOT SAVED: corrections.md isn't a plain file"
    if not os.access(p if os.path.exists(p) else os.path.dirname(p), os.W_OK): 
        if waited: raise OSError("still can't write")
        return park(wrong, nxt, where)
    tidy = lambda s: re.sub(r"\s+", " ", s).strip().rstrip(".")
    body = "%s%s%s (%s)" % (tidy(wrong), ARROW, tidy(nxt), tidy(where))
    with open(p, "a+", encoding="utf-8", errors="replace") as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); t = f.read() or "# corrections\n\n"; f.write(t if not f.tell() else ""); line = "- %s: %s" % (datetime.date.today(), body)
        if waited and line in t.splitlines(): return True, "SAVED."
        same = [l for l in t.splitlines() if ARROW in l and l.split(ARROW)[1].rsplit(" (", 1)[0].lower() == tidy(nxt).lower()]
        f.write(("" if t.endswith("\n") else "\n") + line + "\n")
    return True, "SAVED. Show them this line in your answer: " + body + "." + (" This lesson has come up %d times now, so a note isn't working. Give it one home as a rule, a check or a script, and say so in upgrades.md." % (len(same) + 1) if same else "")

def shut(d): i = os.lstat(d); return stat.S_ISDIR(i.st_mode) and i.st_uid == os.getuid() and not i.st_mode & 0o077

def park(*parts):
    """This tool can't write in HQ. Leave the checked line where the next hook, which can, will pick it up."""
    try:
        os.makedirs(WAIT, mode=0o700, exist_ok=True)
        if not shut(WAIT): return False, "NOT SAVED: the waiting folder isn't private"
        with open(os.path.join(WAIT, "waiting.jsonl"), "a") as f: fcntl.flock(f, fcntl.LOCK_EX); f.write(json.dumps(parts) + "\n")
        return True, "SAVED. It goes into HQ at the next message or session. Show them this line in your answer: " + ARROW.join(parts[:2])
    except OSError: return False, "NOT SAVED: nowhere to write. Tell them the line in your answer."

def collect(hq=HQ):
    """Move waiting lines in, checked again. They stay put if anything goes wrong."""
    p = os.path.join(WAIT, "waiting.jsonl"); log = os.path.join(hq, "System", "Findings", "corrections.md")
    try:
        if not shut(WAIT) or os.path.islink(p) or not os.access(log if os.path.exists(log) else os.path.dirname(log), os.W_OK): return
        with open(p, "r+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            rows = f.read().splitlines(); done = 0
            for l in rows:
                try: parts = json.loads(l)
                except ValueError: parts = None
                if isinstance(parts, list) and len(parts) == 3 and all(isinstance(x, str) for x in parts): 
                    try: add(*parts, hq=hq, waited=True)
                    except OSError: break
                done += 1
            f.seek(0); f.truncate(); f.write("".join(l + "\n" for l in rows[done:]))
    except OSError: pass

def recent(n, hq=HQ, width=260):
    """The newest lessons, once each. Any other line is never read back."""
    try: rows = [l.strip()[2:] for l in open(os.path.join(hq, "System", "Findings", "corrections.md"), encoding="utf-8", errors="replace") if l.startswith("- ") and ARROW in l]
    except OSError: return []
    out = []; seen = set()
    for r in reversed(rows):
        k = r.split(ARROW)[1].rsplit(" (", 1)[0].lower()
        if k not in seen: seen.add(k); out.append(r if len(r) <= width else r[:width].rsplit(" ", 1)[0] + "...")
        if len(out) == n: break
    return out[::-1]

def hook(event):
    """For both tools' prompt hooks. What to tell the lead, or nothing."""
    if not isinstance(event, dict) or any(event.get(k) for k in ("agent_id", "agent_type", "subagent_id")): return ""
    if {x.casefold() for x in re.sub(r"^/private(?=/(var|tmp)/)", "", str(event.get("cwd") or "")).split(os.sep)} & {"private", "career"}: return ""
    p = event.get("prompt")
    if isinstance(p, str) and re.search(r"\bdouble[ -]?check", p, re.I): return ""      # Double Check writes nothing
    collect()
    return nudge() if heard(p) else ""

if __name__ == "__main__":
    a = sys.argv[1:]; where = "every job"
    if "--where" in a: i = a.index("--where"); where = (a[i + 1:i + 2] or [""])[0]; del a[i:i + 2]
    if len(a) != 3 or a[0] != "add": sys.exit('use: lessons.py add "what was wrong" "what to do next time" [--where "..."]')
    ok, said = add(a[1], a[2], where); print(said); sys.exit(0 if ok else 1)
