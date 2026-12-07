# Step 316: Covered halls

[Step 316](../pillars/P-5-look-and-feel/slices/S-316-covered-halls/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-316-Req-1](../pillars/P-5-look-and-feel/slices/S-316-covered-halls/requirements.md#s-316-req-1). It
comes from your look at [281.3](S-281-covered-floors.md#2813-an-abandoned-temple): "we should also
consider keeping that same style flooring in the corridors and stairs". Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-316-covered-halls/cards/03-look.md)).

## What changed

In an abandoned temple, dirt has crept over the whole floor of each room. Before, the halls and
stairs between those rooms were clean tiles, so you stepped from a dirty room onto a clean hall.
Now the temple's halls and stairs have the same dirt as its rooms. The rough rock tunnel that leads
to the mine keeps its rock.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 316.1 The abandoned temple's halls and stairs

The zone of [281.3](S-281-covered-floors.md#2813-an-abandoned-temple). Walk the temple's halls: from
**room_7** to room_5 and to room_9, from **room_9** to room_11, and from **room_10** to room_8. Then
walk the two stairs: **room_5 to room_8** and **room_8 to room_9**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Do the temple's halls have the same dirt-over-tiles floor as its rooms?
- [ ] **[MUST]** Do the two stairs have it too, on every step?
- [ ] **[MUST]** When you walk from a room into a hall, is there no line where dirty tiles turn into
      clean ones?
- [ ] **[SHOULD]** Does the rock tunnel from **room_2** (the mine) to room_5 keep its rock floor,
      with the change at room_5's door?
- [ ] **[SHOULD]** Does the dirt in the halls sit on the tile grid, lined up with the tiles under it?

## Known, not this step

- Repeating tile patterns are [step 317](S-317-floor-variety.md).
- Only a room whose whole floor is covered (an abandoned District) passes its floor to its halls. A
  dirt strip at one door ([step 281](S-281-covered-floors.md)) stays in its room.

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `hall_covers` (registered by `register_covers`) and
`generators/geometry.py` `MeshBuilder._cover_hall`, which relabels the corridor's up-facing faces of
the covered room's floor material. Commit `8192b264`.

mine_delve,temple sequential, graph moderate 12, seeds 2001-2040 (2 seeds with a whole-covered
abandoned District): laid corridors with the cover, 0 of 8 before and 8 of 8 after; stairs, 0 of 2
before and 2 of 2 after. One corridor and one stair at those Districts are rock and keep it.

Seed 2031, laid floor faces covered (before, after):

| Corridor | Rooms | Before | After |
|---|---|---|---|
| corr_6 | room_7, room_5 | 0/3 | 3/3 |
| corr_7 | room_7, room_9 | 0/7 | 7/7 |
| corr_9 | room_10, room_8 | 0/8 | 8/8 |
| corr_11 | room_9, room_11 | 0/11 | 11/11 |
| corr_8 (stair) | room_5, room_8 | 0/157 | 157/157 |
| corr_10 (stair) | room_8, room_9 | 0/135 | 135/135 |
| corr_5 (rock) | room_2, room_5 | none laid | none laid |

</details>
