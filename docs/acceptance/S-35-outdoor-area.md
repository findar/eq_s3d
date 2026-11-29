# S-35 Outdoor area — acceptance

The manual 3D pass for [step 35](../pillars/P-7-engaging/slices/S-35-outdoor-area/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 35 — Outdoor area

> Roadmap step 35 (`zone-generator-outdoor-area`), the area layer: the area is built first
> and what attaches to it is fitted after. A wilderness's extent now comes from the plan's
> **Size** (task 6), in stock's bands of the built width: small 4000–4800 u, medium
> 4800–7100, large 7100–10500, huge 10500–13900, unset drawn, and non-square at stock's
> aspect. The interior **lava patch** shows only when the plan asks for lava (task 2). An
> outdoor dungeon's **host hill** is sized from its rooms and race before the dungeon is laid
> in (task 4), and the layout sits toward the approach so the **Tunnel** is short (task 13).
> The way in is a **Mouth** that flares in width and height (task 5), or about 1 in 3 a
> **cliff opening** cut into a scarp on the hill (task 12); the map marks it on the **Way
> in** layer. Sites come in Groups at stock's shares (task 11). Three Levels at Dramatic moved
> to [P-7-19](../pillars/P-7-engaging/OPEN.md#p-7-19) (archive decision 5): it is the graph
> engine's, not the hill's, so case v below has two.
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer.

Every build ran through `/api/generate` (rule planner, no API key, `EQ_PATH` =
`F:\everquest_rof2`, branch `agent/area-8` at `3800dad`, Decor left at its default, none), one
at a time. Controls cases pick the zone type and leave every other control at its default
unless the table names it. Cases l and p are prompts because the Controls panel has no Element
select; the same seed in Controls with `elemental_tint` lava (or none) and Size medium builds
the same zone. Each passed the gate and the Format_Checker on its first build with no warnings
and no quality fault. Case g's seed is 2 because seed 1 fails (OA.5): 2 is the first seed from
1 that builds. Cases m and c are the first seeds from 1 of each entrance kind at the defaults
(seeds 1, 3 and 7 are cliff openings; 2, 4, 5, 6 and 8 Mouths). Measures are from each
build's `.zone.json` and `.spec.json`. A zone's extent is what it builds at (`built_extent`:
matrix cells × 160 u), width (X) × depth (Y); the mesh's bounds are one 40 u terrain cell
less. A Tunnel's **run** is from the entrance room's wall to the portal along the Tunnel
(`test_tunnel_runs_no_further_than_the_flank`'s measure); task 13's bar is the flank plus two
cells, 380 u. A giant's H is 22 u, a human's 6 u.

| Case | Settings | Seed | Build | Time | Vertices |
|---|---|---|---|---|---|
| a | Wilderness, Size **small** | 1 | `gen_1795925417_f413da` | 5.8 s | 10,752 |
| b | Wilderness, Size **huge** | 1 | `gen_1795925655_e0635e` | 55.4 s | 83,616 |
| d | Wilderness, Size **huge**, Trees **dense** | 1 | `gen_1795925762_4ef2ee` | 59.7 s | 83,616 |
| l | Prompt "a medium volcanic wilderness" | 1 | `gen_1795926092_653544` | 16.5 s | 20,592 |
| p | Prompt "a medium wilderness" | 1 | `gen_1795926109_93bf29` | 16.7 s | 20,592 |
| s | Wilderness, Size **large**, Sites **dense** | 1 | `gen_1795925823_9e44d7` | 33.2 s | 44,688 |
| g | Outdoor dungeon, Race **giant**, Rooms **12** | 2 | `gen_1795925458_7acc19` | 42.5 s | 77,650 |
| v | Outdoor dungeon, Rooms **12**, Verticality **Dramatic** | 1 | `gen_1795925865_569a60` | 9.4 s | 13,668 |
| m | Outdoor dungeon, defaults (5 rooms) | 2 | `gen_1795925902_a1379d` | 6.1 s | 8,601 |
| c | Outdoor dungeon, defaults (5 rooms) | 1 | `gen_1795925909_835464` | 4.5 s | 6,696 |

| Case | Extent (u), aspect | Ground | Sites (Groups: sizes) | Way in | Rooms |
|---|---|---|---|---|---|
| a | 3840 × 4480, 1.17 | 306 trees, no lava | 6 (4: 1, 1, 2, 2) | — | — |
| b | 10720 × 12480, 1.16 | 2,733 trees | 40 (27: 19 single, 5 pairs, 1 of 3, 2 of 4) | — | — |
| d | 10720 × 12480, 1.16 | 5,589 trees (grove share 0.73) | 40, as b | — | — |
| l | 5280 × 6240, 1.18 | 623 trees, **lava patch** `lava_0` 160 × 160 u | 12 (7: 5 single, 1 of 3, 1 of 4) | — | — |
| p | 5280 × 6240, 1.18 | 625 trees, no lava | 10 (8: 6 single, 2 pairs) | — | — |
| s | 7840 × 9120, 1.16 | 1,412 trees | 44 of 44 (29: 19 single, 7 pairs, 1 of 3, 2 of 4) | — | — |
| g | 5120 × 5120 | hill radius 2019 u, flank 300 | 11 (7 Groups) | **Mouth** W, 134 × 123 u; Tunnel 40 × 55 u, run **102 u** | 12 of 12, 176–484 u across, 74–220 u tall; Levels 0 (9) and −1 (3), 262 u apart |
| v | 1920 × 2560 | hill radius 442 u, scarp | 2 (2) | **cliff opening** E, 74 × 86 u; Tunnel 18 × 15 u, run **308 u** | 12 of 12, 48–132 u across; **two** Levels, 0 (8) and −1 (4), 102 u apart |
| m | 1600 × 2560 | hill radius 250 u, no scarp | 1 | **Mouth** W, 40 × 34 u (h/w 0.84); Tunnel 18 × 15 u, run **42 u** | 5 of 5, 48–132 u across; Levels 0 (3), −1 (2) |
| c | 1280 × 1920 | hill radius 250 u, scarp | 1 | **cliff opening** E, 74 × 85 u (h/w 1.14); Tunnel 18 × 15 u, run **118 u** | 5 of 5, 54–132 u across; Levels 0 (3), −1 (2) |

### OA.1 — Area size (cases a, b and d)

- [ ] **[MUST] Small and huge** — Case a is 3840 × 4480 u (zone size 3600 × 4200 in matrix
      units), its longer side in small's band; case b is 10720 × 12480 u, in huge's, nearly
      three times as wide. Both are non-square, at 1.17 and 1.16 (seed 1 draws the same aspect
      at every Size). Fly across each from its Spawn (a: 220, 240; b: 355, 490): a should read
      as a compact Karana-style field, b as a large open zone that takes a while to cross,
      the Rim mountains far off and the ground not one repeated tile. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] Dense trees at huge** — Case d is case b with Trees **dense**: 5,589 trees
      (2,794 broadleaf, 1,677 conifer, 1,118 sapling) against b's 2,733, grove share 0.73
      against 0.68, the same 40 Sites and the same terrain (83,616 vertices); it built in
      59.7 s against b's 55.4 s. Check the groves read as woods with clearings, not an even
      carpet, no tree stands on a Site, and the camera stays smooth across the whole zone. Not
      looked at in the 3D viewer for this section.

### OA.2 — Lava only when asked (cases l and p)

- [ ] **[MUST] The patch** — Case l (the rule planner reads "volcanic" as element lava): one
      lava region `lava_0`, 160 × 160 u at x 1365–1525, y −1325 to −1165, damaging, about
      1,930 u from the Spawn (185, 215); the sidecar's `lava` list holds it. Walk to it: it
      should read as a lava pool in the field, not a hole or a decal. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] None in a plain zone** — Case p, the same seed and Size: no lava region and no
      lava at that spot, the same terrain (20,592 vertices). Only what stands round the patch
      differs: 625 trees against 623, and the Sites redraw (10 against 12, in 8 Groups against
      7). Not looked at in the 3D viewer for this section.

### OA.3 — Sites in Groups (case s)

- [ ] **[MUST] Groups read as hamlets** — Case s, Sites **dense** at large: 44 Sites in 29
      Groups, 19 single, 7 pairs, one of three and two of four (4 barns dropped: 3 in their
      Site_Clear, 1 too close to another Structure). Walk the fours: Group 12 at about
      (2510, 2780), a gnoll camp, two human huts and a centaur shrine, 120–160 u apart; Group 57
      at about (−590, 4270), a ruin, two huts and a shrine, 154–172 u apart. And the three,
      Group 40 at about (2310, −2100), two huts and a shrine, 186–215 u apart. Each should read
      as a small cluster with its own approaches, the singles scattered between, no Site on
      another's path. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] The map** — Case s, map dialog, layer Sites: the Groups show as clusters and
      the singles spread over the zone. Not looked at in the browser's map dialog.

### OA.4 — The outdoor dungeon and its way in (cases g, v, m and c)

- [ ] **[MUST] A giant dungeon keeps its rooms** — Case g: 12 giant rooms of 12 (fortress),
      176–484 u across (8–22 H) and 74–220 u tall, under a hill of radius 2019 u in a 5120 u
      square zone. Its way in is a **Mouth** on the W flank, 134 u wide and 123 u tall, flaring
      from the 40 × 55 u Tunnel, and the Tunnel runs **102 u** from room_0's wall to the portal
      (task 13 found 430–1813 u before). Walk from the Spawn (−2140, 260; 806 u from the Apron
      and 102 u above it) down to the Mouth, through the Tunnel into room_0 (the `entrance`),
      and on to every room, including the three on Level −1 (room_3, room_7 and room_10,
      262 u down). Check the Mouth is giant-sized against the hill, not a slot, and the rooms
      read as giant halls. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Dramatic: the Levels it has** — Case v (human, 12 rooms of 12) has **two**
      Levels, not three: Level 0 holds eight rooms (floors 4–26 u), Level −1 four (room_8 to
      room_11, floors −85 to −71 u), 102 u apart. Three Levels is P-7-19's. Its way in is a
      cliff opening, 74 × 86 u, whose Tunnel runs **308 u**, the longest here, under the 380 u
      bar. Walk down to Level −1 and back; say whether two Levels reads as Dramatic. Not looked
      at in the 3D viewer for this section.
- [ ] **[MUST] A wide, flaring Mouth** — Case m: a Mouth on the hill's W flank, **40 u wide
      and 34 u tall** (drawn 32–96 u), flaring from the 18 × 15 u Tunnel out to the Apron at
      (−330, 0, −9); the Tunnel runs **42 u** to room_0 (floor 5 u). Walk in from the Apron
      and out again: it should read as a cave mouth cut into the hill, wider than the passage
      behind it, with no seam showing sky where the flare meets the ground. Not looked at in
      the 3D viewer for this section.
- [ ] **[MUST] A cliff opening** — Case c: the hill (radius 250 u) carries a scarp on its E
      side, a steep face about 110 u high over a level foot. The way in is a **cliff opening**
      in it, **74 u wide and 85 u tall** (h/w 1.14), with no flared approach; its floor (1.5 u)
      is at the scarp's foot and the Apron at (380, −20). The Tunnel (18 × 15 u) runs **118 u**
      and climbs to room_0 (floor 47 u). Walk from the foot in and back out: the opening should
      read as a hole in a cliff face, walkable both ways with nothing to jump. Not looked at in
      the 3D viewer for this section.
- [ ] **[MUST] The Spawn on open ground** — In every case the Spawn stands in front of the
      hill, off it: from the hill's centre g 2305 u (the hill's edge, radius plus half the
      flank, at 2169 u), v 967 u (592), m 665 u (400), c 631 u (400). From the Spawn the Mouth
      or the opening is in sight across open ground, and the Apron a short walk away (m 241 u,
      c 197 u, v 100 u, g 806 u). Not looked at in the 3D viewer for this section.
- [ ] **[MUST] The map's Way in** — Cases m and c, then g and v, map dialog, layer **Way in**
      (on by default): an arrow through the entrance titled "Mouth, 40 u wide, 34 u tall" (m),
      "Cliff opening, 74 u wide, 85 u tall" (c), "Mouth, 134 u wide, 123 u tall" (g) and
      "Cliff opening, 74 u wide, 86 u tall" (v), on the side the 3D view has it (W, E, W, E).
      Toggle the layer off and on. Not looked at in the browser's map dialog.

### OA.5 — Known, not this step

- **Giant 12 rooms, seed 1 fails** before a dungeon is laid: the area's `build_matrix` raises
  "playable cells unreachable from Spawn (30, 16)", and the server answers HTTP 500 rather
  than a clean generation error. Task 13 saw it at giant 12, giant 30 and dragon 30 on seed 1,
  before and after its change (area code). Case g uses seed 2.
- **Cliff openings give the longer Tunnels** (archive follow-up): v's 308 u and c's 118 u
  against the Mouths' 42 u and 102 u. Giant and dragon cliff openings are squat (the scarp's
  ~110 u face caps them); none is in this section.
- **Three Levels at Dramatic** is [P-7-19](../pillars/P-7-engaging/OPEN.md#p-7-19) (archive
  decision 5).
- **Giant 30-room outdoor dungeons** take 77–152 s an attempt (task 14, not landed at
  `3800dad`), so case g has 12 rooms.
- **Nothing in this section was looked at in the 3D viewer or the browser's map dialog.**
