# START HERE

## Set up a shared project

Claude Code and Codex can work from the same folder. The decisions, evidence and review criteria live with the project, while each tool controls which roles and scripts it can run.

[Install](#install-on-a-mac) · [Claude Code](#start-in-claude-code) · [Codex](#start-in-codex) · [First review](#try-it) · [Compare tools](#what-works-in-each-tool)

Start with the tool you already use. Add the other when you want an independent review across models.

## Install on a Mac

You’ll need Git, Python 3.8 or later and a signed-in Claude Code or Codex command line tool. Install both if you want one to review the other’s work.

**Already followed the [README](README.md#install)?** If the local checks passed, go straight to [Claude Code](#start-in-claude-code) or [Codex](#start-in-codex).

From Terminal, choose a folder for your projects. These commands create a new folder called `my-hq` and disconnect it from the public repo.

```sh
git clone https://github.com/seeqeu/cqstack my-hq
cd my-hq
git remote remove origin
git remote -v
```

The last command should print nothing. If it lists a remote, check where it points before adding any personal notes. With a ZIP, extract the files, open Terminal in the extracted folder and skip the Git commands. The optional weekly report needs Git history.

Read the [project rules](AGENTS.md) and inspect the scripts before running them. Leave connected apps off and use sample data for the first run.

```sh
python3 check.py
```

Blank settings are expected. If a line says `FAIL`, resolve it before continuing. A pass covers the local files and examples. Each tool still needs permission to run the project’s scripts, known as hooks.

## Start in Claude Code

1. Review [the project hooks](.claude/settings.json) and the scripts they call.
2. Run `claude` from the kit folder. Review the project trust request and check which hooks are enabled.
3. Check that the project’s [Reviewer](.claude/agents/reviewer.md) is available.

Continue to [Set up once](#set-up-once). If you also want Codex, complete the next section in the same folder.

## Start in Codex

Claude Code reads the role files directly. Codex uses copies generated from those same files. Inspect [the generator](.codex/port_agents.py), [hook script](.codex/hook.py) and [review reminder](.codex/review_reminder.py) before running them.

```sh
python3 .codex/port_agents.py
python3 .codex/port_agents.py --check
```

The first command writes project files in `.codex/agents/` and `.codex/hooks.json`. The second compares them with the expected roles and commands. Git ignores both the generated roles and the hooks file by default.

1. Run `codex` in the kit folder. Review the trust prompt and check that subagents are enabled.
2. Open [`/hooks`](https://developers.openai.com/codex/hooks/). Check the commands before approving them. Look for five registrations across four events. Two run before a tool call, one for connected apps and one for code patches.
3. Reopen the project and check which [roles](README.md#the-roles) are available. If a role or hook is missing, leave that check open.

If the folder moves, the hook commands can point to the old location. Save any custom edits first. If the generator reports a different hooks file, compare it with the expected commands before moving it aside. Regenerate in the new location, check the paths and review trust again.

## Set up once

Use either tool in the kit folder. Both read the same answers. Start with sample details, skip questions you don’t need and review the changes before adding real information. What you share in a chat can reach the AI provider.

> Read `AGENTS.md` and `.claude/skills/cq-setup/SKILL.md`. Set up this folder and show which files changed.

**Using Codex?** Personalising the source roles can leave generated copies out of date. Run `python3 .codex/port_agents.py --check` again. If it lists changed roles, preserve any local edits, update the originals in `.claude/agents/` if needed, then regenerate and check again. Reopen the project after regenerating.

Run `python3 check.py` once more, then open a fresh chat in the project to try the setup.

## Try it

Choose a piece of work you know well enough to judge. Give the lead the original brief, the latest draft, the decision criteria and the source material it’s allowed to use. Keep one known issue aside so you can see whether the reviewer finds it independently.

> Double check this draft against the brief and the source material. Which assumption has the biggest effect on the recommendation? Show what supports it, what would change the answer and what couldn’t be verified. Leave the draft as it is.

Check that a separate reviewer took part and look at the evidence it used. If it missed the known issue, find out whether it had the right material and understood the criteria before relying on its verdict.

When you want a revision, stay in the same chat and specify what the lead can change.

> Full loop on the draft. Resolve the findings within the agreed scope, explain any trade-offs and have the affected parts checked again. Keep the result local.

To check what carries across sessions, save the decision, its rationale and what would make you revisit it in the project notes. Open a fresh chat in the same folder and ask the lead to identify the relevant decision and check it against the latest evidence. Compare the source it cites with the note you saved.

## What works in each tool

Both tools follow [the same working rules](AGENTS.md). Whichever one you start in leads the work and makes the fixes. The other AI gets involved when the work concerns money, is hard to undo or is going out to others, including emails, quotes, contracts and public releases. Ordinary texts and chats only need the extra check if you ask.

| In this kit | Claude Code | Codex |
|:---|:---|:---|
| Project rules | Reads AGENTS.md through CLAUDE.md | Reads AGENTS.md directly |
| Eight roles | Loads the source files | Uses generated copies |
| Tool limits | Each role lists its tools | Six roles are told to read only |
| Notes | Checks supported writes and edits | Checks Markdown in supported patches |
| Connected actions flagged by the guard | Asks for approval | Blocks the action |
| As the other AI on a code review | Reads the supplied copy | Can run supported Python tests on a Mac |
| Weekly report | Drafts and reviews | Optional additional review |

With trusted hooks, both tools can turn a correction into a short written lesson, load recent lessons, recognise the two review requests and remind you about a missed code review. A reminder can miss an edit. Look for the review itself.

## How a handoff works

For a code change, each reviewer gets a separate copy of the same version. The tool you started with collects the results. If the work changes during review, check the affected parts again.

The second reviewer only joins in when the rules call for it or you ask. If you start in Claude Code, that reviewer is Codex. Start in Codex and Claude Code takes that role.

Up to three independent handoffs can run at once, with at most one going to Claude Code. If all three places are in use, a fourth request stops. Wait for a free place before retrying it. The [checks on each job](System/Handoffs/README.md#parallel-handoffs) still run in order.

## Test a review

A code review and a successful test run answer different questions. Check the version, command, exit code and test receipt before counting a reported result. The [optional verification procedure](docs/verify-review.md) includes a reproducible fault and its fix so you can check what each reviewer actually ran.

## Run the same Python test from either tool

With the Codex command line tool installed on a Mac, either lead can [run a separate Python test](docs/verify-review.md#run-the-same-python-test-from-either-tool) on a matching copy. Include the result in both briefs and credit the tool that ran it. If the test is unavailable or the version has changed, leave that check open.

## What counts as approval?

Ticking a request on the [approval list](Inbox/Needs%20Your%20Yes.md) marks it for discussion. Saying “clear my yeses” brings up the ticked items so you can see exactly what would happen.

That phrase covers ticked items that haven’t changed and can be undone. Sends, payments, deletions, sharing, access, account settings and anything public each need explicit approval in chat for the current version. If the draft, recipient or terms change, review them again before deciding. The tool’s own restrictions still apply.

Scheduled tasks can only add requests to the list. The lead removes a line once the result is verified or you’ve declined it in chat. [See the approval rules](.claude/skills/cq-mode/playbooks/approvals.md).

## Permissions and limits

- **Protect the originals.** Reviewers can read permitted project notes as well as the supplied copy. Keep secrets and sensitive material outside the review folder. Check the command and copy path before allowing one tool to start the other.
- **Check what each role can access.** Six of the generated Codex roles, including the Reviewer, can open files and are told not to change them. That's an instruction, not a lock. In a trial, a role with the same sandbox setting could still write. Give a reviewer a separate copy and verify the original afterwards. Codex also disables apps, plugins, memories and permission requests for all eight generated roles. Separately configured tools may still be visible. Give a reviewer that can’t read a file the relevant excerpt and test results. Flag anything it couldn’t inspect.
- **Keep approval prompts on.** The [shared guard](.agents/guards/send_policy.py) checks recognised connected actions. It can miss unfamiliar wording. Browser clicks and shell commands fall outside its scope. A review never authorises a send or a push.
- **Check what was learned.** After a correction, look for a new line in `System/Findings/corrections.md` saying what was wrong and what to do next time. [The script](.agents/guards/lessons.py) doesn’t log your message, and the lead is asked not to quote you. It refuses lines that look private, but no filter catches everything. The lead is asked to show you each line, and a lesson never counts as permission. Double Check writes nothing. Keep this log private.
- **Report gaps.** Note checks can miss shell edits. The reminder depends on a readable session record. If access, credits or a required reviewer are missing, say which check is open.

## Optional extras

**Notes on your phone, and jobs in the cloud.** Obsidian Sync can carry the notes to your other devices, and a private GitHub repo lets scheduled tasks and normal Claude chats read and save them while the computer's off. Start with sample notes, then follow [the notes guide](docs/notes-everywhere.md).

Try the [weekly report](.agents/jobs/README.md) on sample notes before scheduling it. The timer is off by default. The [task prompts](tasks/README.md) are separate examples. Review their permissions before connecting any apps.

[Test kit](System/Lab/Test%20Kit.md) · [Earlier results](docs/results.md)

## Using another AI tool

Start with `AGENTS.md`. Check role discovery, file access and approval prompts separately. An earlier version ran the 19-task comparison and a simulated mailbox test in Cursor. Keep the setting that blocks an action if the guard fails. The full review process remains unverified in Cursor.
