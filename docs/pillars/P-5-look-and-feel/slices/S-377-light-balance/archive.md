# Archive — S-377 Light balance

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Room kinds' light Weight 0.37, their recipes furnished with webs, rocks, bones and furniture; a dungeon corridor recipe at stock's per-area rates, Props by the walls, lights evenly spaced; dungeon bands swept at seeds 0-80 | `59850e07`, `3521b373`, `01000b96` |
| 2 | Acceptance file | `05077301`, `f4d3f76e` |
| 3 | The user's look passed, 2026-12-09: "it's lit fine, the corridor is lit too" | — |

## Decisions

1. **Light balance is step 377** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The rooms give up their light; the corridors take it.** From the user's look at 349.3 (2026-12-08): "too many braziers in room4". The room kinds (chamber, entrance, lair, hall, deep, passage) take a light Weight of 0.37 in `rules/decor/rooms.toml`, and their recipes gain webs, a rock or bones and more furniture (a laid table at the entrance, tableware on tables) in its place. The default recipe and `every` are unchanged, so `test_the_figures_sit_in_finding_1s_bands` and cities read as before. Hubs keep their light. The boss's flanking braziers stay at 0.6, and `bare` stays 0.26.
3. **Corridors have a recipe of their own** (`[corridors.<zone type>]` in the rules), drawn once for each 1000 u² of reached floor. The rates come from stock's survey (15 dungeon-style zones: 0.252 lights and 0.683 Props per 1000 u²; debris 0.257, furniture 0.059, container 0.047, hanging 0.026). They are written about 4× those rates, because the survey's corridor floor is about 4× our corridor contexts' floor (it counts room edges and small rooms the survey doesn't split out). Only `dungeon` has one; a cave's layer replaces it with webs, rocks, mushrooms and bones. Floor Props stand within 4 u of a corridor's edge (`CORRIDOR_SIDE`), and its middle stays clear. Lights are spread evenly, never nearer than stock's 38 u spacing, and use a model that hangs under the walls' tops.
4. **A corridor's floor Prop keeps its plan out of the wall faces** (`wall_gap >= 0`), as a sunk Prop already did. A winding corridor's walls cross the grid's cells, so a plan on floor cells could still reach 0.75 u into the wall.
5. **The band test sweeps dungeon seeds 0-80** (`tests/test_decor_bands.py`: `SEEDS["dungeon"]`); city stays at 0-40, Dense at 0-40. Master itself was out of band at 81 dungeon seeds (light 0.47-0.50, furniture 0.067-0.077, raised 0-0.029). A city at 81 seeds reads raised 0.026, under its band, which this step doesn't touch (follow-up).
6. **Widenings outside Owns:** `generators/decor/rules.py` gains the `corridors` section (`DecorRules.corridors`, `recipe_for(source="corridor")`, a layer may replace it), and `docs/DECOR_RULES.md` and `rules/decor/layers/README.md` rename their layer example from deep to hub, since deep now carries a kind Weight.

## Follow-ups

- **A city corridor misses its torches under low walls.** Fitting the torch to the walls, as the dungeon's recipe does, doubles a city's corridor lights and takes its light share from 0.441 to 0.488, over the band. It waits for a city light pass.
- **A city at 81 seeds reads raised 0.026**, under the 0.03 band, so the city sweep stays at 41 seeds.
- **Typed rooms** (a themed dungeon's barracks, forge, shrine) take the kinds' light cut through their kind, but not the added webs and rocks.
- **`generators/room_context.py`'s docstring** still says decor "lights a corridor on its walls" only.
- **An outdoor dungeon has no corridor recipe**: its corridors keep only spaced torches.
