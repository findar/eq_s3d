# 2 — The brief writes `brief.json` and `props.json`; the tomb fixture

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-469-Req-1](../requirements.md#s-469-req-1), [S-469-Req-2](../requirements.md#s-469-req-2) and [S-469-Req-5](../requirements.md#s-469-req-5): a new module `generators/theme_brief.py` writes `brief.json` and `props.json` as [`design.md`](../design.md#briefjson) gives them, from the specs `scripts/texture_brief.py` already makes; the script calls it after `write_brief`. The tomb brief's four data files are committed under `tests/fixtures/brief/tomb/`, with one slow test that compares a fresh brief with them ([the fixture](../design.md#the-fixture)). Forked from `agent/s469` after task 1.

## Done when
- [x] `python scripts/texture_brief.py --theme tomb --output "F:\Dev Projects\eq_s3d-scratch\s469-2\a"` writes `brief.json` and `props.json` beside the five things it wrote before, and a second run to `...\b` gives the same bytes for all four data files (`fc /b` or a Python compare).
- [x] For each of the 12 themes in `ai.schema.VALID_DUNGEON_THEMES`, `python scripts/texture_brief.py --theme <t> --seeds 2 --output <scratch>\<t>` exits 0, and its `brief.json` has `colours` with a floor and a wall; the commit body lists each theme's kind count.
- [x] The tomb's `props.json` names at least the 31 kinds the design's trial found, with corridors' kinds added; the commit body lists any difference from the trial and why.
- [x] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; changing one colour in a scratch copy of the fixture makes the test fail naming the field.
- [x] `python scripts/check_parts.py` is clean (one new module in `app`, no new known line); `python scripts/lint.py` is clean.
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Read the design's "Where the plan and the code differ" against the code first: the repo can have moved since `f29dd189`. A palette or decor lookup that changed shape is a question for the lead.
- Edit nothing in `generators/semantics.py`, `generators/decor/`, `generators/textures/brief.py` or any file phase 5 holds ([`requirements.md`](../requirements.md#held-files)). Read private names (`_THEME_PALETTES`, `_desaturate`) where the design says; if a lookup seems to need a new helper in one of them, stop and say so.
- Same bytes twice: sorted keys where order carries no meaning, rounded floats, no date, commit or absolute path. [`docs/LESSONS.md`](../../../../../LESSONS.md), "A build's bytes depend on the processor and the system": record the fixture on this machine.
- The plans are made once, under `texture_mode("procedural")`, and both writers take the same specs; don't make them twice.
- Mark the test `slow` (about 50 s). It builds no zone, so `shared_results` doesn't fit; it uses `tmp_path` and writes nothing else.
- The part-map line goes in the `app` part next to `generators.textures.brief`. S-468 edits other lines of `scripts/parts.toml` on its own branch; touch no other line.
- Commit message from a file in your worktree.

## Result
✔ 45625add · 5846 passed; gate and full: lead batch
