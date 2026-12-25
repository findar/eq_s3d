# 4 — Four sheets of five colours

Index entry: [`tasks.md`](../tasks.md) task 4. No code of the generator changes.

## Goal
[S-500-Req-4](../requirements.md#s-500-req-4): four sheets the owner can pick from.

## What there is
- **The temple's floor** was drawn on 2026-12-25: `temple.png` in `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\colours\`, by `sheets_.py` there (read, don't change; `asked_keep.json` holds the colours to ask for). Its candidates stay as they are: a ochre sandstone in running slabs (112,94,68); b today's marble, dimmed (116,110,100); c dark red basketweave (90,60,48); d grey-green squares (76,84,68); e worn flagstones (102,90,72).
- **The sunken ruin** has none yet: its floor is polished sand stone (172,136,98) and its walls are grey-green rock. The judges' words: polished marble in a raw cave, stopping dead at the rock with no border.
- **The ice keep's rock floor** has none yet: it is the shared rock, 31 darker than the ice beside it. The judges' words: a choppy dark sea, or ash, with no snow drift, rubble or broken ice between.
- **Door frames in rock**: `frame_choices_mock.png` in `..\steps_frames\` has today's and four choices for the lava forge.

## Done when
- [x] `candidates/colours.py` redraws all four sheets on current master: from a built zone, swapping pictures in memory ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)), never by building the zone again.
- [x] **The sunken ruin's floor**, five that differ in kind as well as colour, for a drowned temple: for example dark wet slate, grey-green flags, black silted stone, pale worn limestone dimmed, the wall's rock laid as paving. None is polished.
- [x] **The ice keep's rock floor**, five: for example packed snow over rock, grey ice with cracks, pale frozen gravel, the wall's own ice, dimmer, and today's rock under frost.
- [x] Each of these floors is within 9 in hue and 20 in lightness of its wall (Lab), as real dungeons are.
- [x] **The frame of a door in rock**, five, on the lava forge and the sunken ruin side by side: timber; sandstone; the wall's own colour in dressed blocks; a neutral dark grey; and one of your own.
- [x] Each sheet has six rows, five lettered a to e and today's, each row two or three views from the same places a player can stand at: a room, a passage, and for the frames the door close up. Letters are large.
- [x] Joints are drawn as [task 7](07-pictures.md) will make them, a darker shade of the stone, on every row but today's.
- [x] A table in your report: each candidate's mean colours, the hue and lightness gaps between floor, wall and roof, and which you would pick and why. Hold each beside the other themes: none may look like the tomb, the fortress or the cave.

## Pitfalls
- Classic EverQuest pictures are dark, quiet and low in detail. A bright or strongly coloured floor fails that.
- Client pictures never go into the repository or a sheet.

## Result

✔ 7afe9393 · hygiene 21 passed; no code a test reads changed · temple e, kept as drawn on 2026-12-25, looks like the fortress floor
