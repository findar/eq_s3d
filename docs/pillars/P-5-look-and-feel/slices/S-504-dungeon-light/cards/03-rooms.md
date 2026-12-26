# 3 — The rooms' lamps as picked

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-504-Req-3](../requirements.md#s-504-req-3) and [S-504-Req-4](../requirements.md#s-504-req-4). The pick is letter b ([`archive.md`](../archive.md), decision 4): a dungeon room's lamp keeps the hue it has, has half the colour, and is as bright to the eye as before. Nothing else about a room's light changes: one lamp a room, where it hangs, how far it reaches, how it fades with depth.

## The rule
For a lamp's colour as the spec stores it today, already cut off at 1:

1. Take the brightest of its three channels, `m`. Move each channel halfway toward `m`. That keeps the hue and halves the saturation.
2. Turn the result down as a whole until it is as bright to the eye as the colour it came from: 0.2126 of the red, 0.7152 of the green and 0.0722 of the blue, summed. It never passes 1.

| Kind of light | Today | With half the colour |
|---|---|---|
| `_WARM` | 1.000, 0.550, 0.150 | 0.763, 0.591, 0.439 |
| `_FIRE` | 1.000, 0.450, 0.120 | 0.704, 0.510, 0.394 |
| `_ARCANE` | 0.700, 0.450, 0.950 | 0.597, 0.507, 0.688 |
| `_COLD` | 0.450, 0.600, 0.850 | 0.531, 0.592, 0.694 |
| `_CAVE` | 0.500, 0.580, 0.720 | 0.541, 0.576, 0.638 |
| `_CRYSTAL` | 0.600, 0.720, 1.000 | 0.667, 0.717, 0.834 |

The owner's sheet was drawn by this rule, in seven rooms; four more levels were drawn the same way since. The pictures stayed as bright as today's within 4 parts in 100, so no other correction is needed ([measured](../design.md#the-colour-of-a-rooms-lamp)).

## How it is today
Read on 2026-12-26. `semantics._apply_regions_and_lights` gives each room of a dungeon with a theme its lamp's colour. A dungeon with no theme keeps what `LayoutGenerator._room_light_rgb` gave it. The entryway's lamp and the fill lights copy the colour of their room's lamp (`builder.room_light_rgb`), so they follow by themselves.

## Done when
- [x] One small function in `generators/semantics.py` holds the rule, with the half as a named constant that says whose pick it is. Both places above use it, and nothing else does.
- [x] A test (`tests/test_room_light.py`, new, quick) checks the function on every colour of `ROOM_TYPES` and `_TINTS`: the hue stays within half a degree, the saturation halves, the brightness stays within a thousandth. It also plans one dungeon with a theme and one without, and finds each room's lamp at half the saturation its kind has.
- [x] A zone with Districts keeps its light, and so do a city and a wilderness: their tests pass unchanged (`test_district_light`, `test_district_purposes`), and their corpus cases don't move. The rooms under the hill of an outdoor dungeon are laid out as a dungeon's, so their lamps change with them.
- [x] A Prop that burns keeps its own colour (`PROP_LIGHT_RGB`): a torch is a fire a player can see.
- [x] Before and after pictures by the page's own light (the brief names the kit): a warren, a mine and a sanctum, looked at and described in the commit body.
- [x] The light stored in the file still matches the page: no corner of two fresh dungeons is off by more than one level of 255 (the check is named in the brief).
- [x] One `Behaviour:` commit. The whole corpus is recorded again, and its body says what moved: lamps, and the light stored in the corners of a dungeon's file ([task 1](01-file.md)).

## Pitfalls
- Leave `_WARM` and the other colours as they are. `_room_light` compares them by value, and a District's room takes its level from the brightest channel of its kind's colour (`_lean_to_purpose`): a softened table would darken every District.
- Soften after the colour is cut off at 1, not before. The lava tint passes 1, and the sheet was drawn from the stored colours.
- `test_deep_climax` compares a lamp with `_room_light_rgb` itself, so soften inside that function, for a dungeon only.

## Result

✔ 15c3b479 · recorded 0d4f9185, 5c2f49b5 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
