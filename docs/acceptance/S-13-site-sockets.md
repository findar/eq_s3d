# S-13 Point Site Sockets — acceptance

The manual 3D pass for [step 13](../pillars/P-7-engaging/slices/S-13-site-sockets/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 13 — Point Site Sockets

> Roadmap step 13 (`zone-generator-site-sockets`). The World now offers **point `site`
> Sockets** (`site0`, `site1` ...) on good ground, in **Groups** the way stock zones cluster
> their hamlets, and each Site stands on one. A Site's kind is drawn first by the biome's and
> Inhabitant's weights; it then takes the next point in Group order that fits it, so Sites
> gather in a Group until it is full and only then start another. An outdoor dungeon keeps only
> its rooms, corridors, Tunnel and Apron clear, so at Normal and Dense it now always gets a Site.
> The map dialog (M) draws every point as a small orange diamond: filled where a Site stands,
> hollow where unused. **Reroll rooms** moves the Sites among the same points. Restart the
> Server on the merged code first and check the side panel shows no stale-code banner.

### Cases

Pin the seed. Leave the description box empty; Trees normal, Rooms 5, Sites **Normal** and
Inhabitants biome's mix unless the row names them. Every case was built on this code through
the Server's own route (`POST /api/generate`) on its first attempt with the gate passing.
A Site's point is `sites.sites[].socket` in the sidecar; the point's Group is on its entry in
`sockets` (`group`).

| # | Controls | Seed | Rooms seed | What it shows |
|---|----------|------|------------|---------------|
| a | **Wilderness** | 1003 | blank | **A hamlet:** a human hut at (600, −281) and a human camp at (599, −502), both on Group 0's points (`site0`, `site1`). 10 points, 6 Groups |
| b | **Wilderness**, Sites **Dense** | 1003 | blank | **A bigger hamlet:** a's two, and a gnoll camp at (687, −178) and a human shrine at (815, −28): four Sites in Group 0 |
| c | **Wilderness** | 1001 | blank | A centaur camp (4 hide lean-tos) at (−682, −562) and a human hut at (−818, −478), both in Group 2 |
| d | **Wilderness** | 1001 | **12345** | **Rooms reroll:** c's ground, water and trees. The Sites move to other points: a gnoll wattle hut at (−145, −17) in Group 1 and a centaur burial mound ringed by 5 stones at (417, −672) in Group 6 |
| e | **Wilderness** | 1004 | blank | **Two apart:** a human ruin (one wall) at (−162, −27) in Group 4 and a gnoll wattle hut at (−916, −9) in Group 1, about 750 u apart |
| f | **Wilderness**, Sites **Dense** | 1005 | blank | A human camp at (−457, 1082) and a human hut at (−645, 995) in Group 5, and an orc ruin (2 walls) alone in Group 1 |
| g | **Wilderness** | 1002 | blank | A centaur camp (2 lean-tos) at (439, 1018) and a centaur burial mound at (505, 831), Group 4 |
| h | **Outdoor dungeon** | 2 | blank | **A Site by the dungeon:** a human shrine at (341, 120), across the ground from the west hill and its Mouth. 6 points |
| i | **Outdoor dungeon** | 3 | blank | A human ruin of 4 walls at (214, 412). Only 2 points: this landscape has little flat ground |
| j | **Outdoor dungeon** | 18 | blank | A human hut at (439, 115). Hill W |
| k | **Outdoor dungeon**, Sites **Dense** | 2 | blank | h's shrine and no more: Dense asks for more, but the other points are too small for any kind left (a known lean) |

c and d are the reroll pair: build c and press **reroll rooms** (the ⟳ gives a fresh rooms
seed, so its Sites differ from d's; the ground stays c's either way). From the command line:

```bash
python main.py generate points_a --zone-type wilderness --seed 1003
python main.py generate points_b --zone-type wilderness --seed 1003 --sites dense
python main.py generate points_d --zone-type wilderness --seed 1001 --rooms-seed 12345
python main.py generate points_h --zone-type outdoor_dungeon --seed 2
```

The `.eqg` files contain the client's own models and textures (Decor): don't commit or share
them.

### T.1 — Sites read as hamlets

- [ ] **[MUST] Together on good ground** — In a and b the Sites stand near one another on one
      patch of level ground, like a small hamlet seen in a stock plains zone, not strewn across
      the zone. b adds two more to the same place.
- [ ] **[MUST] Room to breathe** — In a, b, c and f no two Sites overlap or crowd: a tent,
      fence or wall of one never stands in another's ground, and you can walk between them.
- [ ] **[MUST] Not on a slope or in water** — Every Site above stands on ground about as level
      as before (step 10): nothing tilts, floats, sinks to its roof or stands in water.
- [ ] **[SHOULD] Apart when they're apart** — In e the two Sites read as two separate places,
      each on its own patch of ground.
- [ ] **[SHOULD] Not too many** — At Normal a wilderness still reads as a Karana with a place or
      two, not a town.

### T.2 — Outdoor dungeons get a Site

- [ ] **[MUST] One, out of the way** — In h, i and j the Site stands on the open ground, not on
      the hill above the dungeon, not in the Tunnel or the Apron trench, and not on the path from
      the Spawn to the Mouth.
- [ ] **[MUST] The dungeon walk holds** — In h, walk from the Spawn to the Mouth and through
      every room: as in step 12.

### T.3 — The points on the map

- [ ] **[MUST] Diamonds where the Sites stand** — Press **M** on a. Small orange diamonds mark
      the points: two filled (where the hut and the camp stand, next to their Site markers and
      labels), the rest hollow.
- [ ] **[MUST] Hover text** — Hovering a filled diamond names its point, Group and Site, for
      example `site site0, Group 0: hut`; a hollow one says `site site5, Group 2: unused`.
      Points of one Group sit close together on the map.
- [ ] **[MUST] Outdoor dungeons too** — On h the six points show, one filled (the shrine), with
      `hill0` and `ground` drawn as in step 12.

### T.4 — Rerolling the rooms moves the Sites

- [ ] **[MUST] Same points, new Sites** — On c, **reroll rooms**: the ground, water and trees
      stay; the hollow and filled diamonds stand in the same places, but a different set of
      them is filled, and the Sites may be other kinds (d).
- [ ] **[MUST] Walkable after a reroll** — In d walk from the Spawn to each Site.

Known issues (not regressions; open follow-ups in the spec's `archive.md`):

- The kind mix follows step 10's weights, which give fewer farmsteads (about 10 %) than stock
  plains (about 27 %): retuning the weights against a stock survey is a follow-up.
- At Dense a big Site often starts a new Group, so Dense gathers less than Normal (decision 11).
- Outdoor-dungeon points are mostly small, so big recipes (farmsteads, ruins of many walls)
  rarely fit there, and Dense seldom adds a second Site (k). Flatter points are a follow-up.
- The thorough suite at this step (task 13): 3103 passed, 3 failed (45 min, while the cases
  above were built alongside). Two failed on pytest's own temporary folders going missing
  mid-run and passed alone. The third, `test_corridor_clearance.py::test_elevated_box_builds_have_one_band`,
  drew a 30-room dungeon (seed 403, moderate) with 4 depth bands on 3 Levels: it fails the
  same way on the code before this step (dungeon layout, untouched here), so it is
  pre-existing and stays open.

### T.5 — In-client check (deferred to M6)

- [ ] **[DEFERRED]** Walking round the hamlets in the RoF2 client needs a takeover install. It
      moves to M6's in-engine smoke load.
