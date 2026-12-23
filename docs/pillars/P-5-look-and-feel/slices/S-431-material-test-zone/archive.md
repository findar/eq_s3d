# Archive — S-431 Material test zone

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `python scripts/material_test_zone.py` builds one zone with a room per wall, floor, ceiling and doorway material the tables name (`generators/material_zone.py`), through the normal pipeline; the map and `INSTALL.txt` name each room | `08572427` |
| 2 | The acceptance section | `7f730ac5` |
| 4 | The page's material gallery shows a face-on swatch per material at real scale | `994b6be1` |
| 3 | The look (passed 2026-12-23): every material can be judged at a real scale, and none is stretched or blurred | — |

Committed on master (5 commits). Batch: gate 855 passed (`727298d0`), full 7847 passed (`97fdeee4`). The lead's batch over `d69a8b60` holds it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Material test zone is step 431**. Opened on the user's words, not from an open item.
2. **A material is a texture set, read from the tables** (task 1): every set `textures.library.THEMES`, `styles/texture_recipes.json` and `semantics.PURPOSE_PALETTES` name (not `earth`, a covered floor's ground only), each Purpose's abandoned and ruined sets, and every `rules/doors/themes.toml` [doorways] picture as a frame: 46 rooms, 93 materials. A surface no table names for a set is the shared `dungeon_<surface>`, as a generated zone roofs a themed room. Big-race sets (`giant_*`, the `LARGE` pictures) and the `<set>_rock_*` look add no picture the zone lacks, so they have no rooms.
3. **Default textures are the build's default rules** (task 1): the card's "procedural by default (no API)" read as no API key, and its "look exactly as they do in a generated zone" as the default rules (library pictures, recipes where none); `--textures procedural` draws every recipe instead.
4. **Names in the browser and the client** (task 1): the page's gallery (`/?gallery=material_test`, `web/src/gallery.ts`, no web change) labels a tile per room with its set and pictures, plus a face-up tile per ceiling; the in-game map labels each room; `INSTALL.txt` lists each room's `#goto`. No in-world sign: that would need geometry outside the normal pipeline.
5. **New module `generators/material_zone.py`** (task 1): the catalogue and the hand-made ZoneSpec (a snake of 80 x 80 x 40 u rooms, straight 18 u corridors in the look of the room they leave, a frame by `transitions`' own helpers). A kind is `entries`/`dress`/`furnish`; step 424's liquids plug in as one more kind.

## Follow-ups

1. Wilderness ground (`wild_*`) is not in the zone: it is drawn on the heightfield at its own scale, not in box rooms; a ground kind would need a terrain patch. ([P-5-366](../../OPEN.md#p-5-366))
2. A doorway frame has no recipe, so `--textures procedural` draws it as the fallback dressed stone (as a generated zone does). (already [P-5-363](../../OPEN.md#p-5-363))
3. In-world signs for the client: a sign model per room, placed by the ZON, if the map labels are not enough. ([P-5-367](../../OPEN.md#p-5-367))

## Notes

- The look named materials that read off: the city's bricks at half scale, `craft_sandstone_floor`, the sunken ruin's and the water floors, and the faded cave, mine delve and ice keep variants ([results](../../../../acceptance/RESULTS-2026-12-23.md)). Not filed: the textures are being redone through the brief and an art tool.
- The zone has grown since the card was written: 106 rooms and 142 gallery tiles at the look, against 46 rooms and 93 materials in decision 2.
