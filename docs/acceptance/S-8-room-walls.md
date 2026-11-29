# S-8 Room walls — acceptance

The manual 3D pass for [step 8](../pillars/P-5-look-and-feel/slices/S-8-room-walls/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 8 — Room walls

> Roadmap step 8 (`zone-generator-room-walls`). A **Graph** room keeps its Box for
> placement and corridors, and draws its real walls inside it, in one of three styles:
> **Rough** is a natural cave (irregular walls, a ceiling that rises and falls, a rolling
> floor, rock on every surface), **Hewn** a man-made cave (a convex room of a few long
> facets, a floor that's still laid, moving ceilings) and **Built** a masonry dungeon
> (mostly plain rectangles, some with cut corners, wings or crosses; flat floors and
> ceilings). Since step 9 each room takes the style of its **finish**, 0-3 Rough, 4-6 Hewn,
> 7-10 Built, so a zone can mix them; step 9's section covers the mixing. Here the
> **Finish** control (step 9 task 21, which replaced Walls) leans every room one way: 9 for
> Built, 5 for Hewn, 1 for Rough. It leans and doesn't pin, so the cases below use seeds
> where every room took the style. Corridors match in the rock styles; stairs and bridges
> stay square. Classic stays rectangles. Restart the Server on the merged code first and
> check the side panel shows no stale-code banner.

### Cases

Pin the seed. **Every case is made from the Controls panel alone**; leave the description
box empty. Layout is Graph (l aside), Size and Locks stay at their defaults, Verticality
is Moderate unless the row names it, Theme and Race stay None, and Rule set, Finish,
Structure, Clutter and Overlay stay From theme or From rules unless the row names them.
Each builds on the first attempt (checked through the server's own route).

| # | Controls | Seed | What it shows (sidecar `layout.rooms`) |
|---|----------|------|-------------------------|
| a | Dungeon, 12 rooms, Rule set **classic_eq**, Finish **9** | 15 | Every room `built`; 6 plain, 4 `cut`, 2 `ell`; mean `fill` 0.95; a bridge (`corr_8`) over `room_9` |
| b | Same, Finish **5** | 15 | Every room `hewn`; 10 `blob`, 1 `long`, 1 `cut`; mean `fill` 0.87 |
| c | Same, Finish **1** | 15 | Every room `rough`; 10 `blob`, 1 `long`, 1 `ell`; mean `fill` 0.75 |
| d | Dungeon, 12 rooms, Theme **Warren** | 4 | 10 `rough`, 2 `hewn`: the theme leans rough |
| e | Dungeon, 12 rooms, Theme **Mine delve** | 4 | 6 `hewn`, 6 `rough`; a bridge (`corr_7`) over `room_7` |
| f | Dungeon, 12 rooms, Theme **Temple** | 1 | 9 `built`, 3 `hewn`; `nave` applied, its hall `long` |
| g | Dungeon, 12 rooms, Theme **Ice keep**, Finish **1** | 9 | Every room `rough`, but its walls stay ice |
| h | Dungeon, 12 rooms, Race **Ogre**, Finish **1** | 8 | `great_hall` applied; every room `rough`; bigger bends for a bigger body; about 14,300 polygons |
| i | Dungeon, 8 rooms, Race **Dragon**, Finish **5** | 8 | `great_hall` applied; every room `hewn`; about 23,500 polygons |
| j | Dungeon, 12 rooms, Rule set **classic_eq**, Finish **1** | 37 | Every room `rough`; two bridges in a cave, `corr_7` over `room_3` and `corr_8` over `room_1` |
| k | Outdoor dungeon, 8 rooms, **Dramatic**, Landscape defaults | 13 | Every room `rough`; two Levels; a bridge (`corr_0`) over `room_6`; the Tunnel opens into a shaped room |
| l | Dungeon, 12 rooms, Layout **Classic** | 10 | No `walls`; all rectangles; about 640 polygons |

Cases a, b and c share a seed on purpose, and have the same rooms, Levels and corridor
routes: Finish moves nothing but each room's style. To see what a style draws without
building a zone:

```bash
python scripts/topology_rules.py draw-walls --out output/rules/
```

### R.1 — The styles

- [ ] **[MUST] Obvious at a glance** — a, b and c look like three different places, not one
      dungeon with different textures.
- [ ] **[MUST] Rough reads as a cave** — c and d's rough rooms have no Box left to see: no long straight
      wall along a room's side, a ceiling that rises and falls, rock underfoot and overhead.
- [ ] **[MUST] Hewn reads as cut** — b and e's hewn rooms are a few long, straight facets:
      laid out by someone, not formed by water.
- [ ] **[MUST] Built reads as masonry** — a and f have square walls and flat floors and
      ceilings, with cut corners and wings among mostly plain rooms.
- [ ] **[MUST] Kinds show** — f's nave is long, and hubs and deep rooms differ from side rooms.
- [ ] **[SHOULD] Themes keep their character** — g's walls are ice, not rock.

### R.2 — Walking them

- [ ] **[MUST] Every room on foot** — In each of a–l, walk from the spawn to every room
      (case k: in through the mouth, as O.3).
- [ ] **[MUST] Nothing shows through** — Look along walls, up at ceilings and across floors:
      no gaps, no seam of void at a wall's foot or head, no see-through at a door.
- [ ] **[MUST] Floors don't trap or slide** — c's rolling floor walks like a floor: no pits,
      no slope that stops you, no step you catch on.
- [ ] **[MUST] Doors** — Each door meets its corridor flush, the floor level across it, with a
      lintel over it; the room opens out from a straight strip inside it.
- [ ] **[SHOULD] Headroom** — Ceilings come down, but never so low you stoop or clip them.

### R.3 — Corridors, stairs and bridges

- [ ] **[MUST] Corridors match** — In c, corridors wander a little and their ceilings move;
      their ends meet the rooms square. In a they stay ruler-straight.
- [ ] **[MUST] Bridges in a cave** — In j, cross both bridges and look up from below, as V.3:
      the shaft is closed, and the room's ceiling doesn't move around the slot.
- [ ] **[MUST] Stairs in a cave** — In c, stairs walk as in V.2. They stay square.
- [ ] **[SHOULD] Sized for the race** — h's and i's bends are bigger than c's and b's.

### R.4 — Maps, controls and sidecar

- [ ] **[MUST] Map draws walls** — The map (M) draws each room's real shape, and it matches
      the 3D view. The EQ map layers bend with the walls.
- [ ] **[MUST] Controls** — Finish shows for Dungeon and Outdoor dungeon under Graph, and hides
      under Classic and for City and Wilderness.
- [ ] **[MUST] Sidecar** — `layout` has `walls`, and each entry in `layout.rooms` has `style`,
      `shape`, `fill` and `outline` (`null` for a plain room).
- [ ] **[MUST] Pinned seed repeats; blank seed is fresh** — As in W.4.
- [ ] **[SHOULD] Snappy** — 14 rooms take about 6 s; 30 Rough rooms about 32 s.

Known limits (follow-ups in the spec's `archive.md`, not failures here): stairs and bridges
stay square in caves; rough rooms read about
13% narrower than their Box, hewn 7%, built 4%; Classic stays rectangles; built zones are
fully flat, a touch flatter than stock; what's inside rooms (pillars, stalactites) is step 9.
Style measures rest on few built stock zones (Befallen, Kurn's Tower, the Qeynos Catacombs).

### R.5 — In-client check (deferred to M6)

- [ ] **[DEFERRED]** Walking shaped rooms in the RoF2 client needs a takeover install; sharp
      concave corners may snag there. It moves to M6's in-engine smoke load.
