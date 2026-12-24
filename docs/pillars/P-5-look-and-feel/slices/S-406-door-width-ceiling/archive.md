# Archive — S-406 Door width and ceiling

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Door width by race: Raced doorways cut to their race's width; Re-record goldens and room fixtures for raced doors and roofs | `273a00b8`, `c99ab176` |
| 2 | Ceiling profile by race: Raced rooms take their race's roof; Re-record goldens and room fixtures for raced doors and roofs | `203ad04d`, `c99ab176` |
| 3 | Acceptance section: Step 406 door width and ceiling | `1fe8fbed` |
| 6 | A warren's roofs rise and fall: A race's roof stays up only at its doors and Bridges; Re-pin the ogre fortress golden for the race roofs; Measure floor and ceiling repeats by plan length | `21c5f7da`, `889a0a16`, `7403e4cc` |
| 4 | The look: passed 2026-12-23 | — |

## Decisions

1. **Door width and ceiling is step 406**. Opened from open items whose files no step in flight owns.
2. **A raced door widens at its mouth, not its corridor** (task 1). The corridor stays `CORRIDOR_WIDTH_H`; the room's door is cut the race's width and step 392's mouth splays out to it (`geometry.door_flare`, `_mouth_draws`), on plain links only. Owns widened, all in `generators/geometry.py` and tests: the Outline wall builder (splits at the flared ends), `_trim_door_ends` (trims the jamb pieces past the flare), `_add_leg` (a rough-0 leg with a mouth goes through `_add_rough_leg`); the door cut is in `geometry.room_doors`, not `layout.py` or `transitions.py`. Goldens re-pinned in `test_topology_levels`, `test_material_names`, `test_layout_engine`, `test_door_models`; `test_rough_corridors` re-pinned to seed 2000 room_10 with proof (commit `c99ab176`).
3. **Door places stay put; the flare keeps the corner margin instead** (task 1). Widening `layout`'s corner margin for the race's door width moved door places and failed 14 tests (intrusion, mapview, transitions), so it was reverted; the flare is capped at `max(MOUTH_CLEAR, layout.corner_margin(wall))` from the corner.
4. **Roofs ride on the wall style's relief** (task 2). Varied races draw a fall from `VARIED_FALL` at `VARIED_SCALE_H` spacing; domed races get `outline.add_relief`'s `dome` on `DOME_CHANCE` of rooms; draws come from their own `Random("<seed>:<room>:roof")`, so flat and un-raced builds are byte-identical. `rules/walls/*.toml` untouched.
5. **A race's roof stays up only at its doors and Bridges** (task 6). `add_relief`'s `race_roof`, set by `WallStyle.draw` for a varied fall or a dome: the ceiling is pinned over `ceiling_keeps` (each door's collar and Bridge slot, as step 429's shaped fall) in place of every Throat, which held up 24-78% of a small room's roof; a gnoll's varied fall spreads over the room's own noise above its `RACE_FLAT` (0.4) share (`_race_fall`). Un-raced, flat, and shaped (froglok, sarnak) roofs build as before. Owns widened to `generators/wall_styles.py` (the lead, 2026-12-23).

## Follow-ups

1. ([P-5-309](../../OPEN.md#p-5-309)) **Step 394's mesh door measure can't see a mouth flare.** It reads the passage's width where it meets the room, which saturates near 3.5 H, so S-406-Req-1's median on the mesh stays at 2.4-3.7 H while the doors on the wall plane hit the race's width (plain doors within 0.1 H). Meeting it on the mesh needs a race passage width (corridors wider than 3 H): a call for the user.
2. ([P-5-310](../../OPEN.md#p-5-310)) **Sarnak and giant doors are mostly not plain.** Under half their links are plain (stairs, frames, seams keep their old doors), so their all-doors median stays 3.0 H; widening framed and stair doors is its own step.
3. ([P-5-311](../../OPEN.md#p-5-311)) **Varied roofs fall short of 0.4 spread:** gnoll 0.39, froglok 0.34, sarnak 0.28 (stock .46/.51/.69). About a third of froglok and sarnak rooms are built Box rooms with no Outline (no relief), and `MIN_HEAD_H` caps the fall in low rooms.

## Notes

- An ogre's, troll's or giant's room that draws no dome (about half, `semantics.DOME_CHANCE` 0.5) keeps a flat roof after task 6: rooms 1, 3, 4, 7 and 10 of the 406.1 ogre warren (seed 1). `DOME_CHANCE` is in `generators/semantics.py`, held by phase 4d; task 6's bar is every gnoll room and every domed ogre room until it is free.
- A steep roof's texture stretches along its slope: a ceiling's UVs are a projection from above (per unit of plan, as `tests/test_texel_density.py` now measures floors and ceilings), so after task 6 a gnoll roof sloping at the ceiling grade's most repeats up to about a quarter longer along the slope. Slope-aware ceiling UVs would go in `generators/mesh/rooms.py` (held by phase 5).
- Not seen in 3D when it landed: flared mouths, domes and varied roofs were checked by tests and the mesh measure only. The
  look passed on 2026-12-23, so nothing is filed.
