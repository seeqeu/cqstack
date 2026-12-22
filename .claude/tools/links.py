#!/usr/bin/env python3
"""Fix broken links in HQ. Usage: links.py <HQ> [--apply]. Prints what it fixes and what it can't."""
import os,re,sys,urllib.parse,unicodedata,collections
HQ=sys.argv[1]; APPLY="--apply" in sys.argv
SKIP={"Private",".obsidian",".claude",".trash","Lab"}
def norm(x):
    x=unicodedata.normalize("NFC",urllib.parse.unquote(x)).lower()
    x=re.sub(r"[^\w\s-]","",x,flags=re.U); return re.sub(r"\s+"," ",x).strip()
notes=[];files=collections.defaultdict(list)
for r,ds,fs in os.walk(HQ):
    ds[:]=[d for d in ds if d not in SKIP and not d.startswith(".")]
    for f in fs:
        p=os.path.join(r,f)
        files[norm(f)].append(p)
        if f.endswith(".md"): notes.append(p)
stems=collections.defaultdict(list)
for n in notes: stems[norm(os.path.splitext(os.path.basename(n))[0])].append(n)
fixed=collections.Counter(); left=[]
import json
BEAR=json.load(open("/tmp/bearids.json")) if os.path.exists("/tmp/bearids.json") else {}
for n in notes:
    s=open(n,encoding="utf-8",errors="ignore").read(); o=s; d=os.path.dirname(n)
    def wiki(m):
        inner=m.group(1); target,alias=(inner.split("|",1)+[None])[:2]
        t,sep,head=target.partition("#")
        if t.startswith("/") and not sep:  # your quick-capture app-style [[/Section]]
            fixed["bear section link"]+=1; return "[[#"+t[1:]+(("|"+alias) if alias else "")+"]]"
        if not t: return m.group(0)
        base=os.path.basename(t)
        if norm(base) in stems or os.path.exists(os.path.join(HQ,t)) or os.path.exists(os.path.join(HQ,t+".md")): return m.group(0)
        if re.search(r"(?m)^#+ "+re.escape(t.strip())+r"\s*$",s):
            fixed["section link"]+=1; return "[[#"+t.strip()+(("|"+alias) if alias else "")+"]]"
        cand=stems.get(norm(re.sub(r"^see ","",base,flags=re.I)),[])
        if len(cand)==1:
            new=os.path.splitext(os.path.basename(cand[0]))[0]; fixed["note link"]+=1
            return "[["+new+(sep+head if sep else "")+(("|"+alias) if alias else "")+"]]"
        left.append((os.path.relpath(n,HQ),"[["+target+"]]")); return m.group(0)
    s=re.sub(r"\[\[([^\]]+)\]\]",wiki,s)
    def flink(m):
        txt,url=m.group(1),m.group(2)
        bm=re.search(r"open-note\?id=([0-9A-Fa-f-]+)",url)
        if bm:
            title=BEAR.get(bm.group(1).upper()) or BEAR.get(bm.group(1))
            if title:
                cand=stems.get(norm(title),[])
                if len(cand)==1:
                    fixed["bear note link"]+=1; return "[["+os.path.splitext(os.path.basename(cand[0]))[0]+"|"+(txt or title)+"]]"
            left.append((os.path.relpath(n,HQ),"bear link: "+(title or "unknown note"))); return m.group(0)
        if re.match(r"(https?|mailto|obsidian):|#",url): return m.group(0)
        path=url.split("#")[0].strip().strip("<>")
        if not path or os.path.exists(os.path.normpath(os.path.join(d,urllib.parse.unquote(path)))): return m.group(0)
        cand=files.get(norm(os.path.basename(path)),[])
        if len(cand)>1:
            near=[c for c in cand if os.path.commonpath([c,d])==d]; cand=near if len(near)==1 else cand
        if len(cand)==1:
            rel=os.path.relpath(cand[0],d); fixed["file link"]+=1
            return f"[{txt}]("+urllib.parse.quote(rel)+")"
        left.append((os.path.relpath(n,HQ),path[:80])); return m.group(0)
    s=re.sub(r"(?<!!)\[([^\]]*)\]\(([^)\n]+)\)",flink,s)
    s=re.sub(r"!\[([^\]]*)\]\(([^)\n]+)\)",lambda m:"!"+flink(m),s)
    if s!=o and APPLY: open(n,"w",encoding="utf-8").write(s)
print(("Fixed" if APPLY else "Would fix"),dict(fixed))
print("Can't fix automatically:",len(left))
c=collections.Counter(os.path.basename(x[1]) if "(" not in x[1] else x[1] for x in left)
for k,v in c.most_common(12): print(f"  {v}x {k}")
