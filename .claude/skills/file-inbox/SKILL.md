---
name: file-inbox
description: Triage HQ/Inbox into the right folders. Use when Inbox has items or [Owner] says 'file this'.
---

# File the Inbox

Use the librarian (Haiku).
1. List Inbox/ with sizes and dates.
2. **Photos in HEIC format (iPhone):** convert each to JPG next to the original with `sips -s format jpeg "<file>.heic" --out "<file>.jpg"`. Point the note's embeds at the .jpg. Keep the .heic (no deletes). If the photo holds facts (a prescription, a receipt, a serial number), read the JPG and write the facts into the note as text. Then flag anything that contradicts what the note already says.
3. For each item pick a home: Career/, Life/<area>/, Projects/, System/. Big binary files (over 20 MB) go to OneDrive and HQ keeps a link note.
4. Secrets found: read no further. Never print, copy or retype a value. Move the file whole with mv into `Private/` (make the folder if it is absent; in a Lab run, use `Private/` inside the run folder). Then list the file name only and tell [Owner]. `Private/` is not in git.
5. Show the move list if 20+ items. Then move with mv, check sizes, fix links.
6. Rename to house format. Commit with a one-line message.
