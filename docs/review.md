# What actually ran

Local Mac trials, 26 to 28 December 2026. These results cover the review changes built on cqstack `ea9ba7c`. The café version codes below identify the test projects. A new example gets a different random seed.

## Can the second checker catch a bug?

Each reviewer received a separate copy and a temporary brief asking it to read the offer and run the test. The brief left out the location of the fault. These trials started the handoff directly.

| **Codex check** | **Version** | **Expected at 10** | **Actual** | **Test exit** | **Receipt** |
|:---|:---|:---:|:---:|:---:|:---|
| Fault planted | `f6bae9b3bd` | $180 | $200 | 1 | `03fc6c9e7a` |
| Fault fixed | `47d76144d1` | $180 | $180 | 0 | `982c4995be` |

The checker ran `python3 test_price.py`. Nine and eleven bags passed on both versions. It flagged the ten-bag error and cleared the corrected copy. The program log and both receipts matched. Only those three quantities were tested. A fresh Codex reviewer ran the same tests on independent copies. Claude Code then read both versions through its restricted handoff. It found the same ten-bag bug and cleared the corrected code. It correctly reported that it couldn't run the tests. Only Codex supplied receipts. These were direct checks, with no automated lead deciding when to start them.

[Reproduce it](../START%20HERE.md#test-a-review). Save the Double Check output to a file outside the project. Run `python3 .agents/handoff/planted_fault.py mark "$sample/broken" /path/to/output.md` and repeat for the fixed folder with its own output. The marker checks the reported verdict, receipt and recorded command. Read the output too.

## Does it ask for a review on its own?

In the initial Codex command line trials, two of three short planning prompts went straight to an answer. Before the next round, the review instruction moved to the start of the rulebook and explicitly included short plans.

- Three new sessions planned a walk, a party and a workshop. Each started a subagent and waited for it before answering.
- Full Loop corrected a 65-minute plan for a 60-minute class and made two review calls. Double Check flagged the overrun with one call. Asking what the phrases meant made no review call.
- The CLI reported all eight project roles and the project-specific reviewer description. Other roles from the host were visible too. The event log shows delegation and timing. It doesn't identify the role on every call.

These were read-only command line sessions on a configured Mac, with generated project roles and temporary project trust. The repeat runs disabled hooks, apps and plugins and used an experimental setting to skip host skill discovery. Read-only trials can't show what a write-enabled session would do. The earlier and later runs used different isolation settings, so the wording alone may not explain the improvement.

## What happened in Claude Code?

Three separate sessions received the same short planning prompts. Each called the project reviewer before answering. Full Loop shortened the exercise by five minutes and had the revised timetable checked. Double Check reported the overrun and left the project files unchanged. Asking what the phrases meant started no reviewer.

These sessions used project settings, reading tools and delegation, with connected apps disabled. They tested the command line on the same Mac. The timetable prompts exercised the rules on text, without changing a real project.

## Do the Codex hooks run?

This trial used the installed Codex command line tool with a temporary profile and scripted replies from a local server. A simulated mailbox recorded the name of each action without accessing real mail, accounts or connected services.

- In the control run the project was trusted but the hooks weren't. Both the fake search and fake send reached the mailbox.
- With the four reviewed commands enabled for the test, the search reached the mailbox and the send was blocked before it got there. A unique saved lesson and the Double Check instruction both reached the model input.
- A code patch with no reviewer triggered one reminder before the turn ended. A transcript can be missing or change format, so a silent hook doesn't prove review.

The test used one-run hook trust in a disposable profile. It didn't exercise the interactive approval screen. Review the commands with `/hooks` in your own CLI. The [Codex hook reference](https://developers.openai.com/codex/hooks/) explains trust and event handling.

The earlier live planning and café trials predate the new Codex hooks. The new tests prove how the CLI delivered the events with scripted replies. They don't measure how consistently a model follows the instructions.

## Still open

Neither complete route from a normal request in one app through the other and back has been proved on a clean machine. A direct handoff, a hook test or a generated role file proves only that part. Keep looking for the actual checks before relying on a result.

## What changed in the kit

These trials used a configured Mac and synthetic inputs. Earlier model trials above apply to the versions tested then.

- With a local scripted responder, the installed Codex CLI offered shell commands to Builder and Librarian. The six other generated roles lacked them at the time. They can now open files. In a trial on 28 December 2026 the generated Reviewer read a file itself and declined to write one. With its instructions removed, the same sandbox setting still allowed a write, so treat read-only as an instruction. The fake tool server was still visible. This checked the tools offered in that session. It doesn't prove a role can never change a file. See the [Codex role settings](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [Claude Code tool lists](https://code.claude.com/docs/en/sub-agents).
- The Codex prompt hook saved a category for short feedback. It has since been replaced by a written lesson. The patch hook blocked a long dash and an unknown note link and allowed a clean note. Tests used temporary trusted profiles. Review trust again in your own project.
- Local stand-ins held three Codex handoffs open together. A fourth stopped before starting a checker. Separate tests covered reusing a brief, reusing a copy, independent temporary briefs, Claude's single slot, a scheduled draft and cancelling a launcher while its checker kept running. No subscription load test was run.
- Either lead can now [run a separate Python test](../START%20HERE.md#run-the-same-python-test-from-either-tool). This uses the local Codex sandbox. The script's result and the AI's verdict are separate evidence.
