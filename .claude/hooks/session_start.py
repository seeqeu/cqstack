#!/usr/bin/env python3
"""SessionStart hook: read back what the crew already learned.

The problem this fixes. On 24 Nov 2026 twelve Upgrade lines were written in one
day. Not one of them changed any behaviour that day, because nothing read them
back. upgrades.md was write-only until the weekly Coach run, which needs [Owner]
to trigger it. A lesson nobody reads is a diary, not a rule.

So: at the start of every session, print the most recent upgrades and [Owner]'s
most recent pushback. stdout from a SessionStart hook becomes context.

Keep it short. A wall of text at session start gets skimmed, which is the same
failure in a new costume.
"""
import os, re, sys

HQ = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
UPGRADES = os.path.join(HQ, "System/Findings/upgrades.md")
CORRECTIONS = os.path.join(HQ, "System/Findings/corrections.md")
FINDINGS_INDEX = os.path.join(HQ, "System/Findings/_index.md")
N_UPGRADES, N_CORRECTIONS, N_FINDINGS, WIDTH = 8, 4, 5, 300


def tail_bullets(path, n, width, newest_first=False):
    """The n newest "- " bullets. upgrades.md is newest first (top), corrections.md
    adds at the bottom. Until 22 Dec 2026 this always took the bottom, so every
    session replayed the oldest upgrades (24 Nov) instead of the newest."""
    try:
        lines = [l.strip() for l in open(path, encoding="utf-8")
                 if l.strip().startswith("- ")]
    except Exception:
        return []
    out = []
    for l in (lines[:n] if newest_first else lines[-n:]):
        l = re.sub(r"\s+", " ", l[2:]).strip()
        out.append(l if len(l) <= width else l[:width].rsplit(" ", 1)[0] + "...")
    return out


def recent_findings(n):
    """The last n rows of the findings index: filename | subject | tags.

    Upgrade lines carry the lesson but not where the detail lives. Without this
    a new session has no idea the findings exist unless it goes looking, and the
    global rule telling it to look is prose, which is the thing that fails.
    """
    try:
        rows = [l.strip() for l in open(FINDINGS_INDEX, encoding="utf-8")
                if "|" in l and l.strip().endswith(tuple("abcdefghijklmnopqrstuvwxyz"))
                and l.strip()[0].isdigit()]
    except Exception:
        return []
    out = []
    for r in rows[-n:]:
        parts = [p.strip() for p in r.split("|")]
        if len(parts) >= 2:
            name = parts[0].removesuffix(".md")
            out.append(f"[[{name}]] - {parts[1]}")
    return out


def main():
    ups = tail_bullets(UPGRADES, N_UPGRADES, WIDTH, newest_first=True)
    cors = tail_bullets(CORRECTIONS, N_CORRECTIONS, 160)
    finds = recent_findings(N_FINDINGS)
    if not ups and not cors and not finds:
        sys.exit(0)

    print("## What this crew already learned")
    print()
    print("From `System/Findings/upgrades.md`. These are standing rules, not trivia. "
          "The failure they keep describing is asserting what a file, page, profile "
          "or account contains without opening it this session.")
    print()
    if ups:
        print("**Most recent upgrades:**")
        for u in ups:
            print(f"- {u}")
        print()
    if cors:
        print("**[Owner]'s most recent pushback** (their words, captured automatically):")
        for c in cors:
            print(f"- {c}")
        print()
    if finds:
        print("**Recent findings**, in `System/Findings/`. Read the relevant one "
              "before redoing work it already covers:")
        for f in finds:
            print(f"- {f}")
        print()
    print("**Before stating what something contains, open it.** A note describing a "
          "file, a profile or a folder is a claim about the past, not evidence about "
          "now. Yesterday's instruction is a claim too: check it before following it.")
    sys.exit(0)


if __name__ == "__main__":
    main()
