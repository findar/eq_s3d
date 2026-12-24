# Archive — S-281 Covered floors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Covered texture: Covered floor pictures, and the rim draws rock | `702962a8` |
| 2 | Breach bands: Breach bands of covered floor at a dug breach's door | `ef5d11b0` |
| 3 | Ruin bands: Ruin bands and abandoned floors | `48173e08` |
| 4 | Acceptance section: Acceptance file for covered floors | `273321bf` |
| 5 | The look: dropped 2026-12-21: replaced by steps 314, 316 and 319; 281.3 passed, 281.5 is P-5-380 | — |

## Decisions

1. **Covered floors is step 281**. Opened from open items whose files no step in flight owns.

2. **A covered name keeps its floor's** (task 1, `702962a8`): `<floor material>_covered_<ground>`, ground `dirt`
   (`floor_ground_dirt`) or `rubble` (`wall_rock`); the cover is a half in a band and a quarter on an `abandoned` set
   (a whole floor), read from the name. One share per band, not step 278's two rows: a dungeon band is one tile deep.
3. **Task 2's Owns widened** (task 2, `ef5d11b0`): the band is worked out in a new `generators/covered.py`, the floor
   faces are cut and re-materialed in `generators/geometry.py` (`add_room` -> `_cover_floor`, `_close_cuts`), and
   `generators/builder.py` `surface_of` reads a covered name as its floor's set and surface so it textures and tiles
   as the floor. `generators/layout.py` untouched.
4. **A band is whole tiles at its door** (task 2): on the floor's texture grid (its texel density), from the wall to
   the grid line nearest 29 u in (half a tile to two), half a tile to a tile and a half past each end of the door. A
   breach bands only from a natural-floored intruder into a built host; a ruin bands at a door whose corridor floor is
   natural there; a whole covered floor replaces bands in its room; a dais keeps its laid top.
5. **The abandoned weight is a module constant** (task 3, `48173e08`): `covered.ABANDONED_COVER` 0.5, drawn from the
   zone seed and the District id, not a `rules/` file (a single weight; a rules file when a second one joins).

## Follow-ups

- With Texture_Mode procedural (recipe) a covered floor has no recipe, so it draws layered noise, not its floor's
  recipe with the ground over it.
- The texture manifest names a covered floor's built PNG only (`library_png`), not its ground's.
- A covered floor's dirt isn't thicker toward its door (step 278's 0.6 / 0.3 rows): world-planar UVs give one picture
  per material; a second material per row would do it.

## Notes

- Not looked at in 3D or the client when it landed: the bands, the whole floor and the rim's rock. Its look was replaced by
  steps 314, 316 and 319's, so nothing is filed (2026-12-23).
