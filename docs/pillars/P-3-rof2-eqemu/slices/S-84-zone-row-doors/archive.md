# Archive — S-84 Zone row and doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A test that the zone row per zone type keeps the safe point and `underworld` (the row itself landed in step 47) | `daaa8ebb` |
| 2 | A test that each theme's door spans its doorways' width within 10% (the door catalogue landed in step 55; since step 423 the export ships its own door model) | `b3751566` |
| 3 | Acceptance: step 84's look (the section left the look list on 2026-12-23) | `ec4d5723` |
| 4 | The look: 84.1 passed 2026-12-23 on the owner's word that the export works in the client; not walked check by check | — |

## Decisions

1. **Zone row and doors is step 84**. Opened from open items whose files no step in flight owns.
2. **Both items had already landed; this step verifies them and fills the test gaps** (tasks 1 and 2). The zone row is
   [S-47](../S-47-zone-row/archive.md) (`ef73d09`, `0e0aee23`: decision 19's code rides in `time_type`, `ztype` stays
   stock's 255) and the door models are [S-55](../S-55-door-models/archive.md) (`67e835e7` catalogue in
   `rules/doors/catalogue.json` + `themes.toml`, `a1de4a8c` pick). Neither has closed yet, which is why P-3-4 and
   P-3-11 still read open. No `generators/sqlexport.py` change and no new `rules/doors.toml`: the code meets both
   requirements; tasks 1 and 2 add tests only.
3. **"Fits within 10%" is the door's span across the doorway's width** (task 2). A door's `size` scales it uniformly,
   generated doorways are 5:6 (height:width) at every race, and nearly every stock door is square, so a door that
   spans the width stands about 20% taller than the doorway; S-55 sinks that excess below the floor (at most
   `MAX_SINK`, 25%). Height within 10% is reachable only by `SCADOOR801` (sunken_ruin, 1.03) and two leaves of
   `KATDOOR303A` (temple, war_city, 1.05-1.08); the rest stand 1.18-1.20. The test checks the span within 10%, floor
   to lintel, the theme's least-sunk fit, and `BBDOOR1` only where nothing of the theme fits.

## Follow-ups

- P-3-4 and P-3-11 are fixed by S-47 and S-55, not by this step: close them with those steps' commits once their
  in-client looks pass (S-47 task 4, S-55 task 4), which the S-84 look repeats. Done: [P-3-4](../../OPEN.md#p-3-4) was marked fixed by step 305, and [P-3-11](../../OPEN.md#p-3-11) at this step's close.
- Doors stand about 20% taller than their doorways for 9 of 12 themes, the excess under the floor (decision 3). A
  doorway as tall as it is wide would let square stock doors fit within 10% of the height too; that is a layout call
  (`semantics.CORRIDOR_HEIGHT_H`), not an export one ([P-5-55](../../../P-5-look-and-feel/OPEN.md#p-5-55)).
- `doors.pick` ranks by height fit, not by the model's own width, so a giant's 66-wide doorway can take a 10-wide model
  at size 660 (fortress `KNDOOR102`). Preferring a model near the doorway's width among equal fits would scale less ([P-3-14](../../OPEN.md#p-3-14), fixed by step 171).
