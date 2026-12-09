# Step 370: View lights

[Step 370](../pillars/P-7-engaging/slices/S-370-view-lights/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-370-Req-1](../pillars/P-7-engaging/slices/S-370-view-lights/requirements.md#s-370-req-1) and
[S-370-Req-2](../pillars/P-7-engaging/slices/S-370-view-lights/requirements.md#s-370-req-2). It comes from
[P-7-156](../pillars/P-7-engaging/OPEN.md#p-7-156): in [363.3](S-363-entry-light.md#3633-the-caves-wall-props) the
props by the cave's walls read dark in the 3D view, though the room's own light reaches them in the game.
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-370-view-lights/cards/03-look.md)).

## What changed

**The zone's own lights light the 3D view.** Before, the 3D view lit everything with one sun, a fill light and a dim
glow from all sides, and showed the zone's lights only as balls. Now the 8 zone lights nearest you shine for real, in
their own colours, out to their reach. As you fly, the view picks the nearest 8 again.

**Less sun under a roof.** In a dungeon the sun and fill light are turned down, so the rooms' own lights carry the
room. A wilderness, an outdoor dungeon and a city keep their sun.

**Props take light.** The props, trees and Site models were drawn as if made of metal, so light hardly showed on
them and they read near black away from the sun. That was the real cause of the dark props. Now they take light like
the walls and floors. Trees and Sites outdoors read in their own colours too.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). The **Lights** overlay still shows the balls; untick it to see
the rooms without them. The lights shine whether it is ticked or not.

## 370.1 The cave's wall props

Your cave from [348.2](S-348-hanging-props.md#3482-your-cave-from-1102), crystal grotto `room_4`. Its light is pale
blue and reaches every prop in the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)

- [ ] **[MUST]** Do the crystals and rocks by the walls look like crystal and rock, not black shapes?
- [ ] **[MUST]** Is the room lit a little blue, the colour of its light ball?
- [ ] **[SHOULD]** Fly around the room. Do the props stay lit on the side that faces the room's light?

## 370.2 A plain dungeon's first room

Seed 1, `room_0`. Its light is warm orange.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_0)

- [ ] **[MUST]** Are the floor and walls near the light ball lit warm orange?
- [ ] **[MUST]** Is the room still easy to see, not too dark to read?
- [ ] **[SHOULD]** Untick **Focus** and fly down a hall into the next room. Does that room light up in its own colour as
  you get near?

## 370.3 Outdoors keeps its sun

An outdoor dungeon with trees and Sites.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** Is the ground lit by the sun as before?
- [ ] **[SHOULD]** Do the trees read green, not near black?

## Known, not this step

- **Only the 8 nearest lights shine.** A light farther away goes dark until you come near. Seen from far off, a room
  may look darker than it will when you stand in it.
- **A face turned away from every light stays dim.** A big rock whose side faces away from the room's light reads dark
  on that side, as it would in the game.

## Reference

<details>
<summary>How it works and the measurements</summary>

- [`web/src/scene.ts`](../../web/src/scene.ts): `nearestZoneLights` picks the sidecar's lights by how far the camera
  stands outside each one's reach (0 inside it), then by distance; at most `ZONE_LIGHTS_MAX` (8). A fixed pool of 8
  `PointLight`s is made once, so the light count never changes and no shader recompiles as you fly; the pool refills
  when the camera has moved 12 u. Each light is the ZON light's colour times `ZONE_LIGHT_INTENSITY` (2.0; the sun is
  1.6), decay 0, cut off at the light's radius (three's smooth window from the middle to nothing at the reach).
- `skyLevels`: a dungeon's ambient, sun and fill are 1.1, 0.45, 0.25 (outdoors 1.4, 1.6, 0.6).
- `dielectricDefaults`: the GLB's meshes with no material (decor, Sites, trees; `core/eqg.py` `_extra_trimesh`) load
  with GLTFLoader's default material, metalness 1. A metal gets no diffuse light, ambient included. They are set to
  metalness 0, as the terrain's own materials are.
- Frame time at the default view (headless Chrome, RTX 3070 Ti, 1000 x 802; ms per frame, median of 9 reps, three
  rounds; the machine was busy with other test runs, so the numbers are noisy):

| | Before | After |
|---|---|---|
| Plain seed 1 | 3.12 / 3.05 / 2.09 | 2.33 / 2.93 / 3.50 |
| Cave seed 17 | 2.56 / 1.87 / 2.09 | 2.78 / 1.77 / 2.41 |

</details>
