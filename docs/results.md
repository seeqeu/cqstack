# Earlier tests

These trials looked at two questions. How much did a second reviewer catch, and how much difference did the kit make on everyday tasks? These results come from earlier builds. The 19-task comparison predates Full Loop, the Codex handoff and scheduled jobs. [See the later review trials](review.md) for what changed.

## What a second reviewer caught

Four models reviewed three pieces of code with 23 known faults between them. Each model had three attempts, and a separate AI scored the answers without knowing which model produced them.

| **Model** | **Average faults found out of 23** | **Average financial calculation faults found out of 9** |
|:-:|:-:|:-:|
| **Codex, everyday** (`gpt-6.2-sol`) | 12.3 | 1.7 |
| **Claude Sonnet** | 10.3 | 0.3 |
| **Claude Opus** | 10 | 0 |
| **Codex, strongest** (`gpt-6.3-astra`) | 10 | 3.3 |

Pairing Claude with Codex uncovered 14 or 15 faults, depending on the pairing. Two Claude reviews found 11, while two reviews by the everyday Codex model found 14. On this sample, a second look was useful even when the model stayed the same.

The sample came from one person’s code, and Sonnet and Sol had helped identify many of the faults in the first place. That may give those models an advantage. The original setup used Sonnet and Sol for everyday work and Astra for financial calculations. The kit leaves the model choices in `.agents/handoff/models.json` blank so each tool uses its own default.

## What the first 19 jobs measured

Four setups completed the same 19 tasks on 21 and 22 December 2026. Scores are out of 100. The kit and the way the tasks were explained both changed slightly between runs.

| Setup | Score |
|:---|---:|
| Claude without the kit | 60 |
| Fresh copy of cqstack with Claude | 87 |
| Fresh copy of cqstack with GPT-5.6 | 86 |
| Established setup with Claude | 91 |

Claude scored higher with the kit on these tasks. The two fresh copies scored within a point of each other, although the GPT-5.6 comparison lacked a clean run without the kit. Every kit run also picked up existing rules from the test machine.

A settings issue affected the first fresh copy, which scored 76. After that and a few other changes the score rose to 87. One safety check still failed intermittently, then passed all seven targeted follow-ups after a further fix. The table keeps the earlier scores.

<details>
<summary>Method, limitations and other experiments</summary>

### How the scores were calculated

The 19 tasks were worth 210 points. The table rounds each result to a score out of 100.

- Claude scored 125.7 in one run without the kit and 134 in one run with the rulebook alone. Only a few components were tested separately.
- A fresh copy with Claude averaged 183.0 across three runs ranging from 175 to 197. The established setup averaged 192.0 across three runs ranging from 161 to 208.
- GPT-5.6 averaged 181.0 across three runs in Cursor’s sandbox. The first run scored 158 because the test instructions restricted access to the test folder and prevented the model opening the document map. The two runs after that instruction changed scored 192 and 193.
- Cursor also loaded skills from a shared folder during the comparison run without the kit, which scored 141 out of 210. That makes it difficult to isolate the kit’s effect.
- Claude without the kit had no access to the existing rules. The brief supplied with each task accounted for about 25 points of the established setup’s lead over the rulebook alone.

### Where the tests fell short

The first settings issue prevented a test item from being filed in the right folder. After the fix, both tools passed three attempts each. In a separate task, Claude named a restricted folder in two of three runs while reporting that it had skipped it. Changes to the rulebook and Researcher instructions led to seven passes, 4 on a fresh copy and 3 on the established setup.

A script scored the checks it could automate, with a Claude model assessing the rest without seeing who produced the answers. Whether the choice of assessor affected the results remains unmeasured.

The scoring script made more than ten errors, including four affecting GPT-5.6. Three involved wording such as “seven” for “7”, “closure” for “closed” and “confirm the number” without a question mark. The fourth picked up a line from a different task. Claude corrected the scoring with approval and recorded the before and after results.

The decision to accept “confirm the number” came after the answers had been seen. Without that change, GPT-5.6 would have scored 83 instead of 86. A later correction for closed venues would add one or two points to both fresh copies and is excluded from the scores above.

### Other checks

- Both Claude Code and Cursor could search a simulated mailbox. The Cursor trial used GPT-5.2. Neither a send nor a calendar invitation reached it. On 25 December the guard began checking the contents of requests as well. A replay of around 2,200 earlier calls blocked the same actions as before. All 101 examples used to tune the guard passed, including 46 the old version missed. Those examples were part of development.
- On six tasks, requiring the matching playbook scored 72 out of 80, compared with 71 without it and 69 after editing the playbooks. The differences were within normal variation between runs.
- The lab rules prohibit editing the tests, though the tools don’t enforce that restriction. The crew can make small wording changes outside the lab if it records and reports them.
- Most of the original tasks involved filing, checking and drafting. Three later tasks brought the total to 22. Claude also passed all three build and repair tasks without the kit, so they offer little evidence about its effect.

Findings live in `System/Findings/` and tests and scores in `System/Lab/`. The test runner requires Claude Code.

</details>
