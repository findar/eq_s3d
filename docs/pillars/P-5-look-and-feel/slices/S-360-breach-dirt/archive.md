# Archive — S-360 Breach dirt

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A breach onto giant tiles spills a fade from its hole (`covered._breach_fade`); a crack, a dug basin, debris and a door onto a ruin are dirt sources (`covered.floor_sources`); a laid basin is none | `c45ade4d` |
| 2 | Acceptance: [step 360](../../../../acceptance/S-360-breach-dirt.md) | `5655bc12` |

## Decisions

1. **Breach dirt is step 360** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A breach onto tiles too big for a band spills a fade, not a band** (task 1, `covered._breach_fade`): the intruder's ground over the floor's covered picture, `spill_fall` from the hole at `SOURCE_FALL` (S-356's rate) over a ruin's reach, ragged by the spill noise. It takes the place of S-336's nothing on a giant's 74.5 u tiles (no part tile, the user at 331). A breach onto smaller tiles keeps its S-281 band (whole tiles, two rows): swapping every band for a fade would retire S-281/S-284/S-288/S-292 and their tests, a call for the user.
3. **Inside an abandoned floor, a crack (`SOURCE_POOLS`: step 339's `fissure`), a basin dug as a rough pit (`DUG_POOLS`, its room's outline `rough`) and a collapsed gallery's debris are sources** (task 1, `covered.floor_sources`): 0 in the polygon, its plain distance round it; a door of that room starts the walk at its distance from the nearest. A door onto a `ruined` District's built floor is a source too (a covered room's door through a corridor not covered, or a covered hall's end in that room). A breach into an abandoned room was one already (its passage floor is natural). **A basin laid in a built room (a regular outline, tiled) is no source**: it opens nothing onto earth (S-360-Req-1). Read as one, seed 2031's room_5 basin took room_5 from 0.26 / 0.96 mean / peak to 0.56 / 1.00, 0.99 of its floor over `SOURCE_LOW / 2` (S-343's "not one picture everywhere" check, under 0.95, failed), and room_7 (64 u past it) lost its "more dirt than tile near a source" reading.
4. **The S-331 band-depth test asks for no band on the giants' breach, not no cover** (task 1): the requirement moved (S-360-Req-1); the fade is checked by `test_a_breach_onto_giant_tiles_spills_dirt_from_its_hole`.

## Follow-ups

- A crack, debris or a door onto a ruin's broken floor as a source is written but no build exercises it: no abandoned covered room in seeds 2001-2040 of six plans (mine/temple, warren/temple, fortress/warren, lava forge/fortress, temple/cavern, fortress/fortress/warren) under sequential, abandoned_vs_active and intrusion has a fissure, a collapsed gallery's debris, a breach or a ruined neighbour; only laid basins (2031, 2032), which aren't sources. The dug-basin path is tested by reading 2031's basin as dug.
- A laid basin in an abandoned temple (seed 2031 room_5) is no dirt source; if the user wants one, S-343's "not one picture everywhere" check needs a call (the small shrine goes 0.99 dirty). Answered at 360.2, the user, 2026-12-08: "the basin is a source of water, not dirt, so it should not track dirt from it"; kept as built ([P-5-226](../../OPEN.md#p-5-226), closed).
- A breach onto smaller tiles (human, ogre) still lays its hard band; it could fade like the giants' if the user wants one look.
- Not looked at in 3D or in the RoF2 client.
