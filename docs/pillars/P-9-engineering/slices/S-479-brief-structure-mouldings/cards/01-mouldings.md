# 1 — Structure for ribbed and coffered vaults

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-479-Req-1](../requirements.md#s-479-req-1) to [S-479-Req-4](../requirements.md#s-479-req-4): `generators/textures/structure.py` gives a structure for the `vault` family's `rib` and `coffered` layouts, by the numbers its painter uses: the pieces under the mouldings, then `rib`, `boss`, `rib_w`, `rib_foot` and `boss_r`. The format document names the new arrays.

## Done when
- [ ] `python -m pytest tests/test_texture_structure.py -q` passes, with a ribbed vault whose web joints are where the picture is darkest and a coffered vault whose rail is lighter than its sunk field.
- [ ] `python scripts/texture_brief.py --theme fortress --output <scratch>\a` twice: `structure/` the same bytes, and `fortress_ceiling.npz` holds the five new arrays.
- [ ] For each of the 12 themes and no theme, `--seeds 2`: exit 0; the commit body gives the count of slots with a structure, before and after.
- [ ] `python -m pytest tests/test_theme_brief.py tests/test_texture_sheet.py -q` passes; the commit says which files under `tests/fixtures/brief/tomb/` change, or that none does.
- [ ] `python scripts/check_parts.py` and `python scripts/check_links.py` show nothing new.
- [ ] `Move:` commits; `python scripts/equiv.py check --fast` passes before each, with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Don't edit a painter.** Repeat its numbers. If a painter must change, stop and tell the lead.
- **Add, never change.** The eight arrays every file has stay as they are and in their order; the new ones come after, and only in a vault of mouldings' file.
- Geometry only: no height or profile for a rib. Commit message from a file in your worktree.

## Result

✔ `bba97494` · quick ✔ 6005 passed, 7 xfailed; `equiv.py check --fast` 38 of 38 the same; gate and full: lead batch
