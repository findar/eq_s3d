# P-4 True-layout artifacts — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec).

## When maps are made

Only for an accepted build, after both gates pass ([`generators/pipeline.py`](../../../generators/pipeline.py)
`_write_map_artifacts`). A rejected attempt never gets maps. If tracing fails the build still
passes and the sidecar says `outline_unavailable` or `eqmap_unavailable`.

## The outline ([`generators/mapgeom.py`](../../../generators/mapgeom.py))

`extract_outline(ter, safe_point, ...)`:

1. **Floor faces**: standable triangles, signed so a ceiling never counts.
2. **Floor boundary**: an edge is boundary where floor coverage on one side ends, found by exact
   interval coverage (not by shared-edge topology: box corridors overlap the room floor 2 u inside
   each doorway, so a topological reading would draw a wall across every door).
3. **Classes**: a boundary with wall above is a wall line; with a drop beside it, a ledge.
4. **Merge**: collinear runs within 0.02 u join; angled lines (winding corridors) fold the same
   way. The result doesn't depend on face order (fixed in `0af5124`).
5. **Depth bands**: floors split into at most 4 bands by stacked height; a non-stacked zone is
   one Main band. A room outline's weld (`generators/outline.py` `_weld`) drops a cell left with no area, whose
   fan of opposite windings once put an upward ceiling triangle at ceiling height and read as an extra band
   ([step 78](slices/S-78-district-map/tasks.md), landed in step 79's `ab4f5cc3`).

`with_solids` adds Features and placed models; `outline_summary` goes into the sidecar.

## The EQ map file ([`generators/eqmap.py`](../../../generators/eqmap.py))

- The convention is **negate and swap**: map `(mx, my, mz) = (-y, -x, z)`. It was scored against
  stock maps (all 8 sign and swap candidates, matched within 5 u), and a test pins it. It is its
  own inverse.
- Grammar `L x1, y1, z1, x2, y2, z2, r, g, b` and `P x, y, z, r, g, b, size, text`; we write the
  single-space form, 4 decimals, Windows line endings. The parser accepts the looser stock forms.
- One layer per depth band (`<name>.txt`, `_1`, `_2`, `_3`); `Entrance` and `Boss` labels in the
  band holding their room's floor; ledges take their band's colour. Lines and labels only.
- [`scripts/eqmap_preview.py`](../../../scripts/eqmap_preview.py) overlays a `.txt` on the mesh for a check without the client.

## The SVG map ([`generators/mapview.py`](../../../generators/mapview.py))

`render_map_svg(spec, outline=..., sites=..., props=...)`: the traced outline under the schematic annotations (room boxes
and ids, corridors along their real path, pacing roles, Gates and keys, Districts' hulls and
Thresholds, Sites, POIs, Props). The root carries `data-frame-a/-b/-s` (the world-to-pixel
frame) so the page can place Socket markers. Annotations sit in named groups (`outline`, `sites`, `props`, `districts`, ...) that, since [step 31](../P-7-engaging/slices/S-31-district-races/tasks.md),
the page shows and hides as layers; the page can also draw the EQ-map view. A District label keeps clear of every
other label, at the nearest clear spot in or near its region ([step 152](slices/S-152-labels-apart/tasks.md)), smaller or on two
lines before it leaves the region ([step 303](slices/S-303-small-region-labels/tasks.md)); a room's
labels stack as one block clear of the rest, dropping minor tags in tiny rooms ([step 155](slices/S-155-room-labels/tasks.md)); a depth number takes the nearest clear
spot inside its room, or joins its label block ([step 160](slices/S-160-depth-numbers/tasks.md)). Where Districts' rooms stack,
the upper District owns the spot, its room's edge included ([step 164](slices/S-164-stacked-districts/tasks.md)).
No two District regions overlap (`mapgeom.district_regions`, `_split_shared`): a cell two regions claim goes to the
District whose own room is there, the higher room's where two stack (`DistrictPiece.floors`), else to the first to
reach it growing a cell at a time, a tie to the lower id ([step 67](slices/S-67-map-names/tasks.md),
[step 78](slices/S-78-district-map/tasks.md)).

A District label that can't fit its region pushes the depth numbers aside and, past that, sits off it with a leader
line ([step 309](slices/S-309-district-labels-fit/tasks.md)); 73 of 1308 still do ([P-4-13](OPEN.md#p-4-13)).

## On the page

[`web/src/artifacts.ts`](../../../web/src/artifacts.ts) Files panel: SVG, a 2× PNG drawn by the browser, the `.txt` layers, the
`.eqg`, the sidecar and a bundle zip, from `/api/zones/{zone}/{version}/{file}` (versioned paths,
segments checked with `fullmatch`, HTTP HEAD requests supported). [`web/src/sockets.ts`](../../../web/src/sockets.ts) reads the SVG frame.
