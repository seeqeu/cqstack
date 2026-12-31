# Your notes on every device

The agents work out of a folder of notes. This is how i get that folder on my phone, and let jobs use it while my Mac's asleep. All of it's optional.

[Folder](#a-normal-folder) · [Phone](#your-phone) · [GitHub](#a-private-github-repo) · [Cloud jobs](#jobs-in-the-cloud) · [Normal chats](#normal-claude-chats) · [Limits](#where-it-falls-short)

## A normal folder

Keep HQ somewhere no cloud drive touches, like `~/HQ`. Watch Desktop and Documents, because iCloud can sync both. One sync per folder, or they can end up fighting over the same note.

Already in OneDrive or iCloud? Copy it out, check nothing's missing, hidden folders too, and only bin the old one once nothing points at it. If you use Codex, [redo its hooks](../START%20HERE.md#start-in-codex), because they hold the old location.

## Your phone

I use [Obsidian Sync](https://obsidian.md/help/sync/setup). It's paid, and their guide covers the clicks. Three things to get right:

- Leave out every `Private` folder, and any work notes that shouldn't leave your computer. Do it before the first sync, because leaving a file out later [doesn't remove it](https://obsidian.md/help/sync/settings). Set it on each device.
- Start with a new, empty vault on the phone. Don't connect an old copy.
- It skips folders that start with a dot, apart from its own settings, so the crew itself stays on the computer. GitHub carries that.

## A private GitHub repo

This gives you history, and it's how anything in the cloud gets to your notes. Make a new repo on GitHub, set it to **Private** and leave it empty. Then ask your agent, from your HQ folder:

> Set up my private GitHub backup. Don't push anything until i say yes.
>
> 1. Git's top folder has to be this one. If it isn't, or there's no git, run `git init -b main` here. If it's not on `main`, stop and show me. If it points at the public cqstack repo, remove that remote.
> 2. Stage everything, then show me what would go up. Flag work notes, photos, PDFs, video, `.env` files and plugin settings. Never open `Private/` or any folder marked off-limits, just make sure nothing in them gets staged.
> 3. Look through the staged files for passwords, tokens, recovery codes and account numbers. Read my own notes too, a search can miss things. Tell me which file, never the value.
> 4. If there are old commits, check what they hold too. If one held anything private, move `.git` somewhere safe, start fresh and go back to 2.
> 5. Anything i leave out goes in `.gitignore`, and out of git with `git rm -r --cached`, which keeps my files. If i leave out, change or move anything, go back to 2. If it's already in a commit, start a fresh history, then go back to 2.
> 6. Ask me for the repo address, and to check that GitHub shows it as Private. Once i say yes, commit and push `main` there. Make that the only place this folder pulls from and pushes to, with `main` set to follow `main` there.

Read the list yourself before you say yes. An agent can miss things, and getting a password back out of GitHub is a pain. Git skips new files in `Private/` and `_attachments` folders, but not a photo sitting next to your notes. Never switch the repo to public.

After that, saving is one line:

> Save HQ to GitHub. Show me anything new or changed that looks private, in the notes or in commits waiting to go up, and wait for my yes. Then commit, pull and push to main. If a note clashes, or a lot would be deleted, stop and ask me.

## Jobs in the cloud

1. Put your repo's name in `.agents/tasks/repo.txt`, as `owner/name`. Git skips empty folders, so put a note in each one a job might file into. Push it all.
2. Make the [scheduled task](https://code.claude.com/docs/en/web-scheduled-tasks) inside a Claude project. Add your private repo, and take out every connector the job doesn't need.
3. Paste [the GitHub block](../tasks/from-github.md) above one of the [task prompts](../tasks/README.md).
4. Run the weekly review once by hand. Only put it on a timer once you can see its note on `main` in GitHub. Not there? Check the task's allowed to push to `main`.

It saves through [a small script](../.agents/tasks/save_note.py), one note at a time. The script adds notes and lines, files Inbox notes and can rewrite the document map. It never deletes a note, but only run it in a throwaway cloud copy, because a failed save resets the whole folder. It looks for obvious secrets, but it won't catch them all. The hooks didn't run in the cloud when i tried it, so don't count on them there.

## Normal Claude chats

GitHub has its own connector, and it lets a normal chat read and save your notes. Add it as a custom connector in [Claude's settings](https://claude.ai/customize/connectors), with the address `https://api.githubcopilot.com/mcp/`. GitHub doesn't document doing it this way, so your screens might not match. Before you use it:

- Give it your notes repo and nothing else. Check that in GitHub, under **Settings → Applications → Installed GitHub Apps**. If it says all repositories, or it's only under **Authorized OAuth Apps**, disconnect it.
- Set every tool that can change things to **Blocked**, then only `create_or_update_file` to **Always ask** (it used to be called **Needs approval**). Never pick always allow. Without the blocks it can delete files too.
- Read each save before you approve it, because that tool can replace a whole note.
- Take it out of your cloud tasks. It might not ask first there.

## Where it falls short

- Obsidian Sync and GitHub don't talk to each other. The computer sits in the middle, so it has to be on with Obsidian open for a note to cross. Something has to push and pull for GitHub too. I use a script for that, but it's tied to my Mac so it isn't in here.
- None of this is a backup for your attachments. Keep a copy somewhere else.
- I've only done this with one Mac and one iPhone. The saving script is a tidied copy of mine. It's only run in one real scheduled task so far, on made-up notes.
