import os, subprocess, tempfile, sys, shutil
T=tempfile.mkdtemp(); n=0
S=T+'/tool/save_note.py'; os.makedirs(T+'/tool'); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'save_note.py'),S)
def repo(t): open(T+'/tool/repo.txt','w').write(t)
repo('sam/notes\n')      # the owner's own repo.txt is never read or changed here
def sh(c,cwd):
    r=subprocess.run(c,shell=True,cwd=cwd,capture_output=True,text=True); assert r.returncode==0,(c,r.stderr); return r.stdout
def w(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(t); return p
def run(*a,cwd=None):
    r=subprocess.run([sys.executable,S,*a],cwd=cwd or A,capture_output=True,text=True); return r.returncode,r.stdout+r.stderr
def move(a,b,cwd=None,base=None):
    f=f'{cwd or A}/{a}'
    return run('move',a,b,base or w(f'{T}/tmp/mb',open(f).read() if os.path.isfile(f) else 'x'),cwd=cwd)
def ok(c,name,extra=''):
    global n; n+=1
    if not c: print('FAIL',name,extra); sys.exit(1)
def main_has(p):
    sh('git fetch -q origin',B); return subprocess.run(['git','cat-file','-e','origin/main:'+p],cwd=B,capture_output=True).returncode==0
def clean(): return sh('git status --porcelain',A)=='' and sh('git rev-list origin/main..HEAD',A)==''
def other(p,t):
    sh('git pull -q origin main',B); w(f'{B}/{p}',t); sh('git add . && git commit -qm o && git push -q origin HEAD:main',B)
os.makedirs(T+'/sam'); sh('git init -q --bare -b main sam/notes.git',T); SEED=f'{T}/seed'
sh('git init -q -b main seed',T)
C='git config user.name t; git config user.email t@t'; sh(C,SEED)
w(f'{SEED}/.gitignore','Private/\n**/_attachments/\n'); w(f'{SEED}/System/Log.md','# Log\n\nold 1\nold 2\n'); w(f'{SEED}/System/OneDrive Map.md','# Map\nline \u2014 old\nb\n')
w(f'{SEED}/Life/x.md','x\n'); w(f'{SEED}/Inbox/Needs Your Yes.md','q\n')
for i in range(13): w(f'{SEED}/Inbox/n{i}.md',f'note {i}\n')
sh('git add . && git commit -qm s && git remote add origin ../sam/notes.git && git push -q origin main',SEED)
A,B=f'{T}/a',f'{T}/b'
for d in 'ab': sh(f'git clone -q sam/notes.git {d}',T); sh(C,f'{T}/{d}')
D=lambda name,t: w(f'{T}/tmp/{name}',t)
c,o=run('new',D('r','# R\nhi\n'),'System/R.md'); ok(c==0 and main_has('System/R.md'),'new',o)
c,o=run('new',D('r','# R\ntwo\n'),'System/R.md'); ok('R-2.md' in o and main_has('System/R-2.md'),'new taken',o)
c,o=run('new',D('r','a \u2014 b'),'System/Z.md'); ok(c==2 and clean() and not main_has('System/Z.md'),'dash')
c,o=run('new',D('r','password: hunter2'),'System/Z.md'); ok(c==2 and clean(),'secret')
c,o=run('new',D('r','# token budget\nit used 5 tokens, password rules\n'),'System/ok.md'); ok(c==0,'plain words are fine',o)
for p in ('Private/a.md','System/../Private/a.md','/etc/a.md','.claude/a.md','Life/_attachments/a.md','Nope/a.md','System/a.txt'):
    c,o=run('new',D('r','x'),p); ok(c==2 and clean(),'path '+p,o)
base=D('base',open(f'{A}/System/Log.md').read())
c,o=run('add',D('l','# Log\n\nnew\nold 1\nold 2\n'),'System/Log.md',base); ok(c==0 and 'new' in sh('git show origin/main:System/Log.md',A),'add',o)
c,o=run('add',D('l','# Log\n\nnew\nold 2\nmore\n'),'System/Log.md',D('base',open(f'{A}/System/Log.md').read())); ok(c==2 and clean(),'lost line')
base=D('base',open(f'{A}/System/Log.md').read()); other('System/Log.md','# Log\n\ntheirs\nnew\nold 1\nold 2\n')
c,o=run('add',D('l',open(base).read()+'mine\n'),'System/Log.md',base); ok(c==4 and clean() and 'theirs' in open(f'{A}/System/Log.md').read(),'changed on GitHub',o)
base=D('base',open(f'{A}/System/Log.md').read()); c,o=run('add',D('l',open(base).read()+'mine\n'),'System/Log.md',base); t=sh('git show origin/main:System/Log.md',A); ok(c==0 and 'theirs' in t and 'mine' in t,'redo keeps both')
other('Life/elsewhere.md','e\n'); c,o=run('new',D('r','q\n'),'Life/after.md'); ok(c==0 and main_has('Life/elsewhere.md'),'main moved on')
c,o=run('map',D('m','# Map\nline \u2014 old\nnew row\n'),D('base',open(f'{A}/System/OneDrive Map.md').read())); ok(c==0,'map',o)
c,o=run('map',D('m','#'),D('base',open(f'{A}/System/OneDrive Map.md').read())); ok(c==2,'tiny map')
open(f'{T}/sam/notes.git/hooks/pre-receive','w').write('#!/bin/sh\nexit 1\n'); os.chmod(f'{T}/sam/notes.git/hooks/pre-receive',0o755)
c,o=move('Inbox/n12.md','Life/n12.md'); ok(c==5 and clean() and os.path.exists(f'{A}/Inbox/n12.md'),'refused move put back',o); os.remove(f'{T}/sam/notes.git/hooks/pre-receive')
other('Inbox/swap.md','one\n'); sh('git pull -q --ff-only origin main',A); base=D('sw','one\n'); other('Inbox/swap.md','two\n'); c,o=move('Inbox/swap.md','Life/swap.md',base=base); ok(c==4 and clean() and main_has('Inbox/swap.md') and not main_has('Life/swap.md'),'a note swapped since is not filed',o)
c,o=move('Inbox/swap.md','Life/swap.md',base=base); ok(c==4 and main_has('Inbox/swap.md'),'nor on a second go with the old copy',o)
c,o=move('Inbox/n0.md','Life/n0.md'); ok(c==0 and main_has('Life/n0.md') and not main_has('Inbox/n0.md'),'move',o)
c,o=move('Inbox/n0.md','Life/n0.md'); ok(c==2 and 'moved already' in o and clean() and main_has('Life/n0.md'),'same move again does nothing',o)
for a,b in (('Inbox/n1.md','Life/other.md'),('Inbox/n1.md','Private/n1.md'),('Life/x.md','System/x.md'),('Inbox/Needs Your Yes.md','Life/Needs Your Yes.md'),('Inbox/none.md','Life/none.md')):
    c,o=move(a,b); ok(c==2 and clean() and main_has('Inbox/n1.md'),f'move refused {a} {b}',o)
other('Life/N1.md','theirs\n'); c,o=move('Inbox/n1.md','Life/n1.md'); ok(c==2 and main_has('Inbox/n1.md') and sh('git show origin/main:Life/N1.md',A)=='theirs\n','move onto a note differing by case')
for i in range(2,11): c,o=move(f'Inbox/n{i}.md',f'Life/n{i}.md'); ok(c==0,'move',o)
c,o=move('Inbox/n11.md','Life/n11.md'); ok(c==2 and '10 moves' in o and main_has('Inbox/n11.md'),'move cap')
sh(f'git clone -q sam/notes.git a2',T); c,o=move('Inbox/n11.md','Life/n11.md',cwd=f'{T}/a2'); ok(c==2 and '10 moves' in o,'move cap holds in a fresh clone',o)
w(f'{A}/stray.md','s'); c,o=run('new',D('r','x\n'),'Life/s.md'); ok(c==2 and os.path.exists(f'{A}/stray.md'),'dirty clone untouched'); os.remove(f'{A}/stray.md')
c,o=run('new',f'{A}/Life/x.md','Life/s.md'); ok(c==2,'draft inside the clone')
h=f'{T}/sam/notes.git/hooks/pre-receive'; open(h,'w').write('#!/bin/sh\nexit 1\n'); os.chmod(h,0o755)
c,o=run('new',D('r','x\n'),'Life/s.md'); ok(c==5 and clean() and not os.path.exists(f'{A}/Life/s.md'),'push refused',o);
once=f'{T}/once'; open(h,'w').write(f'#!/bin/sh\n[ -e {once} ] && exit 0\ntouch {once}\nexit 1\n')
c,o=run('new',D('r','x\n'),'Life/s.md'); ok(c==0 and main_has('Life/s.md'),'second try works',o)
os.remove(h)
for s in ('TFN 123 456 782','api_key=abc123def','access_token=xyz98765','**Password:** hunter22','BSB 062-000 acct 12345678','AIza'+'a1'*18,'eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.x','Password: CorrectHorse','password is hunter2222','pwd: abc12345','Tax file number: 123 456 782','Account number: 1234 5678','aws_secret_access_key = wJalrXUtnFEMI7K','sk_live_abcdefghij12','Bearer abcdefghijklmnop1234','4111 1111 1111 1111','4111111111111111','| Password | hunter22 |','ABN 51 824 753 556','PIN: 4821','Password - hunter22','Recovery code: ab12-cd34-ef56','api key abc123def456','glpat-abcdef123456xyz','postgres://user:hunter@db.example.com/x','Password: 48213377','DB_PASSWORD=sample123','Password: sunflower','Bearer abcdefghijklmnopqrstuvwx','| Site | Password |\n|:-:|:-:|\n| Netflix | hunter22 |','## Recovery codes\n\n- ABCD-EFGH-IJKL\n- 1234 5678','Password for Netflix: hunter22','Passwords: hunter22','PIN 4821','**Password:**\nhunter22'):
    c,o=run('new',D('r',s+'\n'),'Life/sec.md'); ok(c==2 and clean(),'secret '+s,o)
for s in ('Used 40,000 tokens: about 3 runs','Password: stays in Bitwarden','The token count is 5','The password is in Bitwarden','Password: Bitwarden','Password iCloud Keychain','Token: GitHub','| Site | Password |\n|:-:|:-:|\n| Netflix | Bitwarden |','## Passwords\n\nThey all live in Bitwarden.\n','PIN 2026 review','The password is stored in Bitwarden','| Token | 128,000 |','Token: 128,000 used','password changed 2026-12-30','Order 1234567890123 shipped','The PIN is on the card','https://x.com:443/a','Token use went up 12% on 30 Dec','Paid $1,250 on 2026-12-30','ABC is about 70.3% over 5 years','commit 6fa77a3 on 30 Dec 2026','https://x.com/news/sk-hynix-results-beat-forecasts-in-2026','Account 2026-12-30 was checked'):
    c,o=run('new',D('r',s+'\n'),'Life/fine.md'); ok(c==0,'plain '+s,o)
for x in ('Life/a:b.md','Life/b?.md','Life/ c.md','Life/~$a.md','Life/CON.md'):
    c,o=run('new',D('r','x\n'),x); ok(c==2 and clean(),'name '+x)
c,o=run('new',D('r','same\n'),"Life/\U0001F4B0 it's caf\u00e9.md"); c,o=run('new',D('r','same\n'),"Life/\U0001F4B0 it's caf\u00e9.md"); ok(c==0 and '-2' not in o,'same new note twice lands once',o)
base=D('base',open(f'{A}/System/Log.md').read()); d=D('l',open(base).read()+'one time\n')
run('add',d,'System/Log.md',base); c,o=run('add',d,'System/Log.md',base); ok(c==0 and sh('git show origin/main:System/Log.md',A).count('one time')==1,'same add twice lands once',o)
base=D('base',open(f'{A}/System/Log.md').read()); d=D('l',open(base).read().replace('theirs\n','theirs\nReviewed: yes\n')); other('System/Log.md',open(base).read()+'Reviewed: yes\n')
c,o=run('add',d,'System/Log.md',base); ok(c==4,'same line added elsewhere is not mistaken for ours',o)
base=D('base',open(f'{A}/System/Log.md').read()); d=D('l',open(base).read()+'gone soon\n'); run('add',d,'System/Log.md',base); other('System/Log.md',open(base).read())
c,o=run('add',d,'System/Log.md',base); ok(c==2 and 'changed since' in o,'saved then removed is not called saved',o)
c,o=run('new',D('r','ok\na \u2014 b\nTFN 123 456 782\npwd: abc12345\n'),'Life/sec.md'); ok(c==2 and 'line 2;' in o and 'line 3, 4' in o and '456' not in o,'every bad line named in one go',o)
c,o=run('new',D('r','Account number: 1234-56-7890\n'),'Life/sec.md'); ok(c==2,'date-like account number')
sh(f'git clone -q --depth 1 file://{T}/sam/notes.git sh',T); c,o=move('Inbox/n11.md','Life/n11.md',cwd=f'{T}/sh'); ok(c==2 and 'unshallow' in o,'shallow clone cannot move',o)
c,o=run('new',D('r','x\n'),'Life/a \u2014 b.md'); ok(c==2 and clean(),'dash in the name')
# GitHub takes the push, says it failed, then goes quiet
k=f'{T}/sam/notes.git/hooks/post-receive'; real=shutil.which('git'); fb=f'{T}/bin'; os.makedirs(fb)
open(fb+'/git','w').write(f"""#!/bin/sh
case " $* " in *" push "*) {real} "$@"; touch {T}/dead; exit 1;; *fetch*) [ -e {T}/dead ] && exit 1;; esac
exec {real} "$@"
"""); os.chmod(fb+'/git',0o755); P=os.environ['PATH']; os.environ['PATH']=fb+':'+P
c,o=run('new',D('r','quiet\n'),'Life/quiet.md'); ok(c==6 and 'may have saved' in o,'landed then silent',o)
os.environ['PATH']=P; os.remove(f'{T}/dead'); ok(main_has('Life/quiet.md'),'it had landed')
c,o=run('new',D('r','quiet\n'),'Life/quiet.md'); ok(c==0 and not main_has('Life/quiet-2.md'),'no double after silence',o)
open(f'{A}/.git/index.lock','w'); c,o=run('new',D('r','lk\n'),'Life/lk.md'); ok(c!=0 and not os.path.exists(f'{A}/Life/lk.md'),'lock leaves no stray',o); os.remove(f'{A}/.git/index.lock')
base=D('base',open(f'{A}/System/Log.md').read()); open(f'{A}/.git/index.lock','w'); c,o=run('add',D('l',open(base).read()+'lk\n'),'System/Log.md',base); ok(c!=0,'lock on add'); os.remove(f'{A}/.git/index.lock'); ok(clean(),'lock on add leaves no edit')
c,o=run('add',D('l',open(base).read()+'lk\n'),'System/Log.md',base); ok(c==0,'add works after the lock goes',o)
c,o=run('new',D('r','lk\n'),'Life/lk.md'); ok(c==0,'works after the lock goes',o)
sh('git remote set-url origin ../sam/other.git',A); c,o=run('new',D('r','x\n'),'Life/wrong.md'); ok(c==2,'wrong repo refused')
sh('git remote set-url origin ../sam/notes.git',A)
for t in ('[you/your-private-repo]\n','','sam/note\n','sam/notes extra\n'):
    repo(t); c,o=run('new',D('r','x\n'),'Life/wrong.md'); ok(c==2 and clean(),'repo.txt '+repr(t),o)
# reads from the right repo, sends to another
repo('sam/notes\n')
sh('git remote set-url --push origin ../sam/other.git',A); c,o=run('new',D('r','x\n'),'Life/wrong.md'); ok(c==2 and 'sends to' in o and clean(),'wrong place to send',o)
sh('git remote set-url --push origin ../sam/notes.git && git remote set-url --add --push origin https://evil.example/sam/notes.git',A); c,o=run('new',D('r','x\n'),'Life/wrong.md'); ok(c==2 and 'sends to' in o and clean(),'a second place to send',o); sh('git config --unset-all remote.origin.pushurl',A)
import importlib.util; sp=importlib.util.spec_from_file_location('sn',S); sn=importlib.util.module_from_spec(sp); sp.loader.exec_module(sn)
for u in ('https://github.com/sam/notes','https://github.com/sam/notes.git','git@github.com:sam/notes.git','ssh://git@github.com/sam/notes.git','https://x:y@github.com/sam/notes.git','http://relay@127.0.0.1:4123/git/sam/notes','../sam/notes.git'): ok(sn.right_place(u,'sam/notes'),'right place '+u)
for u in ('https://evil.example/sam/notes.git','https://github.com.evil.example/sam/notes','git@gitlab.com:sam/notes.git','https://github.com/mallory/sam/notes','https://github.com/sam/notes2','https://github.com/xsam/notes','ssh://git@evil.example/sam/notes','https://evil.example?@github.com/sam/notes','https://evil.example#@github.com/sam/notes','https://evil.example\\@github.com/sam/notes'): ok(not sn.right_place(u,'sam/notes'),'wrong place '+u)
os.remove(T+'/tool/repo.txt'); c,o=run('new',D('r','x\n'),'Life/wrong.md'); ok(c==2 and clean(),'no repo.txt',o); repo('sam/notes\n')
base=D('base',open(f'{A}/System/Log.md').read()); d=D('l',open(base).read()+'old 1\n'); c,o=run('add',d,'System/Log.md',base); ok(c==0,'line that repeats an old one',o); other('System/Log.md',open(base).read())
c,o=run('add',d,'System/Log.md',base); ok(c==2 and 'changed since' in o,'removed repeat is not called saved',o)
c,o=run('new',D('r','x\n'),'Life/'+'a'*260+'.md'); ok(c==2 and 'too long' in o,'long name',o)
other('Inbox/again.md','one\n'); os.system(f'rm -f {A}/.git/none'); sh('git pull -q --ff-only origin main',A)
G=['git','-c','user.name=x','-c','user.email=x@x']
sh('git pull -q origin main && git mv Inbox/again.md Life/again.md && git commit -qm mv && git push -q origin HEAD:main',B); other('Inbox/again.md','two\n'); sh('git mv Inbox/again.md Career.md 2>/dev/null || true; git mv Inbox/again.md System/again.md 2>/dev/null; git commit -qam mv2; git push -q origin HEAD:main',B)
c,o=move('Inbox/again.md','Life/again.md'); ok(c==2,'an old move is not called this one',o)
ps=[subprocess.Popen([sys.executable,S,'new',D(f'p{i}',f'par {i}\n'),'Life/par.md'],cwd=A,stdout=subprocess.PIPE,text=True) for i in range(6)]
outs=[p.communicate()[0] for p in ps]; sh('git pull -q origin main',B)
import glob; got=sorted(open(f).read() for f in glob.glob(f'{B}/Life/par*.md')); ok(all('SAVED Life' in o for o in outs) and got==[f'par {i}\n' for i in range(6)],'six saves at once all land',str(outs)+str(got))
# the approval list script and this one, together, on the kit's own empty list
import json, re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sk=open(f'{R}/.claude/skills/needs-your-yes/SKILL.md',encoding='utf-8').read()
q=D('queue_add.py',re.search(r'~~~python\n(.*?)\n~~~',sk,re.S).group(1)+'\n')
empty='# Needs Your Yes\n\n# Open\n\n\n*Started by Claude from the cqstack template. New asks go directly above this line.*\n'; other('Inbox/Needs Your Yes.md',empty)
for i in range(2):
    sh('git pull -q --ff-only origin main',A); base=D('base',open(f'{A}/Inbox/Needs Your Yes.md').read()); asks=D('asks.json',json.dumps([{'date':'2026-12-31','who':'Test','ask':f'Ask {i}','if_yes':'done'}]))
    r=subprocess.run([sys.executable,q,base,f'{T}/tmp/out.md',asks],capture_output=True,text=True); ok(r.returncode==0,'approval script',r.stdout+r.stderr)
    c,o=run('add',f'{T}/tmp/out.md','Inbox/Needs Your Yes.md',base); ok(c==0 and f'Ask {i}' in sh('git show "origin/main:Inbox/Needs Your Yes.md"',A),'approval line saves, empty list first',o)
shutil.rmtree(T); print('passed',n,'checks')
