# Step 218: Pit ramps

[Step 218](../pillars/P-2-traversable/slices/S-218-pit-ramps/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your look at the goblin stair towers in seed 2033:
"would goblins ever have such cleanly made stair towers? shouldn't they have some other things like spiral ramps that
are semi-smooth?", for [S-218-Req-1](../pillars/P-2-traversable/slices/S-218-pit-ramps/requirements.md#s-218-req-1)
and [S-218-Req-2](../pillars/P-2-traversable/slices/S-218-pit-ramps/requirements.md#s-218-req-2).
Waiting on your look ([task 5](../pillars/P-2-traversable/slices/S-218-pit-ramps/cards/05-look.md)).

## What changed

Races that dig their homes (goblins, kobolds, gnolls, trolls and ogres) no longer climb by a neat stair tower. They
climb by a pit: a deep hole dug in the rock with a rough ramp cut round its wall, going round and round from the
bottom to the top. The ramp is not a perfect circle: the wall bulges in and out, the ramp gets wider and narrower, and
it gets a little steeper and flatter as you go. A heap of rubble runs along the ramp's open edge so you don't walk off
into the pit. Races that build (giants, sarnaks and the rest) keep their stairs.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 218.1 The goblins' pits in seed 2033

The zone you looked at: a giant fortress with a goblin warren dug into it. Each goblin climb is now a pit, about as
wide as the old stair tower: room_2 down to room_5, room_2 down to room_7, room_11 down to room_10, and the goblins'
hole from the giants' room_1 down to room_10. The giants' own climb, room_3 down to room_1, stays a stair tower, to
compare.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&room_count=12&verticality=dramatic&seed=2033&generate=1)

- [ ] **[MUST]** Use **Map** to find room_2 and room_5. Walk down the pit from room_2 to room_5 and back up. Can you
      do it without jumping or falling?
- [ ] **[MUST]** Does the climb look like a pit with a ramp round its wall, not a stair tower with steps?
- [ ] **[MUST]** Does it look dug out: is the wall uneven, and does the ramp change width as it goes round?
- [ ] **[MUST]** Is there room over your head all the way, under the part of the ramp that passes above you?
- [ ] **[MUST]** Walk along the open edge of the ramp. Does the rubble heap keep you from stepping off into the pit?
- [ ] **[MUST]** Do the ramp's two ends meet the corridors flat, with no step or gap?
- [ ] **[SHOULD]** Walk the goblins' hole from room_1 down to room_10. Does it look like the goblins dug it, next to
      the giants' built stair from room_3 to room_1?
- [ ] **[SHOULD]** Do the four pits look different from each other, not copies?

## 218.2 A goblin dungeon on its own

A goblin dungeon of 12 rooms with no other race. Every long climb in it is a pit: room_5 up to room_2, room_5 down to
room_9 and to room_10, room_4 up to room_7, and room_3 down to room_8. These climb about half as far as seed 2033's,
so each pit goes round three or four times.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_race=goblin&room_count=12&verticality=dramatic&seed=3&generate=1)

- [ ] **[MUST]** Use **Map** to find room_5. Walk each pit from room_5 to room_2, room_9 and room_10 and back. Can you
      do it without jumping or falling?
- [ ] **[MUST]** Is the ramp a gentle walk, not so steep it feels like a slide?
- [ ] **[MUST]** Look down into a pit from the top. Can you see the ramp going round below you, and the bottom?
- [ ] **[SHOULD]** Does this feel like a goblin's home dug in the rock, more than a stair tower would?

## Known, not this step

- A climb short enough for one straight flight is still a stair, even for goblins; a dug straight ramp is a
  [follow-up](../pillars/P-2-traversable/slices/S-218-pit-ramps/archive.md#follow-ups).
- Where a pit doesn't fit beside its corridor, the climb is still the stair tower it was
  ([follow-up](../pillars/P-2-traversable/slices/S-218-pit-ramps/archive.md#follow-ups)).
- A stair you add by an edit on the page is still a built stair
  ([follow-up](../pillars/P-2-traversable/slices/S-218-pit-ramps/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`digs`, `_pit_shape`, `_layout_pit`, `pit_clears`, `pit_drop`,
`MeshBuilder._add_pit_ramp`, `StairLayout.pit`), `generators/layout.py` (`_dug`, the `pit` flag in `_facing_cor`
and `_u_cor`, the route preference in `_shape`), `generators/zone_spec.py` (`CorridorSpec.pit`). The Sidecar names
the connector `pit`; the maps label it `Pit_ramp` and "pit ramp". The design is in
[design.md](../pillars/P-2-traversable/slices/S-218-pit-ramps/design.md).

Seed 2033 (giant fortress, goblin warren, 12 rooms, dramatic): corr_0 room_2 (12) to room_5 (-248), 9 laps;
corr_3 room_2 (12) to room_7 (-254), 8 laps; corr_8 room_10 (-248) to room_11 (12), 11 laps; corr_13 room_1 (-10)
to room_10 (-248), 9 laps; corr_6 room_3 (252) to room_1 (-10), the giants' spiral stair tower.

Seed 3 (goblin dungeon, 12 rooms, dramatic): corr_3 room_5 (-102) to room_2 (0), corr_4 room_5 to room_9 (-204),
corr_5 room_5 to room_10 (-208), corr_6 room_4 (-8) to room_7 (102), corr_9 room_3 (0) to room_8 (-102); 3-4 laps
each.

A goblin's pit is a 45-49 u square (a stock spiral stairwell is 46 u at p50), its ledge 1.8-2.3 goblin heights wide,
its walk line at a grade of 0.24-0.34; each lap climbs at least 16 u; the rubble lip is 4.25 u tall, up to 30 %
higher, wherever the drop past the edge is over 2 u.

</details>
