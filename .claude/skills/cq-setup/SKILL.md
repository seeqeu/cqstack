---
name: cq-setup
description: First-run setup for cqstack. Asks about ten quick questions and fills in the blanks in AGENTS.md, the voice rules and Settings, so a new owner never faces an empty page. Use when someone has just installed cqstack, says "set me up", or AGENTS.md still has square-bracket blanks.
---

# cq-setup

Turn a fresh copy of cqstack into someone's own setup in about ten minutes. Every question has a default, so "skip" or "you pick" always works. `examples/sam.md` shows what a finished setup looks like.

## Steps

1. **Check where you are.** Read `AGENTS.md` and count the square-bracket blanks. If there are none, say setup is already done and stop
2. **Say what's about to happen** in two lines: about ten questions, the files stay here but your AI provider sees the conversation, every answer can be changed later in `AGENTS.md`
3. **Ask in small batches.** Use the question tool if there is one, two to four questions at a time. Offer the default as the first choice
4. **Write the answers in.**
   - The name blanks (`[Owner]`, `[City]`, `[Employer]`) appear across many files. Replace every one with a short script over the folder's `.md` files, but skip linked files, closed folders, `.git/` and `System/Lab/fixtures/`: the tests need those files exactly as they are. Then search again and prove none are left. No employer (self-employed, student, retired): use their business name, or "their work"
   - Edit the sentence blanks in `AGENTS.md`, the voice skill and `System/Settings.md` in place. Never retype a whole file
   - Remove the "Fill this in" and "Fill these in" prompt lines once the lines under them are filled
   - **Only write what they said.** A line with no answer stays exactly as it was. Never invent an aim, a project or a detail to make a line look finished
5. **Show what changed.** A short list of each blank and what it became
6. **Check the generated roles.** If this folder uses Codex and the agent definitions changed, preview differences with `python3 .codex/port_agents.py --check`. Preserve any local edits before regenerating with `python3 .codex/port_agents.py`. Reload the project to pick up changes. **Run the check.** `python3 check.py`. Report the result
7. **First win.** Suggest one real job to try right now, matched to their answers. For example "full loop: plan something for this weekend" or "double check this" on a draft they already have. Tell them `.claude/skills/cq-mode/checklist.md` is where their own rules go, and to add to it when something goes wrong

## The questions

| **#** | **Ask** | **Fills** | **Default if skipped** |
|:-:|:-:|:-:|:-:|
| **1** | What should I call you? | `[Owner]` everywhere | "you" |
| **2** | What do you do, and where? One line | "Who this is for", `[Employer]`, `[City]` | leave the employer out |
| **3a** | What are you aiming for in the next few years? One line, or skip | "Who this is for" | leave the line as it is |
| **3** | What do you want the crew to help with most? Pick up to three: work, money, home and family, side projects, health and fitness, admin | "Who this is for" | work and admin |
| **4** | How should replies sound? Short and casual, short and formal, or detailed | "Reply style" | short and casual |
| **5** | Which spelling: Australian, British or US? | "How to talk" | guess from their own messages |
| **6** | Paste 10 to 20 messages you've actually sent, from any chat. Or skip | voice skill rules | plain, friendly, no emoji |
| **7** | Any folder the crew must never open? | "Off-limits" | none |
| **8** | Want your notes on your phone, or jobs that run in the cloud? If so, point at `docs/notes-everywhere.md`. Also ask which cloud drive holds their documents, if any | "Where things live", `System/Settings.md` | this computer only |
| **9** | Mac or PC? | "Who this is for" | ask the system |
| **10** | Want the weekly jobs now or later? | nothing yet: point at `tasks/README.md` | later |

## Writing the voice rules from their messages

If they paste messages for question 6:

1. Read them all. Note: capitals or lowercase, full stops or not, typical length, words they use a lot, words they never use, emoji, swearing
2. Write four lines into the voice skill's blanks, in plain words, with one short example each
3. Show the four lines and ask "sound like you?" before saving
4. Never copy their messages into any file. Only the rules go in

## Never

- Ask for passwords, account numbers or anything that belongs in `Private/`
- Guess an employer or city they didn't give
- Fill a blank with something that sounds like the original owner of cqstack
- Turn on scheduled tasks, a sync or a GitHub repo. Those are separate steps, each with their yes
- Touch anything in `System/Lab/fixtures/`
- Add a deny rule or change `.claude/settings.json` without saying so in the reply. Adding their off-limits folder to the deny list is good, just say you did it. Never add `Private/`: any deny rule on it also stops the crew filing a secret into it. The rulebook and `.gitignore` protect it instead

**Reply when done:** what was filled, what's still blank and why, the check result, and the first job to try. Then "not checked:"
