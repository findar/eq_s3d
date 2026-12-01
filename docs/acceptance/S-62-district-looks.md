# Step 62: District looks

[Step 62](../pillars/P-7-engaging/slices/S-62-district-looks/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on the user's look
([task 5](../pillars/P-7-engaging/slices/S-62-district-looks/cards/05-look.md)).

## What changed

Each kind of area (a District's Purpose) now has its own light colour: a tomb glows a pale grave green, a sunken ruin
sea teal, a fortress torch amber, a cave blue-grey. Before, most areas were lit the same torch orange, and a tomb next to
a sunken ruin was the same cool blue on both sides ([P-7-11](../pillars/P-7-engaging/OPEN.md#p-7-11)). An abandoned or
ruined area now loses colour toward grey instead of turning blue. Each area also gets its own boss room: a cave area's
boss is always its crystal grotto, and a crystal grotto never sits off to the side as a dead end
([P-7-13](../pillars/P-7-engaging/OPEN.md#p-7-13)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** to see where each District is.

## 62.1 A tomb next to a sunken ruin

A tomb (where you come in) joined to a sunken ruin. Before this step, the two rooms on either side of the hall between
them were both lit the same cool blue. Walk from the way in to the sunken ruin: on the map it's the second District,
and the hall into it starts at room_1.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&verticality=moderate&districts=1&district_plan=tomb,sunken_ruin&seed=4&generate=1)

- [ ] **[MUST]** When you cross from room_1 into room_3, does the light change colour (green in the tomb, blue-green
      in the sunken ruin)?
- [ ] **[MUST]** Does each District keep one light colour through its rooms, so you can tell which one you're in by
      the light alone?
- [ ] **[SHOULD]** Does the tomb's green read as a tomb (ghostly, cold), not as something cheerful?
- [ ] **[SHOULD]** Are both Districts light enough to walk through? (They are a little darker than before.)

## 62.2 A cave District's boss room

A fortress (where you come in) joined to a cave. Before this step, the cave's boss room was a plain collapsed gallery,
and its crystal grotto (room_5) was a dead end off to the side. Walk through the fortress into the cave and on to its
end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&verticality=moderate&districts=1&district_plan=fortress,cave&seed=1840275513&generate=1)

- [ ] **[MUST]** Is the cave's last room (room_11) a big crystal grotto, the cave's boss room?
- [ ] **[MUST]** Is room_5 a plain cave room now, not a second crystal grotto?
- [ ] **[MUST]** Is the fortress's boss room (room_8) a throne room?
- [ ] **[SHOULD]** Does the crystal grotto feel like the end of the cave, worth the walk?
- [ ] **[SHOULD]** Is the cave (abandoned here, so dim and grey-blue) light enough to find your way?

## Known, not this step

- Sparse cave Districts: some cave rooms have no decor ([step 22 archive](../pillars/P-7-engaging/slices/S-22-district-looks/archive.md)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The lights | [`rules/lights/districts.toml`](../../rules/lights/districts.toml): one hue, saturation and value per Purpose. A District room takes its Purpose's hue and saturation at its Room_Type's level times the Purpose's value |
| Alike | [`generators/semantics.py`](../../generators/semantics.py) `lights_alike`: under 30° of hue apart AND under ×1.4 in level; a light under 0.15 saturation is judged by level only |
| Conditions | `_district_light`: abandoned and ruined lose 25% and 45% of their colour toward grey at the same hue (before: toward cold blue), then ×0.65 and ×0.45 |
| Thresholds | `separate_threshold_lights`: an alike child end is dimmed just past ×1.4; the layout runs it again on its final Thresholds |
| Boss rooms | `_label_districted`: the climax role takes the Purpose's climax type before the room's kind; a `deep` room that isn't a climax takes the arc at its depth |
| Seeds 1–40 (and 1840275513), graph and classic, 490 Thresholds | ends alike 72 → 0; Districts alike 41 → 0; cave Districts whose boss isn't a crystal grotto 95 of 246 → 0; crystal grottos that aren't a boss 37 → 0 |
| 62.1 through `/api/generate` (seed 4) | before (master `709e5fd`): `corr_8` room_1 ossuary and room_3 ossuary both hue 218, level 0.44 and 0.42. After: hue 145 (level 0.31) and hue 180 (level 0.29). Tomb mean hue 145, sunken ruin 180. Sunken ruin's boss room_11 was a ritual chamber, now an inner sanctum |
| 62.2 through `/api/generate` (seed 1840275513) | before: fortress boss room_8 armory, cave boss room_11 collapsed gallery, room_5 crystal grotto as a dead end. After: throne, crystal grotto, no other grotto. The cave is `cave_abandoned` (mean level 0.21) |

</details>
