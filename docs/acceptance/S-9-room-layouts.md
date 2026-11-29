# S-9 Room layouts — acceptance

The manual 3D pass for [step 9](../pillars/P-7-engaging/slices/S-9-room-layouts/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 9 — Room layouts

> Roadmap step 9 (`zone-generator-room-layouts`). Rooms vary as you walk a zone, by rules,
> not at random. Every **Graph** room draws three **Scales** from 0 to 10: **finish** (raw
> rock to dressed stone, which picks its wall style), **structure** (how much is built
> into it) and **clutter** (how much lies about). The weights come from the default, the
> race, the theme, an **Overlay** (what happened to the place since), the room's kind and
> type and a rule's wing, blended together, and a room leans toward its neighbours, so a
> zone changes slowly and a wing keeps a hard edge. What stands in a room comes from its
> **recipe** (`rules/rooms/layouts.toml`), moved by its Scales: **pillars**, **plinths**,
> **daises** you walk onto, and **boulders** (a stand-in until step 11's placed objects).
> Where two styles meet, the corridor carries a **Transition**: a **Seam** (the look changes
> at one clean line), a **Frame** (two jambs and a lintel in the finer style, recorded as a
> Door_Spot for a door later) or a **Breach** (uneven jambs, nothing overhead). The
> **Finish**, **Structure** and **Clutter** controls (From rules or 0-10) lean every room's
> draw; **Overlay** picks one. Restart the Server on the merged code first and check the
> side panel shows no stale-code banner.

### Cases

Pin the seed. **Every case is made from the Controls panel alone**; leave the description
box empty. Dungeon, Layout Graph, 16 rooms and Verticality Moderate unless the row says
otherwise; Size and Locks at their defaults; Theme and Race None; Rule set, Finish,
Structure, Clutter and Overlay From theme or From rules unless the row names them. Each
builds on the first attempt (checked through the server's own route). Styles are built /
hewn / rough rooms, from `layout.rooms.<id>.style`; Transitions are from `layout.transitions`.

| # | Controls | Seed | What it shows |
|---|----------|------|---------------|
| a | All From rules | 3 | 11 / 3 / 2: mostly built, with a cave wing and a masonry wing; frames on `corr_0`, `corr_6` and `corr_13`, seams on `corr_1` and `corr_11`; 4 daises, 2 pillars, 2 boulders |
| b | Race **Ogre** | 4 | 1 / 5 / 10; a breach on `corr_10`, a seam on `corr_12`; 9 pillars, 4 plinths, 2 boulders |
| c | Race **Goblin** | 4 | 2 / 6 / 8: b's rooms, kept a little finer |
| d | Theme **Temple** | 1 | 12 / 4 / 0; `nave` applied; 14 pillars, 6 plinths, 5 daises; no boulders |
| e | Theme **Mine delve** | 5 | 1 / 5 / 10; 28 boulders, mostly in collapsed galleries |
| f | Race **Ogre**, Overlay **Reclaimed** | 4 | b's rooms and styles with the mess gone: no boulders, a few more pillars |
| g | Overlay **Ruined** | 4 | 0 / 1 / 15; 25 boulders |
| h | Finish **1** | 7 | 7 / 0 / 9: rough, but a masonry wing stays built (a wing's edge is hard) |
| i | Finish **9** | 7 | 16 / 0 / 0, on h's rooms |
| j | Structure **1** | 7 | h's rooms, near bare: 4 pillars |
| k | Structure **9** | 7 | 8 pillars, 5 daises, 2 plinths |
| l | Clutter **1** | 7 | No boulders |
| m | Clutter **9** | 7 | 22 boulders |
| n | Theme **Fortress** | 1 | A throne (`room_12`: a dais, a plinth and pillars) and a barracks (`room_9`) |
| o | Theme **Corrupted sanctum** | 1 | An inner sanctum (`room_12`) ringed with pillars round a plinth; 5 / 6 / 5 |
| p | Theme **Warren** | 1 | 0 / 0 / 16: one cave throughout, so no Transitions; 12 boulders |
| q | All From rules | 10 | Every form: a breach on `corr_1`, frames on `corr_2` and `corr_11`, a seam on `corr_16` |
| r | Race **Giant**, 10 rooms | 6 | Frames on `corr_1`, `corr_3` and `corr_5` at giant size; about 23,200 polygons |
| s | 12 rooms, Rule set **classic_eq**, **Dramatic** | 4 | Two Levels; a bridge (`corr_7`) over `room_7`; a breach and a frame |
| t | Outdoor dungeon, 8 rooms, Landscape defaults | 2 | 1 / 0 / 7; a seam |

b, c and f share a seed and so the same rooms, as do h to m: compare them side by side.
What a room stands is in `layout.rooms.<id>.features`, what didn't fit in `dropped`, and its
Scales in `scales`.

### L.1 — Rooms that vary

- [ ] **[MUST] Not random** — In a and q, the zone changes as you walk it, and neighbours
      mostly agree: a run of caves, then a run of masonry, not a coin toss per room.
- [ ] **[MUST] Races and themes show** — b's ogre rooms read rougher and fuller than d's temple;
      e and g are strewn with rock, and d is swept clean.
- [ ] **[MUST] Overlays show** — f is b tidied: the same rooms, no boulders.
- [ ] **[SHOULD] Wings hold** — In a and h, a masonry wing stays built among caves, and a cave
      wing stays rough among masonry.

### L.2 — The controls lean

- [ ] **[MUST] Each Scale each way** — h is rougher than i, j barer than k, and l clearer than
      m, all on the same rooms.
- [ ] **[MUST] A lean, not a pin** — h keeps its masonry wing; no case is one value everywhere.
- [ ] **[MUST] From rules is as before** — Finish, Structure and Clutter all From rules give a.

### L.3 — What stands in rooms

- [ ] **[MUST] Named rooms read as themselves** — n's throne has its dais and seat; o's sanctum
      is ringed; d's temple has rows of pillars; p's caves have rock lying about.
- [ ] **[MUST] The way through stays clear** — Walk door to door in every room of a, b, d and m:
      nothing stands in a doorway or blocks the path, and daises walk on and off.
- [ ] **[MUST] Pieces suit the room** — A rough room's pillars and boulders are rough; a built
      room's are square.
- [ ] **[SHOULD] Not too full or too empty** — Most rooms of a hold little or nothing; a few
      hold a lot.

### L.4 — Transitions

- [ ] **[MUST] Every form** — In q, walk `corr_1` (breach), `corr_2` (frame) and `corr_16`
      (seam): each looks meant, the floor stays flush across it, and nothing shows through.
- [ ] **[MUST] A frame fits** — The frames in q and r leave room to walk through at the race's
      size, with headroom under the lintel.
- [ ] **[MUST] Door_Spots** — Each frame shows as a bar on the map (M), and has a `door_spot` in
      its `layout.transitions` entry.
- [ ] **[SHOULD] Stairs and bridges** — In s, the bridge and stairs stay square; their change of
      style stands at a door.

### L.5 — Maps, controls and sidecar

- [ ] **[MUST] Controls** — Finish, Structure, Clutter and Overlay show for Dungeon and Outdoor
      dungeon under Graph, and hide under Classic and for City and Wilderness.
- [ ] **[MUST] Map** — The map draws each room's Features and the Door_Spot bars.
- [ ] **[MUST] Sidecar** — Each `layout.rooms` entry has `scales`, `style`, `room_layout`,
      `features` and `dropped`; `layout.transitions` has every corridor's form.
- [ ] **[MUST] Pinned seed repeats; blank seed is fresh** — As in W.4.

Known limits (not failures here): Features are meshes standing in for placed objects, so
boulders read as shortened pillars, and furniture (benches, braziers, bookcases) is step
11's. Rerolling a room's contents without moving the layout isn't a control yet. A
control's number leans the rooms and doesn't pin them: a wing's written edge wins.

### L.6 — In-client check (deferred to M6)

- [ ] **[DEFERRED]** Walking Features and Transitions in the RoF2 client needs a takeover
      install. It moves to M6's in-engine smoke load.
