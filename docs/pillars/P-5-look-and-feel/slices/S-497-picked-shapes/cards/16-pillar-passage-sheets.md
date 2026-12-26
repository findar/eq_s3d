# 16 — Five pillars, and five ways to break up a long passage

Index entry: [`tasks.md`](../tasks.md) task 16.

## Goal
[S-497-Req-4](../requirements.md#s-497-req-4) for a hall's pillars and a long built passage, drawn as [the blocks and rails](08-blocks-rails.md) were. [`candidates/blocks.py`](../candidates/blocks.py), `rails.py` and `stage.py` are the pattern, and most of what you need is in them.

## What there is
- **Pillars.** A built hall's pillar is a plain box or an eight-sided shaft, 9 or 12 u wide, floor to roof, in the wall's brick, with no foot or head; its corners cut the bricks to slivers and the floor cuts its lowest course. A rock pillar is a column with upright sides. Judges marked the built ones in 9 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md) ("look like leftover pieces of wall") and the rock ones, all at once, in 3 ("with no spread at head or foot").
- **Passages.** A built passage is one brick picture and one floor picture from end to end. Judges called two empty at once: bare brick from end to end, with "no band, pilaster, niche or change of floor".
- **Tunnels in raw rock.** The level stretches of a passage that climbs by stairs are cut square in rock too (its passages without stairs have uneven walls). In [a trial](../../../../../acceptance/RESULTS-2026-12-26-trial.md) both pictures of a mine's were marked at once: "flat upright walls, flat ceiling, flat floor and nothing along the way".
- **The zones.** Five whose stone is settled: `python main.py generate --zone-type dungeon --layout graph --rooms 16 --size medium --dungeon-theme <theme> --decor none --seed <seed> --output <base>/<theme> ev_<theme>` at seeds 1451208788 (fortress), 211218259 (wizard's lair), 2007696571 (temple), 1314087038 (lava forge) and 956732421 (ice keep). `stage.zone_of` looks for `<base>/<theme>/*/v1/ev_<theme>.eqg`. The tunnel is in a sixth, the mine delve at seed 971833832, whose stone comes with [step 496](../../S-496-theme-materials/tasks.md)'s task 3: it is for the passages only. The five hold 108 pillars, 86 of them built (50 square of 9 u, 26 square of 12 u, 10 eight-sided) and 22 of raw rock or ice, in rooms 22 to 60 u high.

## Done when
- [x] **Five pillars**, in `candidates/pillars.py`, that differ in kind: for example a foot course and a cap in cut stone round today's body; whole dressed stones up the four corners with brick between; a stepped foot and a stepped cap; a body wholly of large cut blocks; a cap that spreads to carry the roof. Each is also drawn for raw rock and ice, where it has no laid stones: wider at foot and head, unevenly. Say which make no sense there, or on eight sides, and leave those out.
- [x] A pillar is built from its outline (square, eight-sided or uneven, 6 to 18 u across), its height (15 to 60 u) and what it wears. Up to 9 u over the floor nothing stands out of the outline by more than 0.5 u; above that it may by up to 1.5 u. The body may stand inside the outline by up to 1.5 u: that is where a spreading foot comes from. No brick or stone on it is cut to a sliver, at a corner, the foot or the head.
- [x] At most 70 triangles, not counting the rows a tall side is cut into (`WALL_ROW`) nor the two hidden ends. On eight or nine corners that is one foot and one head with flat ledges (`ledges_as_rings=False` in `blocks.stacked`: 60 and 68) or a splayed foot and head (48 and 54); two steps at each end fit a square pillar only (48).
- [x] **Five passages**, in `candidates/passages.py`, for one 15 to 18 u wide with a level run over 90 u: for example the doorway's stone frame repeated about every 48 u; flat piers of cut stone on both walls; a beam of timber or stone across the roof on brackets; a band of cut stone along each wall at 4 u; a paved strip of another stone down the middle. Nothing narrows the way by more than 3 u or hangs lower than 12 u. At most 120 triangles for each 48 u of passage.
- [x] Each passage is also drawn in raw rock, in timber where a built one has cut stone (the owner's rule for rails): pit props, for example, two posts and a cap beam about every 24 u. Say which of the five make no sense there, and leave those out.
- [x] Each is drawn in the same places from the same point a player can stand at. Pillars: the fortress's `room_12`, the wizard's lair's `room_11`, the temple's `room_15`, the ice keep's `room_1` and the lava forge's `room_13`. Passages: the fortress's `corr_5` (level for 131 u at z 85.3: the one judges marked), the wizard's lair's `corr_9` (181 u at z -192) and the temple's `corr_9` (a straight leg of 155 u at z 105.5); in raw rock the mine's `corr_6` (87 u at z -84.8), from (412.1, 66.6, -79.3) toward (392.1, 66.6, -80.9), where the judge stood.
- [x] Two sheets in your scratch folder, drawn with `still.stand`, `still.draw` and `stage.sheet` (no browser): the five, lettered a to e, and today's.
- [x] `python candidates/pillars.py --check --base <base>` and the same for `passages.py` find nothing over every pillar of the five zones and every level run over 60 u of the six: no face turned the wrong way, no open edge, no size over its limit. The counts are in the commit body. `python -m pytest tests/test_hygiene.py -q -n 0` passes.
- [x] Your report says which of each you would pick and why, which existing picture each part wears, and whether any needs a picture nobody has painted.

## Pitfalls
- A pillar's `height` in the spec is 0: it runs from the floor to the roof, and the build uses `room.height`. Give `blocks.todays` a copy of the feature with the room's height, or it leaves today's pillar standing inside yours.
- A rock or ice roof slopes: over one pillar it is 2 to 6 u under the room's height. Find the roof over the pillar's outline (`still.cast`, straight up), hang the head from its lowest point, and run the shaft on through it. Close the solid at both ends, or let the check off at the roof as `blocks.py` does at the floor.
- The three passages start or end at a stairwell, which `corridor_route` counts in the leg, so `still.views` gives no picture of them: give `still.stand` the level end's height.
- A picture on a thin part must be sized for it. That is the fault the rails had.
- The door frame's picture is a sheet of strips ([`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json)): use one strip, not a cut through several. `Stone.side` in `blocks.py` runs down the whole sheet: in the fortress's every third course is then a short one with a sliver 21 dots high under it, which hardly showed on a low block and will on a pillar. Give each course its own faces in one strip, or make the big blocks one or two courses to a face, and count the triangles that costs.
- `stage.py` adds and removes faces; it cuts none. A strip in the floor or a band flush with the wall needs the passage's own floor or wall faces taken out and laid again beside it; anything that stands out is a closed solid (`rails.loft`).
- Low poly: the game's own pillars are boxes and eight-sided shafts with a wider foot and head.
- Look at the sheets yourself before you report, at full size.

## Result

✔ 64cb4d6c · hygiene 21 passed; no suite needed (no generator code). Sheets in `output/picks/`: `pillars_sheet.png`, `passages_sheet.png`.
