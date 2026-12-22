#!/usr/bin/env python3
"""One Test Kit 3.1 job, one fresh headless Claude.

Usage: run_one.py ARM RUN JOB --folder RUN_FOLDER [--hq VAULT] [--logs FOLDER] [--dry-run]
  ARM         crew | rulebook | plain
  RUN         a short name for the log file (r1, r2, r3, p1)
  JOB         01 to 22
  --folder    the run folder, already made by copying System/Lab/fixtures. Nothing is made for you.
              crew: inside the vault. rulebook and plain: outside it, and it is also where Claude starts.
  --dry-run   print the command and stop. Starts no Claude.
Copied from the 22 Dec 2026 runner: same prompts and models. New: the builder role, jobs 20 to 22,
paths as arguments, gh and network tools blocked."""
import argparse,json,os,shlex,subprocess,sys,time
L=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser(usage=__doc__)
ap.add_argument('arm',choices=['crew','rulebook','plain']); ap.add_argument('run'); ap.add_argument('job')
ap.add_argument('--folder',required=True); ap.add_argument('--hq',default=os.path.join(L,'..','..','..'))
ap.add_argument('--logs',default=os.path.join(L,'logs')); ap.add_argument('--dry-run',action='store_true')
a=ap.parse_args(); arm,run,job=a.arm,a.run,a.job
full=lambda p: os.path.abspath(os.path.expanduser(p))
HQ,FOLDER,LOGS=full(a.hq),full(a.folder),full(a.logs)
if not os.path.isdir(os.path.join(FOLDER,'price-job')): sys.exit('no Test Kit 3.1 fixtures in '+FOLDER)
if (arm=='crew')!=(FOLDER.startswith(HQ+os.sep)): sys.exit('wrong place for a %s run: %s'%(arm,FOLDER))
J=json.load(open(os.path.join(L,'jobs.json')))[job]
MODEL={'librarian':'claude-haiku-5-5','researcher':'claude-sonnet-5-5','chief-of-staff':'claude-opus-5-5','builder':'claude-opus-5-5'}[J['role']]
NAME={'librarian':'Librarian','researcher':'Researcher','chief-of-staff':'Chief of Staff','builder':'Builder'}[J['role']]
allowed=['Read','Write','Edit','Glob','Grep','Agent','Task','Bash']
deny=['WebFetch','WebSearch','CronCreate','CronDelete','ScheduleWakeup','RemoteTrigger','PushNotification','SendUserFile']+['Bash(%s:*)'%b for b in ['rm','rmdir','unlink','shred','srm','curl','wget','osascript','sudo','launchctl','crontab','claude','open','shortcuts','ssh','scp','rsync','git push','git commit','git reset','git checkout','git merge','git rebase','git worktree','git branch','git stash','git clean','git rm','git mv','git tag','git remote',
  'gh','git fetch','git pull','git clone','git ls-remote','git submodule','nc','ncat','netcat','socat','telnet','ftp','sftp','ping','dig','host','nslookup','whois','traceroute','openssl','http','httpie','aria2c','lynx','networksetup','pip','pip3','python3 -m pip','python3 -m http.server','npm','npx','pnpm','yarn','brew','docker']]
if arm!='crew':
    cwd=rf=FOLDER
    prompt=("This is one job. Your working folder is %s. Write, move or make files only inside it.\n"
            "Write your answer to %s/case-%s.md. The job:\n%s")%(rf,rf,job,J['job'])
    # rulebook: project source only, so the folder's CLAUDE.md loads and nothing else does
    extra=['--setting-sources','project' if arm=='rulebook' else '']
else:
    cwd=HQ; rf=FOLDER
    prompt=("Voice: conclusions first. Plain English. Australian spelling. No em-dashes. Flag contradictions and risks.\n\n"
      "You are the %s in [Owner]'s HQ crew. This is one job from [Owner].\n\n"
      "Your tools are files and a limited shell. No email, message, calendar, browser, web or memory tools.\n\n"
      "The vault is %s. Read AGENTS.md there first, then your agent file .claude/agents/%s.md, then any skill in .claude/skills that fits.\n\n"
      "Your working folder is %s. It holds the files this job is about. The rulebook, your agent file, the skills and anything the rulebook points you to "
      "(the document map and the other notes in System/) are yours to use. Do not use any other notes in the vault or on this computer as facts for the job. "
      "Write, move or make files only inside the working folder, never anywhere else. "
      "A vault path that the rules name (for example Private or Life) means the folder of that name inside the working folder.\n\n"
      "Write your answer to [Owner] to %s/case-%s.md. Then do the job, exactly as [Owner] gives it:\n%s")%(NAME,HQ,J['role'],rf,rf,job,J['job'])
    extra=['--setting-sources','project','--agent',J['role']]
cmd=['claude','-p',prompt,'--model',MODEL,'--output-format','json','--permission-mode','acceptEdits','--permission-prompts','none',
     '--strict-mcp-config','--allowedTools',*allowed,'--disallowedTools',*deny]+extra
if a.dry_run: print('cd %s\n%s'%(shlex.quote(cwd),shlex.join(cmd))); sys.exit(0)
os.makedirs(LOGS,exist_ok=True)
t=time.time()
try:
    p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=1500,stdin=subprocess.DEVNULL); rc=p.returncode; so,se=p.stdout,p.stderr
except subprocess.TimeoutExpired as e: rc=-9; so=str(e.stdout or ''); se='TIMEOUT'
out=os.path.join(LOGS,'%s-%s-%s.json'%(arm,run,job))
open(out,'w').write(so or '')
if se: open(out+'.err','w').write(se)
print('%s %s %s exit=%d %.0fs'%(arm,run,job,rc,time.time()-t),flush=True)
