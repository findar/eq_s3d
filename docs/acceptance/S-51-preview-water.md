# Step 51: Water in the preview

[Step 51](../pillars/P-5-look-and-feel/slices/S-51-preview-water/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md). Waiting on the user's look
([task 3](../pillars/P-5-look-and-feel/slices/S-51-preview-water/cards/03-look.md)).

## What changed

Water in the 3D view used to be a flat blue sheet, so a flooded room or a river looked like painted floor
([P-5-12](../pillars/P-5-look-and-feel/OPEN.md#p-5-12)). Now the water is see-through, so you can see the floor under
it. It has small ripples that drift slowly, and the light shines off it. This is only in the browser: the zone file
the game loads is the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Fly down close to the water and look at it from a low angle,
then from straight above.

## 51.1 A flooded room

A sunken ruin with flooded rooms. Water stands about knee to waist deep over the floor of each flooded room
([step 24](../pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/tasks.md)). Click **Map** to find them: they are
the rooms with water over the floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_theme=sunken_ruin&room_count=14&seed=5&generate=1)

- [ ] **[MUST]** Does the water in a flooded room look like water, not like a blue floor?
- [ ] **[MUST]** Can you see the floor under the water?
- [ ] **[MUST]** Do the ripples move slowly when you hold still?
- [ ] **[SHOULD]** When you look across the water at a low angle, does the light shine off it?
- [ ] **[SHOULD]** If you go down under the water and look up, can you still see the water's surface?
- [ ] **[SHOULD]** Does the water still look right where it meets the walls and the doorways?

## 51.2 Outdoor water

A small wilderness with a river along its east and south sides. The river lies past the edge of the area you can walk,
so fly up over the edge to see it. The generator makes rivers, not lakes, so this is the outdoor water to look at.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=E:river,S:river&seed=3&generate=1)

- [ ] **[MUST]** Does the river look like water, not like a blue floor?
- [ ] **[MUST]** Can you see the river bed under the water near the bank?
- [ ] **[MUST]** Do the ripples move slowly?
- [ ] **[SHOULD]** Does the light shine off the river when you look along it?
- [ ] **[SHOULD]** Do the ripples look the right size for a river (not huge waves, not tiny dots)?

## Known, not this step

- Where a flooded room's water meets a doorway, it may look like a sheet hanging in the opening: that is step 24's
  follow-up ([step 24 archive](../pillars/P-5-look-and-feel/slices/S-24-flooded-rooms/archive.md#follow-ups)).
- On some seeds the river bank sits below the water ([P-5-13](../pillars/P-5-look-and-feel/OPEN.md#p-5-13)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The GLB's water | material `liquid_water`: alphaMode BLEND, base alpha 180/255, roughness 0.2, two-sided; the image is still the packed DDS ([`core/eqg.py`](../../core/eqg.py) `PREVIEW_WATER`) |
| The viewer's water | [`web/src/water.ts`](../../web/src/water.ts): a 256 px tileable ripple texture drawn on a canvas, a normal map at twice the repeat, roughness 0.18, both drifting slowly; no API |
| Texture size on the ground | one tile per UV: about 100 u in a flooded room, 128 u outdoors |
| The `.eqg` | byte-identical (all but the 4-byte write time) before and after, at sunken_ruin graph seed 5 (14 rooms) and wilderness seed 3 small with E and S rivers |

</details>
