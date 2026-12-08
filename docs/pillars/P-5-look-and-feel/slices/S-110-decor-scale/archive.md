# Archive — S-110 Decor scale

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Five BLOCK models tagged by what they are; `open_ground` screened at stock scale | `be47b95b` |
| 2 | Bands pass at stock scale (big Props refused at the fit check, none shrunk); sky only from faces stock doesn't draw; a room's left-out corner is the room's | `ce9bf4c3`, `197525c8` |
| 3 | Acceptance: [step 110](../../../../acceptance/S-110-decor-scale.md) | `bcab66b7` |

## Decisions

1. **Decor scale is step 110** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The BLOCK retags live in `rules/decor/tags.toml`** (task 1), as step 106's VSPBLOCK301: CABLOCK103 and CABLOCK105 `structure` (cut plinths), CHOPBLOCK200 `workbench` (a butcher's block), ERUBLOCK `beam`, MIRBLOCK701 `structure` (a standing slab), each with the `suits` the tagger gives the new kind. No recipe asks for `structure` or `beam`.
3. **The footprint coverage returns when no pair hits** (task 1; widens its Owns to `analyzer/footprints.py`, one guard). `_near_by_object` indexed an empty hit list, so `prop_catalogue.py screen` stopped on 11 models (GKTROUGH400 at 1.0). Nothing is covered then, as `_near_each` says.
4. **Big Props are kept out by the fit checks already there; nothing is shrunk** (task 2). Over dungeon and city seeds 0-40, 229 of 1231 first tries found no spot, 170 of them models 20 u or more; a `smaller` model of the same kind stands in, never a scaled one. The biggest placed, NIHCHAIN803 (49.7 u), hangs in rooms 84-156 u across. No placement change.
5. **Sky is the faces stock doesn't draw** (task 2). `wall_survey.sky_faces` reads a stock zone's invisible-material faces (render method 0: CLOUD_MDF, SKY_MDF, M0000_MDF); `open_ceilings` drops them and reads no lid. A built zone has no lid in either survey. A top ceiling stock draws (kurn, chardok, neriak's cave roof) is a room's.
6. **A room's corner the split leaves out is the room's** (task 2). `decor_survey.alcoves`: a piece of the split's leftover floor meeting one room and no other chamber, all within `WIDTH` of it. Dungeon 11's climax torch and city 5's corner lamps read as their rooms'.

## Follow-ups

- **Finding 1's bands were read by the old survey** (task 2): with the sky faces and room corners, stock reads dungeons per room p25-p75 3.60-7.05 (was 2.90-6.80), min-max 0.90-13.70 (0.90-11.50); cities 4.30-12.80 (4.00-12.50), 2.20-18.20 (1.90-17.40). South Qeynos reads 6 rooms where it read 40 (its streets were under invisible faces), Neriak's two halves 21 and 27 (13 and 9). `tests/test_decor_bands.py` `BANDS` and `HARD_PER_ROOM` are left at finding 1's numbers; re-deriving them is the lead's call.
- **The catalogue's observed fields were read under the old lid** (task 2): `decor_survey.py --write` judges `under` and the zone type with `Surfaces`; not re-run here.
- **Not looked at in 3D** (tasks 1-3).
