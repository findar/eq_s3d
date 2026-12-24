# 2 — Structure for bone walls and two trims

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-480-Req-2](../requirements.md#s-480-req-2) to [S-480-Req-5](../requirements.md#s-480-req-5): `generators/textures/structure.py` gives a structure for the `bones` family (stack, cemented, skulls) and the `trim` family's sill and knuckles: the eight arrays, then `relief`, `kind` and `hole`. The format document names the new arrays.

## Done when
- [ ] `python -m pytest tests/test_texture_structure.py -q` passes, with a wall of bones whose hollows and ground are darker in the picture than its bones, and a sill and a cornice in the bands the picture paints.
- [ ] `python scripts/texture_brief.py --theme tomb --output <scratch>\a` twice: `structure/` the same bytes, and the five new files hold `relief`, `kind` and `hole` after the eight arrays.
- [ ] For each of the 12 themes and no theme, `--seeds 2`: exit 0; the commit body gives the count of slots with a structure, before and after.
- [ ] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; the commit says which files under `tests/fixtures/brief/tomb/` change.
- [ ] `python scripts/check_parts.py` and `python scripts/check_links.py` show nothing new.
- [ ] A `Move:` commit; `python scripts/equiv.py check --fast` passes before it, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Add, never change.** The eight arrays every file has stay as they are and in their order; the new ones come last, and only in a bones or trim file.
- Relief is the placeholder's own height and a guide. No light, material or colour.
- Every test run goes through `python scripts/heavy.py run -- ...`.

## Result

✔ `5f839e63` · quick ✔ 6066 passed, 7 xfailed; `equiv.py check --fast` 38 of 38 the same; gate and full: lead batch
