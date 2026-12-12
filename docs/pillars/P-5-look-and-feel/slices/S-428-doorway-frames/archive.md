# Archive — S-428 Doorway frames

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A frame stands only at a Gate's door or a vault's Door_Spot, in its theme's doorway pack picture (`rules/doors/themes.toml` [doorways]); every other frame is a plain opening | `be4b8dd2` |
| 2 | [Acceptance file](../../../../acceptance/S-428-doorway-frames.md) | `3d0e4eb3` |

## Decisions

1. **Doorway frames is step 428** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A frame stands only where a door is meant** (task 1): a Gate's corridor is always asked for a frame, at the end its door hangs in (`transitions.gate_door_ends`, the SQL export's `_sealing_opening` end, so the two never disagree); a frame the weights draw stays only where an end room's table in `rules/rooms/transitions.toml` says `door = true` (the vault, as its Door_Spot). Any other frame is none, or a seam where the look changes. The pair weights are unchanged.
3. **The doorway material lives in `rules/doors/themes.toml` `[doorways]`** (task 1): per theme a list of pack pictures, best first, plus `default`; a frame takes the first neither room's wall (nor its corridor's) draws, as `doorway_<stem>_wall`, tinted its own picture's mean colour so the tint keeps it. Timber (`wall_wood_trimsheet`) for cave, mine, warren, fortress, war city; dressed stone trim in the other stone's colour elsewhere (grey `floor_stone_trimsheet` for the sand temples and the forge, warm `floor_stone_sand_trimsheet` for tomb, wizard's lair, sunken ruin, ice keep).
4. **Owns widened to `generators/textures/library.py`** (task 1): `pick` draws a `doorway_<stem>_wall` material's pack picture itself (`DOORWAY_PREFIX`), so the rules name the picture. Not the liquid tables. Tests widened as their checks of a frame needed: `tests/test_drops.py` (a frame's line passes `door=True`), goldens in `tests/test_walls_mixed.py`, `tests/test_topology_levels.py`, `tests/test_decor_builds.py`, and `tests/test_winding_control.py`'s seed 9 built with 3 locks (proof in `be4b8dd2`).
5. **Measured** (task 1; seeds 1-160, nine races at home theme and the twelve unraced themes, 12 rooms, moderate; probe `F:\Dev Projects\eq_s3d-scratch\s428\probe428.py`). No locks: frames 3511 to 101 (the vaults' Door_Spots), every one of master's 3511 in a room's wall picture, none after. With 3 locks: master 3511 frames, 874 on a Gate's corridor by chance; after 7143, 7046 at a Gate's door (all at the end the SQL hangs the door in), 97 for vaults, 0 sharing a wall's picture; 7046 of 10080 Gates framed (70%; the rest too short a leg, too low or narrow, a stair or a bridge). Link fidelity identical per zone (the layout doesn't move). Walk and quality 200/200 on seeds 1-20; walk 720/720 on 21-80. `record_rooms --check` and `record_worlds --check` clean after re-recording five room fixtures.

6. **No frame by a Gate** (the lead, 2026-12-12, after batch `d805aa45`'s full run failed `test_locks_do_not_touch_geometry` at s=0, dungeon, 4 rooms, 1 lock): a Gate's frame makes a lock change the TER, against the settled call that gates never touch geometry. Frames come only from the rules (`door = true`); a Gate's door is our own door model in its plain doorway (task 5).

## Follow-ups

1. A Gate's frame stands just inside its corridor (the inset a door line keeps), not in the wall plane where the door hangs; whether the door's swing clears the jambs is not checked in the client. ([P-5-361](../../OPEN.md#p-5-361))
2. About 30% of Gates get no frame (their corridor is too short, low or narrow for jambs and a lintel, or a stair or bridge); a slimmer door frame could reach more of them. ([P-5-362](../../OPEN.md#p-5-362))
3. A doorway material tiles at a human's scale for every race (no race word in `doorway_<stem>_wall`), and in Texture_Mode `procedural` it takes the wall fallback painter, not a recipe of its own. ([P-5-363](../../OPEN.md#p-5-363))
4. `tests/test_floor_seams.py::test_a_cave_districts_ramp_meets_the_laid_floor_on_a_slope_break` (slow) fails on master `42df10eb` too: seed 3010's ramp seam now lists `cave_wall` among its materials, so the test's exact-materials filter finds nothing. Not this step's. Re-pinned to 3101 by the lead (`e44811d1`); the wall material in the seam is [P-5-360](../../OPEN.md#p-5-360).
