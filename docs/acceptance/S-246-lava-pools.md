# Step 246: Lava pools

[Step 246](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). It builds the lava pool that its
[design](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/design.md) lays out, for
[S-246-Req-1](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/requirements.md#s-246-req-1)
(open item [P-5-5](../pillars/P-5-look-and-feel/OPEN.md#p-5-5)).
Waiting on your look ([task 4](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/cards/04-look.md)).

## What changed

Before this step, a forge room's lava was an invisible box over most of the room, standing on the floor. You
walked in it and nothing showed it was there.

Now a forge room has a real lava pool sunk into its floor, like the ones in Solusek's Eye and Nagafen's Lair. Some
are round pools and some are long channels. The lava lies well below the floor, with rock sides down to it. A rock
vent stands in the lava with glowing lava in its top and a crack of lava running down its side: that is where the
lava comes from. The lava zone is only the lava itself, so you only get burned if you fall in. There is always floor
to walk round the pool, from every door to every other door.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 246.1 Three forge rooms: pools and a channel

A lava forge of 10 rooms. Three rooms are forges: room_1 and room_4 have round pools, and room_3 (a long room) has a
long lava channel.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_theme=lava_forge&room_count=10&verticality=moderate&seed=4&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1, room_3 and room_4. Does each one have lava in it?
- [ ] **[MUST]** Is the lava below the floor, down a rock edge, not lying on top of the floor?
- [ ] **[MUST]** Is room_1's and room_4's lava a pool, and room_3's a long channel?
- [ ] **[MUST]** Does each pool have a rock vent standing in it, with lava in its top and a crack of lava down its
      side?
- [ ] **[MUST]** Can you walk round each pool, from every door of the room to every other door, without stepping in
      the lava?
- [ ] **[MUST]** Walk over the floor next to the lava. Do you stay dry (no lava damage) until you step off the
      edge?
- [ ] **[MUST]** Step off the edge into the lava. Do you sink into it, not stand on top of it?
- [ ] **[SHOULD]** Does the edge of each pool look natural and uneven, not a neat box?
- [ ] **[SHOULD]** Does the vent show above the floor from across the room?

## 246.2 A big pool in a big hall

A lava forge of 10 rooms. room_1 is a big hall with one big pool in it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_theme=lava_forge&room_count=10&verticality=moderate&seed=16&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1. Is there one big lava pool sunk in its floor, with floor all round it?
- [ ] **[MUST]** Can you walk round the pool from every door to every other door?
- [ ] **[MUST]** Is the floor round the pool whole, with no holes or gaps where it meets the pool's rock edge?
- [ ] **[SHOULD]** Does the pool look like it belongs in the room, as in Solusek's Eye or Nagafen's Lair?

## Known, not this step

- The lava does not glow in the web view; it is an orange colour with waves
  ([design, "Not done here"](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/design.md#not-done-here-follow-ups)).
- No lava falls from the room's walls and no forge sluices yet: the vent is the only source
  ([design, "Not done here"](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/design.md#not-done-here-follow-ups)).
- Resizing a room leaves its lava where it was, as it does water
  ([design, "Not done here"](../pillars/P-5-look-and-feel/slices/S-246-lava-pools/design.md#not-done-here-follow-ups)).

<details>
<summary>Reference</summary>

Builds: `ZonePlan(zone_type="dungeon", dungeon_theme="lava_forge", room_count=10, layout="graph")`, each seed passing
the gate on its first build (`tests/test_lava_pools.py`, seeds 1 to 20, 48 forge rooms, every one with a pool).

| Seed | Room | Shape | Across (u) | Lava under the floor (u) | Lava depth (u) |
|---|---|---|---|---|---|
| 4 | room_1 | pool | 24 x 24 | 14.9 | 15 |
| 4 | room_3 | channel | 29 x 128 | 12.8 | 15 |
| 4 | room_4 | pool | 34 x 27 | 17.5 | 15 |
| 16 | room_1 | pool | 91 x 70 | 9.8 | 15 |

Stock, for comparison (the Classic dungeons soldunga, soldungb and soltemple, from `scripts/lava_survey.py`):
the lava lies 10 to 24 u under the floor (p50), its region reaches about 15 u under the surface, pools and channels
are about half and half, 12 to 76 u across.

The vent rises 0.5 H over the floor, no more than 2.5 u. The lava regions are `lava_<n>` (and `lava_<n>_<k>`) strips
from the bed to the surface, `liquid_lava`, passable.

</details>
