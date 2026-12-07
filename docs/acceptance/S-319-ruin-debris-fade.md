# Step 319: Ruin debris fade

[Step 319](../pillars/P-5-look-and-feel/slices/S-319-ruin-debris-fade/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-319-Req-1](../pillars/P-5-look-and-feel/slices/S-319-ruin-debris-fade/requirements.md#s-319-req-1). It
comes from your look at [281.2](S-281-covered-floors.md#2812-a-ruined-temple): "consider making the
debris more localized to the door and go from heavier to less dense as it goes away". Waiting on your
look ([task 3](../pillars/P-5-look-and-feel/slices/S-319-ruin-debris-fade/cards/03-look.md)).

## What changed

In a ruined temple, dirt and rock spill in through a door that opens onto a dug or natural passage.
Before, the spill was a neat strip the full width of the wall, and then the clean tiles started in one
straight line. It was easy to spot.

Now the spill is heaviest right at the door and thins out as you walk away from it. Near the door,
the tiles are buried. Farther out, only some tiles have dirt on them, and only a little. The edge of
the spill is ragged, not a straight line. Each tile is still dirty or clean as a whole tile.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the room named in the test.

## 319.1 Dirt spilling into a ruined temple

The same zone as [281.2](S-281-covered-floors.md#2812-a-ruined-temple): a mine beside a ruined temple.
Go to **room_3**, the temple shrine, and find the door where the mine's dirt passage comes in.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2005&generate=1)

- [ ] **[MUST]** Is the floor right at the door covered in dirt and rock?
- [ ] **[MUST]** As you walk away from the door, does the dirt get thinner, with more clean tiles
      showing, until the floor is clean?
- [ ] **[MUST]** Is the edge of the dirt ragged, not one straight line across the room?
- [ ] **[SHOULD]** Does it look like the dirt came in through that door, not like a rug laid on the floor?
- [ ] **[SHOULD]** Does each dirty tile still sit on the tile grid, lined up with the clean tiles
      next to it?

## Known, not this step

- The dirt is a picture on the floor. Loose rocks and rubble you can walk around (props) are not part
  of this step.
- Tile patterns that repeat are [step 317](S-317-floor-variety.md).

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `_ruin_covers` and `ruin_density`: a smoothstep from 1 at the door to 0
at `ruin_reach(tile) = max(2 * BAND_DEPTH, 2.5 tiles)`, drawn per tile from the zone seed. The tiles
across the door at the wall are always the heavy row, and the debris is never one rectangle. Commit
`552e80e3`.

Ruin doors, mine_delve,temple sequential and warren,temple intrusion, graph moderate 12, seeds
2001-2040 (9 doors): the share of floor tiles covered (mean cover share) by distance from the door.

| Distance (u) | Before | After |
|---|---|---|
| 0-8 | 0.99 (0.59) | 0.99 (0.59) |
| 8-16 | 1.00 (0.60) | 0.97 (0.54) |
| 16-24 | 1.00 (0.60) | 0.96 (0.51) |
| 24-32 | 0.76 (0.46) | 0.88 (0.39) |
| 32-40 | 0.26 (0.16) | 0.65 (0.22) |
| 40-48 | 0.04 (0.02) | 0.52 (0.17) |
| 48-56 | 0 | 0.46 (0.15) |
| 56-64 | 0 | 0.15 (0.05) |
| 64-72 | 0 | 0.03 (0.01) |

Debris that is one rectangle: 9 of 9 before, 0 of 9 after. Seed 2005: room_3's ruin door is corr_9's.

</details>
