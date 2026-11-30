# S-37 Entrance follow-ups — acceptance

The manual 3D pass for [step 37](../pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 37 — Entrance follow-ups

> Roadmap step 37, the dungeon layer's follow-ups to step 36. A scarp host whose plan took a
> **Mouth** is now laid out a little short of its move toward the way in, so its Tunnel climbs to
> the face's foot and the way in becomes a **cliff opening** (task 2): a giant's scarp at 12 rooms
> took a Mouth every time in step 36, and now takes a cliff opening. A Tunnel past the bar (380 u)
> tries the nearer layouts first, so an unpinned giant 30 generate that planned for 78 s now plans
> in about 9 s (task 1).

### How to run a case

Run each case the same way as step 36's: see
[How to run a case](S-36-area-followups.md#how-to-run-a-case). In short: click the link (or, until
[step 41](../pillars/P-1-web-app/slices/S-41-web-followups/tasks.md) task 7 lands, set the Controls
shown and click **Generate**). Hide the Controls with the **›** button beside **Controls**. The
view starts at the south edge facing north, so **east is on your right and west on your left**.
**Map** (top bar) shows the way in as a green arrow. Click to look,
**W A S D** to move, **E**/**Q** up and down, **Shift** to go slowly, **R** back to the start.

Every case below was rebuilt on master `c20e6aa` and passed the gate on its first build, with no
warnings.

### EF.1 — A giant's scarp host takes a cliff opening (cases a and b)

[**Open case a**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=1&generate=1):
Zone type **Outdoor dungeon**, Race **Giant**, Rooms **12**, Seed **1**. About 15 s.

Step 36 built a Mouth here. Now the way in, on your **right** (east), is a cliff opening
**272 u wide and 185 u tall** at the foot of a 209 u face. Its Tunnel runs about 315 u down into
the hill to room_0.

- [ ] **[MUST]** Does it read as a tall cave mouth in the cliff, with solid rock over it and no
      seam of sky?
- [ ] **[MUST]** Fly the whole Tunnel to room_0 and back: does it read as a passage down into the
      hill, with nothing needing a jump?
- [ ] **[MUST]** Does it read better than step 36's Mouth here did
      ([P-7-45](../pillars/P-7-engaging/OPEN.md#p-7-45))?

[**Open case b**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&seed=7&generate=1):
the same, Seed **7**. About 13 s.

The way in is on your **left** (west): a cliff opening **300 u wide, 185 u tall**, its Tunnel
about 250 u to room_0. Before, it was a low Mouth (240 × 64 u).

- [ ] **[MUST]** Do cases a and b read as the same kind of giant-sized cliff opening?

### EF.2 — A dragon's scarp host the same way (case c)

[**Open case c**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=12&seed=1&generate=1):
Zone type **Outdoor dungeon**, Race **Dragon**, Rooms **12**, Seed **1**. About 16 s.

The way in is on your **right** (east): a cliff opening **260 u wide, 177 u tall** (a Mouth in
step 36), its Tunnel about 295 u to room_0. In front of the face is a level forecourt about 300 u
deep, where step 36 cut away the flank.

- [ ] **[MUST]** Walk from the start toward the face: is the forecourt level, with no leftover
      lip or step at its edge?
- [ ] **[MUST]** Does the face rise straight from the forecourt around the opening? Fly along it
      north and south: does the cut end cleanly where the face does?

### EF.3 — The two giant 30 cases (d and e)

[**Open case d**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1):
Zone type **Outdoor dungeon**, Race **Giant**, Rooms **30**, Seed **3**. About 45 s.

Step 37 still built a Mouth here; [step 40](../pillars/P-7-engaging/slices/S-40-levels/tasks.md)
task 2 moved the layout across to meet the face, so it is now a cliff opening on your **left**
(west), **249 u wide, 185 u tall**.

- [ ] **[MUST]** Does it read like case a's opening, in the face and not on the gentle flank
      beside it?

[**Open case e**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=139951793&generate=1):
the same, Seed **139951793**. This was the plan that took 78 s before step 37.

- [ ] **[MUST]** Does the whole build come back in under a minute (about 45 s here)?
- [ ] **[MUST]** The way in is on your **left** (west): a cliff opening **243 u wide, 183 u
      tall**, its Tunnel about 135 u to **room_4** (not room_0). Fly in: is room_4 a real room of
      the fortress, with the rest reachable from it?

### EF.4 — The map's arrow

- [ ] **[MUST]** For each case, click **Map** (the **Way in** layer is on): the arrow points
      through the entrance on the same side as the 3D view (E, W, E, W, W), and hovering it reads
      "Cliff opening, *N* u wide, *N* u tall" with the sizes above.

### Known, not this step

- **Nothing here has been looked at in the 3D viewer or the map yet.**

<details>
<summary>Measures (for reference)</summary>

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
