# Step 363: Entry light

[Step 363](../pillars/P-7-engaging/slices/S-363-entry-light/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-363-Req-1](../pillars/P-7-engaging/slices/S-363-entry-light/requirements.md#s-363-req-1) and
[S-363-Req-2](../pillars/P-7-engaging/slices/S-363-entry-light/requirements.md#s-363-req-2). It comes from two
open items: the [step 346](S-346-entryways.md) entryway has no light, and your look at
[348.2](S-348-hanging-props.md#3482-your-cave-from-1102) found "the thing on the wall which looks weird" reading dark.
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-363-entry-light/cards/03-look.md)).

## What changed

**A light where you land.** In the real dungeons, most zone-ins have a light close by: in 27 of 35 the spot where you
land is inside a light's reach. Now every entryway has one too. It hangs over the middle of the passage, a few steps
from where you land toward the first room, a little over head height. It has the first room's colour and reaches about
70 units, like the real ones.

**A light over props no light reaches.** If a room has props that no light reaches, the room gets one more light over
them, in the room's own colour. This was rare: one room in the 90 zones we built (raced seed 2003, `room_11`).

**What this does not change in the 3D view.** The 3D view does not light the zone with these lights. It lights
everything with the same sun and fill light, and shows each zone light as a small coloured ball with a faint wire ball
for its reach (the **Lights** overlay). So in the 3D view you check that the ball is there. In the game the light is
real. The dark prop from 348.2 was already inside its room's light: it looked dark in the 3D view because the sun
didn't reach its side (see "Known, not this step").

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Keep **Lights** ticked under **Overlays**. Click **Map** to
find the entryway: the thin passage that leaves `room_0` and ends in a dead end.

## 363.1 A human entryway's light

Seed 1: a Z passage off `room_0`'s south wall. You land about 40 u from its dead end. The light is 20 u further on,
toward `room_0`.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Fly into the passage near its dead end. Is there a light ball over the passage, a little way in from
  the dead end?
- [ ] **[MUST]** Is the ball inside the passage, under its ceiling and between its walls?
- [ ] **[SHOULD]** Is it the same colour as the ball in `room_0`?

## 363.2 A giant's entryway's light

Seed 2001 (raced, fortress:giant + warren:goblin): the wide Z passage off `room_0`'s west wall. The light hangs higher
here (33 u over the floor), as a giant's passage is taller.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2001&generate=1)

- [ ] **[MUST]** Near the passage's dead end, is there a light ball over the middle of the passage?
- [ ] **[MUST]** Is it under the ceiling, not buried in it?

## 363.3 The cave's wall props

Your cave from [348.2](S-348-hanging-props.md#3482-your-cave-from-1102), crystal grotto `room_4`. Its own light, in the
middle of the room, reaches every prop in it, the ones by the walls too. The entryway's light is by the landing, south
of `room_0`.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)

- [ ] **[MUST]** In `room_4`, does the faint wire ball of the room's light take in the props by the walls?
- [ ] **[MUST]** Do the props by the walls look like rock and crystal, not black shapes?
- [ ] **[SHOULD]** Is there a light ball in the cave's entryway, near its dead end?

## 363.4 In the game

- The link: build the zone from the 363.1 link, then the 363.3 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, is the passage around you lit, not pitch dark?
- [ ] **[SHOULD]** In the cave's `room_4`, do the props by the walls show their colours?

## Known, not this step

- **The 3D view doesn't light the zone with its lights.** It shows them as balls. A prop whose side faces away from the
  view's sun stays dark there whatever lights the zone has. Lighting the 3D view by the zone's lights is a follow-up in
  the step's [archive](../pillars/P-7-engaging/slices/S-363-entry-light/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D view or the game yet.** The checks above are what the measurements say.

## Reference

<details>
<summary>How it works and the measurements</summary>

- The entry light: [`generators/builder.py`](../../generators/builder.py) `entry_light`, written into the ZON after the
  rooms' own lights as `entry_light`. On the passage's centreline `ENTRY_LIGHT_AHEAD` (20 u) on from the landing toward
  the room, `ENTRY_LIGHT_UP` (1.6 H) over the floor and at least 1 H under the ceiling, reach `ENTRY_LIGHT_RADIUS`
  (70 u), the first room's colour.
- The fill lights: `fill_lights`, after the Props' own lights, as `decor_fill_<n>`. A Prop's middle (halfway up what it
  spans) out of every light's reach gets a light over the ones within 70 u of it, at their middle, at least 1 H over
  the floor and under 3/4 of the room's height, reaching the farthest by 5 u (50 u at the least). A ZON light only,
  never collision.

Stock, 36 Classic to PoP dungeons on `.s3d` (their `lights.wld` point lights), each one's main landing (step 346's
survey):

| | Stock |
|---|---|
| Landings in a light's reach | 27 of 35 |
| The nearest light, landings in reach (p25 / p50 / p75) | 12.4 / 24.9 / 38.8 u away |
| Its height over the floor | 6.7 / 9.8 / 14.7 u (Kael, giants: 44.7) |
| Its reach | 60 / 70 / 75 u |
| Lights reaching the landing | 2 / 4 / 5 |
| Chambers no light reaches | 324 of 2093 (15%); none in 23 of 36 dungeons |

Built with `main.py generate`, Decor normal (plain: graph, moderate, 12 rooms; raced: the same with fortress:giant +
warren:goblin intrusion; cave: the cave theme), before (master `e91d1e82`) and after:

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 | Cave, seeds 1-40 |
|---|---|---|---|
| Entryways | 40 | 10 | 36 |
| Landing in a light's reach, before / after | 16 / 40 | 0 / 10 | 1 / 36 |
| Rooms with props | 381 | 94 | 168 |
| Rooms with a prop out of every light, before / after | 0 / 0 | 1 / 0 (2003 `room_11`, 2 props) | 0 / 0 |
| ZON lights, before / after | 1360 / 1400 | 1631 / 1642 | 200 / 236 |

Seed 1: the landing (-63.5, -216.8, 5), the light (-63.5, -196.8, 9), 20.4 u apart. Seed 2001: the light 33 u over
the floor, 34.4 u from the landing. Cave seed 17: the light 19.7 u from the landing; `room_4`'s own light (reach
132.7 u) already reached all its props before.

</details>
