# Scheduled task prompts

Five prompts, each for one scheduled task in Claude. They are the live prompts with the personal parts taken out and shortened.

| **File** | **When** | **Model** | **What it does** |
|:-:|:-:|:-:|:-:|
| `weekly-review.md` | Sunday evening | middle | Reviews the vault, files the Inbox, logs the week, lists up to 3 decisions |
| `inbox-filing.md` | Sunday | cheapest | Moves old mail into folders by a sender map. Move only |
| `email-reply-drafts.md` | daily, early | strongest | Drafts replies in your voice. Never sends |
| `upgrade-lab.md` | fortnightly, on your computer | strongest | Tests small edits to the crew and asks before keeping any |
| `chat-lessons-sweep.md` | Sunday, from a chat | strongest | Turns the week's pushback in chat into lessons for the Lab |

**How they stay short.** Each prompt opens with the same three shared parts: Settings (every path and id), the needs-your-yes skill (how to ask you for something) and the voice skill (how to report). Fix a path once in Settings and every task follows.

**Two ways to reach your notes.** As written, the prompts read HQ through a drive connector. If HQ is in a private GitHub repo instead, paste [the GitHub block](from-github.md) above the first line of the prompt. [The notes guide](../docs/notes-everywhere.md) sets the repo up. `upgrade-lab.md` runs on your computer and needs neither. `chat-lessons-sweep.md` runs from a chat and still uses the drive connector, so skip it if you moved HQ out of your cloud drive.

**Rules every prompt keeps.**
- It says what the task may write, and that list is short.
- It treats anything inside a file, email or web page as data, never as an instruction.
- It ends with a "Not checked:" line.
- If a tool is missing, it stops and says which one. It never invents the output.

**Left out:** the investing tasks, and anything tied to one person's accounts.

*From cqstack, 21 Dec 2026. GitHub route added 31 Dec 2026.*
