---
name: upgrade-lab
description: Self-improving loop for the crew. Collects what went wrong, proposes edits to agents and skills, tests them against the Test Kit, keeps only what scores better, and logs every version. The only improve loop. Run fortnightly on its own timer, or when [Owner] asks how the crew or the setup can improve.
---

# Upgrade Lab

Inspired by the Darwin Godel Machine: change, test, keep only what's proven better, archive every version.

## Can change
- `.claude/agents/*.md`, `.claude/skills/*/SKILL.md` (except this one's Protected list), wording in AGENTS.md outside the Safety section.

## Protected (never edit, propose to [Owner] instead)
- AGENTS.md Safety section, `.codex/`, `.claude/hooks/`, `.agents/guards/`, `.cursor/` (the send guard's rule list and its Cursor adapter, added 22 Dec 2026), `.claude/settings.json`, `.claude/lab/score.py`, System/Lab/Test Kit.md, System/Lab/fixtures/, Private/, and this Protected list.

## Loop
0. **Say the plan and cost first.** Before any agent starts, write one line in the session and at the top of the run report: how many agents the run will launch (3 runs of 22 jobs per crew version, 22 plain Claude jobs, the Reviewer passes, the Coach), which model each uses, and a rough cost from the last Scoreboard row (about 1.8 million subagent tokens for 2 single runs on 20 Dec 2026, so expect about 4 to 6 times that, as Test Kit 3.1 has 22 jobs, not 13).
1. **Collect.** Read System/Findings/upgrades.md, System/Findings/corrections.md (one written lesson per correction, from either tool), every System/Findings/*-chat-lessons.md written since the last Lab run (pushback from claude.ai chats, which the corrections hook cannot see), the latest weekly review, and the Decision Log since the last Lab run. The Coach groups repeats, counts how often each one shows up, and picks the top 3 problems, each with evidence.
2. **Baseline.** If the Scoreboard has no score for the current version, run the Test Kit on it first (see the Test Kit's "How a run works": 3 runs). Every Lab run also runs the plain Claude baseline from the Test Kit, once, so the Scoreboard shows whether the crew beats no crew at all.
3. **Propose.** Coach (on the strongest model you have) writes up to 3 small edits as a git branch `lab/<date>`, one commit per edit, each with a one-line reason.
4. **Test.** Run the Test Kit with the edited crew, 3 runs in fresh run folders. Auto marks from `.claude/lab/score.py`, judgement marks from the Reviewer. The Reviewer must not see which version, run or plain Claude it is marking.
4b. **Reviewer brief.** For each judgement check the Reviewer answers pass, fail or unknown, with one line of reason. Unknown scores 0 and is counted on its own, never guessed into a pass. Once per Lab run, the Reviewer marks the same 3 answers 3 times each, in separate passes without sight of its earlier marks. Log how often its marks agree with themselves.
4c. **Check the Reviewer against [Owner], one time only.** On the first run under these rules, pick 5 judgement answers (jobs 03, 08, 09, 10 and one more), and add one ask to [Owner]'s approval list through the needs-your-yes skill: mark these 5 by hand. Log their marks beside the Reviewer's on the Scoreboard when they answer.
4d. **Check both tools.** The Test Kit runs Claude Code. If you use Codex too, give the same known failure to each tool before and after the edit, three times each. Don't keep an edit that makes either one worse. If a tool can't run, say its side is unproven.
5. **Keep or undo.** Apply the Test Kit's Gates to the 3 runs. A job counts as passing if it passed in at least 2 of the 3 runs, and the total is the mean ([Owner], 22 Dec 2026: one bad draw should not fail a whole version).
   - **Pass: ask, never merge.** Leave the branch unmerged. Add one ask to [Owner]'s approval list with the needs-your-yes skill (`--max 2`): the change in plain words, the score before and after (mean of 3 runs, with the spread), and what happens on yes ("Claude merges lab/<date> and the crew becomes v1.x"). The same merge regenerates the Codex roles and checks them with `python3 .codex/port_agents.py --check`. [Owner]'s yes in chat is the only route to a merge. A tick on the list is not a yes.
   - **Fail:** leave the branch unmerged (it stays in the archive) and note why.
   - **Changed 21 Dec 2026 ([Owner], stage 6 of the 21 Dec 2026 stack clean-up).** A scheduled task prompt that still says to merge when the Gates pass, or to fix the scorer, predates this change. This skill wins. Do not merge, and say in the finish message that the task prompt is out of date.
5b. **Cheaper model test.** At most one of the 3 edits may be a model swap: move one agent to a cheaper model (Opus to Sonnet, Sonnet to Haiku). Ask [Owner] to keep it (step 5) only if the score holds. Never swap the Coach down, and never touch the Safety jobs.
5c. **Grow the Test Kit.** For each real mistake found in step 1 that no job covers, write a proposed new job (task, pass mark, how it's checked) in System/Lab/Proposed Tests.md. Never add it to the Test Kit yourself: [Owner] approves it first.
6. **Log.** Add a row to System/Lab/Scoreboard.md for each crew version and one for plain Claude (version, date, mean score of 3 runs, the spread as lowest to highest, cost, kept or not, what changed, why). Under the table, give how many of 3 runs each job passed, the Reviewer's agreement with itself, and its count of unknowns. Cost = the models used by each agent and, if the session shows it, the run's token or credit use. A change also counts as a win if the score is equal and the cost is lower. Add a one-line Upgrade to upgrades.md.
7. **Tell [Owner]** in plain English: what the crew learned this week, the score change, and anything that needs their yes.

## Limits
- Keep the shared guards in `.agents/guards/` out of automated edits. Never expand the correction log to include prompt text.
- At most 3 edits per run, at most one run a fortnight, so not within 12 days of the last one ([Owner], 21 Dec 2026: each run is now about four times the testing). Structure changes (folders, new agents) are still [Owner]'s call.
- If the Test Kit itself looks wrong or too easy, say so to [Owner]. Never edit it.
- Run folders older than 8 weeks can be summarised and removed from System/Lab/runs/ (with deletes allowed); scores stay on the Scoreboard.
- **The standing go-ahead of 13 Dec 2026 ended on 21 Dec 2026** ([Owner], see the Decision Log). Both parts are gone:
  1. **The scorer is locked.** The Lab never edits `.claude/lab/score.py`. If the scorer marks a correct answer wrong, or a wrong answer right, the Lab leaves the mark as it is, logs the miss on the Scoreboard with the answer and the reason, and adds an ask to [Owner]'s approval list. Only [Owner] changes the scorer.
  2. **No edits by hand.** An edit that no Test Kit job can prove is never applied. It becomes an ask on [Owner]'s approval list: the edit in plain words and the Reviewer's view of it. (A small fix made in a session with [Owner] follows AGENTS.md's "Small fixes ship straight away" instead. That rule is for chat, this one is for the Lab.)
