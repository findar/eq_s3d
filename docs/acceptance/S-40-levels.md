# S-40 Three Levels and the cross move — acceptance

The manual 3D pass for [step 40](../pillars/P-7-engaging/slices/S-40-levels/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 40 — Three Levels and the cross move

> Roadmap step 40, two dungeon-layer items. At **Dramatic** an outdoor dungeon now goes **three
> Levels** down into its hill (task 1). The hill always had the depth for three, but the rules
> almost never grew a graph that used it under 12 rooms. Now a part of the graph that hangs off one
> corridor goes down a Level whole, so that corridor becomes a stair. A **scarp host whose Tunnel's
> line missed the face** is now laid out moved **across** the approach, so the way in opens in the
> face as a **cliff opening** (task 2). Giant 30 seed 3 kept a Mouth in step 37; now it takes a
> cliff opening. Moderate and Flat plans are unchanged.
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer.

### How to run a case

Run each case the same way as [step 36's](S-36-area-followups.md#how-to-run-a-case): click the
link, which fills the Controls and generates (from another device, change `localhost` to
`192.168.0.16`). The view starts at the south edge facing north, so **east is on your right and
west on your left**. **Map** (top bar) shows the way in as a green arrow and the rooms by name.
Click to look, **W A S D** to move, **E**/**Q** up and down, **Shift** to go slowly, **R** back to
the start. A **Level** is a storey of the dungeon (Level 0 the entrance's, then −1 and −2 below);
a **stair** is a corridor between two Levels. Every case was rebuilt on master `2ab1a06` and
passed the gate on its first build.

### LV.1 — Dramatic goes three Levels down (cases a, b and c)

[**Open case a**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&verticality=dramatic&seed=1&generate=1):
Zone type **Outdoor dungeon**, Rooms **5**, Verticality **dramatic**, Seed **1**. A few seconds.

A small human dungeon, way in on your **right** (east), a cliff opening 74 × 85 u. Before this
step it had two Levels; now it has **three**: 3 rooms on Level 0, one on −1, one on −2, joined by
2 stairs, each about 102 u of climb.

- [ ] **[MUST]** Go in through the opening and down each stair to the bottom room and back up:
      nothing needs a jump.
- [ ] **[MUST]** Does the bottom room feel like the bottom of the place, not a room tucked just
      under the rest?

[**Open case b**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&verticality=dramatic&seed=2&generate=1):
Race **Giant**, Rooms **12**, Verticality **dramatic**, Seed **2**. About 30 s.

A giant's hill with no cliff: the way in is a **Mouth** on your **left** (west) flank,
134 × 89 u. Rooms are 7 / 4 / **1** over three Levels, with 3 stairs; a giant's Level is 262 u.

- [ ] **[MUST]** Walk from room_0 down to the room on Level −2 and back: do the long giant
      stairs read as stairs, not ramps into a pit?
- [ ] **[MUST]** Where rooms stack over each other, is there rock between them?

[**Open case c**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=30&verticality=dramatic&seed=7&generate=1):
Race **Dragon**, Rooms **30**, Verticality **dramatic**, Seed **7**. About a minute.

A dragon's 30 rooms on 16 / 11 / **3**, with 8 stairs. The way in, on your **left** (west), is
now a **cliff opening 287 × 177 u** (it was a low Mouth, 287 × 76 u).

- [ ] **[MUST]** Go in and find the three rooms on Level −2 (the Map names them): does the third
      Level read as a real lower storey, or as a few rooms dropped below the rest
      ([P-7-19](../pillars/P-7-engaging/OPEN.md#p-7-19))?
- [ ] **[MUST]** Does the cliff opening read like step 36's (tall, solid rock over it, no sky
      seam)?

### LV.2 — The layout moves across to meet the face (case d)

[**Open case d**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1):
Race **Giant**, Rooms **30**, Seed **3** (Verticality moderate). About 45 s. This is also
[step 37's case d](S-37-entrance-followups.md#ef3--the-two-giant-30-cases-d-and-e).

Step 37 built a low Mouth here (249 × 67 u) out on the gentle flank south of the cliff. The layout
now moves across to meet the face, so the way in, on your **left** (west), is a **cliff opening
249 u wide and 185 u tall**, its Tunnel about 270 u down to room_0.

- [ ] **[MUST]** Does the opening sit in the face, with solid rock over it, and the Tunnel read as
      a passage down into the hill with nothing needing a jump?
- [ ] **[MUST]** Does it read better than step 37's Mouth
      ([P-7-46](../pillars/P-7-engaging/OPEN.md#p-7-46))?

### LV.3 — A cliff opening kept with three Levels (case e)

[**Open case e**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&verticality=dramatic&seed=15&generate=1):
Rooms **8**, Verticality **dramatic**, Seed **15**. A few seconds.

Human 8 on three Levels (4 / 3 / 1). The way in, on your **left** (west), is still a small cliff
opening (57 × 34 u), as before this step.

- [ ] **[SHOULD]** Go in and down the three stairs: nothing needs a jump.

### LV.4 — Known, not this step

[**Open case f**](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&verticality=dramatic&seed=1&generate=1) if you like:
Rooms **12**, Verticality **dramatic**, Seed **1**. Its way in is now a **Mouth** (74 × 59 u, on
your right) where it was a cliff opening: on this small hill the three-Level layout can't move
close enough to the face ([P-7-47](../pillars/P-7-engaging/OPEN.md#p-7-47)).

- **Nothing here has been looked at in the 3D viewer or the map yet.**

<details>
<summary>Measures (for reference)</summary>

Every build ran through `/api/generate`, one at a time and alone (under `scripts/heavy.py`): rule
planner, no API key, `EQ_PATH` = `F:\everquest_rof2`, branch `agent/s40` at `0716d58`, port 8045.
Each case is a Controls request with only the fields shown. Every other control is at its default:
fortress at 12 and 30 rooms, no theme at 5 and 8, graph layout, Decor none, and Verticality
moderate where none is named. The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "verticality": "dramatic"}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12, "verticality": "dramatic"}, "seed": 2}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 30, "verticality": "dramatic"}, "seed": 7}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 8, "verticality": "dramatic"}, "seed": 15}` |
| f | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 12, "verticality": "dramatic"}, "seed": 1}` |

Each passed the gate and the Format_Checker on its first build, with no warnings. Seeds are not
swapped. Case d is step 37's case d.

Measures are from each build's `.spec.json` and its area. A **Level** is a storey of the dungeon
(Level 0 is the entrance's, then −1 and −2 below it); a **stair** is a corridor between two
Levels. A Tunnel's **run** is from the entrance room's wall to the portal along the Tunnel. "Base"
is `9dcacb1`, the slice's base, measured from the same request's plan.

| Case | Race, rooms | Build | Time | Vertices | Hill | Spawn |
|---|---|---|---|---|---|---|
| a | human, 5 | `gen_1796007491_830336` | 2.4 s | 8,574 | radius 250 u, scarp **E** | (460, 160, 0) |
| b | giant, 12 | `gen_1796007493_3b8c97` | 11.6 s | 75,798 | radius 2019 u, no scarp, W approach | (−2140, 260, 20.8) |
| c | dragon, 30 | `gen_1796007505_28a651` | 32.6 s | 175,050 | radius 3124 u, scarp **W**, face 201 u | (−3340, 340, 0) |
| d | giant, 30 | `gen_1796007537_14d5b9` | 30.9 s | 166,298 | radius 3279 u, scarp **W**, face 209 u | (−3490, 350, 0) |
| e | human, 8 | `gen_1796007568_377a88` | 3.0 s | 12,904 | radius 333 u, scarp **W** | (−490, 170, 0) |
| f | human, 12 | `gen_1796007571_3e722c` | 4.6 s | 15,142 | radius 442 u, scarp **E** | (800, 180, 0) |

| Case | Rooms by Level (0 / −1 / −2) | Stairs | Floors | Base `9dcacb1` |
|---|---|---|---|---|
| a | 3 / 1 / **1** | 2 | −171 to 47 u (Level 102 u) | 3 / 2, two Levels |
| b | 7 / 4 / **1** | 3 | −647 to −123 u (Level 262 u) | 8 / 4, two Levels |
| c | 16 / 11 / **3** | 8 | −650 to −118 u (Level 252 u) | 16 / 14, two Levels |
| d | 27 / 3 (moderate) | 3 | −407 to −117 u | 12 / 18 |
| e | 4 / 3 / **1** | 3 | −181 to 34 u (Level 102 u) | 6 / 2, two Levels |
| f | 1 / 7 / **4** | 2 | −154 to 50 u (Level 102 u) | 8 / 4, two Levels |

| Case | Way in | Opening, width × height (h/w) | Tunnel, run | Portal (x, y) | Entrance room floor, Apron floor | Base `9dcacb1` |
|---|---|---|---|---|---|---|
| a | cliff opening E | 74 × 85 u (1.14) | 18 × 15 u, 117 u | (340, −20) | room_0 47 u, 1.5 u | cliff opening 74 × 85 u, 124 u |
| b | Mouth W | 134 × 89 u (0.66) | 40 × 55 u, 195 u | (−1860, 0) | room_0 −137 u, −39 u | Mouth 134 × 123 u, 70 u |
| c | **cliff opening** W | **287 × 177 u (0.62)** | 40 × 52.5 u, **278 u** | (−3260, −400) | room_0 −132 u, 0 u | **Mouth** 287 × 76 u, 159 u to room_4 |
| d | **cliff opening** W | **249 × 185 u (0.74)** | 40 × 55 u, **270 u** | (−3410, 490) | room_0 −131 u, 0 u | **Mouth** 249 × 67 u (0.27), 121 u at (−2610, −1070) |
| e | cliff opening W | 57 × 34 u (0.59) | 18 × 15 u, 91 u | (−410, 70) | room_0 34 u, 0 u | cliff opening 57 × 34 u, 97 u |
| f | **Mouth** E | 74 × 59 u (0.80) | 18 × 15 u, 67 u | (200, 160) | room_0 50 u, 16.4 u | **cliff opening** 74 × 86 u, 308 u |

Planning time for case d (`plan_to_spec`): 14.4 s on the base, 16.1 s now.

Rebuilt on master `2ab1a06` through the server: a 6.5 s, b 27.2 s, c 62.7 s, e 8.2 s, f 9.6 s (the machine was
running other suites), the same Levels and ways in; d as step 37's rebuild.

</details>
