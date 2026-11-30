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

### LV.1 — Dramatic goes three Levels down (cases a, b and c)

- [ ] **[MUST] A small dungeon reaches the third Level** — Case a: human, 5 rooms, Dramatic. On the
      base it was two Levels (3 rooms on the entrance's, 2 below). Now it is **three**: 3 rooms on
      Level 0, one on −1 and one on −2, joined by **2 stairs**, floors from 47 u down to −171 u.
      Walk from the Spawn (460, 160) through the cliff opening at (340, −20) into room_0, then
      down each stair to the bottom room and back up. Each stair should be one Level (about 102 u)
      with no step that needs a jump, and the bottom room should feel like the bottom of the place.
      Not looked at in the 3D viewer for this section.
- [ ] **[MUST] A giant's 12 rooms on three Levels** — Case b: giant 12, Dramatic, no scarp (a
      Mouth on the W flank at (−1860, 0)). On the base it was two Levels (8 / 4). Now it is 7 / 4 /
      **1**, three stairs, floors −123 to −647 u (a giant's Level is 262 u). Walk down from room_0
      to the room on Level −2 and back: the long giant stairs should read as stairs, not ramps
      into a pit, and the rooms stacked over each other should have rock between them. Not looked
      at in the 3D viewer for this section.
- [ ] **[MUST] A dragon's 30 rooms on three Levels** — Case c: dragon 30, Dramatic, scarp W. On
      the base it was two Levels (16 / 14) and a low Mouth (287 × 76 u). Now it is 16 / 11 / **3**
      with 8 stairs, and the way in is a **cliff opening 287 × 177 u** at (−3260, −400), its Tunnel
      running 278 u to room_0 (−132 u). Walk from the Spawn (−3340, 340) to the opening and in, then
      find the three rooms on Level −2. Say whether the third Level reads as a real lower storey or
      as a few rooms dropped below the rest ([P-7-19](../pillars/P-7-engaging/OPEN.md#p-7-19)). Not
      looked at in the 3D viewer for this section.

### LV.2 — The layout moves across to meet the face (case d)

- [ ] **[MUST] Step 37's Mouth is now a cliff opening** — Case d: the same giant 30 as step 37's
      case d, scarp W, face 209 u. The face stands across only part of the approach (y −850 to
      1310), and step 37's Tunnel ran at y −1070, past its south end over the gentle flank, so the
      way in was a low Mouth (249 × 67 u) at (−2610, −1070). Now the layout is moved across, and
      the way in is a **cliff opening 249 u wide and 185 u tall** (0.74) at (−3410, 490), its
      floor at the foot (0 u), its Tunnel (40 × 55 u) running **270 u**, under the 380 u bar, to
      room_0 (−131 u). Walk from the Spawn (−3490, 350), about 160 u from the portal, to the face and
      in. The opening should sit in the face with the Rock_Cover over it, and the Tunnel should
      read as a passage down into the hill with nothing needing a jump. Say whether it reads
      better than step 37's Mouth ([P-7-46](../pillars/P-7-engaging/OPEN.md#p-7-46)). Not looked
      at in the 3D viewer for this section.

### LV.3 — A cliff opening kept with three Levels (case e)

- [ ] **[SHOULD] Three Levels and still a cliff opening** — Case e: human 8, Dramatic, scarp W. With
      three Levels (4 / 3 / 1) and task 1 alone it took a Mouth (57 × 33 u, Tunnel 59 u); the move
      across now finds the face,
      and the way in is a cliff opening 57 × 34 u at (−410, 70), Tunnel 91 u, as on the base (97 u).
      Walk in from the Spawn (−490, 170) and down the three stairs. Not looked at in the 3D viewer
      for this section.

### LV.4 — Known, not this step

- **Human 12 seed 1 at Dramatic takes a Mouth** (case f): a Mouth 74 × 59 u on the E side at
      (200, 160), its Tunnel 67 u to room_0 (50 u), where the base took a cliff opening 308 u
      out. Its Tunnel's line meets the face, so the move across has nothing to do. Its three-Level
      layout can be moved only 152 u toward the flank on this small hill (radius 442 u), which
      leaves the wall 547 u from the face, past the bar. A slice follow-up in the
      [archive](../pillars/P-7-engaging/slices/S-40-levels/archive.md). Look at it from the Spawn
      (800, 180) if you like.
- **Nothing in this section was looked at in the 3D viewer or the browser's map dialog.**
