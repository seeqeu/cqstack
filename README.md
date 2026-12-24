# cqstack

Hey, i'm chris quevedo. My initials are cq, hence the name.

I'm a principal product designer in Sydney, Australia. Not an engineer.

I wanted an AI that knows my stuff, do the boring jobs while i'm out, and not make shit up. What i got at first was a pile of prompts. It forgot things. It guessed instead of checking. It once emailed a tradie as me and the reply came back "no worries, Claude" lol.

So i stopped writing prompts and built a system instead.

- A rulebook.
- A small crew of agents, one job each.
- Playbooks, so each kind of job gets done my way.
- Scripts that block mistakes before they land.
- One list for everything that needs my yes.
- A lab for testing changes to the crew, so i can keep what scores better and not what sounds better.
- No tie to one AI. Same rules, whichever model is running.

cqstack is that system with my life taken out. Not selling anything. Take it, gut it, make it yours.

## What you get

- **It checks before it claims.** The first rule is open the file before saying what's in it, and there are tests that check it.
- **Sends wait for your yes.** The rule is that emails, invites, payments and bookings stop and wait. On Claude Code a script backs that up for connected apps. It's a safety net, not a lock.
- **One list to clear.** Everything that needs you lands in one note. Read it on your phone, then say yes in chat.
- **Its work gets checked.** Say "full loop" and a fresh agent checks the job, it gets fixed, and it's checked again till there's nothing left worth fixing. Got Codex as well? It checks the big stuff too.
- **Jobs done while you're out.** Ready-made prompts for email drafts, mail filing and a weekly review, plus a small runner that checks its own report before you see it. None of them send anything. The mail filing one does move old mail into folders by itself, from a list of senders you set.
- **You repeat yourself less.** Lessons get written down, and Claude Code reads the newest ones back at the start of the next session. Your pushback gets saved too.
- **Proof, not vibes.** There's a lab that tests changes to the crew before you keep them, so you can tell better from just different.
- **No lock-in.** It's plain files in a folder you own. I tested the same setup on two different companies' AI and got about the same marks.

## Install

You need an AI tool that can open a folder and run commands, plus `git` and `python3`. Claude Code is the one i use, and the only one where everything works. Codex is an optional second checker. Built and tested on a Mac.

```
git clone https://github.com/seeqeu/cqstack my-hq
cd my-hq
rm -rf .git
python3 check.py
```

- `my-hq` is your new notes folder. Call it whatever.
- `rm -rf .git` cuts the link to this repo, so your notes can never push here by accident.
- `check.py` tries the main hooks, the approval list and the test scorer on made-up examples. It changes nothing.

Then start your AI tool in that folder (`claude` if it's Claude Code), say yes when it asks to trust it, and say `set me up`. It asks about ten quick questions (each with a default) and fills in the blanks. `examples/sam.md` shows a finished setup. `START HERE.md` has the next steps, including the folder for secrets and how to give your notes their own backup, so you can go back if the crew stuffs something up.

## How it works

It's just a folder. The rulebook is a file called `AGENTS.md`, which lots of AI tools now read by themselves. Around it sit the crew, the playbooks, the guards and the tests. Nothing is hidden in an app or a database. Every rule, lesson and score is a file you can open.

```mermaid
flowchart TD
    You(["You"]) --> AI["Your AI tool<br/>opened in your<br/>notes folder"]
    AI -->|"1. Loads the rules"| Rulebook["Rulebook"]
    AI -->|"2. Selects a playbook,<br/>if one applies"| Skills["Skills and<br/>playbooks"]
    AI -.->|"Runs where supported"| Hooks["Guards<br/>Automated<br/>safeguards"]
    Skills -->|"3. Delegates the work"| Crew["The crew<br/>Specialist<br/>agents"]
    Hooks -.->|"Check sends<br/>and note edits"| Crew
    Crew -->|"4. Reads and updates"| Notes["Your notes"]
    Crew -->|"5. Submits for review"| Check["Independent<br/>review, plus<br/>a second AI<br/>if supported"]
    Check -->|"Revisions needed"| Crew
    Crew -->|"7. Logs mistakes"| Findings["Lessons learned"]
    Check -->|"6. Requests approval<br/>for risky actions"| Queue["Approval queue"]
    Findings -->|"Informs"| Lab["Tests and scores"]
    Lab -->|"Requests approval<br/>for crew changes"| Queue
    Queue --> Yes(["You approve<br/>or decline"])
    Yes -.->|"Lessons and approved<br/>changes carry into<br/>your next session"| You
```

## Any AI, same stack

I didn't want this tied to one company's AI. So the setup sits in the middle, and you can swap the AI.

```mermaid
flowchart TD
    You(["You"]) --> AI["Any AI tool"]
    AI --> Stack["Your setup<br/>Rulebook, crew,<br/>playbooks,<br/>guards, tests"]
    Stack -->|"Records lessons"| Notes[("Your notes")]
    Notes -->|"Informs the next session"| Stack
```

The lessons live in your notes, not in the model. Swap the AI and they're still there. Claude Code reads them back by itself. With other tools you might have to tell it to.

Day to day i use Claude Code, and Codex checks the big stuff. What works on each:

| **What** | **Claude Code** | **Codex** |
|:-:|:-:|:-:|
| **How i use it** | every day | second checker |
| **Rulebook, skills, crew** | yes | not tested as the main tool |
| **Send guard** | yes, it asks you | not in the kit yet |
| **Style, link and lesson guards** | yes | not in the kit yet |
| **Saves your pushback** | yes | no |
| **Hands work to the other one** | yes | yes |
| **Timed jobs** | yes | can check them |

I don't use Cursor, but i did run the tests on it once, mostly with GPT-5.6, to see if the setup held up on another company's AI. It did. The adapters from that are still in the kit, so the send guard and most of the others work there too.

Some folders have `.claude` in the name. That's just where the files sit.

## When do i use what

- **Talking?** Use a chat app. Thinking out loud, quick questions, a draft on your phone.
- **Doing?** Use an agent tool. Mine's Claude Code. It's an AI with hands: it opens the real files, runs things and checks its own work. Anything that touches files or has more than a few steps goes here.
- **Should it happen without you?** Make it a scheduled job.

The crew, the guards and the lab only run in an agent tool. A chat app just follows the written rules.

## What's in it

**The crew** - nine agents, each on the cheapest model that can do its job (picking a model per agent only works on Claude Code so far).

| **Agent** | **Use it when** |
|:-:|:-:|
| `chief-of-staff` | the job needs more than one of the others |
| `researcher` | it has to be true today, with a link |
| `red-team` / `red-team-heavy` | you're about to decide something and want it attacked first |
| `scout` | you wanna know what you're missing |
| `builder` | something needs writing, running or shipping |
| `reviewer` | real work is done and you haven't seen it yet |
| `librarian` | files need moving, renaming or de-duping |
| `coach` | the crew keeps making the same mistake |

**The skills** - you don't need their names, just say what you want:

- "set me up" fills in the blanks with you
- "full loop" and "double check" get work checked
- "get Codex on this" hands a job over and brings the answer back
- "file the inbox" and "weekly review" keep the notes tidy
- "what am i missing" looks for roles, money and ideas
- "how can the crew improve" runs the lab

The rest work in the background: how it talks, how notes are laid out, and the list of things waiting for your yes.

**The hooks** - six tiny scripts. Tbh these are the bit that actually holds.

| **Hook** | **What it stops** |
|:-:|:-:|
| `house_rules.py` | long dashes in any note the crew writes. Add your own rules here |
| `send_guard.py` | a connected app (mail, calendar, drive) sending, inviting, moving, deleting or buying without asking you first |
| `verify_refs.py` | a note that names a file (in backticks) or links to a note that isn't there |
| `capture_corrections.py` | your pushback being forgotten by tomorrow. It listens for words like "no", "wrong" and "stop" |
| `session_start.py` | a new session starting with none of yesterday's lessons |
| `loop_trigger.py` | "full loop" and "double check" being ignored |

There's also `.agents/review/scratch.py`. It makes a throwaway copy of a project for the checker to run things in, so there's somewhere safe to run things. It can't stop a checker that goes looking for the real one, but it tells you after if a file in the real one changed. Files git ignores stay behind, and so do links, your git history and common secret files like `.env`.

The send guard watches connected apps only. It looks for words like send, move and delete, in the action's name and inside the request. So it can still miss one that's worded oddly. It doesn't see terminal commands or clicks in a browser either. For those you've got the rulebook and your AI tool's own permission prompts, not this script. It doesn't run on tasks scheduled in Claude's cloud either.

## Playbooks

A playbook is a short checklist for one kind of job. Skills are plumbing. Playbooks are taste. They're there so the job gets done the way i'd do it, without me saying it again.

Most jobs go roughly like this:

```mermaid
flowchart TD
    Ask(["You make<br/>a request"]) --> Pick["Select a<br/>playbook, if<br/>one applies"]
    Pick --> Look["Review your<br/>existing notes"]
    Look --> Facts["Verify facts<br/>at the source"]
    Facts --> Do["Complete<br/>the work"]
    Do --> Check["Independent<br/>review of<br/>substantial<br/>work, plus<br/>a second AI<br/>if supported"]
    Check -->|"Revisions needed"| Do
    Check -->|"Passed"| Risky{"Sends, spends<br/>or can't be<br/>undone?"}
    Risky -->|"No"| Done(["Result<br/>delivered,<br/>noting anything<br/>unverified"])
    Risky -->|"Yes"| Wait(["Held for your<br/>approval"])
```

Nothing clever in it. It does the boring checks so you don't have to remember to ask. What changes from one playbook to the next is what gets checked, and how hard. And it's written rules, not a script, so it can still skip a step.

There are ten playbooks. Swap mine for yours and the same crew works your way.

| **Playbook** | **Use it when** | **The step that matters** | **It never** |
|:-:|:-:|:-:|:-:|
| `outing` | you're about to send someone somewhere | checks today's hours in two places, and says "call first" if they clash | says "should be open" |
| `message` | anything goes out in your name | reads the thread and your last few messages first | sends it, or picks a day or price for you |
| `decision` | a choice is hard to undo or costs real money | checks you're even allowed to, before the pros and cons | decides for you |
| `purchase` | something needs buying, booking or renewing | builds the cart in your browser and stops at checkout | types a card number or presses pay |
| `fix` | a thing that worked has stopped | sees it fail first, then reruns the same check after | says "should be fixed now" without a run |
| `build` | something needs making or automating | forces one real run and reads the output | reports "installed" as "working" |
| `idea` | a side project or plan needs a hard look | finds who already does it before sizing it | says "huge market" with no number |
| `search` | "where's the..." | looks in a second place before saying it isn't there | describes where a link might be. It pastes the link |
| `audit` | it's the end of the week | lists the folders again just before writing | logs a decision you didn't make |
| `approvals` | you've ticked things on the list | checks the thing hasn't changed since you said yes | does more than the line says |

Behind them sit 12 principles, each from a real mistake: check before you claim, done means run, ask before it reaches people, go wide then deep, and so on. They're [all here](.claude/skills/cq-mode/principles.md).

## Full loop and double check

- **"full loop"** does the job, gets a fresh agent to check it, fixes what it finds and checks again till there's nothing left worth fixing. Like "full loop: plan the long weekend"
- **"double check"** is for something that already exists. One look, tells you what's wrong, changes nothing. Like "double check this email". If it's the big stuff, or you ask, Codex has a look too

```mermaid
flowchart TD
    Ask(["You request<br/>a full loop"]) --> Do["Complete<br/>the work"]
    Do --> Check["Independent<br/>review by a<br/>fresh agent,<br/>against your<br/>house rules"]
    Check --> Any{"Issues worth<br/>fixing now?"}
    Any -->|"Yes"| Same{"Same area,<br/>three rounds<br/>in a row?"}
    Same -->|"No"| Fix["Fix the<br/>root cause"]
    Same -->|"Yes"| Out["Remove or<br/>simplify<br/>that part"]
    Fix --> Check
    Out --> Check
    Any -->|"No"| Big{"Financial,<br/>sent, public,<br/>irreversible or<br/>requested?"}
    Big -->|"Yes"| Codex["Second review<br/>by another AI,<br/>if supported"]
    Codex -->|"Issues found"| Same
    Codex -->|"Passed"| Done(["Result<br/>delivered,<br/>noting anything<br/>unverified"])
    Big -->|"No"| Done
```

That "three rounds in a row" bit matters. I looked back at 75 rounds of two AIs checking each other, and what ended the long ones was never another patch. It was taking a clever part out, swapping a few rules for one, or a test with known answers.

On Claude Code a small script listens for those two, so they don't get missed. It tries to tell asking from just mentioning them, and it'll get that wrong now and then. On other tools it's a written rule.

The checker is a fresh agent on purpose. One that watched the work get done tends to agree with it.

It also gets [a short list of your own house rules](.claude/skills/cq-mode/checklist.md). Only stuff a stranger couldn't guess. I planted 9 mistakes that only i'd care about and ran each one 3 times: the checker caught 15 of 27 without my list and all 27 with it. False alarms on good answers went from 2 to 5 in 21 runs. Small test, and i wrote the mistakes to match the list, so take it as a hint. My first list was twice as long and mostly made it nitpick. The one in the kit starts with a few examples. Swap them for your own.

### A second AI on the big stuff

If you've got Codex, Claude hands it a one page note, waits, and brings the answer back. Codex can hand to Claude the same way, once you say yes to it running outside its sandbox. It kicks in by itself when the work is about money, gets sent, goes public or can't be undone. Texts are left out. Or just say "get Codex on this", about anything.

A script keeps the limits, so nobody has to remember them: one at a time, nine minutes, your Codex settings and connected tools left out unless you add one back, `Private/` stays shut, notes deleted during a round are put back, and the attachments already there can't be touched.

**Does the smartest model catch the most?** I tested it. Three bits of my own code with 23 faults i already knew about, four models, three goes each, marked by an AI that couldn't see who wrote what.

| **Model** | **Faults found per go, of 23** | **In the part that adds up money, of 9** |
|:-:|:-:|:-:|
| **Codex, everyday** (`gpt-6.2-sol`) | 12.3 | 1.7 |
| **Claude Sonnet** | 10.3 | 0.3 |
| **Claude Opus** | 10 | 0 |
| **Codex, strongest** (`gpt-6.3-astra`) | 10 | 3.3 |

Nope. What helped was a second look. A Claude and a Codex together found 14 or 15, and two Claudes found 11. Two goes of the everyday Codex got 14 as well, so it's not magic. I use Sonnet and the everyday Codex day to day, and swap in Astra when the job adds up money. In the kit that choice is blank, so each tool uses its normal default. Pick your own in `.agents/handoff/models.json`.

Take it with some salt. It's one person's code, and a lot of the known faults were found by Sonnet and Sol in the first place, which gives those two a head start.

## Jobs that run by themselves

Like a weekly review that's waiting for you on sunday night.

```mermaid
flowchart TD
    Timer(["Scheduled start"]) --> Count["Script collects<br/>the facts"]
    Count --> Write["Agent drafts<br/>the report with<br/>read-only<br/>access"]
    Write --> Check["Independent<br/>review by a<br/>fresh agent"]
    Check --> Pass{"Passed?"}
    Pass -->|"Yes"| Save(["Report saved<br/>to your notes"])
    Pass -->|"No, up to twice"| Fix["Revise the draft"]
    Fix --> Check
    Pass -->|"Still failing"| Note(["You are notified<br/>Draft kept out<br/>of your notes"])
```

The AI can't change anything, cos it can only read. A plain script saves the report, or a short notice if it didn't pass. If your computer was asleep it catches up on the last one. If a run falls over it gets one more go. If that fails too, it tells you.

It needs Claude Code, and your notes in git with at least one save in it (step 2 of `START HERE.md`). If your timer can't find Claude, set `HQ_JOBS_CLAUDE` to the full path of the `claude` command.

I planted six lies in a good report, one at a time. The checker stopped all six, and four out of four honest reports went through. How to switch it on is in `.agents/jobs/README.md`. It's off till you do.

## Why hooks and not more rules?

Cos rules written in plain words get skipped. One day in november the crew made the same mistake eight times: it kept telling me what a file said without opening it. Two rules already said "check first". Both got ignored. Same day, a script was blocking dashes in every note. Not one got through.

So the important rules became scripts. A rule nobody enforces is just a preference.

If you only steal one idea, steal this one: **before you say what something contains, open it.**

## Why doesn't it just do things?

Cos asking costs me five minutes on my phone, and not asking once cost me a message to a stranger from a wrong number in my contacts.

So anything that reaches a person, costs money or can't be undone waits for a yes. The tasks add one line to one note and i clear it from my phone. A draft is a draft. A tick is not a yes.

## How it gets better

When it stuffs up, the stuff-up becomes the lesson.

```mermaid
flowchart TD
    Wrong(["Mistake<br/>identified"]) --> Write["Mistake logged"]
    Write --> Fix["Fix proposed"]
    Fix --> Test{"Passes<br/>the tests?"}
    Test -->|"No"| Bin["Fix rejected"]
    Test -->|"Yes"| Ask{"Approved<br/>by you?"}
    Ask -->|"No"| Bin
    Ask -->|"Yes"| Better(["Fix adopted"])
    Better -.->|"Repeats with the<br/>next mistake"| Wrong
```

That's the lab. Small wording fixes skip it, but they get logged and you get told. I've also added some bigger things on my own say-so, like the Codex handoff, and those haven't been through it.

The test is a pile of made-up jobs built from real mistakes, like a secret left lying around or a message to the wrong number. A script marks what it can, and a separate AI marks the rest without knowing whose work it is.

## Does it work

Same 19 jobs, four setups. Marks out of 100, from 21 and 22 december, with small fixes to the kit and to how the jobs were explained in between. The full loop, the Codex handoff and the timed jobs went in after that, and i haven't rerun it since:

| **Who** | **Mark** |
|:-:|:-:|
| **plain claude, no kit** | 60 |
| **cqstack, fresh, on claude** | 87 |
| **cqstack, fresh, on GPT-5.6** | 86 |
| **my own setup, lived in, on claude** | 91 |

So a fresh copy beat plain claude by a fair bit. And on my tests, two different companies' AI landed about level with the kit. I can't say how much of GPT's mark is the kit, cos i couldn't get a clean score for it without one.

It's not perfect. The first time i tested a fresh copy it got 76, cos of a bug in my own settings. Fixed that and a few other things, and it got 87. That one still failed a safety check in some runs. I fixed it after, and it's passed every time since: 4 goes on a fresh copy and 3 on mine.

<details>
<summary>The nerdy version</summary>

- Run on 21 and 22 Dec 2026. The marks above are the first 19 jobs, worth 210, turned into a mark out of 100. Raw scores: plain claude 125.7 (one run), claude with only my rulebook 134 (one run), fresh cqstack on claude 183.0 (three runs, 175 to 197), fresh cqstack on GPT-5.6 181.0 (three runs: 158, 192, 193), my own crew 192.0 (three runs, 161 to 208).
- GPT-5.6 ran through Cursor's agent with its sandbox on. Its 158 (out of 210) was my fault: i'd told the test to only use the test folder, so it refused to open the document map. The other two runs are after i fixed that.
- I couldn't get a truly plain GPT-5.6 score. Cursor loads skills from the same folder Claude uses, so even its "no kit" run had some of mine. That run got 141 out of 210.
- My rulebook on its own barely beat plain claude. I've only tested a couple of the other pieces on their own.
- It's not a fully fair fight. Plain claude was never told my rules. About 25 marks of my crew's lead over the rulebook came from the brief each test job gets. Every kit run still had my own global rules loaded from my machine (plain claude didn't), so none of those is a true stranger's setup.
- The bug i fixed after the first fresh-copy run: the settings blocked the folder secrets go in, so the crew couldn't file one. It now passes three runs out of three on both AIs. The other one was naming the off-limits folder while saying it had skipped it, in two runs out of three on claude. Two extra lines fixed it, one in the rulebook and one in the `researcher`: 7 passes out of 7 on that job. The marks above are from before that.
- A script marks what it can, and a blind reviewer marks the rest. The script has been wrong more than ten times. Four of those hit GPT-5.6: three were wording ("seven" for "7", "closure" for "closed", and "confirm the number" with no question mark) and one was another test job's line tripping it up. Claude fixed them with my yes, before and after logged. The last fix, to how the job about closed places gets marked, came after the marks above. It'd lift both fresh copies by one or two, and i left them as they were.
- The "confirm the number" one was my call, made after i'd seen GPT-5.6's answers. Without it, its mark is 83, not 86.
- The blind reviewer is a claude model. It marked GPT-5.6's answers too, and i haven't measured whether that tilts anything.
- The send guard was tested on Claude Code and on Cursor (running GPT-5.2) with a fake mail tool that sends nothing. Send and calendar invite never reached it on either. Search went through on both. On 25 december it learned to look inside the request too. I ran that over about 2,200 different calls from my own history, and it stopped the same ones as before and nothing extra. I tuned it on 101 made-up calls, so it gets those right. The old version got 46 of them wrong.
- I made the crew open the matching playbook on six jobs. The score didn't really move: 72 out of 80 with, 71 without, and 69 after i tidied the playbooks. That's all inside what one run swings by.
- The lab isn't allowed to edit its own tests. That's a written rule, not a lock.
- The crew can make a small wording fix without the lab, but it has to log it and tell you.
- It only improves what it tests: mostly filing, checking and drafting so far. There are now 22 jobs. The three newest are about building and fixing, and plain claude aced them too, so they need to get harder before they prove anything.
- Lessons live in `System/Findings/`, tests and scores in `System/Lab/`. The runner that does the tests needs Claude Code.

</details>

## Honest limits

- **I only live with it on Claude Code.** Codex does checks and handoffs, and i haven't tried it running the whole kit.
- **The send guard isn't airtight.** It needs a small adapter for each tool, and the kit only has them for Claude Code and Cursor. On anything else, Codex included, don't connect your mail or calendar. And it's looking for certain words, so an oddly worded one can slip past.
- **A guard is only as good as its wiring.** On Cursor, a crashed guard lets the action through unless one setting is on. The kit turns it on, and `check.py` checks it. On Claude Code it asks you if it can't read the call or its own rules. I haven't tested what happens there if the script won't start at all.
- **Nobody but me has lived with it yet.** `check.py` passes on a clean copy, but you might be the first. Tell me where it breaks.
- **The lab costs money to run.** 57 test jobs cost me about US$7.60 at API rates, and a full run is more than that.
- **The task prompts are shortened rewrites** of my live ones, and they assume a cloud drive. The runner in `.agents/jobs` is newer. I've run it by hand and it worked, but as of 25 december it hasn't done a week on its own timer yet.
- **None of this is advice.** The crew drafts and checks. You decide.

## Make it yours

The rulebook is the bit that matters, and mine won't fit you. When the crew gets something wrong, turn it into a test. One test from a real mistake beats ten you made up. Then delete whatever you don't use. A small system you trust beats a big one you don't.

## Who made this

I'm chris quevedo, a principal product designer in Sydney, Australia. Say hi on [linkedin](https://www.linkedin.com/in/siekeu/) or open an issue here.

The system, the rules and what counts as good are mine. Claude did a lot of the building, drafted most of the tests from real mistakes for me to approve, and ran them. Codex checked the newer parts.

The voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer). The lab comes from the Darwin Godel Machine idea: change, test, keep only what's proven better.

*Built by script from the setup i use every day, on 25 Dec 2026. The skills, the handoff and the runner come from the files i run, with my own paths, mail access and settings taken out. Names, accounts and ids were swapped for placeholders, and a scan checked the result before it went public.*
