#!/usr/bin/env python3
"""Counts things for the weekly review, so the AI isn't guessing. Reads only. Usage: weekly_review.py HQ_FOLDER"""
import json, datetime, os, re, shutil, subprocess, sys
HQ = sys.argv[1]; T = datetime.date.today(); WEEK = T - datetime.timedelta(days=7)
SKIP = {"Private", "HQ", "_attachments", "node_modules"}; OFF = "__offlimits"
DONE = re.compile(r"^System/Archive/|/archive/|recipe|grocer|shopping|meal", re.I)      # lists that were never meant to be ticked off, and things already put away
# The notes' own history. If you keep it somewhere else, set HQ_GIT to that folder
ELSE = next((p for p in (os.environ.get("HQ_GIT"),) if p and os.path.isdir(p)), None)
GIT = ["git", "-C", HQ] if os.path.exists(os.path.join(HQ, ".git")) else ["git", "--git-dir", ELSE, "--work-tree", HQ] if ELSE else None
if not GIT: sys.exit("no git history found for the notes, so there's nothing to compare. Run git init and make a first commit, or set HQ_GIT")
def git(*a): return subprocess.run([*GIT, *a], capture_output=True, text=True, check=True).stdout      # if git is broken, stop. Never report 0
def notes():
    for d, ds, fs in os.walk(HQ):
        ds[:] = sorted(x for x in ds if x not in SKIP and x != OFF and not x.startswith("."))
        if os.path.relpath(d, HQ) == "System/Lab": ds[:] = [x for x in ds if x != "runs"]
        for f in sorted(fs):
            if f.endswith(".md"): yield os.path.relpath(os.path.join(d, f), HQ)
LOST = []
def listed(p): return os.listdir(os.path.join(HQ, p)) if os.path.isdir(os.path.join(HQ, p)) else []
def text(p):
    try: return open(os.path.join(HQ, p), encoding="utf-8").read()
    except (OSError, UnicodeDecodeError): LOST.append(p); return ""
M = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
def days(s):
    out = []
    for y, m, d in re.findall(r"\b(20\d\d)-(\d\d)-(\d\d)\b", s): out.append((int(y), int(m), int(d)))
    for d, m, y in re.findall(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (20\d\d)\b", s): out.append((int(y), M[m.lower()], int(d)))
    ok = []
    for x in out:
        try: ok.append(datetime.date(*x))
        except ValueError: pass
    return ok
def show(title, rows, most=40):
    print("\n## %s: %d" % (title, len(rows)))
    for r in rows[:most]: print("- " + r)
    if len(rows) > most: print("- and %d more" % (len(rows) - most))
print("Counted %s. The week is %s to %s." % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), WEEK, T))
seen = {}
for l in git("-c", "core.quotepath=off", "log", "--since=" + str(WEEK), "--name-status", "--no-renames", "--format=").splitlines():
    k, _, p = l.partition("\t")
    if p and k[:1] in "AMD" and p.split("/")[0] not in SKIP | {".claude", ".agents", ".codex", ".cursor", ".obsidian"} and OFF not in p.split("/") and "/runs/" not in p: seen.setdefault(p, set()).add(k[0])
new = [p for p, k in seen.items() if "A" in k and os.path.exists(os.path.join(HQ, p))]; gone = [p for p, k in seen.items() if "D" in k and not os.path.exists(os.path.join(HQ, p))]
show("Files made this week", sorted(new)); show("Files changed this week, not made", sorted(p for p, k in seen.items() if k == {"M"})); show("Files gone this week", sorted(gone))
inbox = sorted(x for x in listed("Inbox") if not x.startswith(".")); show("Waiting in Inbox", [x + (" (stays here on purpose)" if x == "Needs Your Yes.md" else "") for x in inbox])
show("Open asks on Needs Your Yes", [l[6:300] for l in text("Inbox/Needs Your Yes.md").splitlines() if l.startswith("- [ ]")])
todo = text("System/Todo.md"); part = ""; rows = {}
for l in todo.splitlines():
    if l.startswith("# "): part = l[2:]
    elif l.startswith("- [ ]"): rows.setdefault(part, []).append(l[6:])
for k in ("To do", "Doing", "Needs review"): show("System/Todo.md, " + k, rows.get(k, []))
wait = rows.get("Needs review", []); print("\n## Of those needing review, waiting on a person and not an AI: %d of %d" % (sum(bool(re.search(r"reviewer: (?!Claude|Codex|Cursor)\w", x)) for x in wait), len(wait)))
folders = {}
for p in new: folders["/".join(p.split("/")[:2]) if p.count("/") > 1 else p.split("/")[0]] = folders.get("/".join(p.split("/")[:2]) if p.count("/") > 1 else p.split("/")[0], 0) + 1
show("New files by folder", ["%s: %d" % x for x in sorted(folders.items(), key=lambda x: -x[1])], 15)
old, stale, total = [], [], 0
for p in notes():
    total += 1; s = text(p); top = s[:1200]; d = days(top)
    if p not in ("System/Todo.md", "Inbox/Needs Your Yes.md") and not p.startswith("System/Lab/") and not DONE.search(p):
        for l in s.splitlines():
            if re.match(r"\s*- \[ \]", l):
                when = max(days(l) or d or [None], key=lambda x: x or datetime.date.min)
                if when and (T - when).days > 30: old.append("%s, %s: %s" % (when, p, "(not quoted, it's in Career)" if p.startswith("Career/") else l.strip()[6:160]))
    if not DONE.search(p) and re.search(r"\*\*Status:\*\*[^·\n]*\b(active|current|live|in progress)\b|^status:\s*(active|current|live)", top, re.M | re.I) and d and (T - max(d)).days > 90: stale.append("%s, last dated %s" % (p, max(d)))
show("Open to-dos dated over 30 days ago, leaving out recipes, shopping lists and archives", sorted(old)); show("Notes marked active with no date in the last 90 days", sorted(stale))
up = re.findall(r"^- (\d{1,2} \w{3} 20\d\d)", text("System/Findings/upgrades.md"), re.M); print("\n## Lines added to upgrades.md this week: %d" % sum(any(x >= WEEK for x in days(u)) for u in up))
runs = sorted(x[:10] for x in listed("System/Lab/runs") if re.match(r"20\d\d-\d\d-\d\d", x)); print("## Last Upgrade Lab run: " + (runs[-1] if runs else "none found"))
CONF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config.json")      # a sync log is only read if config.json names one
log = os.path.expanduser((json.load(open(CONF)) if os.path.exists(CONF) else {}).get("sync_log") or ""); tail = open(log).read().splitlines()[-4:] if os.path.exists(log) else []
print("\n## Backups"); print("- last sync lines: " + (" / ".join(tail) or "no sync log set")); print("- last saved to git: " + git("log", "-1", "--format=%cd", "--date=format:%Y-%m-%d %H:%M").strip()); print("- not saved to git yet: %d files" % len(git("status", "--short").splitlines())); print("- free disk space: %d GB" % (shutil.disk_usage(os.path.expanduser("~")).free // 10**9)); print("- notes in HQ: %d" % total); show("Files this script couldn't read, so counts may be short", sorted(set(LOST)))
