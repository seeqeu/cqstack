#!/usr/bin/env python3
"""PreToolUse hook: a note may not claim a file or note exists when it does not.

Written 24 Nov 2026 after a day where most mistakes were the same mistake:
stating what a file, folder, profile or section contained without looking.
Two of those were mechanically checkable and nothing checked them.

  - "~/Developer/Learnings/" was named in a rule that had never worked,
    because the folder had never existed. THIS HOOK CATCHES THAT.

So: every wikilink and every file path written into an HQ note must resolve.
Exit 2 blocks with the list. Exit 0 allows.

WHAT THIS CANNOT CATCH, and do not assume it does. It checks existence, not
meaning. Saying "the corrections hook is `.claude/hooks/house_rules.py`" passes
here, because that file exists: it is simply the wrong file (the corrections
hook is capture_corrections.py). Wrong-but-real references, stale counts, and
claims about what a page or profile contains all need a reader, not a hook.
That is the Reviewer's provenance check and the session-start recall.

Writing ABOUT something that is gone is normal and allowed: say so on the
line (retired, removed, deleted, superseded, gone, was, no longer, or ~~strike~~)
and the reference is skipped.
"""
import sys, json, os, re

HQ = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
HOME = os.path.expanduser("~")

# Lines explicitly about something that is not present right now, in either
# direction: already gone, or proposed and not built yet. Both are honest
# writing about absence; only an unmarked reference is a claim that it is there.
DEAD_OK = re.compile(
    r"~~|\b(retired|removed|deleted|superseded|no longer|never existed|"
    r"does not exist|doesn't exist|gone|was at|used to|formerly|dead|"
    r"proposed|to be created|to be written|not yet|would be|new fixture|"
    r"once approved|on approval)\b", re.I)

# Historical records legitimately name things that have since gone.
SKIP_DIRS = ("/System/Archive/", "/_attachments/", "/archive/", "/System/Lab/runs/")

PATH_RE = re.compile(r"`([^`\n]+)`")
WIKI_RE = re.compile(r"\[\[([^\]|#][^\]|]*?)(?:\|[^\]]*)?\]\]")
# Only treat a backticked string as a path if it looks like one.
LOOKS_LIKE_PATH = re.compile(r"^[~./]?[\w./\- ]+\.(md|py|json|sh|xlsx|docx|pdf|csv|txt|mdc|html|js|ts)$")


def resolve(p):
    p = p.strip().rstrip("/")
    if p.startswith("~"):
        cand = [os.path.expanduser(p)]
    elif p.startswith("/"):
        cand = [p]
    else:
        cand = [os.path.join(HQ, p), os.path.join(HOME, p)]
    return any(os.path.exists(c) for c in cand)


CLOSED = {"private", "__offlimits", ".git", "worktrees", "hq"}


def note_paths(root):
    """Walk the open part of the project once, without following links."""
    for folder, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [d for d in dirs if d.casefold() not in CLOSED | {"node_modules", "_attachments"}
                   and not os.path.islink(os.path.join(folder, d))]
        for f in files:
            path = os.path.join(folder, f)
            if f.lower().endswith(".md") and not os.path.islink(path):
                yield os.path.relpath(path, root)


def wiki_names(paths):
    for path in paths:
        stem = os.path.splitext(path)[0].casefold()
        yield stem
        yield os.path.basename(stem)


def references(path, text):
    """Extract only added claims that the existing rule treats as references."""
    if not path.lower().endswith(".md") or any(s in path for s in SKIP_DIRS):
        return
    seen = set()
    for line in text.splitlines():
        if DEAD_OK.search(line):
            continue
        for m in PATH_RE.finditer(line):
            ref = m.group(1).strip()
            if LOOKS_LIKE_PATH.fullmatch(ref) and ("path", ref) not in seen:
                seen.add(("path", ref))
                yield "path", ref
        for m in WIKI_RE.finditer(line):
            ref = m.group(1).split("#", 1)[0].strip()
            if ref.lower().endswith(".md"):
                ref = ref[:-3]
            if ref and ("wiki", ref) not in seen:
                seen.add(("wiki", ref))
                yield "wiki", ref


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    ti = data.get("tool_input", {}) or {}
    path = ti.get("file_path", "") or ""
    texts = [ti.get("content", ""), ti.get("new_string", "")]
    texts += [e.get("new_string", "") for e in ti.get("edits", []) or []]
    text = "\n".join(t for t in texts if t)
    if not text:
        sys.exit(0)

    problems, names = [], None
    for kind, ref in references(path, text):
        if kind == "wiki":
            if names is None:
                names = set(wiki_names(note_paths(HQ)))
            if ref.casefold() not in names:
                problems.append(f"wikilink has no target note: [[{ref}]]")
        elif not resolve(ref):
            problems.append(f"path does not exist: `{ref}`")

    if problems:
        print("Unverified references. Check each against the real filesystem "
              "before writing it:\n  - " + "\n  - ".join(problems[:12]) +
              "\n\nIf you are writing about something that is GONE, say so on the "
              "same line (retired, removed, no longer, or ~~strikethrough~~) and "
              "this check will skip it.", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
