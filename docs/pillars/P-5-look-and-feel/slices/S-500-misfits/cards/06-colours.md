# 6 — The picked colours go in

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-500-Req-4](../requirements.md#s-500-req-4), with the picks recorded in [`archive.md`](../archive.md#decisions).

## Done when
- [ ] **The floors.** The temple's, the sunken ruin's and the ice keep's rock floor are asked for in their theme files, so that what is drawn has the picked mean colours, to 5 levels a channel. No other theme's rock floor moves.
- [ ] **The frames.** A door's frame in rock is the picked kind, in the lava forge, the sunken ruin, and any theme whose rock is as far from its frame. If the pick is the wall's own colour, `doorway_material` makes it from the wall's mean.
- [ ] **A test over every theme** (`tests/test_theme_colours.py`): as the game's first dungeons are, floor and wall are within 12 in hue and 41 in lightness (Lab), roof and wall within 12 in hue, and a door's frame within 15 of the wall it stands in. The pictures it reads are the ones a build draws. It fails on master for the temple and the sunken ruin, by name. The wizard's lair is let off the hue rule by name, with the reason ([decision 4](../archive.md#decisions)). A theme whose hue means nothing because it is grey (a colour strength under 5) is held in lightness only.
- [ ] **The painted pack.** `python scripts/pack_ledger.py packs/painted_all` names the pictures these changes make stale. They come out of the pack in the same commit (file, `[textures]` line, ledger entry), so a build draws our own until [task 7](07-pictures.md) brings the new ones. Nothing is typed into the ledger.
- [ ] `tests/fixtures/material_snapshot.json` is recorded again with `python scripts/material_snapshot.py`: the lava forge's frame moves two of its rows (abandoned, and giant). The corpus case `tint_lava` moves for the same reason.
- [ ] Before and after pictures of the three themes and of a door in rock, looked at, beside the owner's sheet.
- [ ] One `Behaviour:` commit a theme and one for the frames, each with the cases that moved. `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- `polished` is never graded (`EXEMPT` in `generators/textures/conformance.py`), so such a floor's asked colour is its drawn one. A floor of another family may be pulled toward the average dungeon's brightness: measure what is drawn, not what is asked.
- `tests/test_texture_conformance.py` holds every recipe inside the average's band. If a pick falls outside it, say so; don't widen the band.

## Result
