# Draft card: the brief writes a plain layout picture and each slot's words

**Opened on 2026-12-22 as [step 472](../pillars/P-9-engineering/slices/S-472-brief-layouts/tasks.md); its card there is the one to work from.** This draft is kept as written. To use it, the lead opens a slice in the plan's
[phase 4d](../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief), gives it requirement
IDs, checks it against the code of that day, and copies it into the slice's `cards/`.
Written 2026-12-22 against master `e9d5f36d`.

Serves: Priority 0; G-5 (phase 4d: the brief an art tool reads).

## Why

An art tool is meant to read the brief folder and nothing else
([`docs/BRIEF_FORMAT.md`](../BRIEF_FORMAT.md)). Two trials of such a tool showed it can't yet
([the research log](../RESEARCH.md#painting-textures-with-an-image-model-steering-against-assembling-dec-2026)):

- **It needs each material's picture with no guide lines on it, at tile size.** An image model
  keeps the stones, boards or plates it is given and can't be trusted to invent them. The
  brief's `templates/` are marked-up sheets, so the trial tool had to import this project to
  draw the plain picture.
- **It needs the theme's words for each slot.** `brief.json` has words for the floor and the
  wall, and nothing says which slot takes which.

Both are new fields and files, so the format number stays 1 ("A new field doesn't raise it").
No build changes.

## Goal

1. The brief folder gains `layouts/<material>.png` for every slot that has a picture: today's
   picture as the generator draws it (`picture(e)` in
   [`generators/textures/brief.py`](../../generators/textures/brief.py)), `tile_px` square,
   with no guide lines, labels or border.
2. Each entry of `slots.json` gains `layout_file`: the path of that picture from the brief
   folder (`"layouts/tomb_wall.png"`), or `null` where the slot has none.
3. `brief.json` gains `slot_words`: an object from a slot's `file` to the theme's words for
   it. A floor takes `colours.floor.words` and a wall `colours.wall.words`. A door frame, a
   band or a panel takes the words of the wall it `matches`. A slot the theme has no words for
   (a ceiling, a liquid, a brief with no theme) is left out.
4. `brief.json`'s `files` gains `"layouts": "layouts/"`.
5. [`docs/BRIEF_FORMAT.md`](../BRIEF_FORMAT.md) describes all four, and says the layout is the
   picture an art tool repaints while `templates/` is for a person.

## Tasks (one task, Size M)

- Type: agent · Size: M (5 files) · Depends: none
- Owns: `generators/textures/brief.py`, `generators/theme_brief.py`, `docs/BRIEF_FORMAT.md`,
  `tests/test_theme_brief.py`, `tests/fixtures/brief/tomb/`

## Done when

- [ ] `python scripts/texture_brief.py --theme tomb --output "F:\Dev Projects\eq_s3d-scratch\brief-layouts\a"`
  writes `layouts/`, and every slot's `layout_file` names a file that is there, is `tile_px`
  square, and has the same pixels as `picture(e)` for that material. A slot with
  `"layout": "none"` has `layout_file` `null` and no file.
- [ ] A second run to `...\b` writes the same bytes in `brief.json`, `slots.json` and every
  file under `layouts/` (a test compares the two folders).
- [ ] For each of the 12 themes in `ai.schema.VALID_DUNGEON_THEMES`,
  `python scripts/texture_brief.py --theme <t> --seeds 2 --output <scratch>\<t>` exits 0;
  every key of `slot_words` is a `file` in `slots.json`; every wall and floor slot of a theme
  with `colours` has words; a frame, band or panel has its wall's words.
- [ ] With no `--theme`, `slot_words` is `{}`.
- [ ] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes. The
  tomb fixture's `brief.json` and `slots.json` are refreshed once, and the commit body says
  why: only new fields were added. No picture goes into the fixture.
- [ ] `python scripts/check_textures.py` still passes on a scratch copy of the brief with
  today's pictures in it: the checker reads no new field.
- [ ] `python scripts/check_parts.py`, `python scripts/lint.py` and
  `python scripts/check_links.py` are clean.
- [ ] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no
  re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls

- **Check the held list first** ([`AGENTS.md`](../../AGENTS.md), "The re-architecture"). Step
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
- **Same bytes on one kind of machine** ([`docs/LESSONS.md`](../LESSONS.md), "A build's bytes
  depend on the processor and the system"). PNG bytes come from the pinned Pillow.
- The fixture test is `slow` (about 50 s); keep new checks inside it, with no second run of
  the command.
- Commit message from a file in your worktree.

## Not in this card

- Words by builder, group or condition, and signs: the
  [builders and history proposal](builders_and_history.md), step 4.
- A layout with boards drawn in it for the timber wall, which the timber and metal trial found
  missing: content work on one recipe.
- Anything about Props; `props.json` is unchanged.
- The art tool itself, which lives outside this repository.

## Result

(the worker fills this in)
