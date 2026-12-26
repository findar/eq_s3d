# Archive — S-504 The light of a dungeon

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `795c848b`, `f7ea6435`, `44549a11`, merged in `7011ffea` | A dungeon's file holds the light the page shows: a colour for each corner of its walls and of every object in it. Its lamps stand where the client reads them. Three fresh levels were read back: no corner is more than half a level of 255 off the page, and all 51 lamps are in place. The glTF gives a lamp the page's colour |
| 3 | `15c3b479`, merged in `b07763cd` | A dungeon room's lamp has half the colour its kind of room names, the same hue, and is as bright to the eye: the stone's own colour shows |
| 7 | `772ade6a`, `991633de`, merged in `e5530568` and `2328aa38` | A level opens without lamp markers and room names, as a player sees it. A link to one room shows that room's name, small and near the ceiling |

## Decisions

1. The file is made to match the page, not the page the file: every look so far was judged on the page (the lead, 2026-12-25).
2. All of a dungeon's light is stored in the corners, in a `.lit` named after the terrain's file, and its lamps light only what moves. Live lamps would reach a wall three at a time, by the client's own choice of three; the stored sum is the page's, and is what nearly every real zone has (the lead, 2026-12-26). This replaces a version 3 terrain with its light in the vertices, which rested on a wrong reading: that colour is a tint.
3. Our own `.zon` now holds its lamps as the client reads them (turned, `LIT_` or `LIB_`, sRGB): a test that
   compares them with a spec's reads them back with `scene_lamps` in `tests/test_file_light.py` (task 1).
4. A room's lamp is letter b of [five](cards/02-pick.md): the hue it has, which tells the kind of room, at half its colour and as bright as before. The rule is in [card 3](cards/03-rooms.md). The lead had put forward a white lamp with a torch at the door; the owner chose the light nearest to today's (2026-12-26).
5. The page opens a level without lamp markers and room names, and a link to one room still shows that room's name (the owner, 2026-12-26).
6. The rooms under the hill of an outdoor dungeon are dungeon rooms: their lamps have half the colour too (the lead, 2026-12-26). The same room should look the same whatever stands over it.

## Follow-ups

- Outdoors and in cities the export has no stored light either, so by the client's program their ground gets no sun: [P-3-36](../../../P-3-rof2-eqemu/OPEN.md#p-3-36), parked, since the first release is dungeons only.

## Notes
