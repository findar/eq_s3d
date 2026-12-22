# 3 — The format, written down

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-469-Req-4](../requirements.md#s-469-req-4): `docs/BRIEF_FORMAT.md`, the brief's format 1 for a reader outside this repository, with everything [`design.md`](../design.md#docsbrief_formatmd) lists: the folder, every field of `brief.json`, `props.json` and `styles/art_style.json` (meaning, type, unit, source), when the format number changes, what the brief doesn't promise, and how to refresh the fixture. Forked from `agent/s469` after task 1, side by side with task 2.

## Done when
- [x] Every field in the design's tables for `brief.json`, `props.json` (and each `props` entry) and `styles/art_style.json` has a row, and every top-level field of task 1's `styles/art_style.json` is in it.
- [x] `python scripts/check_links.py` is clean.
- [x] Commits change docs only; quick tier not needed (no code); `python scripts/equiv.py check --fast` passes before each, with no re-record.

## Pitfalls
- Written from the design while task 2 writes the code: a field task 2 had to change is reconciled by task 4, which compares this doc with the fixture. Don't wait for task 2.
- Link [`docs/PROP_STYLE.md`](../../../../../PROP_STYLE.md), [`rules/packs.toml`](../../../../../../rules/packs.toml) and [`packs/__init__.py`](../../../../../../packs/__init__.py) rather than restate them. Files that don't exist when you write (`generators/theme_brief.py`, the fixture) are named in backticks, not linked, until they do ([`docs/STYLE.md`](../../../../../STYLE.md), "References").
- Plain words ([`docs/STYLE.md`](../../../../../STYLE.md)): units with every number, "theme" defined once as a Purpose.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result
✔ 54f9786f · docs only; equiv fast 38 of 38 the same; check_links clean
