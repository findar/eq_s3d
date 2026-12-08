# Step 342: Look focus

[Step 342](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/tasks.md) is part of
[P-6, Iterative feedback](../pillars/P-6-iterative-feedback/PLAN.md). It answers what you asked on 2026-12-07: "if
the purpose is to display a singular room generated item could we display it that way?", for
[S-342-Req-1](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/requirements.md#s-342-req-1),
[S-342-Req-2](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/requirements.md#s-342-req-2) and
[S-342-Req-3](../pillars/P-6-iterative-feedback/slices/S-342-look-focus/requirements.md#s-342-req-3).

## What changed

A look link can now end with `focus=` and the name of a room, a corridor or a pool (or a spot). The page still
builds the whole zone, since the joins between rooms are what a look so often checks, but it starts you in that
room with the rest hidden: no other rooms, no other room names, no light or water boxes. Two boxes under
**Overlays** bring things back: **Focus** off shows the whole zone, **Show neighbours** shows the rooms joined to
it. There is also a gallery page that shows one thing, like the lava cracks, cut out of many different zones side
by side. And the look links waiting on you can be built ahead, so they open at once.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 342.1 A focus link starts in one room

The build of [314.1](S-314-breach-entry.md): a giant fortress broken into by a goblin warren. The link names
room_2, the room the goblin tunnel breaks into.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_2)

- [ ] **[MUST]** Do you start inside room_2, looking into it, with only the "room_2" name showing?
- [ ] **[MUST]** Look out through a doorway. Is the room past it hidden (dark), not drawn?
- [ ] **[MUST]** Under **Overlays**, tick **Show neighbours**. Do the rooms joined to room_2 come back, with
      their names?
- [ ] **[MUST]** Untick **Focus**. Does the whole zone show again, every room and name?
- [ ] **[SHOULD]** After the zone loads, does the address bar still end with `focus=room_2`, so a reload opens
      the same way?
- [ ] **[SHOULD]** Change the link's end to `focus=room_99` and open it. Does the whole zone show, with a
      yellow note saying there is no room_99?

## 342.2 A lava crack, on its own

A lava forge. The link names lava_6, a lava pool, instead of a room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=2&generate=1&focus=lava_6)

- [ ] **[MUST]** Do you start looking at the lava, with its room around it and the rest of the zone hidden?
- [ ] **[MUST]** Is the view clear: no room names, no light balls and no see-through red boxes over the lava?

## 342.3 The lava crack gallery

Lava cracks (fissures) from many lava forge zones, side by side. Each tile is one room cut out of its own whole
zone, with the ceiling off so you look in from above.

- Open <http://localhost:5180/?gallery=fissure_lava_forge> (the lead makes it with
  `python scripts/feature_gallery.py fissure --theme lava_forge --seeds 1-40 --max 12`).

- [ ] **[MUST]** Do you see a grid of tiles, each a room with a glowing crack in its floor, turning slowly?
- [ ] **[MUST]** Drag a tile. Does it turn with your mouse?
- [ ] **[MUST]** Click a tile's name (seed and room). Does a new tab open the whole zone, starting at that crack?
- [ ] **[SHOULD]** Is it quicker to compare the cracks here than by opening each zone?
- [ ] **[SHOULD]** Do the same with the temple basins: <http://localhost:5180/?gallery=basin_temple>.

## 342.4 A waiting look link opens at once

The lead builds every look link waiting on you ahead (`python scripts/warm_looks.py`, after the server restarts).
Then a link opens as fast as the page can load it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)
  (the [323.1](S-323-spring-curve.md) build)

- [ ] **[MUST]** Does the zone show in a second or two, not after the usual wait?
- [ ] **[MUST]** Is it the same zone as before: seed 17, 30 rooms, the water column on corr_15?
- [ ] **[SHOULD]** Change the seed in the link to 18 and open it. Does that one take the usual time (it was not
      built ahead)?

## Known, not this step

- The gallery tiles are plain cut-outs: water does not ripple, and where the ground fades from one texture to
  another the tile shows only the first texture. Open the tile's link to see the room as it really looks.
- A link built ahead is only kept until the server's code changes; after a restart on new code, the lead runs the
  warm again.

<details>
<summary>Reference</summary>

Code: `web/src/address.ts` (`focus`, `parseFocus`), `web/src/scene.ts` (`focusView`, `roomBox`, `setFocus`),
`web/src/panel.ts` (`makeFocusToggles`), `web/src/gallery.ts`, `scripts/feature_gallery.py`,
`scripts/warm_looks.py`, `server/app.py` (`warm_key`, `warm_answer`, `get_gallery`).

A focus keeps drawn what lies in its box: a room's outline bounds from 80 u under its floor to 260 u over it, cut
just under a room stacked over it and half way to one under it. A corridor's box spans its two rooms' middles
plus 60 u; a pool's is its room's grown over the pool; a point's is 150 u round it. The camera starts south of the
thing, 40 u over its floor, tilted down to it.

The warm key: the resolved plan (a blank decor counted as the default), the Rim, trees and Sites, the seed and
stage seeds, the Textures choice and override, and the server's source fingerprint. Only a new zone with a pinned
seed is kept or answered.

Tests: `tests/test_look_focus.py`, `tests/test_feature_gallery.py`, `tests/test_warm_looks.py`.

</details>
