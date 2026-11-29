# S-37 Entrance follow-ups — acceptance

The manual 3D pass for [step 37](../pillars/P-7-engaging/slices/S-37-entrance-followups/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 37 — Entrance follow-ups

> Roadmap step 37, the dungeon layer's follow-ups to step 36. A **Tunnel** that runs past the bar
> (the flank plus two cells, 380 u) still tries the plan's other layouts, but now plans first the
> ones that reach nearer the way in, and an Envelope draw that can't fit is dropped before its
> corridors are laid (task 1). An unpinned giant 30 generate that planned for 78 s now plans in
> about 9 s. A **scarp host whose plan took a Mouth** is now laid out a little short of its move
> toward the way in, so its Tunnel can climb to the face's foot and the way in becomes a **cliff
> opening** (task 2). A giant's scarp at 12 rooms took a Mouth every time in step 36; now it takes
> a cliff opening.
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer.

Every build ran through `/api/generate`, one at a time: rule planner, no API key, `EQ_PATH` =
`F:\everquest_rof2`, branch `agent/s37-3` at `4b850bf`, port 8030. Each case is a Controls
request with only the fields shown; every other control is at its default (fortress at 12 and
30 rooms, graph, moderate, Decor none). The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 7}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 1}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 139951793}` |

Each passed the gate and the Format_Checker on its first build, with no warnings and no quality
fault. Seeds are not swapped. Case e is the unpinned giant 30 generate (job rng 10) that planned
for 78 s on the base; it is pinned here to its drawn seed.

Measures are from each build's `.spec.json` and its area. A Tunnel's **run** is from the
entrance room's wall to the portal along the Tunnel. Height over width is the opening's height
over its width; stock's p10 is 0.48. "Base" is `50f223c`, the parent of the slice's opening
commit, measured from the same request's plan.

| Case | Race, rooms | Build | Time | Vertices | Hill | Spawn |
|---|---|---|---|---|---|---|
| a | giant, 12 | `gen_1795979572_40b612` | 11.6 s | 71,347 | radius 2019 u, scarp **E**, face 209 u | (2500, 260, 4.5) |
| b | giant, 12 | `gen_1795979584_3b9df1` | 9.8 s | 55,284 | radius 2019 u, scarp **W**, face 209 u | (−2140, 260, 0) |
| c | dragon, 12 | `gen_1795979594_a18b50` | 11.0 s | 74,305 | radius 1920 u, scarp **E**, face 201 u | (2500, 260, 4.2) |
| d | giant, 30 | `gen_1795979605_203094` | 30.6 s | 159,421 | radius 3280 u, scarp **W**, face 209 u | (−3490, 350, 0) |
| e | giant, 30 | `gen_1795979636_ad843c` | 31.0 s | 150,577 | radius 3280 u, scarp **W**, face 209 u | (−3490, 350, 0) |

| Case | Way in | Opening, width × height (h/w) | Tunnel, run | Portal (x, y) | Entrance room floor, Apron floor | Base `50f223c` |
|---|---|---|---|---|---|---|
| a | **cliff opening** E | **272 × 185 u (0.68)** | 40 × 55 u, **315 u** | (2220, 120) | room_0 −157 u, 0 u | **Mouth** 272 × 217 u, 195 u (step 36 case d) |
| b | **cliff opening** W | **300 × 185 u (0.62)** | 40 × 55 u, **251 u** | (−2060, −80) | room_0 −121 u, 0 u | **Mouth** 240 × 64 u (0.27), 123 u |
| c | **cliff opening** E | **260 × 177 u (0.68)** | 40 × 52.5 u, **295 u** | (2060, 120) | room_0 −148 u, −0.7 u | **Mouth** 260 × 207 u, 172 u (step 36 case e) |
| d | **Mouth** W | 249 × 67 u (0.27) | 40 × 55 u, **121 u** | (−2610, −1070) | room_0 −115 u, −55 u | the same |
| e | **cliff opening** W | **243 × 183 u (0.75)** | 40 × 55 u, **135 u** | (−3410, −30) | room_4 −68 u, −0.2 u | **Mouth** 243 × 129 u (0.53), 107 u to room_0 (−140 u) |

Planning time (`plan_to_spec`, alone, three runs each): case e **77.8–77.9 s on the base, 9.3 s
now**; case d 9.8 s against 8.2 s; cases a to c about 1.7 s on both.

Rooms: a 12 of 12, 176–484 u across, floors −412 to −143 u; b 12 of 12, 176–484 u, −369 to
−107 u; c 12 of 12, 168–462 u, −402 to −134 u; d 30 of 30, 176–484 u, −391 to −101 u; e 30 of
30, 176–484 u, −351 to −61 u.

### EF.1 — A giant's scarp host takes a cliff opening (cases a and b)

- [ ] **[MUST] Step 36's Mouth is now a cliff opening** — Case a: the same giant 12 as step 36's
      case d, a hill of radius 2019 u with its scarp on the E side and the giant's 209 u face. In
      step 36 the way in was a Mouth 272 × 217 u cut into the face. Now it is a **cliff opening
      272 u wide and 185 u tall** (0.68), its portal at (2220, 120), its floor at the foot (0 u).
      The layout sits a little farther back under the hill, so the Tunnel (40 × 55 u) runs
      **315 u**, under the 380 u bar, down to room_0 (floor −157 u). Walk from the Spawn
      (2500, 260), 280 u out from the portal line, to the opening, through the Tunnel into room_0
      and back. The opening should read as a tall cave mouth in the cliff with the Rock_Cover over
      it and no seam of sky, and the long Tunnel should read as a passage down into the hill with
      nothing needing a jump. Say whether it reads better than step 36's Mouth here
      ([P-7-45](../pillars/P-7-engaging/OPEN.md#p-7-45)). Not looked at in the 3D viewer for this
      section.
- [ ] **[MUST] A second giant 12, on the W face** — Case b: giant, 12 rooms, scarp W. On the base
      the way in was a low Mouth (240 × 64 u, 0.27) cut into the face. Now it is a **cliff opening
      300 u wide and 185 u tall** (0.62) at (−2060, −80), floor 0 u, its Tunnel running **251 u**
      to room_0 (floor −121 u). Walk it both ways from the Spawn (−2140, 260). Compare with case a:
      both should read as the same kind of giant-sized cliff opening. Not looked at in the 3D
      viewer for this section.

### EF.2 — A dragon's scarp host the same way (case c)

- [ ] **[MUST] Step 36's dragon Mouth is now a cliff opening** — Case c: the same dragon 12 as
      step 36's case e, scarp E, face 201 u. In step 36 the way in was a Mouth 260 × 207 u at
      (2060, 120). Now it is a **cliff opening 260 u wide and 177 u tall** (0.68) at the same
      portal, its floor at the foot (−0.7 u), its Tunnel (40 × 52.5 u) running **295 u** to
      room_0 (floor −148 u). Walk from the Spawn (2500, 260) west over step 36's cut forecourt to
      the face and in. The forecourt should still be level with no lip at its edge, and the face
      should rise straight from it round the opening. Not looked at in the 3D viewer for this
      section.

### EF.3 — The slow giant 30 plan (case e)

- [ ] **[MUST] The case that planned for 78 s** — Case e: giant, 30 rooms, scarp W, the seed an
      unpinned generate drew in step 36 (job rng 10). Its first plan's Tunnel ran past the bar; on
      the base the retry planned every other layout (78 s) and kept a Mouth 243 × 129 u whose
      Tunnel ran 107 u. Now the retry plans the nearer layouts first and keeps the first under the
      bar in 9.3 s: a **cliff opening 243 u wide and 183 u tall** (0.75) at (−3410, −30), floor at
      the foot, its Tunnel running **135 u** to room_4 (floor −68 u), not room_0. Generate it from
      the controls above and check the whole build comes back in about 30 s. Walk from the Spawn
      (−3490, 350) to the opening and in: the entrance room should be a real room of the fortress
      with the rest reachable from it. Not looked at in the 3D viewer for this section.

### EF.4 — Known, not this step

- **Giant 30 seed 3 keeps its Mouth** (case d): a Mouth 249 × 67 u (0.27) on the W side, at
      (−2610, −1070), its Apron at −55 u and its Tunnel running 121 u to room_0 (−115 u), the same
      as the base. Its Tunnel's line misses the scarp face: the flank there falls from about 105
      to 70 u over 400 u, gently, so moving the layout back finds no face to open in. A cliff
      opening would need the layout moved across the approach:
      [P-7-46](../pillars/P-7-engaging/OPEN.md#p-7-46). Look at it from the Spawn (−3490, 350) if
      you like: the Mouth is about 1670 u south-east of it, on the flank.
- **Nothing in this section was looked at in the 3D viewer or the browser's map dialog.**
