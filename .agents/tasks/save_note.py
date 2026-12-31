#!/usr/bin/env python3
"""Save one note to your private GitHub repo from a cloud task. One note, one commit, one push.

  save_note.py new  DRAFT PATH          a brand new note. If PATH is taken, -2, -3... is added
  save_note.py add  DRAFT PATH BASE     an older note you added lines to. BASE is the copy you started from
  save_note.py map  DRAFT BASE          System/OneDrive Map.md, the one note that may be rewritten
  save_note.py move OLD_PATH NEW_PATH BASE   an Inbox note to its home, same file name, 10 in 12 hours at most

Put your repo in repo.txt beside this script first, as owner/name. It checks the address
matches, for reading and for sending. It can't tell a private repo from a public one, so check that yourself.
Run it from the top of a throwaway clone, never your real HQ folder: a refused push resets
the whole clone, and any other edits in it go. DRAFT and BASE live outside the clone. Never edit the clone by hand.
Exit 0 saved. Exit 2 refused, nothing saved. Exit 4 the note changed on GitHub: start again from the
fresh copy now in the clone. Exit 5 GitHub refused the push 3 times, nothing saved.
Exit 6 GitHub stopped answering partway, so it may have saved. Keep the draft. The same command, run once
more later from a fresh clone, is safe: it can tell if the first one landed
(a move is refused instead: look at both places).
"""
import fcntl, hashlib, os, re, subprocess, sys, time, unicodedata

DASHES = ("\u2014", "\u2013")
MAP = "System/OneDrive Map.md"
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo.txt")
LABEL = (r"(?i:(?<![A-Za-z])(?:password|passcode|passphrase|passwd|pwd|pw|secret|recovery[ _-]?codes?|backup[ _-]?codes?|"
         r"(?:api|secret|access|private)[ _-]?key|token|client[ _-]?secret)s?(?![A-Za-z]))")
GAP = r"(?:(?: for)? [\w .]{1,30}(?=[:=]))?(?:[\s*_`\"'|:=-]|\bis\b)+"
# letters and digits together, or a capital in the middle, 6 or more characters, and not a date
VALUE = r"(?!(?i:icloud|github|bitwarden|onedrive|1password|lastpass)\b)(?!\d{4}-\d\d-\d\d\b)(?=[^\s|]*[A-Za-z])(?=[^\s|]*(?:\d|[a-z][A-Z]))[^\s|]{6,}"
SECRETS = [r"-----BEGIN [A-Z ]*PRIVATE KEY", r"\bgh[pousr]_[A-Za-z0-9]{20,}", r"\bgithub_pat_\w{20,}", r"\bglpat-[\w-]{10,}",
           r"\bsk-(?=[\w-]*\d)(?=[\w-]*[A-Z])[\w-]{20,}", r"\bsk-[a-z0-9]{24,}\b", r"\bAKIA[0-9A-Z]{16}\b",
           r"\bxox[abprs]-[\w-]{10,}", r"\bAIza[0-9A-Za-z_-]{30,}", r"\beyJ[\w-]{10,}\.[\w-]{10,}\.",
           r"\b[srp]k_(?:live|test)_\w{10,}", r"(?i)\bbearer\s+[\w.~+/-]{20,}", r"\w+://[^\s/:@]+:[^\s/@]+@",
           LABEL + GAP + VALUE,
           r"(?i:\b(?:password|passcode|passphrase|passwd|pwd))[*_`\"' ]*[:=|][\s*_`\"'|]*\d{4,}\b",
           r"(?i:\bpin(?: (?:code|number))?)[*_`\"' ]*(?:[:=| -]|\bis\b)+[\s*_`\"'|]*(?!20\d\d\b)\d{4,8}\b",
           r"(?i:\b(?:tfn|tax file (?:number|no)))\b\D{0,12}\d{3}[ -]?\d{3}[ -]?\d{2,3}\b",
           r"(?i:\babn)\b\D{0,12}\d{2}[ -]?\d{3}[ -]?\d{3}[ -]?\d{3}\b",
           r"(?i:\bbsb)\b\D{0,12}\d{3}[ -]?\d{3}\b",
           r"(?i:\b(?:account|acct|acc))\b(?: number| no\.?)?\W{0,6}(?!\d{4}-\d\d-\d\d(?!\d))\d(?:[ -]?\d){5,}"]
TRIES = 3


class Stop(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def git(*a, ok=True):
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=off", *a], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        r = subprocess.CompletedProcess(a, 124, "", "timed out")
    if ok and r.returncode:
        raise Stop(2, "git %s failed: %s" % (a[0], r.stderr.strip()[-200:]))
    return r


def path_ok(p):
    parts = p.split("/")
    if p.startswith("/") or "\\" in p or any(x in ("", ".", "..") for x in parts):
        raise Stop(2, "bad path")
    if any(x.lower() == "private" or x.startswith(".") for x in parts):
        raise Stop(2, "that folder is off limits here")
    if re.search(r'[:*?"<>|\x00-\x1f]', p) or any(x != x.strip() or x.endswith(".") or x.startswith("~$") or "_vti_" in x
                                                       or re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", x) for x in parts):
        raise Stop(2, "that name won't work on every device")
    if not p.endswith(".md"):
        raise Stop(2, "only .md notes")
    here = "."
    for x in parts[:-1]:
        here = os.path.join(here, x)
        if os.path.islink(here):
            raise Stop(2, "the path goes through a link")
        if not os.path.isdir(here):
            raise Stop(2, "folder doesn't exist: " + "/".join(parts[:-1]))
    if os.path.islink(p):
        raise Stop(2, "the path is a link")
    if git("check-ignore", "-q", "--", p, ok=False).returncode == 0:
        raise Stop(2, "git ignores that path, so the note would be lost")


def taken(p):
    want = unicodedata.normalize("NFC", os.path.basename(p)).lower()
    d = os.path.dirname(p) or "."
    return any(unicodedata.normalize("NFC", n).lower() == want for n in os.listdir(d))


def read(p):
    try:
        with open(p, encoding="utf-8", newline="") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Stop(2, "can't read %s (%s)" % (os.path.basename(p), type(e).__name__))


def outside(p):
    if (os.path.realpath(p) + "/").startswith(os.path.realpath(".") + "/"):
        raise Stop(2, "keep drafts outside the clone")


def card(l):
    """True if the line holds a number that passes the card check sum."""
    l = re.sub(r"https?://[^\s)>|]+", " ", l)  # long numbers in web links set it off
    for m in re.finditer(r"(?<![\w.-])[2-6]\d{3}(?:[ -]?\d){10,12}(?![\w-]|\.\d)", l):
        d = [int(c) for c in m.group() if c.isdigit()][::-1]
        if len(set(d)) > 1 and sum(d[::2]) % 10 == -sum(sum(divmod(2 * x, 10)) for x in d[1::2]) % 10:
            return True
    return False


PASS = r"(?i:(?<![A-Za-z])(?:password|passcode|passphrase|passwd|pwd|pw)s?(?![A-Za-z]))"
FINE = set("""bitwarden keychain icloud apple none null blank unknown changed reset stored saved stays kept lives same see ask
hidden removed redacted not needed required optional manager github tbd n/a yes no done""".split())
CODES = r"(?i:(?:recovery|backup)[ _-]?codes?|passwords?|passcodes?|pins?|secrets?)"
CODE = r"(?=[\w -]*(?:\d|[A-Z]{4}))[A-Za-z0-9]{3,}(?:[ -][A-Za-z0-9]{3,})*"


def one_word(l):
    """Password: sunflower. One or two plain words after the label, none of them harmless."""
    m = re.search(PASS + r"[^:=|\n]{0,30}[:=|][\s*_`\"'|]*([^\s|*`\"']{5,})[\s*_`\"'|]*$", l)
    return bool(m) and m.group(1).lower().strip(".,") not in FINE and not re.fullmatch(r"[\d.,-]*|\[\[.*", m.group(1))


def secret_in(l):
    return card(l) or one_word(l) or any(re.search(s, l) for s in SECRETS)


def blocks(lines):
    """Lines that are only risky because of the heading, label or table column above them."""
    out, cols, under = [], None, False
    for n, l in enumerate(lines, 1):
        cells = [c.strip(" *_`") for c in l.strip().strip("|").split("|")] if l.count("|") >= 2 else None
        if cells is None:
            cols = None
        elif cols is None:
            cols = [i for i, c in enumerate(cells) if re.fullmatch(CODES, c)]
        elif any(i < len(cells) and len(cells[i]) > 3 and cells[i].lower() not in FINE
                 and not re.fullmatch(r":?-+:?", cells[i]) for i in cols):
            out.append(n)
        s = l.strip()
        if re.fullmatch(r"(?:#+ *|[*_]+)?[\w ]{0,30}?" + CODES + r"[*_: ]*", s) and s:
            under = True
        elif under and s:
            if re.fullmatch(r"(?:[-*>] *|\d+[.)] +)?[`*]*" + CODE + r"[`*]*", s):
                out.append(n)
            else:
                under = False
    return out


def check_name(p):
    if any(d in p for d in DASHES):
        raise Stop(2, "the file name has an em-dash or en-dash")
    if secret_in(p):
        raise Stop(2, "the file name looks like it holds a secret. Don't print it")
    if max(len(x.encode()) for x in p.split("/")) > 240 or len(p) > 350:
        raise Stop(2, "the file name is too long")


def check_lines(lines):
    dash = [str(n) for n, l in enumerate(lines, 1) if any(d in l for d in DASHES)]
    secret = [str(n) for n, l in enumerate(lines, 1) if secret_in(l)]
    secret = [str(n) for n in sorted({int(x) for x in secret} | set(blocks(lines)))]
    why = []
    if dash:
        why.append("em-dash or en-dash on added line " + ", ".join(dash))
    if secret:
        why.append("possible secret on added line %s. Don't print those lines anywhere" % ", ".join(secret))
    if why:
        raise Stop(2, "; ".join(why))


def added(old, new):
    """Every old line must still be there, in order. Gives back the new ones."""
    out, i, o = [], 0, old.splitlines()
    for l in new.splitlines():
        if i < len(o) and l == o[i]:
            i += 1
        else:
            out.append(l)
    if i != len(o):
        raise Stop(2, "an old line is missing or changed: line %d" % (i + 1))
    return out


def fetch():
    for i in range(TRIES):
        r = git("fetch", "-q", "origin", "main:refs/remotes/origin/main", ok=False)
        if r.returncode == 0:
            return True
        time.sleep(i)
    return False


def landed_already(mark):
    """The note's path if this exact save is already on GitHub, from an earlier try."""
    c = git("log", "-1", "--format=%H", "--fixed-strings", "--grep=Note-Save: " + mark, "origin/main").stdout.strip()
    if not c:
        return None
    p = [x for x in git("show", "--format=", "--name-only", "-z", c).stdout.split("\0") if x.strip()]
    return p[0].strip() if len(p) == 1 and os.path.isfile(p[0].strip()) else None


def right_place(url, home):
    """github.com, or a cloud container's own relay to it on this machine, or a plain folder (the tests)."""
    end = re.escape(home) + r"(\.git)?/?$"
    if re.match(r"(https://([^/@?#\\]*@)?github\.com/|(ssh://)?git@github\.com[:/])" + end, url, re.I):
        return True
    return bool(re.match(r"(https?://([^/@?#\\]*@)?(localhost|127\.0\.0\.1)(:\d+)?/|file:///|[./])(.*/)?" + end, url))


def fresh():
    home = read(REPO).strip()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", home):
        raise Stop(2, "put your private repo in .agents/tasks/repo.txt first, as owner/name")
    for way in ([], ["--push"]):      # git can read from one address and send to another
        for url in git("remote", "get-url", *way, "--all", "origin").stdout.split("\n")[:-1]:
            if not right_place(url, home):
                raise Stop(2, "this clone reads from or sends to somewhere that isn't " + home)
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != "main":
        raise Stop(2, "the clone isn't on main")
    if git("status", "--porcelain").stdout.strip():
        raise Stop(2, "the clone has edits in it. Nothing was touched")
    if not fetch():
        raise Stop(2, "GitHub isn't answering")
    if git("rev-list", "origin/main..HEAD").stdout.strip():
        raise Stop(2, "the clone has commits that were never pushed. Nothing was touched")
    git("merge", "-q", "--ff-only", "origin/main")


def once(cmd, a):
    fresh()
    if cmd in ("new", "add"):
        check_name(a[1])
    parts = {"new": lambda: [read(a[0]), a[1]], "add": lambda: [read(a[0]), a[1], read(a[2])],
             "map": lambda: [read(a[0]), read(a[1])], "move": lambda: a}[cmd]()
    mark = hashlib.sha256("\0".join([cmd, *parts]).encode()).hexdigest()[:20]
    done = landed_already(mark) if cmd != "move" else None
    if done:
        now = read(done)
        try:
            if cmd == "add":
                added(read(a[0]), now)  # every line of the draft is still there, in order
            if cmd == "add" or now == read(a[0]):
                return done
        except Stop:
            pass
        raise Stop(2, "this was saved earlier and changed since. Leave it as it is now: " + done)
    if cmd == "new":
        draft, path = a
        outside(draft)
        path_ok(path)
        text = read(draft)
        if not text.strip():
            raise Stop(2, "the draft is empty")
        check_lines(text.splitlines())
        stem, n = path[:-3], 2
        while taken(path):
            if os.path.isfile(path) and read(path) == text:
                return path
            path, n = "%s-%d.md" % (stem, n), n + 1
        write, gone, msg = (path, text), None, "Add "
    elif cmd in ("add", "map"):
        draft, path, base = a if cmd == "add" else (a[0], MAP, a[1])
        outside(draft)
        outside(base)
        path_ok(path)
        if not os.path.isfile(path):
            raise Stop(2, "no such note on GitHub: " + path)
        text, was = read(draft), read(base)
        if read(path) != was:
            raise Stop(4, "the note changed on GitHub. Start again from the fresh copy in the clone")
        if cmd == "add":
            new = added(was, text)
            if not any(l.strip() for l in new):
                raise Stop(2, "nothing was added")
        else:
            if len(text) < len(was) / 2:
                raise Stop(2, "the new map is less than half the size of the old one")
            new = [l for l in text.splitlines() if l not in was.splitlines()]
        check_lines(new)
        if text == was:
            raise Stop(2, "nothing changed")
        write, gone, msg = (path, text), None, "Update "
    else:
        old, path, base = a
        outside(base)
        path_ok(old)
        path_ok(path)
        if git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
            raise Stop(2, "run git fetch --unshallow first")
        # counted from GitHub's history, so a fresh clone can't reset it
        if len(git("log", "--since=12 hours ago", "--format=%h", "--fixed-strings", "--grep=Note-Move: ", "origin/main").stdout.split()) >= 10:
            raise Stop(2, "10 moves already in the last 12 hours")
        if not old.startswith("Inbox/") or path.startswith("Inbox/"):
            raise Stop(2, "only moves out of Inbox")
        if os.path.basename(old) != os.path.basename(path):
            raise Stop(2, "keep the file name the same")
        if os.path.basename(old).lower() == "needs your yes.md":
            raise Stop(2, "that note never moves")
        if not os.path.isfile(old):
            raise Stop(2, "that Inbox note isn't on GitHub. It may have moved already, so look at both places. Nothing was done: " + old)
        if read(old) != read(base):      # a different note under the same name must not be filed by mistake
            raise Stop(4, "that Inbox note changed on GitHub since your copy. Read it again before you file it")
        if taken(path):
            raise Stop(2, "a note with that name is already there")
        write, gone, msg = None, old, "File "
    sent = False
    try:
        if write:
            with open(write[0], "w", encoding="utf-8", newline="") as f:
                f.write(write[1])
            git("add", "--", write[0])
        else:
            git("mv", "--", gone, path)
        seen = set(git("diff", "--cached", "--name-only", "--no-renames", "-z").stdout.split("\0")) - {""}
        if seen != {x for x in (path, gone) if x}:
            raise Stop(2, "the save would have touched other files")
        git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com",
            "commit", "-q", "-m", msg + os.path.basename(path), "-m", ("Note-Move: " if cmd == "move" else "Note-Save: ") + mark)
        sent = True
        mine = git("rev-parse", "HEAD").stdout.strip()
        if git("rev-parse", mine + "^").stdout != git("rev-parse", "origin/main").stdout:
            raise Stop(2, "something else changed the clone partway")
        git("push", "-q", "origin", mine + ":refs/heads/main", ok=False)
        # whatever the push said, only GitHub's own copy counts
        if not fetch():
            raise Stop(6, "GitHub stopped answering, so this may have saved. Keep the draft: " + path)
        if git("merge-base", "--is-ancestor", mine, "origin/main", ok=False).returncode == 0:
            return path
    except BaseException:
        if not sent:
            undo(path if write else None, None if cmd == "new" else (write and was))
        raise
    undo()
    return None


def undo(made=None, old=None):
    # the clone was clean and level with GitHub before this save, so this only drops this save
    r = git("reset", "-q", "--hard", "origin/main", ok=False)
    if not made:
        return
    if old is not None:
        if r.returncode:
            with open(made, "w", encoding="utf-8", newline="") as f:
                f.write(old)
    elif os.path.exists(made) and git("ls-files", "--", made, ok=False).stdout == "":
        os.remove(made)


def main(argv):
    need = {"new": 2, "add": 3, "map": 2, "move": 3}
    if len(argv) < 2 or need.get(argv[1]) != len(argv) - 2:
        print(__doc__)
        return 2
    cmd, a = argv[1], argv[2:]
    try:
        if os.path.realpath(git("rev-parse", "--show-toplevel").stdout.strip()) != os.path.realpath("."):
            raise Stop(2, "run this from the top of the clone")
        # one save at a time in a clone, from before the first look until the push or the undo ends
        lock = open(os.path.join(git("rev-parse", "--absolute-git-dir").stdout.strip(), "save-note.lock"), "w")
        for i in range(120):
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if i == 119:
                    raise Stop(2, "another save is still running")
                time.sleep(1)
        for _ in range(TRIES):
            path = once(cmd, a)
            if path:
                print("SAVED", path)
                return 0
        raise Stop(5, "GitHub refused the push 3 times")
    except Stop as e:
        print("MAY HAVE SAVED:" if e.code == 6 else "NOT SAVED:", e)
        return e.code
    except OSError as e:
        print("NOT SAVED: the disk refused it (%s)" % type(e).__name__)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
