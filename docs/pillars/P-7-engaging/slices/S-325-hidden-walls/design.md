# Design — S-325 Hidden walls (roadmap step 325)

Requirements: [`requirements.md`](requirements.md) ([S-325-Req-1](requirements.md#s-325-req-1)). Task index:
[`tasks.md`](tasks.md). Survey: [`scripts/hidden_wall_survey.py`](../../../../../scripts/hidden_wall_survey.py).

The user, 2026-12-06: "another feature common in everquest is hidden walls. when we start looking at ways from a
district to another, or connecting interesting rooms, hidden walls should be a consideration. these are walls which
present a texture but allow players to traverse through. there are examples in zones like mistmoore and lower guk"

And, the same day: "the other thing about hidden walls is they can be one way"

This file is the survey's findings and the design for a later build step. Nothing here changes `generators/`.

## 1. What stock does

### How the survey reads a zone

`scripts/hidden_wall_survey.py` reads a zone's own mesh (read only, `F:\everquest_rof2`):

- **A hidden face** is a near-vertical face (|normal z| < 0.3) the client does not collide with: the WLD 0x36
  polygon flag `0x10`, or an `.eqg` polygon with `0x01` set (`core.ter.FLAG_PASSABLE`). Note the `.eqg` sense:
  `0x01` *set* means passable ([LESSONS](../../../../LESSONS.md), "EQG collision is per-triangle").
- **Drawn with a wall texture**: its bitmap is not a water, fall, smoke, web or curtain one, and at least half that
  bitmap's vertical area in the zone is solid wall. That keeps out waterfalls and webs and keeps a panel that looks
  exactly like the wall round it.
- **Pieces**: hidden faces within 1 u of each other on one plane (either winding).
- **Sides**: rays from the piece to the first solid face each way (depth), a fan of rays for the open room on each
  side, and floor under each side.
- **The other way round**: step 6's floor raster (`dungeon_topology_survey.Floor`) with the floor under the piece cut
  out. No path left: the panel is the only way, and the floor the far side still reaches is what lies behind.
  Otherwise the walk round over the straight line through is the detour.
- **Faces and backs (one way)**: which side sees the texture (the client draws a face from one side only), whether a
  solid face shares its corners, and, when a solid face stands under 4 u behind it, which way that face is drawn and
  what lies past it.
- **The server**: the EQEmu `.map` (V2, `F:\emu\server\maps\base`, read only) keeps collidable and non-collidable
  triangles apart; each piece is looked up in both.
- **The in-game map**: whether the zone's EQ map draws a line along the piece (the map sets step 6 reads).

### Mistmoore and Lower Guk

`python scripts/hidden_wall_survey.py --maps F:\emu\server\maps\base --pieces`. A walkable panel is a piece at least
3 u wide and 6 u tall with no solid face within 4 u on either side and floor on both.

| Zone | Walkable panels | Size (w x h, u) | Textures | Behind | Drawn | Server `.map` | In-game map |
|---|---|---|---|---|---|---|---|
| Mistmoore (castle) | 8 | 10-12 x 10-12 | the castle's brick (`BRICK&TRIM`, `TRASHEDBRICK`, `BRICKTRIM&PROTRAIT`...) | 1 secret room (2336 u²); 3 shortcuts (way round 3.1x, 4.4x, 67x); 4 with a way round under 2x | both sides | open, 8 of 8 | wall line along 7 of 8 |
| Lower Guk | 11 | 14 x 14-28 | the halls' own `GUKW4`, `GUKW5`, four with `GUKW4RUNE1` | 8 secret rooms (768-5920 u²); 3 with a way round of 2.4-2.6x | both sides | open, 11 of 11 | wall line along 11 of 11 |

Not walkable, and left out of the design: Lower Guk's 16 jambs (2 u wide: the slab edges of its panels), 8 veneers
(28 x 14 u faces drawn one side only, 1.8 u in front of a solid wall) and 5 underwater panels off the walked floor;
Mistmoore's one 2 u trim strip.

### Thirty zones

`--scan` read every zone archive (1323 read, 453 zones with a mesh): 78 have a hidden-wall piece of any size. The
detailed pass then ran on Mistmoore, Lower Guk and 28 more whose pieces are doorway-sized (Qeynos Catacombs,
Najena, both Qeynos, both Sol dungeons, Tower of Frozen Shadow, High Keep, Erudin Palace, Befallen, Unrest, Kaesora,
the three Neriaks, Ssraeshza Temple, Charasis, Plane of Mischief, Upper Guk, Cabilis East, Karnor's Castle,
Felwithe, Kurn's Tower, the two classic Freeports, Droga, Sanctus Seru, the City of Mist). 120 walkable panels in 25
of them:

| Measure | Value |
|---|---|
| Size | width p10 / p50 / p90 10 / 14 / 18 u, height 12 / 15 / 25 u: a doorway |
| What lies behind | 33 secret rooms (floor behind p10 / p50 / p90 768 / 3936 / 15712 u²); 2 links between two parts of a zone (Najena 33440 u², Charasis 48464 u²); 45 shortcuts (way round p10 / p50 / p90 3.8x / 10.6x / 84.7x); 40 with a way round under 3x |
| Drawn | 70 on both sides, 50 on one side only (Plane of Mischief 23, High Keep 8 of 8, Qeynos Catacombs, Sol A and Charasis 3 each...) |
| Server `.map` | non-collidable in 120 of 120; 15 also coincide with collidable triangles (the solid backs below) |
| In-game map | a wall line along 113 of 120 |
| Solid back | 5, all in Plane of Mischief: a passable face drawn one way with a solid face on the same corners drawn the other way |

### Findings

1. **A hidden wall is a doorway-sized panel in the wall's own texture.** p50 14 x 15 u, the zone's wall bitmap (half or
   more of that bitmap's wall area is solid elsewhere), standing where a doorway would. Built from one plane drawn both
   ways (Mistmoore) or a 2 u slab with jambs (Lower Guk); some carry a mark (Lower Guk's `GUKW4RUNE1`, the thief's
   `THEIF` texture in Qeynos and Najena).
2. **It mostly hides a dead end or a shortcut.** 33 of 35 only-way panels close a pocket (p50 3936 u², a small room or
   two); 45 more are shortcuts whose way round is p50 10.6x the step through. Only 2 split a zone in two.
3. **Everyone walks through it.** The client files mark it passable and the server's map leaves it out of collision
   (120 of 120), so NPCs path and see through it too.
4. **The in-game map keeps the secret.** 113 of 120 have a wall line drawn along them.
5. **One way, two ways of building it.** 50 of 120 are drawn from one side only: from the other side the client draws
   nothing there (it culls a face's back), so it is an open doorway one way and a wall the other, while both ways walk.
   Plane of Mischief alone pairs a passable face with a solid one on the same corners, each drawn from its own side
   (5 panels): a wall both ways to the eye, collided by the server, and passed only if the client collides with a
   face from its front alone. Which way it passes is a client check (section 4).
6. **Caveat: the "way round under 3x" class.** The floor raster joins floor that touches, so a short way round may be
   the raster stepping round a thin jamb rather than a real second opening. None of the survey was looked at in the
   client or a 3D viewer.

## 2. Where our layouts put a hidden wall

### The feature

A hidden wall is a property of one corridor: `CorridorSpec.hidden`, a small record with

- `end`: `"from"` or `"to"`, the room whose doorway the panel fills. The panel stands in that room's wall plane, so
  from inside the room the wall reads unbroken (stock's panels are flush with the wall round them; the in-game map
  draws the wall line straight across them, finding 4).
- `way`: `"both"` (walked through either way, drawn on both sides, as 70 of stock's 120 walkable panels are) or
  `"one_way"` (section 4).

The panel is the doorway itself: our openings are already doorway-sized, and stock's panels are one doorway (p50
14 x 15 u, p90 18 x 25 u). No new size is drawn. It is a slab 2 u thick (Lower Guk's pairs of planes 2 u apart) or a
single plane drawn both ways (Mistmoore's): the build uses the slab, so its jambs read as a wall's edge from the
side. Every face of it is passable (`FLAG_PASSABLE`) and textured with the room's own wall material. A mark, as
Lower Guk's rune and the thieves' sign in Qeynos and Najena, is a later decor choice, off by default.

### Where it goes, first choice first

1. **A secret room.** A dead-end room (pacing role `deadend`, one corridor) whose corridor gets the panel at the
   other room's end, so the whole corridor and room lie behind it. 33 of stock's 35 only-way panels close a pocket
   (p10 / p50 / p90 768 / 3936 / 15712 u²: one or two of our small rooms). The room's decor can lean to treasure (a
   later decor line, not this design).
2. **A loop shortcut.** A loop edge (one the room graph doesn't need to stay connected) whose way round is long gets a
   panel at either end. Stock has 45, saving a walk p50 10.6x the step through (p10 3.8x, p90 84.7x). The visible way
   round stays.
3. **A second way to the climax.** A loop edge into the `climax` room may take a panel: a secret back door to the boss.
   The climax always keeps a visible way in.
4. **A District link.** A link between two Districts that is not the pair's Threshold and not its only link: a goblin
   tunnel into the host whose end in the host's room is a panel, so the host's hall looks whole (the race-built
   shapes rule: a link looks like whoever made it). The Threshold and an intrusion's lone way back stay visible.
   Stock rarely does this (2 of 120 panels split a zone in two, Najena and Charasis), which is why it comes last.

**Never** on: the entrance room's corridors, a Threshold, a drop's lower opening (that wall is already solid below
the sill), a stair, U-route or Bridge end, or a corridor whose end room holds a gate's key. A zone takes few: drawn
like drops, from a stream salted off the zone seed (`f"{seed}:hidden"`), so nothing else draws differently: a share
of the eligible edges (a starting point of 1 in 8 deadends and 1 in 10 loop edges and links, set from the scan's
counts in a build step), and an off switch in the controls (decor-like: present by default at a low share only if the
user agrees at the build's first look).

## 3. How the walk gate and the solvability check read it

**The walk gate needs no new rule to walk through it.** A passable face is not a wall to the walk surface
(`analyzer.traverse.build_walk_surface` skips passable faces when it builds its solid set), so the flood, corridor
continuity and the outline checks see the doorway open, as the client and the server both do (finding 3). The build
adds a regression test that a panel in a doorway leaves the room reached.

**Never the only way, unless a lock says so.** Players miss secrets, so a panel must not stand between the entrance
and anything the zone needs:

- A panel goes on edge `e` only when every room still reaches, and is reached from, the entrance with `e` removed,
  on the directed graph (drops one way, `gate_adjacency`), **except** the rooms behind a secret-room panel.
- Those rooms hold no gate key, no climax and no zone line. That exception is the "lock": the sidecar records the
  panel as an advisory gate of kind `hidden` (the key is knowing where it is), so the finishing pass sees that the
  room is optional.
- `gate_solvable` and `edits.solvable` treat a two-way panel as an ordinary edge (the player can walk it), so gating
  doesn't change; the placement rule above is what keeps a key out from behind one.

## 4. One way

The user, 2026-12-06: "the other thing about hidden walls is they can be one way".

### What stock does

The survey looked for the three ways a wall could be one way: a face drawn and passable from one side only, a pair
of one-sided faces, and a passable face backed by a solid one.

- **Drawn from one side (50 of 120 panels, 12 zones).** All of High Keep's 8, 23 of Plane of Mischief's 38. Passable
  both ways; one way to the eye only.
- **A pair of one-sided faces.** Lower Guk's slabs are two planes 2 u apart, but each is drawn both ways, so they read
  as a wall from both sides. No pair in the 30 zones makes one-sided planes face apart.
- **A passable face backed by a solid one.** On the same corners: Plane of Mischief's 5 (`INTWAL1ARC` passable one
  way, `INTWAL1` / `INTWAL1ARC` / `PUPTWAL1` solid the other). 1.8 u behind: Lower Guk's 8 veneers, whose solid
  backs are drawn toward the room, so they are walls to the eye and to the server both ways; they are not ways
  through.

So stock's true one-way hidden wall, if it exists, is Plane of Mischief's coincident pair, and it rests on how the
client collides, which the files can't show.

### Our one-way kinds

1. **A panel over a drop (true one way).** The panel fills a drop corridor's upper end, or the drop's opening in the
   lower room's wall: from the upper side the player walks through the "wall" and drops; from the lower room the
   wall looks whole and its sill is out of reach. The gate already reads a drop as a one-way link
   (`analyzer.traverse.find_drops`, then `directed_reach`), and gating already reads `drop_arc`, so this needs no new
   directed machinery. It is the shortcut back from a climax or treasure room: the climax side drops back toward the
   entrance, through a wall the player couldn't see from below.
2. **A panel drawn from one side (one way to the eye).** Faces of one winding only: from one side it is a wall, from
   the other an open doorway (the client culls a face's back). Both ways walk. Stock builds 50 of its 120 this way.
   This is the "opens from the far side" shortcut: the climax side sees the way home, the entrance side sees wall.
   The gate reads it as two-way, which it is.
3. **Plane of Mischief's pair** (true one way with no drop): a passable panel and a solid face on the same corners,
   drawn from opposite sides. It works only if the RoF2 client collides with a face from one side alone, and which
   side passes is unknown. The server collides it both ways (its map keeps the solid face), so NPCs never path
   through. A client check on the local EQEmu server comes first (walk at Plane of Mischief's `INTWAL1ARC` panels
   from both sides, follow-up); until it passes this kind is not built.

### Never a trap

A one-way panel is a directed edge, added only where the directed graph stays strongly connected with it, the test
drops already pass (`LayoutGenerator._strongly_connected`): whoever goes through can always walk back to the
entrance another way, and it never leads into a dead end. `gate_oneway` takes the one-way panels with the drops, so
`gate_solvable` refuses a key the player could only fetch through one with no way back to its lock. Kind 2 never
traps (both ways walk).

### Open item P-7-5

[P-7-5](../../OPEN.md#p-7-5) asks for one-way walls; drops landed in step 31, "one-way passages realised by doors" did
not. This design realises one-way passages as panels over drops (true one way, proved by the gate as it stands) and
one-sided panels, not doors: a door is a runtime record the client opens from both sides. The design alone doesn't
close P-7-5; the build step that lands kind 1 would, with P-7-5's wording moved from doors to hidden walls at that
step's integration.

## 5. How the maps show it

- **The in-game map (`.txt` export, `generators/eqmap.py`)** keeps the secret: stock draws the wall line straight
  across nearly every walkable panel (finding 4). The export draws the room's wall across the panel's doorway.
- **Our map view (`generators/mapview.py`)**, for the author doing the finishing pass, shows it: a dashed wall line
  across the doorway (an arrow on a one-way one) with a title naming its corridor and kind, in a "Hidden walls"
  layer, on by default, beside "Links and drops".
- **The 3D viewer** draws the panel with its wall texture, as the client does.
- **The sidecar** lists each panel (corridor id, end, way, rectangle) under `hidden_walls`, advisory like gates.

## 6. Files a build would change

| File | Change |
|---|---|
| `generators/zone_spec.py` | `HiddenWall` (`end`, `way`) and `CorridorSpec.hidden`, in the JSON only when set |
| `generators/layout.py` | `_place_hidden_walls` after the drops (salted stream, the rules in sections 2 to 4); `gate_oneway` takes one-way panels with drops |
| `generators/geometry.py` | the panel slab at the doorway: passable faces, `hidden_<wall material>`; one winding for kind 2 |
| `generators/builder.py`, `generators/textures/` | a `hidden_` material takes its wall's texture |
| `analyzer/rof2check.py` | `collision_policy` lets `hidden_` materials be passable (today only `liquid_` may) |
| `analyzer/traverse.py` | none expected; a regression test that a panel doesn't block the flood or continuity |
| `generators/edits.py` | `solvable` reads one-way panels through `gate_oneway` |
| `generators/eqmap.py` | the wall line drawn across a panel |
| `generators/mapview.py` | the "Hidden walls" layer |
| `generators/eqg.py` | `hidden_walls` in the sidecar |
| `ai/schema.py`, `ai/rule_planner.py`, `server/app.py`, `web/src/` | words ("secret passages", "hidden walls") and a control for the share |

`generators/pipeline.py` and `main.py` are not expected to change.
