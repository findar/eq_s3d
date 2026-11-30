# Step 37: Entrance follow-ups

[Step 37](../pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md). Passed
by the user on 2026-11-29 ("37 passes too").

## What changed

When a hill has a cliff, the dungeon's way in should be a cave mouth in that cliff (a **cliff
opening**). In [step 36](S-36-area-followups.md), giant dungeons of 12 rooms always got a hole in
the slope instead (a **Mouth**), because their tunnel couldn't climb up to the foot of the cliff.
Now the dungeon is laid out a little further back, so the tunnel can climb, and the way in is a
cave mouth in the cliff. Big giant dungeons also plan much faster: one that took 78 seconds to
plan now takes about 9.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 37.1 A giant's dungeon gets a cave mouth in the cliff

A giant dungeon of 12 rooms. In step 36 the way in was a Mouth. Now it is a cave mouth in the
cliff on your **right** (east), 272 wide and 185 tall. A long tunnel leads down into the hill to
the first room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Does it look like a tall cave mouth in the cliff, with solid rock over it and no
      gap of sky?
- [ ] **[MUST]** Walk the whole tunnel to the first room (room_0) and back. Does it feel like a
      passage down into the hill, with nothing you have to jump?
- [ ] **[MUST]** Does it look better than step 36's Mouth here did? That was open item
      [P-7-45](../pillars/P-7-engaging/OPEN.md#p-7-45).

## 37.2 A second giant's dungeon, on the west side

Another giant dungeon of 12 rooms. The way in is on your **left** (west): a cave mouth 300 wide
and 185 tall. Before, it was a low slot.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=7&generate=1)

- [ ] **[MUST]** Do tests 37.1 and 37.2 look like the same kind of giant-sized cave mouth?

## 37.3 A dragon's dungeon the same way

A dragon dungeon of 12 rooms. The way in, on your **right** (east), is now a cave mouth in the
cliff (it was a Mouth in step 36). In front of the cliff is flat, open ground.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Walk from the start toward the cliff. Is the ground in front of it flat, with no
      leftover lip or step at its edge?
- [ ] **[MUST]** Does the cliff rise straight up from that ground around the opening? Fly along it
      north and south: does the flat ground end cleanly where the cliff does?

## 37.4 A big giant dungeon moved to meet the cliff

A giant dungeon of 30 rooms. In step 37 this one still got a low Mouth on the slope beside the
cliff. [Step 40](S-40-levels.md) fixed it: the dungeon moves sideways to sit behind the cliff, and
the way in, on your **left** (west), is a tall cave mouth. This build takes about 45 seconds.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1)

- [ ] **[MUST]** Does it look like test 37.1's cave mouth, set into the cliff and not on the
      gentle slope beside it?

## 37.5 The slow giant dungeon now builds fast

A giant dungeon of 30 rooms that used to take 78 seconds just to plan. Now the whole build takes
under a minute. Its way in, on your **left** (west), is a cave mouth that leads to a room in the
middle of the dungeon (room_4), not the first room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=139951793&generate=1)

- [ ] **[MUST]** Does the whole build finish in under a minute?
- [ ] **[MUST]** Walk in. Is room_4 a real room of the dungeon, with the other rooms reachable
      from it?

## 37.6 The map shows the way in

- No separate link: use the links from tests 37.1 to 37.5, then click **Map**.

- [ ] **[MUST]** Does the green arrow point through the way in, on the same side as in the 3D
      view (east, west, east, west, west)?
- [ ] **[MUST]** When you point at the arrow, does it say "Cliff opening" with its size?

## Known, not this step

- **Nothing here had been looked at in the 3D viewer before the user's pass.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Tests 37.1 to 37.5 are cases a to e below.

From each build's `.spec.json`, area and map. Each case is one Controls request with only the
fields shown, every other control at its default (fortress, graph, moderate, Decor none). "Before"
is `50f223c`, the parent of the slice's opening commit.

| Case | Request body | Opening, w × h (h/w) | Tunnel, run | Entrance room | Before |
|---|---|---|---|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 1}` | 272 × 185 u (0.68), E | 40 × 55 u, 315 u | room_0, −157 u | Mouth 272 × 217 u, 195 u |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 7}` | 300 × 185 u (0.62), W | 40 × 55 u, 251 u | room_0, −121 u | Mouth 240 × 64 u (0.27), 123 u |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 1}` | 260 × 177 u (0.68), E | 40 × 52.5 u, 295 u | room_0, −148 u | Mouth 260 × 207 u, 172 u |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` | 249 × 185 u, W (step 40) | — | — | Mouth 249 × 67 u (0.27), 121 u |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 139951793}` | 243 × 183 u (0.75), W | 40 × 55 u, 135 u | room_4, −68 u | Mouth 243 × 129 u (0.53), 107 u |

Planning time (`plan_to_spec`, alone): case e 77.8 s before, 9.3 s after step 37. Rebuilt on
`c20e6aa` through the server: a 14.7 s, b 13.4 s, c 15.7 s, d 45.8 s, e 46.6 s (whole builds).

</details>
