#!/usr/bin/env python3
"""HQ markdown tidy. Usage: tidy.py <HQ> [--apply] [--sample N]. Dry run by default."""
import os,re,sys,difflib
HQ=sys.argv[1]; APPLY="--apply" in sys.argv
SKIP_DIRS={"_attachments","Private",".obsidian",".claude",".trash","Lab","Archive","tasks"}
SKIP_FILES={"CLAUDE.md","AGENTS.md","README.md"}
EM="\u2014"
TYPE={"Career":"career note","Life":"life note","Projects":"project note","System":"system note","Inbox":"inbox note"}
def notes():
    for r,ds,fs in os.walk(HQ):
        ds[:]=[d for d in ds if not d.startswith(".") and d not in SKIP_DIRS]
        for f in fs:
            if f.endswith(".md") and f not in SKIP_FILES: yield os.path.join(r,f)
def fix(path,s):
    stem=os.path.splitext(os.path.basename(path))[0]
    m=re.match(r"(---\n.*?\n---\n)",s,re.S); fm=m.group(1) if m else ""; body=s[len(fm):]
    # em-dashes outside code spans/blocks
    parts=re.split(r"(```.*?```|`[^`\n]*`)",body,flags=re.S)
    body="".join(p if p.startswith("`") else p.replace(" "+EM+" "," - ").replace(EM,"-") for p in parts)
    lead=body[:len(body)-len(body.lstrip("\n"))]; b=body.lstrip("\n")
    h=re.match(r"# (.*)\n?",b)
    if not h: b=f"# {stem}\n\n"+b
    rest=b.split("\n",1)[1] if "\n" in b else ""
    first=rest.lstrip("\n").split("\n",1)[0]
    if not re.match(r"\*\*[^\n]+\*\*",first):
        top=os.path.relpath(path,HQ).split(os.sep)[0]; folder=os.path.relpath(os.path.dirname(path),HQ)
        meta=f"**Type:** {TYPE.get(top,'note')} · **Folder:** {folder}"
        b=b.split("\n",1)[0]+"\n\n"+meta+"\n"+("\n"+rest.lstrip("\n") if rest.strip() else "")
    heads=[x for x in re.findall(r"(?m)^# (.+)$",b)[1:]]
    if "## Contents" not in b and len(b)>1500 and len(heads)>=2:
        lines=b.split("\n"); i=next(k for k,l in enumerate(lines[1:],1) if l.startswith("**"))
        block=["","## Contents"]+[f"- [[#{x.strip()}]]" for x in heads]
        lines[i+1:i+1]=block; b="\n".join(lines)
    return fm+lead+b
changed=0;sample=[]
for p in sorted(notes()):
    s=open(p,encoding="utf-8",errors="ignore").read(); t=fix(p,s)
    if t!=s:
        changed+=1
        if len(sample)<int(sys.argv[sys.argv.index("--sample")+1] if "--sample" in sys.argv else 0): sample.append((p,s,t))
        if APPLY: open(p,"w",encoding="utf-8").write(t)
print(f"{'Changed' if APPLY else 'Would change'}: {changed} notes")
for p,s,t in sample:
    print("\n=====",os.path.relpath(p,HQ))
    for l in list(difflib.unified_diff(s.splitlines(),t.splitlines(),lineterm="",n=1))[2:40]: print(l[:160])
