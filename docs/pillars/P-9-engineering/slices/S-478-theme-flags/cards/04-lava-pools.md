# 4 — Lava, islands, pools and the cave's light are read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-478-Req-3](../requirements.md#s-478-req-3) and [S-478-Req-5](../requirements.md#s-478-req-5): in [`generators/semantics.py`](../../../../../../generators/semantics.py), `ISLAND_THEMES` (line 1631), `LAVA_DISTRICTS` (line 1739), `SUMP_SLIME`'s themes (line 1757), the three theme rows of `FLOOR_POOLS` (lines 1750 and 1751) and the name in `_room_light` (line 1263) come from the theme files; in [`generators/wilderness/matrix.py`](../../../../../../generators/wilderness/matrix.py), `LAVA_THEMES` (line 1148) does ([`design.md`](../design.md#what-reads-the-files)). Every name stays. On the step branch, after task 3. One `Move:` commit.

## Done when
- [ ] The readers answer the same. `tables.py` (task 2's) is run after the edit and equals `before.txt` for: `ISLAND_THEMES`, `LAVA_DISTRICTS`, `LAVA_THEMES` and `SUMP_SLIME` as sets (and `SUMP_SLIME`'s chance); `floor_pool_form` for every room type of `FLOOR_POOLS`, by the 12 themes and no theme, by the lava tint on and off, by the three Features densities, over seeds 0 to 199; `sump_slime` for a sump over the same themes and seeds; `_room_light` for every room type by the 12 themes and no theme; `wants_lava` over the 3 tints and none by the 12 themes and no theme. The commit body gives the count of answers compared and says they are equal.
- [ ] The commit body lists `FLOOR_POOLS` as built, row by row, beside today's, and says where the order of rows differs (it should be the ossuary's two theme rows only).
- [ ] `git grep -nE "\"(lava_forge|sunken_ruin|mine_delve|corrupted_sanctum)\"" generators/semantics.py generators/wilderness/matrix.py` finds nothing; `git grep -n "room_theme == \"cave\"" generators/semantics.py` finds nothing.
- [ ] Import order: `python -c "import generators.wilderness.matrix"`, `python -c "import generators.semantics"`, `python -c "import generators.layout"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python -m pytest tests/test_floor_pools.py tests/test_lava_set.py tests/test_cave_purpose.py tests/test_wilderness_lava.py tests/test_water_below_doors.py tests/test_decor_builds.py tests/test_theme_brief.py -q -n 0` passes with no test edited.
- [ ] `python scripts/check_parts.py` passes with no new violation (`generators.wilderness.matrix` may import `ai.themes`: `generators` may import `model`).
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- **A row's place in `FLOOR_POOLS` reaches a build.** `floor_pool_form` (line 1800) walks a room type's rows in order and sums their chances, so the proof is on its answers, not on the table. Put each `[[pools]]` row just before the first any-theme row of its form, or at the end when there is none ([`design.md`](../design.md#what-reads-the-files)). If that rule can't give today's answers, stop and report; leave the three rows in code.
- `themes == LAVA_DISTRICTS` (line 1820) compares a row's tuple with the name's: the two fissure rows keep `LAVA_DISTRICTS` itself as their themes.
- `_room_light` reads `room.room_theme` only, not the zone's theme. Keep that ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 6). [`tests/test_cave_purpose.py`](../../../../../../tests/test_cave_purpose.py) calls it by name.
- [`tests/test_decor_builds.py`](../../../../../../tests/test_decor_builds.py) (line 430) patches `generators.semantics.FLOOR_POOLS` to an empty dict. The reader must still read the module's name at call time, so the patch reaches it: prove it by running that test and seeing no floor pool in its build ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- `tests/test_hygiene.py` forbids one old name in any tracked file (its line 108 builds the token). Don't name the set of themes that are not torch-lit after the cave; `_UNLIT_THEMES` is free.
- Only these names change. `ARCHETYPES`, `DEFAULT_ARCHETYPE` and the tables read from `rules/` are step 5's. Nothing else in `semantics.py` is tidied: phase 5 step 5 edits it next.
- `matrix.py` imports the standard library only at its top today; `ai.themes` is safe there ([`design.md`](../design.md#what-reads-the-files), "Import order").
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit ([`design.md`](../design.md#no-build-changes)).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 07002425 · quick 6047 passed; gate and full: lead batch
