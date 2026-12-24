#!/usr/bin/env python3
"""One rule list for every AI tool: which connector actions must stop and ask the owner first.
check(name, request) returns "ask" or "allow". An adapter per tool passes on its own hook call.
Same rules as the Claude Code send guard, 22 Dec 2026."""
import json, re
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
    mail_rule = bool(words & {"mail", "email", "gmail", "outlook", "inbox", "mailbox"}) and bool(words & {"filter", "filters", "rule", "rules"}) and bool(words & CHANGE)
    access_write = bool(words & ACCESS) and bool(words & (CHANGE | {"change", "set", "grant", "generate", "manage"}))
    return "ask" if (words & RISKY or event_write or mail_rule or access_write) else "allow"
# Some tools hide the real action inside the request, e.g. manage_event with {"action": "create"}, or a hub tool that names another
# tool. So the action inside is judged together with the name, by the same rules (25 Dec 2026).
ACTION_KEYS = {"action", "actions", "operation", "operations", "op", "ops", "method", "intent", "command", "verb"}
KIND_KEYS = {"type", "kind", "mode"}                      # sometimes the action, sometimes only what sort of thing it is
TOOL_KEYS = {"tool", "tool_name", "tool_slug", "function", "function_name"}
INNER = {"arguments", "args", "input", "params", "parameters", "payload"}      # handed on to that other tool
DO_KEYS = {"publish", "deploy", "delete", "trash", "move", "send", "remove", "uninstall"}
NOUNS = {"post", "order", "schedule", "book"}             # edit_post isn't posting
THINGS = {"order", "request", "history", "list", "record", "receipt", "report", "notification"}      # a purchase order isn't a purchase
READ = {"get", "list", "search", "find", "read", "fetch", "view", "count", "query", "show", "lookup", "suggest", "describe", "check", "availability", "freebusy"}
DRAFTING = {"reply", "forward", "all"}                    # drafting a reply sends nothing
def _split(s): return [w for w in re.split(r"[^a-z]+", re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", str(s)).lower()) if w]
def _words(s): return set(_split(s))
def _one(w): return w[:-1] if w.endswith("s") else w
def _reading(name):
    w = _split(name)
    return bool(w) and (w[0] in ("list", "check") or bool(set(w) & (READ - {"list", "check"}))) and not set(w) & (CHANGE | {"manage", "batch", "run", "execute"})
def _action(v, name):
    """Is this value, e.g. "delete" or "create", a risky thing to do to what the name is about?"""
    w = _split(v) if isinstance(v, str) and len(v) <= 60 else []
    if not w or len(w) > 4 or "block" in w or v == "POST": return False      # deleting or moving a block is an ordinary page edit
    if w[0] in READ and "and" not in w: return False
    if "draft" in _words(name) and set(w) <= DRAFTING: return False
    risky = {_one(x) for x in w} & RISKY
    if risky and risky <= NOUNS and _one(w[0]) not in NOUNS and w[0] not in {"create", "new", "add", "place", "make"}: return False
    return decide(" ".join(_split(name) + w)) == "ask"
def _kind(v, name):
    w = _split(v) if isinstance(v, str) and len(v) <= 60 else []
    if not w or "draft" in _words(name) and set(w) <= DRAFTING or _one(w[-1]) in THINGS and len(w) > 1: return False
    return "block" not in w and _one(w[0]) in RISKY - NOUNS or len(w) == 1 and w[0] in CHANGE and _action(v, name)
def decide_input(x, name=""):
    if isinstance(x, list): return "ask" if any(decide_input(i, name) == "ask" for i in x) else "allow"
    if not isinstance(x, dict): return "allow"
    keys = {"_".join(_split(k)): v for k, v in x.items()}
    inner = next((v for k, v in keys.items() if isinstance(v, str) and (k in TOOL_KEYS or k == "name" and (set(keys) & INNER or _words(name) & {"tool", "tools"}))), "")
    if inner and decide(" ".join(_split(inner))) == "ask": return "ask"
    name = inner or name
    doing = [_split(v) for k, v in keys.items() if _words(k) & ACTION_KEYS and "summary" not in _words(k) and isinstance(v, str)]
    reading = _reading(name) or any(w and w[0] in READ and "and" not in w for w in doing)      # find_meeting_times invites nobody
    if str(keys.get("method", "")).upper() in ("POST", "PUT", "PATCH"):                         # a raw web request, e.g. POST /me/sendMail
        end = str(next((keys[k] for k in ("path", "url", "endpoint", "uri") if keys.get(k)), "")).split("?")[0].rstrip("/").split("/")[-1]
        if {_one(w) for w in _split(end)} & (RISKY - NOUNS): return "ask"
    page_bit = any(isinstance(v, dict) and v.get("object") in ("block", "node") for v in x.values())      # editing part of a page
    for k, v in keys.items():
        w = _words(k); many = v if isinstance(v, list) else [v]
        if "summary" in w: continue                       # "action_summary" is a sentence about a click, not the action
        if w & ACTION_KEYS and not page_bit and (any(_action(i, name) for i in many) or isinstance(v, dict) and any(_action(i, name) for i in v if v[i] not in (None, False))): return "ask"
        if w & KIND_KEYS and not reading and any(_kind(i, name) for i in many): return "ask"
        label = w & {"label", "labels", "tag", "tags"}    # taking the unread label off is only marking it read
        if label and isinstance(v, str): many = _split(v)
        if label and not reading and "remove" not in w and any(str(i).lower() == "trash" for i in many): return "ask"
        if w & DO_KEYS and not label and "block" not in w and v not in (None, False, "", "none", [], {}) and not (reading and v is True): return "ask"
        if not reading and w in ({"trashed"}, {"deleted"}, {"is", "trashed"}, {"is", "deleted"}) and v is True: return "ask"
        if not reading and w & {"attendees", "invitees"} and v: return "ask"
        if not reading and w & {"sharing", "visibility", "access"} and any(i in ("anyone", "public", "everyone") for i in many if isinstance(i, str)): return "ask"
        if k in INNER and isinstance(v, str) and v.lstrip()[:1] in ("{", "["):
            try: v = json.loads(v)
            except ValueError: pass
        if w & {"forward", "forwarding", "redirect"} and any("@" in str(i) for i in many): return "ask"      # a rule that sends mail on
        if decide_input(v, name) == "ask": return "ask"
    return "allow"
def check(name, request=None):
    """The whole answer for one call: its name, then what it's asking for. An unreadable request raises, and the adapter stops the call."""
    if isinstance(request, str) and request.strip(): request = json.loads(request)
    words = " ".join(_split(name or ""))                  # sendMail -> send mail
    return "ask" if "ask" in (decide(words), decide_input(request, words)) else "allow"
if __name__ == "__main__":
    import sys; print(decide(sys.argv[1] if len(sys.argv) > 1 else ""))
