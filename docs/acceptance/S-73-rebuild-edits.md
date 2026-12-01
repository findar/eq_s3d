# Step 73: Rebuild and edits

[Step 73](../pillars/P-6-iterative-feedback/slices/S-73-rebuild-edits/tasks.md) is part of [P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md).

## What changed

The **Feedback** box can now change how the rooms join up. `more loops` adds ways round, so
you can walk in a circle back to where you were. `fewer loops` takes some away, and
`make it linear` takes every loop out, so there is only one way between any two rooms. Before,
these said "not yet supported" ([P-6-9](../pillars/P-6-iterative-feedback/OPEN.md#p-6-9)).
Each one lays the same zone out again with the same seed, so **Undo** gives you the old zone.

A **reroll rooms** of an edited zone keeps its edits
([P-6-2](../pillars/P-6-iterative-feedback/OPEN.md#p-6-2)). Water in a flooded stairwell now
moves with the stairwell when an edit moves it
([P-2-23](../pillars/P-2-traversable/OPEN.md#p-2-23)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test then types an edit into the
**Feedback** box and presses **Apply**. To count loops, open the **Map** and follow the halls:
a loop is a way to leave a room and come back to it without walking the same hall twice.

## 73.1 More loops

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=6&generate=1)
- Edit to type: `more loops`

- [ ] **[MUST]** After **Apply**, do the notes say the topology went from branching to looped?
- [ ] **[MUST]** On the **Map**, are there more loops than on the first version?
- [ ] **[MUST]** In 3D, can you walk every new hall from one room to the other?
- [ ] **[MUST]** Type `more loops` again. Does it say the zone is already looped, and make no
      new version?
- [ ] **[MUST]** Press **Undo**. Is the zone just as it was before the edit?

## 73.2 Fewer loops

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=6&generate=1)
- Edits to type, one after the other: `more loops`, then `fewer loops`

- [ ] **[MUST]** After `fewer loops`, do the notes say the topology went from looped to
      branching?
- [ ] **[MUST]** Does the zone look just like the first version again (same rooms, same halls)?
- [ ] **[SHOULD]** Type `fewer loops` once more. Does it take the zone's last loops out (the
      notes say branching to linear)?

## 73.3 Make it linear

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=6&generate=1)
- Edit to type: `make it linear`

- [ ] **[MUST]** After **Apply**, do the notes say the topology went from branching to linear?
- [ ] **[MUST]** On the **Map**, is there no loop at all: one way only between any two rooms?
- [ ] **[MUST]** In 3D, can you still walk from the entrance to every room?
- [ ] **[MUST]** Type `fewer loops`. Does it say there are no loops to take away, and make no
      new version?
- [ ] **[MUST]** Press **Undo**. Are the old loops back?

## 73.4 Reroll rooms keeps the edits

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=6&generate=1)
- Edits to type, one after the other: `make room 3 a forge`, then `lock the way into room 5`,
  then press **⟳ reroll rooms**

- [ ] **[MUST]** On the **Map** of the new version, have the rooms moved?
- [ ] **[MUST]** Is room 3 still a forge?
- [ ] **[MUST]** Is the way into room 5 still locked, with its key in a room you can reach
      first?

## 73.5 A moved stairwell keeps its water

This zone has a flooded stairwell (`corr_4`) next to room 4. Making room 4 bigger moves the
stairwell.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=8&verticality=dramatic&seed=13&generate=1)
- Edit to type: `make room 4 bigger`

- [ ] **[MUST]** In 3D, does the water fill the stairwell where it now stands, with no water
      left hanging where it used to be?
- [ ] **[MUST]** Can you still swim up the stairwell and climb out at the top?

## Known, not this step

- A small zone may have no room for a new loop. Then `more loops` still makes a new version,
  the same zone as before, and its warnings say `topology_unchanged`.
- An outdoor dungeon and a wilderness answer that their rooms can't be joined another way yet.
- The links' seeds come from builds outside the page: if a build there fails the gate and
  draws new rooms, the zone you get may differ (73.5 most of all).

<details>
<summary>Reference</summary>

- `set_topology {shape: linear|branching|looped | delta: -1|1}` (`generators/edits.py`) sets
  the version's `request.json` `plan` (and `controls`) `topology` and plans the zone again at
  the same seeds, replaying its kept `edits` (`server/app.py` `_edited_request`,
  `_build_edit`). `more loops` is `looped`, `fewer loops` one step back
  (looped, branching, linear), `make it linear` / `no loops` is `linear` (`ai/edits.py`).
- The layout's loop control (`generators/layout.py` `shape_topology`, `trim_topology`,
  `LayoutGenerator._looped`): linear keeps a spanning tree; looped adds loops between rooms 2 to
  4 halls apart on one Level, with spares the conflict pass may drop, and lays the draw out
  again with more until it ends with more loops than as drawn. Branching (or unset) is the
  engine's graph, unchanged.
- Seed 6, 12 rooms: the tests check `more loops` raises the loop count, `fewer loops` on the
  looped version gives the first version's `.eqg` byte for byte, and `make it linear` /
  `fewer loops` leave rooms - 1 halls (`tests/test_edits_topology.py`).
- The rebuild's kept gate results are keyed by the spec's regions too (P-2-17); a resize that
  moves a water column's stairwell moves its `shaft_<corridor>` region
  (`layout.move_shaft_regions`, from `rebuild.build_spec` and `rebuild.replay`). Tests:
  `tests/test_partial_rebuild.py`, `tests/test_edits_rebuild.py`.

</details>
