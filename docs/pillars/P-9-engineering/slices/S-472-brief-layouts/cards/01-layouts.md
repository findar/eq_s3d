# 1 — The brief writes `layouts/`, `layout_file` and `slot_words`

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-472-Req-1](../requirements.md#s-472-req-1) to [S-472-Req-4](../requirements.md#s-472-req-4):

1. The brief folder gains `layouts/<material>.png` for every slot that has a picture: today's
   picture as the generator draws it (`picture(e)` in
   [`generators/textures/brief.py`](../../../../../../generators/textures/brief.py)), `tile_px` square,
   with no guide lines, labels or border.
2. Each entry of `slots.json` gains `layout_file`: the path of that picture from the brief
   folder (`"layouts/tomb_wall.png"`), or `null` where the slot has none.
3. Each entry of `slots.json` gains `words`: the words the build's material carries
   (`MaterialSpec.description`). First asked as a `slot_words` table in `brief.json`; every
   material already has its words, so no table is needed.
4. `brief.json`'s `files` gains `"layouts": "layouts/"`.
5. [`docs/BRIEF_FORMAT.md`](../../../../../BRIEF_FORMAT.md) describes them, and says the layout is the
   picture an art tool repaints while `templates/` is for a person.

## Done when

- [x] `python scripts/texture_brief.py --theme tomb --output "F:\Dev Projects\eq_s3d-scratch\brief-layouts\a"`
  writes `layouts/`, and every slot's `layout_file` names a file that is there, is `tile_px`
  square, and has the same pixels as `picture(e)` for that material. A slot with
  `"layout": "none"` has `layout_file` `null` and no file.
- [x] A second run to `...\b` writes the same bytes in `brief.json`, `slots.json` and every
  file under `layouts/` (compared by a script; the commit body says so).
- [x] For each of the 12 themes in `ai.schema.VALID_DUNGEON_THEMES`, and with no `--theme`,
  `python scripts/texture_brief.py --theme <t> --seeds 2 --output <scratch>\<t>` exits 0;
  every slot has `words`; every slot but a liquid has a layout picture; `layouts/` holds no
  other file.
- [x] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes. The
  tomb fixture's `brief.json` and `slots.json` are refreshed once, and the commit body says
  why: only new fields were added. No picture goes into the fixture.
- [x] `python scripts/check_textures.py` still passes on a scratch copy of the brief with
  today's pictures in it: the checker reads no new field.
- [x] `python scripts/check_parts.py` and `python scripts/check_links.py` are clean.
- [~] `python scripts/lint.py`: not run, ruff and mypy are not installed on this machine.
- [x] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no
  re-record; quick tier ✔; gate and full: batch `d69a8b60` ✔.

## Pitfalls

- **Check the held list first** ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture"). Step
  469 treated `generators/textures/brief.py` and `generators/theme_brief.py` as its own; a
  later phase 4d step may hold them, or `generators/semantics.py`, when this is opened. Read
  `semantics.py`; don't edit it.
- **Add, never change.** No existing field of `slots.json` or `brief.json` changes its name,
  meaning or order. New keys go last in each object, so the fixture's difference is new lines
  only.
- **`slots.json` keeps its odd bytes** (no final newline, the machine's line ends): the format
  says to parse it, not compare bytes. The same-bytes test compares it parsed, and compares
  the pictures as pixels as well as bytes.
- **The picture is the generator's own, not the template's.** Don't draw guides on it, and
  don't crop or scale it: it must be the tile the mesh carries.
- **Words are the code's, as they are.** Don't write new words for themes here; that is the
  theme file's step. Where the words are thin (a ceiling has none), leave the slot out.
- **Plans are made once,** under `texture_mode("procedural")`, as the brief does today.
- **Same bytes on one kind of machine** ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A build's bytes
  depend on the processor and the system"). PNG bytes come from the pinned Pillow.
- The fixture test is `slow` (about 50 s); keep new checks inside it, with no second run of
  the command.
- Commit message from a file in your worktree.

## Result
✔ `90b7b45e` · quick ✔ 5864 passed; gate and full: batch `d69a8b60` ✔. Words are each slot's own (`slots[].words`), not a `slot_words` table: see the archive's Decisions. `scripts/lint.py` not run (ruff and mypy not installed).
