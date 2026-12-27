"""Check Markdown additions in Codex apply_patch without reading note bodies."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude" / "hooks"))
import house_rules
import verify_refs


def _local(root, cwd, name):
    path = Path(os.path.abspath(cwd / name))
    # macOS reports both spellings in hook payloads.
    if sys.platform == "darwin" and path.parts[1:2] in (("var",), ("tmp",)):
        path = Path("/private") / path.relative_to("/")
    try:
        return path.relative_to(root)
    except ValueError:
        return None


def _safe(root, relative):
    if relative is None or any(p.casefold() in verify_refs.CLOSED for p in relative.parts):
        return False
    parent = root
    for part in relative.parts:
        parent /= part
        if parent.is_symlink():
            return False
    return True


def check_patch(root_path, event):
    root = Path(root_path).resolve()
    cwd = Path(event.get("cwd") or root)
    if not cwd.is_absolute():
        cwd = root / cwd
    patch = event.get("tool_input", {}).get("command")
    if not isinstance(patch, str) or not patch.strip().startswith("*** Begin Patch"):
        return "Could not read the patch for note checks."

    # Track file names before resolving anything. A note can link to another
    # file added later in this call. Context and removed lines are ignored.
    added, removed, edits = set(), set(), {}
    path = None
    for line in patch.splitlines():
        if line.startswith(("*** Add File: ", "*** Update File: ", "*** Delete File: ", "*** Move to: ")):
            if line.startswith("*** Move to: ") and path is not None:
                removed.add(path)
            path = _local(root, cwd, line.split(": ", 1)[1])
            if path is None:
                continue
            if line.startswith("*** Delete File: "):
                removed.add(path)
                path = None
                continue
            if line.startswith(("*** Add File: ", "*** Move to: ")):
                added.add(path)
        elif path is not None and line.startswith("+") and path.suffix.lower() in (".md", ".mdc"):
            edits.setdefault(path, []).append(line[1:])

    targets = None
    for path, lines in edits.items():
        if not _safe(root, path):
            return "The note path is linked or closed. Check the destination."
        text = "\n".join(lines)
        issue = house_rules.check(str(root / path), text)
        if issue:
            return issue
        for kind, ref in verify_refs.references(str(root / path), text):
            if kind == "wiki":
                if targets is None:
                    notes = {Path(p) for p in verify_refs.note_paths(root)} - removed
                    notes.update(p for p in added if p.suffix.lower() == ".md" and _safe(root, p))
                    targets = set(verify_refs.wiki_names(notes))
                if ref.casefold() not in targets:
                    return f"Unverified wikilink: [[{ref}]]. Check the target note."
            else:
                if ref.startswith("~"):
                    continue
                target = _local(root, root, ref)
                if target is None:
                    continue
                if not _safe(root, target):
                    return "The note references a linked or closed path. Check the reference."
                if target not in added and (target in removed or not (root / target).is_file()):
                    return f"Unverified path: `{ref}`. Check the file or mark it as removed or proposed."
    return None
