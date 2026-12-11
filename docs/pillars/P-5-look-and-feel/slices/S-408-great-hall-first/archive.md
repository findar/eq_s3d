# Archive — S-408 Great hall first

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Great hall first is step 408** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **"Within step 401's tolerance of stock" means the mixes before the stair fix** (the lead,
   2026-12-10, confirming task 1's reading): built-mesh mix lizardman at least 2.66 and giant at
   least 2.61 (step 401's `0f6db971`), with seeds 1-20, moderate, 12 rooms, each race's home theme.
3. **Placing the great hall first does nothing on its own, so it was dropped** (task 1; the lead,
   2026-12-10). A raced zone's best-connected huge room was set as the placement's first root
   (`embed.start_positions`). Measured on the spec, seeds 1-20: the hall's distance from the area's
   centre was 0.42-0.57 of the half diagonal, against 0.40-0.61 on master `5a05c47b`. Fidelity was
   unchanged (the ogre loop sweep 0.963 against 0.960). Nothing landed, so no goldens moved.
4. **No stair-room variant clears the bars, so P-5-300 stays open** (task 1). On master the
   lizardman and giant mesh mixes are 2.15 and 2.44 (walk and quality 200/200). The upper stair
   room's floor is the general medium room for every race (12.65 H), which the 4.67 H tiles of a
   6 u race round up to 14.0 H. Spec probes, seeds 1-20, 12 rooms, home theme (mix / fidelity),
   with the ogre and giant loop sweep (seeds 0-11, 10/15/20 rooms, fortress):

   | Stair-room floor | ogre loops | giant loops | lizardman | goblin | giant |
   |---|---|---|---|---|---|
   | master: medium for every race, both sides | 0.960 | 0.967 | 3.23 / 0.960 | 3.33 / 0.953 | 2.60 / 0.956 |
   | the race's own medium (`class_side`) | 0.933 | 0.960 | 4.17 / 0.944 | 4.17 / 0.924 | 2.60 / 0.939 |
   | medium on the long side only | 0.933 | 0.955 | 3.87 / 0.957 | 4.17 / 0.944 | 2.80 / 0.919 |
   | 1.2 times the height between Levels | 0.963 | 0.969 | 4.17 / 0.931 | 4.17 / 0.945 | 2.60 / 0.947 |

   Tile rounding has nothing in between: a lizardman or goblin stair room is either 2 tiles
   (9.33 H, the race's medium and the Level floor both round there, and the stairs split) or 3
   tiles (14.0 H, today's size). The smallest whole-tile size that holds the stair is today's.
   The giant's stair floor already equals its own medium (12.4-12.8 H), so no stair floor moves
   its mix. Its fall comes from step 401's draw and the tiles: the hall rounds down to 23.7 H and
   a medium room up to 13.5 H. Gnoll (0.931) and kobold (0.934) are already under 0.95 on master.
   Probes and logs: `F:\Dev Projects\eq_s3d-scratch\s408\` (`fid408.py`, `mesh408.py`, `*.log`).

## Follow-ups

- [P-5-300](../../OPEN.md#p-5-300) (the lizardman and giant mixes) waits on whole-tile rounding
  ([P-5-301](../../OPEN.md#p-5-301)) and the giant's hall band ([P-5-299](../../OPEN.md#p-5-299)):
  a 6 u race's stair room is 2 tiles (too small for its stair) or 3 (today's), and a giant's hall
  rounds down to 23.7 H while its medium room rounds up (decision 4).
- The great hall at the centre needs the topology to grow it as a hub, in
  `rules/topology/*.toml` (the lead: its own step). The halls are the deep end or a huge room in
  line. Halls with three or more links, of 20 seeds: lizardman 1 (mean 1.3 links), sarnak and
  giant 4, froglok 7, goblin and gnoll 8, kobold and troll 9, ogre 12. On master the halls sit 0.40-0.61 of
  the half diagonal from the centre (lizardman 0.61). Placed first, a hall with three or more links still sits 0.29-0.41 out.
  A one-link hall can't be surrounded: the springs keep every link on the wall it started on, so
  the rest of the zone lies past its one neighbour ([P-5-318](../../OPEN.md#p-5-318)).
- Gnoll and kobold home zones keep under 0.95 of their planned links on master (0.931, 0.934) ([P-5-319](../../OPEN.md#p-5-319)).
