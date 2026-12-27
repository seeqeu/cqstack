#!/usr/bin/env python3
"""A throwaway copy of a build for the reviewer, so a check that rewrites files can't change the real work.

  scratch.py make PROJECT     copies PROJECT from disk, including uncommitted work. Prints the copy's path
  scratch.py notes NOTE...    freezes notes from the vault, so every checker reads the same words. Prints the copy's path
  scratch.py code COPY        a short code for the original files in this copy. Two copies of the same thing have the same code
  scratch.py verify COPY      says if the real project changed since the copy was made. Exit 3 if it did

What it does and doesn't do:
  - files git ignores aren't copied, and neither are common secret files (.env, keys, credentials.json), even if git knows them
  - links are never copied or followed, because one could lead back to the real files. A build that needs them won't run in the copy
  - no git history comes along, so nothing old does either, and there's nothing to push. Git must be installed, even for a project outside a repository
  - verify reports changes to included files. It cannot prevent them or detect reads
From cqstack."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", ".DS_Store"}

SECRET = re.compile(r"(^|/)(\.env(?!\.(example|sample|template)$)(\..*)?|id_(rsa|dsa|ecdsa|ed25519)|[^/]*\.(pem|key|p12|pfx)|credentials\.json|\.netrc)$", re.I)
MOST = 20000      # files. More than this is probably the wrong folder

def stop(why): print("SCRATCH STOPPED: " + why); sys.exit(1)

LENT = {}
def git(root, *a):
    r = subprocess.run(["git", *LENT.get(root, ["-C", root]), *a], cwd=root, capture_output=True, text=True)
    if r.returncode: stop("git %s: %s" % (a[0], r.stderr.strip()[:200]))
    return r.stdout

def names(root, *a): return sorted({n for n in git(root, "ls-files", "-z", *a).split("\0") if n and not SKIP & set(n.split("/")) and not SECRET.search(n) and not {"private", "__offlimits"} & set(n.lower().split("/"))})

def ready(root):
    """Git reads the ignore rules. A folder that isn't in git gets a throwaway git folder somewhere else, so the rules work the same there."""
    r = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode == 0:
        if os.path.realpath(r.stdout.strip()) != root: stop("give the project's top folder")
        return
    d = tempfile.mkdtemp(prefix="lent-"); subprocess.run(["git", "init", "-q", "--bare", d], check=True, capture_output=True); LENT[root] = ["--git-dir", d, "--work-tree", root]

def head(root):
    r = subprocess.run(["git", *LENT.get(root, ["-C", root]), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True, text=True); return r.stdout.strip() if r.returncode == 0 else ""

def mark(root, n):
    p = os.path.join(root, n)
    if os.path.islink(p): return "link"
    if os.path.realpath(os.path.dirname(p)) != os.path.dirname(p): return "link above"      # a folder on the way is a link. Don't read through it
    if not os.path.isfile(p): return "gone"
    return "%s %o" % (hashlib.sha256(open(p, "rb").read()).hexdigest(), os.stat(p).st_mode & 0o777)

def state(root):
    if root not in LENT: ready(root)
    every = names(root, "-co", "--exclude-standard"); hidden = {}
    if len(every) > MOST: stop("that folder has more than %d files. Give one project's folder" % MOST)
    for n in names(root, "-oi", "--exclude-standard"):
        try: s = os.lstat(os.path.join(root, n)); hidden[n] = [s.st_mtime_ns, s.st_size]
        except OSError: pass
    return {"root": root, "head": head(root), "files": {n: mark(root, n) for n in every}, "ignored": hidden}

def make(project):
    root = os.path.realpath(project)
    if not os.path.isdir(root): stop("no folder at " + project)
    if os.path.isfile(os.path.join(root, ".claude/skills/cq-mode/SKILL.md")): stop("that's the vault itself. Notes don't need a copy, read them where they are")
    before = state(root)
    box = tempfile.mkdtemp(prefix="review-"); copy = os.path.join(box, os.path.basename(root))
    os.makedirs(copy)
    for n, m in before["files"].items():
        if m == "gone" or m.startswith("link") or SECRET.search(n): continue
        b = os.path.join(copy, n); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(os.path.join(root, n), b, follow_symlinks=False)
    left = [n for n, m in before["files"].items() if m.startswith("link")]
    if state(root) != before: stop("the project changed while it was being copied. Someone is working in it. Try again")
    json.dump(before, open(os.path.join(box, "before.json"), "w"))
    print(copy); print("code: " + code(copy))
    if left: print("links, not copied: " + ", ".join(left))

VAULT = os.path.realpath(os.environ.get("HQ_VAULT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SHUT = {"private", "hq", "__offlimits", ".git", "worktrees"}
def notes(paths):
    """Same kind of box as a build copy. Closed folders are refused, links too."""
    box = os.path.realpath(tempfile.mkdtemp(prefix="review-")); copy = os.path.join(box, "notes"); was = {}
    for p in paths:
        full = os.path.realpath(os.path.join(VAULT, p)); n = os.path.relpath(full, VAULT); parts = {x.lower() for x in n.split(os.sep)}
        if n.startswith("..") or SHUT & parts or SECRET.search(n) or not os.path.isfile(full) or os.path.islink(os.path.join(VAULT, p)): stop("that isn't a note a checker can have: " + p)
        b = os.path.join(copy, n); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(full, b); was[n] = mark(VAULT, n)
        if mark(copy, n) != was[n]: stop("that note changed while it was being copied. Try again: " + p)
    json.dump({"notes": was, "root": VAULT}, open(os.path.join(box, "before.json"), "w")); print(copy); print("code: " + code(copy))

def code(copy):
    """Only the files that came from the real thing. A diff or pictures added to the copy afterwards don't change it."""
    f = os.path.join(os.path.dirname(os.path.realpath(copy)), "before.json")
    if not os.path.isfile(f): stop("that isn't a copy this script made")
    was = json.load(open(f)); h = hashlib.sha256()
    for n in sorted(was.get("notes") or was["files"]):
        p = os.path.join(os.path.realpath(copy), n)
        if os.path.isabs(n) or ".." in n.split(os.sep) or os.path.realpath(os.path.dirname(p)) != os.path.dirname(p): stop("copy contains a path outside the project")
        h.update(n.encode() + b"\0" + (open(p, "rb").read() if os.path.isfile(p) and not os.path.islink(p) else b"not here") + b"\0")
    return h.hexdigest()[:10]

def verify(copy):
    f = os.path.join(os.path.dirname(os.path.realpath(copy)), "before.json")
    if not os.path.isfile(f): stop("that isn't a copy this script made")
    was = json.load(open(f))
    if "notes" in was:
        diff = sorted(n for n, m in was["notes"].items() if mark(was["root"], n) != m)
        if diff: print("NOTES CHANGED SINCE THE COPY: " + ", ".join(diff)); sys.exit(3)
        print("notes unchanged since the copy"); return
    now = state(was["root"])
    diff = sorted(n for n in set(was["files"]) | set(now["files"]) if was["files"].get(n) != now["files"].get(n))
    quiet = sorted(n for n in set(was["ignored"]) | set(now["ignored"]) if was["ignored"].get(n) != now["ignored"].get(n))
    if quiet: print("ignored files that moved (could be someone using the app): " + ", ".join(quiet[:10]))
    if was["head"] != now["head"]: print("REAL PROJECT CHANGED: it is on a different commit")
    if diff: print("REAL PROJECT CHANGED: " + ", ".join(diff[:20]))
    if diff or was["head"] != now["head"]: sys.exit(3)
    print("real project untouched" + (", apart from the ignored files above" if quiet else ""))

if len(sys.argv) > 2 and sys.argv[1] == "notes": notes(sys.argv[2:]); sys.exit(0)
if len(sys.argv) == 3 and sys.argv[1] == "code": print(code(sys.argv[2])); sys.exit(0)
if len(sys.argv) != 3 or sys.argv[1] not in ("make", "verify"): stop("use: scratch.py make PROJECT | notes NOTE... | code COPY | verify COPY")
(make if sys.argv[1] == "make" else verify)(sys.argv[2])
