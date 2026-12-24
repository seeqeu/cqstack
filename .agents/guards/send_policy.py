#!/usr/bin/env python3
"""One rule list for every AI tool: which connector actions must stop and ask the owner first.
decide(name) returns "ask" or "allow". An adapter per tool turns its own hook call into a name.
Same rules as the Claude Code send guard, 22 Dec 2026."""
import re
RISKY = {"send", "reply", "forward", "post", "publish", "respond", "accept", "decline", "delete",
         "trash", "remove", "pay", "purchase", "transfer", "invite", "share", "submit", "order",
         "move", "schedule", "buy", "book", "checkout", "reserve", "cancel", "rsvp", "deploy", "uninstall"}
CHANGE = {"create", "update", "add", "new", "edit", "modify", "patch", "insert"}
# who can see or get into something (23 Dec 2026, gap found in a review)
ACCESS = {"access", "sharing", "permission", "permissions", "visibility", "domain", "domains", "slug",
          "credential", "credentials", "token", "tokens", "parental"}
def decide(name):
    words = set()
    for w in re.split(r"[^a-z]+", (name or "").lower()):
        words.add(w[:-1] if w.endswith("s") and w[:-1] in RISKY else w)
    event_write = bool(words & {"event", "events", "meeting", "meetings"}) and bool(words & CHANGE)
    access_write = bool(words & ACCESS) and bool(words & (CHANGE | {"change", "set", "grant", "generate", "manage"}))
    return "ask" if (words & RISKY or event_write or access_write) else "allow"
if __name__ == "__main__":
    import sys; print(decide(sys.argv[1] if len(sys.argv) > 1 else ""))
