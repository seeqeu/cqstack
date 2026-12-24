#!/usr/bin/env python3
"""A throwaway copy of a build for the reviewer, so a check that rewrites files can't change the real work.

  scratch.py make PROJECT     copies PROJECT as it is right now, saved or not. Prints the copy's path
  scratch.py verify COPY      says if the real project changed since the copy was made. Exit 3 if it did

What it does and doesn't do:
  - files git ignores aren't copied, and neither are common secret files (.env, keys, credentials.json), even if git knows them
  - links are never copied or followed, because one could lead back to the real files. A build that needs them won't run in the copy
  - no git history comes along, so nothing old does either, and there's nothing to push. It works without git too
  - it can't stop a reviewer that goes looking for the real folder. verify catches that afterwards
From cqstack, 24 Dec 2026."""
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

def names(root, *a): return sorted({n for n in git(root, "ls-files", "-z", *a).split("\0") if n and not SKIP & set(n.split("/"))})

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
    print(copy)
    if left: print("links, not copied: " + ", ".join(left))

def verify(copy):
    f = os.path.join(os.path.dirname(os.path.realpath(copy)), "before.json")
    if not os.path.isfile(f): stop("that isn't a copy this script made")
    was = json.load(open(f)); now = state(was["root"])
    diff = sorted(n for n in set(was["files"]) | set(now["files"]) if was["files"].get(n) != now["files"].get(n))
    quiet = sorted(n for n in set(was["ignored"]) | set(now["ignored"]) if was["ignored"].get(n) != now["ignored"].get(n))
    if quiet: print("ignored files that moved (could be someone using the app): " + ", ".join(quiet[:10]))
    if was["head"] != now["head"]: print("REAL PROJECT CHANGED: it is on a different commit")
    if diff: print("REAL PROJECT CHANGED: " + ", ".join(diff[:20]))
    if diff or was["head"] != now["head"]: sys.exit(3)
    print("real project untouched" + (", apart from the ignored files above" if quiet else ""))

if len(sys.argv) != 3 or sys.argv[1] not in ("make", "verify"): stop("use: scratch.py make PROJECT | verify COPY")
(make if sys.argv[1] == "make" else verify)(sys.argv[2])
