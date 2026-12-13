# Step 430: Corridor junctions

[Step 430](../pillars/P-5-look-and-feel/slices/S-430-junctions/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-430-Req-1](../pillars/P-5-look-and-feel/slices/S-430-junctions/requirements.md#s-430-req-1) and
[S-430-Req-2](../pillars/P-5-look-and-feel/slices/S-430-junctions/requirements.md#s-430-req-2)
([P-5-349](../pillars/P-5-look-and-feel/OPEN.md#p-5-349)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-430-junctions/cards/03-look.md)).

## What changed

Before this step, when a passage would have run straight through another passage, it was left
out. Now, when the two floors meet within a step where they cross, both passages are built and
they cross like two tunnels dug through each other: one floor and one roof over the crossing,
with no wall standing in it. A passage that slopes there levels off to the crossing's floor
just before it, so every way in meets the crossing flush.

The tests prove the crossing is walked from every side and has no wall inside it. This look is
only for how it reads.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 430.1 A gnoll warren's passages cross (seed 121)

Go to **room_4**. The passage east from room_4 to **room_8** crosses the passage between
**room_0** and **room_1**. Walk to the crossing and look down each of the four ways out.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=gnoll&layout=graph&verticality=moderate&room_count=12&seed=121&generate=1&focus=room_4)

- [ ] **[MUST]** Does the crossing look like two passages cut through each other, not two tubes jammed together?
- [ ] **[MUST]** Is the floor at the crossing one smooth floor, with no lip, crack or doubled floor where the passages meet?
- [ ] **[SHOULD]** Does the passage from room_4 level off into the crossing in a way that looks dug, not like a hump?
- [ ] **[SHOULD]** Do the rough gnoll walls end cleanly at the crossing's four corners, with no thin leftover wall pieces?

## 430.2 An ogre warren's wide passages cross (seed 121)

Go to **room_4**. The same two passages cross here, but ogres dig wider and taller, so the
crossing is a big square room-like joint.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=121&generate=1&focus=room_4)

- [ ] **[MUST]** Does the crossing look like a joint of two passages, and not like a missing room?
- [ ] **[MUST]** Is the roof over the crossing one roof, with no gap or step where the passages' roofs meet it?
- [ ] **[SHOULD]** Would you believe this crossing was cut by hand in a stock zone?

## Known, not this step

- Only two crossings over seeds 1-160 meet within a step. Most crossings left out are two
  passages that would run along each other for a stretch, or meet at a bend, or cross where
  their floors are more than a step apart. Those stay left out
  ([P-5-349](../pillars/P-5-look-and-feel/OPEN.md#p-5-349)).
- A T, where one passage ends in the side of another, isn't built yet.

<details>
<summary>Reference</summary>

- The rule: `routing.junction` in [`generators/routing.py`](../../generators/routing.py): two
  links with no room in common, plain passages, whose footprints meet only where one leg of each
  crosses the other square through, each running on at least `JUNCTION_ARM` (4 u) past the
  square, their floors within `JUNCTION_STEP` (2 u) at its middle. The square's floor is the
  level passage's height (else halfway), and each arm is regraded to it within
  `JUNCTION_GRADE` (0.5).
- The joint: `MeshBuilder.add_junction` and the leg split in `MeshBuilder._add_leg`
  ([`generators/geometry.py`](../../generators/geometry.py)). The layout's clash test
  (`LayoutGenerator._clash_3d`) and the gate's `corridor_conflicts`
  ([`analyzer/traverse.py`](../../analyzer/traverse.py)) let a junction's pair meet.
- Look zones (moderate, 12 rooms): gnoll 121 and ogre 121, `corr_1` (room_4-room_8) crossing
  `corr_3` (room_1-room_0); gnoll's square 18 u at z -1.13, ogre's 27 u at z -1.47. Both were
  dropped on master; link fidelity 1.0 now.
- Tests: [`tests/test_junctions.py`](../../tests/test_junctions.py).

</details>
