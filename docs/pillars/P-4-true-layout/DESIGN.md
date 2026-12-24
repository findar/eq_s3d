# P-4 True-layout artifacts — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

This is how the maps are made today. It was checked against the code at master `c282884` (2026-12-21, after re-architecture phase 4).

## When maps are made

Maps are made only for an accepted build, after both gates pass ([`generators/pipeline.py`](../../../generators/pipeline.py)
`_write_map_artifacts`). A rejected attempt never gets maps. If tracing fails, the build still
passes and the sidecar says `outline_unavailable` or `eqmap_unavailable`.

## The outline ([`generators/mapgeom.py`](../../../generators/mapgeom.py))

`extract_outline(ter, safe_point, ...)` traces the build scene's world mesh
(`ShippedMesh(result.scene.world)` in the pipeline), in these steps:

1. **Floor faces**: standable triangles, signed so a ceiling never counts.
2. **Floor boundary**: an edge is a boundary where floor coverage on one side ends. It is found by exact
   interval coverage, not by shared-edge topology: box corridors overlap the room floor 2 u inside
   each doorway, so a topological reading would draw a wall across every door.
3. **Classes**: a boundary with a wall above it is a wall line; one with a drop beside it is a ledge.
4. **Merge**: collinear runs within 0.02 u join, and angled lines (winding corridors) fold the same
   way. The result doesn't depend on face order (fixed in `0af5124`).
5. **Depth bands**: floors split into at most 4 bands by stacked height, and a zone with nothing stacked is
   one Main band. A room outline's weld (`generators/outline.py` `_weld`) drops a cell left with no area. Such a cell's
   fan of opposite windings once put an upward ceiling triangle at ceiling height, which read as an extra band
   ([step 78](slices/S-78-district-map/tasks.md), landed in step 79's `ab4f5cc3`).

`with_solids` adds Features and placed models, and `outline_summary` goes into the sidecar.

## The EQ map file ([`generators/eqmap.py`](../../../generators/eqmap.py))

- The convention is negate and swap: map `(mx, my, mz) = (-y, -x, z)`. It was scored against
  stock maps (all 8 sign and swap candidates, matched within 5 u), and a test pins it. It is its
  own inverse.
- The grammar is `L x1, y1, z1, x2, y2, z2, r, g, b` and `P x, y, z, r, g, b, size, text`. We write the
  single-space form with 4 decimals and Windows line endings. The parser also accepts the looser stock forms.
- There is one layer per depth band (`<name>.txt`, `_1`, `_2`, `_3`). The `Entrance` and `Boss` labels go in the
  band that holds their room's floor, and ledges take their band's colour. The file holds lines and labels only.
- [`scripts/eqmap_preview.py`](../../../scripts/eqmap_preview.py) draws a `.txt` over the mesh, so you can check it without the client.

## The SVG map ([`generators/mapview.py`](../../../generators/mapview.py))

`render_map_svg(spec, outline=..., sites=..., props=...)` draws the traced outline under the schematic annotations: room boxes
and ids, corridors along their real path, pacing roles, Gates and keys, Districts' regions and
Thresholds, Sites, POIs and Props. A District's label names its Purpose in the page's plain words (`district_label`,
`plain_words`), and its shape is a region traced round its own rooms and corridors, not a convex hull
([step 45](slices/S-45-map-labels/archive.md)). When the build's outline trace fails, the pipeline says so
(`outline_missing`): the map keeps every layer that needs no outline and carries a note that the walls are missing. The root carries `data-frame-a/-b/-s` (the world-to-pixel
frame), so the page can place Socket markers. Annotations sit in named groups (`outline`, `sites`, `props`, `districts`, ...),
and since [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md) the page shows and hides them as layers. The page can also draw the EQ-map view.

Labels keep out of each other's way:

- A District label sits at the nearest clear spot in or near its region, clear of every other label
  ([step 152](slices/S-152-labels-apart/tasks.md)). It gets smaller, or goes on two lines, before it leaves the region
  ([step 303](slices/S-303-small-region-labels/tasks.md)).
- A room's labels stack as one block clear of the rest, dropping minor tags in tiny rooms ([step 155](slices/S-155-room-labels/tasks.md)).
- A depth number takes the nearest clear spot inside its room, or joins its label block ([step 160](slices/S-160-depth-numbers/tasks.md)).
- Where Districts' rooms stack, the upper District owns the spot, its room's edge included ([step 164](slices/S-164-stacked-districts/tasks.md)).

No two District regions overlap (`mapgeom.district_regions`, `_split_shared`). A cell two regions claim goes to the
District whose own room is there, to the higher room's where two stack (`DistrictPiece.floors`), and otherwise to the first one to
reach it while growing a cell at a time, with a tie going to the lower id ([step 67](slices/S-67-map-names/tasks.md),
[step 78](slices/S-78-district-map/tasks.md)).

The Map's key lies over no room, corridor or label (on a busy map it goes beside the zone and the map grows wider), and
it names each District beside its colour ([step 375](slices/S-375-map-key/tasks.md)). On a districted map each room is
filled with its District's colour, and a busy map's labels stay apart and inside their rooms where they fit
([step 378](slices/S-378-district-fill/tasks.md)).

A District label that can't fit its region pushes the depth numbers aside. If that isn't enough, it sits outside the region
with a leader line ([step 309](slices/S-309-district-labels-fit/tasks.md)); 73 of 1308 still do ([P-4-13](OPEN.md#p-4-13)).

## On the page

The Files panel ([`web/src/artifacts.ts`](../../../web/src/artifacts.ts)) offers the SVG, a 2× PNG drawn by the browser, the `.txt` layers, the
`.eqg`, the preview `.glb` and the sidecar, from `/api/zones/{zone}/{version}/{file}`. The paths are versioned, each
segment is checked with `fullmatch`, and HTTP HEAD requests work. [`web/src/sockets.ts`](../../../web/src/sockets.ts) reads the SVG frame. An Export's bundle zip is listed in the Export row ([`web/src/exportrow.ts`](../../../web/src/exportrow.ts)).
