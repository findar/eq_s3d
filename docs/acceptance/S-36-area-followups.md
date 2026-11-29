# S-36 Area follow-ups — acceptance

The manual 3D pass for [step 36](../pillars/P-7-engaging/slices/S-36-area-followups/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first.

## Step 36 — Area follow-ups

> Roadmap step 36, the area layer's follow-ups to step 35. A cliff opening's **scarp face** now
> stands no farther out than the hill's reach (task 1). On an east or north approach it used to
> build a cell or more past it; the flank left in front of the face is cut to the level ground.
> A **Tunnel** that still runs past the bar (the flank plus two cells, 380 u) tries the plan's
> next layout before it is kept (task 1). A giant's or dragon's scarp face stands as tall as its
> cliff opening needs: giant 209 u, dragon 201 u, with the hill behind rising to it. No cliff
> opening is planned under 0.48 of its width, for any race (task 2). An unpinned generate whose
> area strands ground draws a fresh seed (task 3). A ruin wall's fallen block now lies against
> the wall's low end, so no 2 u pocket shows on a slope (task 4).
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer.

Every build ran through `/api/generate`, one at a time: rule planner, no API key, `EQ_PATH` =
`F:\everquest_rof2`, branch `agent/s36-4` at `97fff8e`, port 8030. Each case is a Controls
request with only the fields shown; every other control is at its default (fortress at 12 and
30 rooms, graph, moderate, Decor none). The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 7}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 3}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon"}, "seed": 1}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12}, "seed": 1}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 1}` |

Each passed the gate and the Format_Checker on its first build. Only case a carries a warning:
`quality_outside_bands_pinned` (max_degree 6 over the band's 5, a pinned seed's quality fault).
Its rooms are the same on the base (the same wall and Tunnel run), so the fault is not from this
step. Seeds are not swapped. Case a failed the gate on `04b1889` (a ruin wall's 2 u pocket on a
slope) and passes since task 4's fix.

Measures are from each build's `.spec.json` and its area. A Tunnel's **run** is from the
entrance room's wall to the portal along the Tunnel, as task 1 measures it. Height over width is
the opening's height over its width; stock's p10 is 0.48. "Base" is `6707ae7`, the slice's
opening commit.

| Case | Race, rooms | Build | Time | Vertices | Hill | Spawn |
|---|---|---|---|---|---|---|
| a | giant, 30 | `gen_1795958702_7e2ae0` | 29.0 s | 152,922 | radius 3279 u, scarp **W**, face 209 u | (−3490, 350, 0) |
| b | dragon, 12 | `gen_1795958731_a6d824` | 11.3 s | 70,005 | radius 1920 u, scarp **W**, face 201 u | (−2140, 260, 0) |
| c | human, 5 | `gen_1795958742_efba04` | 2.2 s | 6,696 | radius 250 u, scarp **E**, the crown's face (~110 u) | (460, 160, 0) |
| d | giant, 12 | `gen_1795958745_587778` | 10.7 s | 71,019 | radius 2019 u, scarp **E**, face 209 u | (2500, 260, 4.5) |
| e | dragon, 12 | `gen_1795958756_0563ac` | 11.1 s | 73,955 | radius 1920 u, scarp **E**, face 201 u | (2500, 260, 4.2) |

| Case | Way in | Opening, width × height (h/w) | Tunnel, run | Portal (x, y) | Room 0 floor, Apron floor | Base `6707ae7` |
|---|---|---|---|---|---|---|
| a | **cliff opening** W | **300 × 185 u (0.62)** | 40 × 55 u, **253 u** | (−3410, −30) | −126 u, 0 u | cliff opening 300 × 86 u (0.29), 253 u |
| b | **cliff opening** W | **237 × 177 u (0.75)** | 40 × 52.5 u, **287 u** | (−2060, −360) | −109 u, 0 u | cliff opening 237 × 68 u (0.29), 287 u |
| c | **cliff opening** E | 74 × 85 u (1.14) | 18 × 15 u, **118 u** | (340, −20) | 47 u, 1.5 u | the same |
| d | **Mouth** E, cut into the face | **272 × 217 u (0.80)** | 40 × 55 u, **195 u** | (2180, 120) | −154 u, −56 u | cliff opening 272 × 85 u, **395 u** (over the bar) |
| e | **Mouth** E | 260 × 207 u (0.80) | 40 × 52.5 u, **172 u** | (2060, 120) | −144 u, −58 u | cliff opening at x 2380, **492 u** (over the bar) |

Rooms: a 30 of 30, 176–484 u across, floors −402 to −112 u; b 12 of 12, 168–462 u, −375 to
−95 u; c 5 of 5, 54–132 u, −66 to 47 u; d 12 of 12, 176–484 u, −412 to −140 u; e 12 of 12,
168–462 u, −402 to −130 u.

### AF.1 — Cliff openings stand tall for their width (cases a, b and c)

- [ ] **[MUST] A giant's cliff opening** — Case a: a giant fortress of 30 rooms under a hill of
      radius 3279 u, its scarp on the W side, a face about 209 u high over a level foot. The way
      in is a **cliff opening 300 u wide and 185 u tall** (0.62; base: 86 u tall, 0.29), its
      portal at (−3410, −30) and its floor at the foot (0 u). Its Tunnel (40 × 55 u) runs 253 u
      down to room_0 (floor −126 u): the rooms sit under the foot. Walk from
      the Spawn (−3490, 350), 80 u out from the portal line, to the opening, through the Tunnel
      into room_0 and back. The opening should read as a tall cave mouth in a cliff, giant-sized,
      not a letterbox slot, with the Rock_Cover over it and no seam of sky. Not looked at in the
      3D viewer for this section.
- [ ] **[MUST] The taller face reads as a cliff** — Case a again, from the Spawn and then from
      above: the face is about twice step 35's (209 u against ~110). The hill behind it should
      rise to the face's top as a sloping back (a cuesta) and stay walkable round, not a wall
      standing alone on the flank. Say whether a 209 u cliff reads right for a giant hill. Not
      looked at in the 3D viewer for this section.
- [ ] **[MUST] A dragon's cliff opening** — Case b: dragon, 12 rooms, scarp W, face about 201 u.
      The way in is a **cliff opening 237 u wide and 177 u tall** (0.75; base 68 u tall, 0.29),
      its portal at (−2060, −360), floor 0 u. The Tunnel (40 × 52.5 u) runs **287 u**, the
      longest here and under the 380 u bar, to room_0 (floor −109 u). Walk it both ways from the
      Spawn (−2140, 260). Check the Tunnel's run reads as a passage into the hill, not a corridor
      to nowhere, and nothing needs a jump. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] A human one beside them** — Case c: the default 5-room human dungeon, the same
      cliff opening as step 35's case c: E side, **74 × 85 u** (1.14), Tunnel 18 × 15 u, run
      118 u, climbing to room_0 (floor 47 u) from the foot (1.5 u) at (340, −20). The Spawn is at
      (460, 160). Compare it with a and b: all three should read as the same kind of cliff
      opening at their race's scale. Not looked at in the 3D viewer for this section.

### AF.2 — The Mouth cuts the tall face (case d)

> **Changed by step 37 (2026-11-29).** Step 37 task 2 lays a scarp host's Mouth out short of its move for a
> cliff opening, so cases d and e now build **cliff openings**, not Mouths: walk them as
> [step 37's cases a and c](S-37-entrance-followups.md). Their face, forecourt and Way in checks below still apply.

- [ ] **[MUST] A giant 12 Mouth in the scarp** — Case d: giant, 12 rooms, a scarp on the E side
      with the giant's 209 u face. The rooms sit about 150 u under the foot (room_0 −154 u), so
      a cliff opening's Tunnel can't climb to it at the ramp's grade, and the plan takes a
      **Mouth, 272 u wide and 217 u tall** (0.80), cut into the face. Its Apron is at −56 u,
      its Tunnel (40 × 55 u) runs **195 u** (base: a cliff opening 85 u tall whose Tunnel ran
      395 u, over the bar). Walk from the Spawn (2500, 260), 320 u out, to the Mouth at
      (2180, 120) and in. The Mouth should read as cut into the cliff, its flare meeting the
      face and the ground with no gap, not a hole punched in the hillside beside it. This is
      [P-7-45](../pillars/P-7-engaging/OPEN.md#p-7-45)'s case: say whether a Mouth here reads as
      well as a cliff opening would. Not looked at in the 3D viewer for this section.

### AF.3 — The face at the hill's reach (case e)

- [ ] **[MUST] An east face moved in, with its cut forecourt** — Case e: dragon, 12 rooms, the
      scarp on the E side. On the base the face built a cell or more past the hill's reach and
      the cliff opening's portal stood at x 2380, its Tunnel running 492 u. Now the face stands
      at the reach, the way in is a **Mouth** at (2060, 120), 260 × 207 u, and its Tunnel runs
      **172 u**. The flank that stood in front of the face is cut to the level ground. Walk from
      the Spawn (2500, 260) west to the face: the ground between should be a level forecourt,
      about 300 u deep, with no leftover lip of flank or step at its edge, and the face should
      rise straight from it. Then fly along the face north and south: the cut should end
      cleanly where the face does. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] The map's Way in** — Cases a to e, map dialog, layer **Way in**: an arrow through
      each entrance on the side the 3D view has it (W, W, E, E, E), titled with its kind and
      size ("Cliff opening, 300 u wide, 185 u tall" for a; "Mouth, 260 u wide, 207 u tall" for
      e). Not looked at in the browser's map dialog.

### AF.4 — Known, not this step

- **A giant's scarp at 12 rooms takes Mouths** (seeds 1, 3, 7 and 15):
  [P-7-45](../pillars/P-7-engaging/OPEN.md#p-7-45). Case d is one.
- **Case a's quality warning** (max_degree 6 over 5) comes from its room graph, which is the
  same on the base.
- **A Tunnel past the bar can take long to plan**: an unpinned giant 30 generate spent 80.6 s
  planning once (archive follow-up). Pinned case a planned in seconds.
- **Nothing in this section was looked at in the 3D viewer or the browser's map dialog.**
