# 1 — Decorations show their pictures

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-509-Req-1](../requirements.md#s-509-req-1). The page draws a decoration with the pictures it has in its pack.

## What there is
`exporters/gltf/preview.py` (`_flat_colours`) gives every decoration one plain colour a corner, its picture's mean, and joins all of them into few meshes. The EverQuest export already writes the pictures.

## Done when
- [x] A decoration in the preview `.glb` wears its own picture at its own place on it, cut-outs cut out; one with no picture stays as it was. Trees, Sites and ladders are drawn as they are now.
- [x] One picture is in the file once, however many decorations wear it, and decorations of one material stay joined: draw calls rise by about the number of materials, not of decorations. The file's size and the draw calls of three furnished dungeons (20 rooms, `decor=dense`), before and after, in the commit.
- [x] The page lights them as it lights the rooms, and Focus, the overlays and the room names work as before. Looked at on the page in a furnished dungeon with `packs/wildenza_psx`.
- [x] `python scripts/equiv.py check`: only cases with decorations differ; re-recorded, with the pins. An undecorated build's files are the same bytes.
- [x] A test for the pictures and one for the sharing, on a build that exists.

## Pitfalls
- The page runs the same Python in the browser: no library that isn't there, and no loop over corners in Python.
- A build made with EverQuest's own props (`stock_`) is never exported: `left_out` keeps that.

## Result
✔ 629d0118b · 89 passed (test_decor_builds, test_glb_textures); gate and full: lead batch
