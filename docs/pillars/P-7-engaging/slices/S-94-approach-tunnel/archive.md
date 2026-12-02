# Archive — S-94 Approach and tunnel

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The Tunnel keeps off Switchback stairwells: crossings 3 to 0 of 600 Draws, the other 597 byte-identical | `3d3de177` |
| 2 | The approach band is built from the planner's own rules (`approach_band`): 540 u across against 228, ending 1308 u out against about 1478; all 1711 Aprons inside it | `f203425a`, `1a0c92bb` |

## Decisions

1. **Approach and tunnel is step 94** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Switchback's stairwell blocks the Tunnel** (task 1, `_plan_entrance_at`): its box, topped at the corridor's
   upper floor plus its height, under the Slab rule a room takes. 3 of step 68's 600 outdoor graph Draws crossed one;
   0 do now, the other 597 are byte-identical.
3. **The approach band is every Apron the planner can make, not a sweep's widest** (task 2,
   `sites.points.approach_band`): across, the footprint's extent less `DOOR_MARGIN` and half a cell; along, the
   footprint's edge plus `plan_dungeon`'s bar plus `APRON_REACH + 1` rows; its radius the widest Mouth of the races
   whose host is no bigger. The hill's foot doesn't bound the portal (goblin 5 seed 18: 140 u past it). Sound, it is
   wider across than step 86's 228 u (540 u on the default hill) and shorter, so it flags more first starts (1412 of
   1716 Worlds against 662) and moves the points of 1187 of 1711 plans; a narrower band would rest on seeds again
   (P-7-64).
4. **Task 2's Owns widened** to `tests/fixtures/worlds/outdoor_{n,e,w,river}.json` and `tests/test_site_builds.py`:
   the band moves their site points (site0, terrain, Spawn, hill0 and ground identical), as step 86 widened to
   `outdoor_n.json`, and so od 1001's Site build bytes (STEP10; step 86's band patched in builds the old bytes).

## Follow-ups

- **A Tunnel past the bar can end its Apron past the band** (task 2): the band takes the Tunnel's run at most
  `plan_dungeon`'s bar (flank plus two cells), which the planner passes only when no try plans under it (2 of 1711
  plans, both inside the band). Bounding it for every plan needs the planner to cap the run.
- **The band covers most of the hill's front** (task 2): 1412 of 1716 Worlds' first farmstead start lands on it, so the
  follow-up start nearly always runs. Narrower only with a tighter bound on how far across the Entrance can sit (seen:
  49 % of the half-width).
- Neither task looked at in 3D or the client: the three re-planned Tunnels (seeds 1589242320, 1679457283, 817127984)
  and the moved Site points.
