# 1 — Our own code, all of it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-495-Req-1](../requirements.md#s-495-req-1). The placing code goes, rather than being written again: anyone who has read it would follow it, and only finished surveys use it: two place with it, and three more (`stair_well_survey`, `well_drop_survey`, `entryway_survey`) read those zones through `stair_survey.load_eqtz`. What they measured is in the rules already. All five read the terrain alone there from now on, and none is run again for its numbers.

## Done when
- [x] [`core/terrain_dat.py`](../../../../../../core/terrain_dat.py) reads a zone's grid, heights, holes, layers, areas and object lists, and places no object: `Placement`, `EqtzZone.placements`, `EqtzZone.height_at`, their turn helpers and `_DEG` are gone. The docstring says what is left out, and that whoever needs it again works it out from the file's own fields and a stock zone, not from another program.
- [x] `EqtzZone.regions` stays. It takes each area's ground from `ground_at` at the area's own world point (`x = a.y + start_x`, `y = a.x + start_y`), and 0 where that is NaN, not from a new version of `height_at`. This moves the height of some stock water boxes (13 of the 103 in 50 zones by over 0.5 u, direwind's by about 154 u): the commit body says so, and no recorded number is written again.
- [x] [`scripts/stair_survey.py`](../../../../../../scripts/stair_survey.py) and [`scripts/ladder_survey.py`](../../../../../../scripts/ladder_survey.py) still run. On a zone of that format they read the terrain and print one line that its placed objects are not read. Proved by `python scripts/stair_survey.py --eq-path F:\everquest_rof2 --zones "" --eqg cryptofshade` and `python scripts/ladder_survey.py --eq-path F:\everquest_rof2 --zones cryptofshade`: each prints that line, and no `error` line (they exit 0 even when a zone fails). `scripts/stair_well_survey.py`'s docstrings no longer say it reads every placed model.
- [x] In `tests/test_terrain_dat.py`, `test_placements_sit_where_the_server_puts_them` keeps its checks of `regions()`, under the name `test_an_area_sits_on_its_ground`, and loses the rest; `test_stock_cryptofshade` keeps its checks of the header, the tiles and the faces, and loses those of the placed objects. No other test in it changes.
- [x] In `tests/test_sqlexport.py`, `_eqemu_heading` is worked out from the one fact [`docs/LESSONS.md`](../../../../../LESSONS.md) records: 512 to a full turn, 0 faces the server's +y and 128 its +x. One `atan2`, no branches. Its test passes unchanged, but for its docstring, which says the headings are read by the server's own formula.
- [x] `generators/field/noise.py` says where the constants of `_hash3` are published (<https://stackoverflow.com/a/37221804>). The code doesn't change. [`CREDITS.md`](../../../../../../CREDITS.md) has a row for it: three hash constants, numbers only; author: the answer's; licence: none needed, no code or text is copied; where: `generators/field/noise.py`, no folder and so no `SOURCE.md`; source: that link.
- [x] `git grep -n -i -w "ported\|LoadV2\|height_at" -- "*.py"` lists only the two notes that say "ported" in `scripts/build_pages.py` and `server/browser.py`, which are about our own code.
- [x] Lint exits 0, and `python scripts/check_parts.py` passes.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- Don't open the server's code, or an older version of these functions, while writing the new heading function.
- The three other readers ([`core/pfs.py`](../../../../../../core/pfs.py), [`core/ter.py`](../../../../../../core/ter.py), [`core/zon.py`](../../../../../../core/zon.py)) were compared line by line and share only facts: leave them alone.

## Result

✔ d6701e1d · 6238 passed (quick, on the branch with tasks 1 to 3)
