#!/usr/bin/env python3
"""When [Owner] asks for a "full loop" or a "double check", make Claude load cq-mode and run that section.
Fires on a request, not on a mention of the words, and never on a message from another agent or the app (24 Dec 2026)."""
import json, re, sys

PHRASE = {"full loop": r"full[\s-]?loops?", "double check": r"double[\s-]?check"}
# talking about the words, or saying no
ABOUT = r"\b(what|what's|whats|why|which|when does|how|difference|versus|vs|compared?|instead of|replaces?|rename|names?|named|called|calling|words?|phrases?|triggers?|skills?|hook|mean|means|meant|regarding|about|don't|dont|do not|didn't|never|no need|without|skip|stop|not a|should (they|it|we)|explain|describe|says?|said|mentions?|read|heard|wrote)\b"
ASK = r"\b(run|do|use|give|go|start|kick off|try|want|need|can you|could you|will you|let's|lets|pls|please|just|then|now|and|also|get|make|put|send)\b"
AFTER = r"^[\"'”’*]*\s*(on|of|this|that|that's|thats|it|its|it's|my|the|these|those|everything|all|if|whether|for|against|with|before|please|pls|first|now|again|bro)\b"

NOT_A_PERSON = r"<(agent-message|task-notification|cross-session-message|ci-monitor-event|side-sessions-event)\b|\[SYSTEM NOTIFICATION|Another Claude session sent"

def asked(text):
    if re.search(NOT_A_PERSON, text): return []
    text = re.sub(r"<(pasted_content|system-reminder|task-notification)\b.*?</\1[^>]*>", " ", text, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(">")).replace("’", "'")
    found = []
    for part in re.split(r"(?<=[.!?;])\s+|\n+", text):
        for name, pat in PHRASE.items():
            for m in re.finditer(r"\b%s\b" % pat, part, re.I):
                before, after = part[:m.start()], part[m.end():]
                clause = re.split(r"[,:]\s|\s-\s", before)[-1]
                first, joined, last = clause.rpartition(" and ") if " and " in clause else clause.rpartition(" then ")
                if joined and not re.search("(%s)\\W*$" % "|".join(PHRASE.values()), first, re.I): clause = last      # "read the invoice and double check it": only the second half is about this
                if re.search(ABOUT, clause, re.I) or re.match(r"[\"'”*]*\s*(is|was|does|do|did|means?|versus|vs|and double|or double|trigger|skill|section|thing|hook)\b", after, re.I): continue
                opens = not re.sub(r"[\"'“*\s]|\b(a|the|ok|okay|yeah|yep|hey|bro|cool|sweet|sure|alright|so|please|pls)\b", "", clause, flags=re.I)
                ends = not re.sub(r"[\"'”*\s.!?]", "", after)
                direct = re.search(r"\b(can|could|will|would) (you|u)( (just|please|pls|quickly|also))*\s*$|\b(pls|please)\s*$", clause, re.I) or joined and opens and re.search(r"\b(can|could|will|would) (you|u)\b|\b(pls|please)\b", first, re.I)      # "can you double check totals": anything after it is the thing to check
                if direct or (opens and (ends or re.search(AFTER, after, re.I))) or (re.search(ASK, clause, re.I) and (ends or re.search(AFTER, after, re.I))) or (opens and after.lstrip("\"' ").startswith((":", ","))):
                    if name not in found: found.append(name)
    return found

def main():
    try: prompt = json.load(sys.stdin).get("prompt", "") or ""
    except Exception: print("{}"); return
    names = asked(prompt)
    if not names: print("{}"); return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
        "[Owner] asked for: %s. Before any reply or other tool call, load the cq-mode skill with the Skill tool and follow its section "
        "\"%s\". This applies to casual asks too. Do not answer from memory." % (" and ".join(names), '" and "'.join(names))}}))

if __name__ == "__main__": main()
