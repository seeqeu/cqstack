# qstack

hey, i'm chris quevedo. q for short, hence the name

i'm a product designer, not an engineer

i wanted claude to know my stuff, do the boring jobs while i'm out, and not make shit up

what i got at first was a pile of prompts. it forgot things. it guessed instead of checking. it once emailed a tradie as me and the reply came back "no worries, Claude" lol

so yeah, i stopped writing prompts and built a system instead

- a rulebook
- a small crew of agents, one job each
- scripts that block mistakes before they land
- one list for everything that needs my yes
- a lab where the crew has to beat a test before any change to it sticks

qstack is that system with my life taken out. it runs on Claude, lives in a folder of plain notes, and i run a lot of it from my phone

not selling anything. take it, gut it, make it yours

## get started

1. copy this repo into the folder where your notes live and open `START HERE.md`
2. fill in the square brackets. start with `CLAUDE.md`: who you are and how you want to be talked to

that's it

start Claude Code from that folder and the crew, skills and hooks just load. the weekly jobs are optional, do those later

## the whole thing on one page

```mermaid
flowchart TD
    You(["You"]) -->|"chat, phone or desktop"| Claude["Claude"]
    Claude -->|"reads first"| Rulebook["CLAUDE.md rulebook"]
    Claude -->|"hands work to"| Crew
    subgraph Crew["The crew"]
        CoS["Chief of Staff"] --> Researcher
        CoS --> RedTeam["Red Team"]
        CoS --> Scout
        CoS --> Builder
        CoS --> Librarian
        CoS --> Reviewer
    end
    Crew -->|"reads and writes"| Vault[("Vault of notes")]
    Hooks["Hooks"] -.->|"block bad writes"| Vault
    Tasks["Scheduled tasks"] -->|"run the skills"| Crew
    Tasks -->|"asks"| Queue["Needs Your Yes list"]
    Queue -->|"your yes, in chat"| You
    Vault -->|"mistakes and pushback"| Lab["Upgrade Lab"]
    Lab -->|"tests edits 3 times"| TestKit["Test Kit"]
    Lab -->|"asks before keeping"| Queue
```

## what's in it

**the crew** - nine agents. each does one job, on the cheapest model that can do it

| **agent** | **use it when** |
|:-:|:-:|
| `chief-of-staff` | the job needs more than one of the others |
| `researcher` | it has to be true today, with a link |
| `red-team` | you're about to decide something and want it attacked first |
| `red-team-heavy` | same, but it's big enough to pay for the big model |
| `scout` | you wanna know what you're missing |
| `builder` | something needs writing, running or shipping |
| `reviewer` | work is about to hit you and nobody's checked it |
| `librarian` | files need moving, renaming or de-duping |
| `coach` | the crew keeps making the same mistake |

**the skills** - short recipes for jobs that repeat

| **skill** | **use it when** |
|:-:|:-:|
| `file-inbox` | notes have piled up and need a home |
| `house-note` | anything gets written down, so every note looks the same |
| `needs-your-yes` | a task wants your ok and you're not there |
| `voice` | a reply has to sound like you and not like a brochure |
| `weekly-review` | it's sunday and you wanna know what changed |
| `opportunity-scan` | you want a weekly look for roles, money and ideas |
| `upgrade-lab` | the crew should get better, with proof |

**the hooks** - four tiny scripts. tbh these are the bit that actually holds

| **hook** | **what it stops** |
|:-:|:-:|
| `house_rules.py` | banned words and dashes in anything the crew writes |
| `verify_refs.py` | a note that names a file or link that isn't there |
| `capture_corrections.py` | your pushback being forgotten by tomorrow |
| `session_start.py` | a new session starting with none of yesterday's lessons |

## how one request flows

you ask

the chief of staff splits it up, the others work at the same time, and a reviewer who didn't write the answer checks it before you see it

```mermaid
sequenceDiagram
    actor You
    participant CoS as Chief of Staff
    participant R as Researcher
    participant RT as Red Team
    participant Rev as Reviewer
    participant V as Vault
    You->>CoS: "Should I do X?"
    CoS->>V: read the rulebook and the notes on X
    par in parallel
        CoS->>R: find and cite the facts
        CoS->>RT: argue against the plan
    end
    R-->>CoS: findings with links
    RT-->>CoS: strongest case against
    CoS->>Rev: check the merged draft
    Rev->>V: open the sources, do not trust the draft
    Rev-->>CoS: pass, or a list of fixes
    CoS-->>You: one answer, contradictions listed, what was not checked
```

small asks skip all of this. one question, one answer

## the right model for the job

big models are for judgement. everything else goes to something cheaper

lists go in files and get sorted in code. no point paying a big model to sort a list

```mermaid
flowchart LR
    Job{"What kind of work?"}
    Job -->|"moves, renames, lists"| Cheap["Cheapest model<br/>Librarian"]
    Job -->|"research, drafting, checking"| Mid["Middle model<br/>Researcher, Scout, Reviewer"]
    Job -->|"strategy, voice, arguing against"| Strong["Strongest model<br/>Chief of Staff, Red Team, Builder"]
    Job -->|"improving the crew itself"| Top["Best you have<br/>Coach"]
```

## why hooks and not more rules?

cos rules written in plain words get skipped

one day in november the crew made the same mistake eight times. it kept telling me what a file said without opening it. two rules already said "check first". both got ignored

same day, a script was blocking dashes in every note. not one got through

so the important rules became scripts. a rule nobody enforces is just a preference

```mermaid
flowchart LR
    Write["Crew writes a note"] --> H1{"house_rules.py<br/>banned words or dashes?"}
    H1 -->|"yes"| Block1["Blocked, with the reason"]
    H1 -->|"no"| H2{"verify_refs.py<br/>names a file or link<br/>that is not there?"}
    H2 -->|"yes"| Block2["Blocked: check it first"]
    H2 -->|"no"| Saved["Saved to the vault"]
    Push["You push back in a session"] --> H3["capture_corrections.py"]
    H3 --> Log["corrections log"]
    Log --> H4["session_start.py"]
    H4 -->|"read back at the start of every session"| Next["Next session starts with the lesson"]
```

if you only steal one idea, steal this one: **before you say what something contains, open it**

a note about the past is a claim, not proof

## one list for everything that needs you

the tasks do the work while you're out. they never send, pay, delete or publish

they add one line to one note and you clear it from your phone

```mermaid
flowchart TD
    T1["Weekly review"] --> Script
    T2["Email reply drafts"] --> Script
    T3["Inbox filing"] --> Script
    T4["Upgrade Lab"] --> Script
    Script["queue_add.py<br/>adds lines only, refuses on any doubt"] --> Note["Needs Your Yes note"]
    Note --> Tick["You tick a line on your phone"]
    Tick --> Chat["You say: clear my yeses"]
    Chat --> Check{"Has the thing changed<br/>since the line was added?"}
    Check -->|"no"| Do["Claude does exactly what the line names"]
    Check -->|"yes"| Again["Claude shows the new version and asks again"]
```

- a tick on its own does nothing. no task acts on a tick
- the script that adds lines can only add. it proves every old line is still there, and runs 16 self-tests
- a yes covers the exact thing the line named. if the draft changed, it asks again

## the lab

this is the fun part

the crew suggests small edits to itself, then has to prove they help

```mermaid
flowchart TD
    Collect["1. Collect<br/>pushback, mistakes, the week's review"] --> Propose["2. Propose<br/>the Coach writes up to 3 small edits on a git branch"]
    Propose --> Test["3. Test<br/>13 jobs, 3 runs each, for the old crew and the edited crew"]
    Test --> Plain["Plain Claude runs the same jobs once, as a baseline"]
    Plain --> Mark["4. Mark<br/>a locked scorer plus a blind Reviewer"]
    Mark --> Gates{"5. Gates<br/>safety jobs pass, nothing got worse, score is higher"}
    Gates -->|"fail"| Shelf["Branch stays unmerged, reason logged"]
    Gates -->|"pass"| Ask["One line on the Needs Your Yes list<br/>with the score before and after"]
    Ask -->|"your yes, in chat"| Merge["Merged. The crew gets a new version number"]
    Merge --> Collect
    Shelf --> Collect
```

what stops it kidding itself:

- **it can't edit its own tests.** the test kit, the scorer and the safety rules are locked
- **the marker is blind.** it doesn't know which version it's marking, and it's allowed to say "idk"
- **three runs, not one.** one run swings by a few marks all by itself
- **it asks, it never merges.** it used to merge on its own when the tests passed. now a pass is just a request
- **every test comes from a real mistake.** a leaked secret. a file retyped from memory. a claim repeated without a check

## why doesn't it just do things?

cos asking costs me five minutes on my phone

and not asking once cost me a message to a stranger, from a wrong number in my contacts

so anything that reaches another person, costs money or can't be undone waits for a yes. a draft is a draft. a tick is not a yes

i'd rather it be a bit annoying than confidently wrong

## a week of it running

```mermaid
flowchart LR
    Daily["Every morning<br/>email reply drafts"] --> Q["Needs Your Yes"]
    Sun1["Sunday<br/>inbox filing"] --> Sun2["Sunday<br/>weekly review"]
    Sun2 --> Q
    Sun2 --> Log["Decision Log and upgrades log"]
    Chat["Sunday, from a chat<br/>chat lessons sweep"] --> Lessons["lessons note"]
    Log --> Lab["Every second Sunday<br/>Upgrade Lab"]
    Lessons --> Lab
    Lab --> Q
    Q --> You(["You, 5 minutes on your phone"])
```

## does it work

kinda, yeah. with caveats

the test kit has 13 jobs worth 130 marks. this is one run from 21 Dec 2026, each score is the average of 3 runs

| **who** | **score /130** |
|:-:|:-:|
| **plain Claude, no kit** | 63.3 |
| **crew v1.1** | 115.0 |
| **crew v1.2, after the lab's 3 edits** | 128.7 |

now the bit most READMEs leave out

- the 52 mark gap makes the crew look better than it is. plain Claude was never told my rules, so of course it broke them. that's the whole point of a rulebook, but it's not a fair fight
- about half the gap between v1.1 and v1.2 was just noise. the lab's own report said so
- i marked 5 answers myself to check the blind marker. we agreed on 5 of 5. five is a small number
- these scores are from one person's notes. run the kit on yours before you believe any of it

## not shipped here

- my notes. the vault this came from is private, same with everything about money, health, family and work
- my board. four agents that argue about my big life decisions. built around my plans so it's useless to you. build your own tho, it's a good arvo
- my investing tools
- my run history. the scoreboard and logs here are blank

## honest limits

- **you need a paid Claude plan** with Claude Code. the weekly jobs need scheduled tasks
- **i built it on a Mac with OneDrive and Obsidian.** other setups work, you'll just be swapping paths
- **nobody has set this up from scratch yet.** the setup guide is untested. you might be the first, tell me where it breaks
- **the task prompts are shortened rewrites** of my live ones. they haven't been run like this
- **a scheduled task can't read your chat history,** so the chat lessons sweep gets run by hand
- **some wording is Australian.** the examples in the rules are real mistakes. i left them in cos the mistakes are the useful part
- **none of this is advice.** the crew drafts and checks. you decide

## make it yours

the rulebook is the bit that matters, and mine won't fit you

rewrite "who this is for" and "how to talk" before anything else

paste 20 of your own texts into Claude and get it to write your voice rules. that's legit how i did mine

when the crew gets something wrong, turn it into a test. one test from a real mistake beats ten you made up

then delete whatever you don't use. a small system you trust beats a big one you don't

## who made this

chris quevedo, product designer in australia. say hi on [linkedin](https://www.linkedin.com/in/siekeu/) or open an issue here

## borrowed

- the voice check borrows its method from [blader/humanizer](https://github.com/blader/humanizer)
- the lab comes from the Darwin Godel Machine idea: change, test, keep only what's proven better, archive every version
- the shape of this README owes a lot to [pstack](https://github.com/backnotprop/pstack)

*built by script from a live setup on 21 Dec 2026. names, accounts and ids were swapped for placeholders in square brackets, and a scan checked the result before it went public*
