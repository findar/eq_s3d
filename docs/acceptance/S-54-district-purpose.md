# Step 54: District purposes

[Step 54](../pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on the user's look
([task 4](../pillars/P-7-engaging/slices/S-54-district-purpose/cards/04-look.md)).

## What changed

Each area of a dungeon (a District) now gets a drawn state: as built, abandoned, or ruined. Before, a dungeon of one
kind of area just flipped back and forth (as built, abandoned, as built), and ruined never showed up
([P-7-12](../pillars/P-7-engaging/OPEN.md#p-7-12)). An abandoned area is greyer and dimmer than an as-built one; a
ruined area is greyer and darker still. Only the colours and the light change: the rooms and halls are the same. The
zone's sidecar file also now says the right District for every room in its layout list
([P-7-14](../pillars/P-7-engaging/OPEN.md#p-7-14)).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** to see where each District is.

## 54.1 A temple in three states

A temple dungeon in three Districts, all of them temple. District 0, where you come in, is as built. District 1 is
ruined, and District 2 is abandoned. Walk from the way in to each of the other two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_plan=temple,temple,temple&seed=3&generate=1)

- [ ] **[MUST]** Do the three Districts look different from each other as you cross from one to the next?
- [ ] **[MUST]** Is the ruined District the greyest and darkest of the three?
- [ ] **[MUST]** Does the abandoned District sit between the other two: greyer and dimmer than where you came in, but
      not as dark as the ruined one?
- [ ] **[SHOULD]** Does the ruined District still look like a temple, only worn down, not like some other kind of
      place?
- [ ] **[SHOULD]** Is the ruined District light enough to walk through without getting lost?

## 54.2 The sidecar names each room's District

The same zone. The sidecar is the `.json` file that goes with the zone. This test checks that its layout list names
the right District for each room. Open the **Artifacts** panel and click **Zone sidecar (.json)**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_plan=temple,temple,temple&seed=3&generate=1)

- [ ] **[MUST]** Under `layout` → `rooms`, do some rooms say `"district": 1` and some say `"district": 2`, not every room
      `0`?
- [ ] **[MUST]** For a room you pick, does its `district` under `layout` → `rooms` match the `district` in the top
      `rooms` list?
- [ ] **[SHOULD]** Do the `districts` list's `palette` values read `temple`, `temple_ruined` and `temple_abandoned`?

## Known, not this step

- A second cave District gets no crystal grotto boss ([P-7-13](../pillars/P-7-engaging/OPEN.md#p-7-13)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The draw | [`generators/districts.py`](../../generators/districts.py) `draw_conditions`: weights as built 3 : abandoned 2 : ruined 1 for every District past District 0; a District with its parent's Purpose drops its parent's level; `abandoned_vs_active` drops as built. It uses a generator salted off the layout's (`condition_rng`), so nothing else in the build moves |
| Seeds 1–40, 16 rooms, before → after | sequential: as built 116 → 78, abandoned 0 → 24, ruined 0 → 14; three temples: 64 / 52 / 0 → 56 / 35 / 25 |
| Looks per level | [`generators/semantics.py`](../../generators/semantics.py) `VARIANTS`: saturation 1 / 0.5 / 0.25, value 1 / 0.85 / 0.7, light 1 / 0.65 / 0.45, light mood `lit` / `dim` / `faint` |
| 54.1's zone | through `/api/generate` (seed 3): District 0 `temple` lit, District 1 `temple_ruined` faint, District 2 `temple_abandoned` dim; `layout.rooms` Districts 0, 1, 2, none differing from `rooms[*].district` |

</details>
