# Step 42: Entrance gap

[Step 42](../pillars/P-7-engaging/slices/S-42-entrance-gap/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

## What changed

An outdoor dungeon's way in used to sit close to the edge of the zone. There was only a short strip of ground in front
of it, and a player zoned in right next to the door. Now there is a wide stretch of open, walkable ground between the
way in and the edge, about as much as in the stock EverQuest zones that hold a dungeon. The player now zones in out on
that ground (at the **Spawn**) and walks up to the way in, as in a stock zone.

To make room, the zone around a hill is a bit bigger than before (most are one or two cells wider). The dungeon itself
is the same; it just sits further from the edge.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

The viewer does not mark the Spawn. Each test says where it is: out on the open ground, on the way-in side, near the
middle of that side. Fly there first, then walk to the way in.

## 42.1 A small dungeon gets a long walk up

A small human dungeon of 5 rooms, with dramatic height. Its way in is a small cave mouth in a cliff on your **right**
(east). Before, the cliff stood a short hop from the zone's edge and the player zoned in almost at the door. Now there
is a wide, open field in front of the cliff, and the Spawn is out near the far side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&verticality=dramatic&seed=1&generate=1)

- [ ] **[MUST]** Stand at the Spawn (east side, near the middle, close to the edge). Can you see the cliff and its cave
      mouth from there, and walk straight to it without jumping or climbing?
- [ ] **[MUST]** Does the walk feel like an approach (a short trip across open ground), not a step to the door?
- [ ] **[MUST]** Is there plenty of open ground between the cave mouth and the zone's edge behind you, with no cliff,
      lava or wall in the way?

## 42.2 A human dungeon with a low cliff

A human dungeon of 8 rooms, with dramatic height. Its way in is a small cave mouth in the cliff on your **left** (west).
The field in front of it is now three times as wide as before.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&verticality=dramatic&seed=15&generate=1)

- [ ] **[MUST]** From the Spawn (west side, near the middle), can you walk to the cave mouth without jumping?
- [ ] **[SHOULD]** Does the ground between the cave mouth and the west edge feel like room to move, not a ledge?

## 42.3 A giant's big dungeon, way in set back from the edge

A giant dungeon of 30 rooms, with normal height. This is the same zone as
[step 40's test 40.4](S-40-levels.md#404-the-dungeon-moves-sideways-to-meet-the-cliff). Its way in is still a tall cave
mouth in the cliff on your **left** (west). Before, the cliff stood close to the west edge and the Spawn was almost at
its foot. Now there is a long, open approach. This build takes about half a minute.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1)

- [ ] **[MUST]** From the Spawn (west side, near the middle), walk to the cave mouth. Is it a real walk across open
      ground, with the cliff in view the whole way?
- [ ] **[MUST]** Is the way in still a tall cave mouth with solid rock over it, as in step 40?
- [ ] **[SHOULD]** Does the open ground in front of the cliff look natural (gentle hills), not a flat strip cut out
      of the land?

## 42.4 A dragon's dungeon

A dragon dungeon of 12 rooms, with normal height. Its way in is a tall cave mouth in the cliff on your **left** (west).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** From the Spawn (west side, near the middle), can you walk to the cave mouth without jumping?
- [ ] **[MUST]** Is there wide, open ground between the cave mouth and the west edge?

## 42.5 A giant's dungeon with a Mouth

A giant dungeon of 12 rooms, with dramatic height. This hill has no cliff, so the way in is a **Mouth** (a hole in
the slope) on your **left** (west). It is the same zone as
[step 40's test 40.2](S-40-levels.md#402-a-giants-dungeon-on-three-floors). The Mouth is now taller than before.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&verticality=dramatic&seed=2&generate=1)

- [ ] **[MUST]** From the Spawn (west side, near the middle), can you walk up the slope into the Mouth without
      jumping?
- [ ] **[SHOULD]** Is there open ground between the Mouth and the west edge?

## Known, not this step

- **A hill with no mountain behind its way in keeps the old gap.** The way in moves away from the edge only when the
  zone has a mountain on the far side to make room. A zone with none keeps the hill in the middle, as before. None of
  the 450 builds measured for this step had one. It is a follow-up in
  [step 42's archive](../pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups).
- **Small hills get the same zone size.** A small or medium human hill now always gets a zone at least 1800 u across,
  so those two Sizes now give the same zone. It is a follow-up in
  [step 42's archive](../pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Tests 42.1 to 42.5 are cases a to e below.

Every build ran through `/api/generate`, one at a time: rule planner, no API key, `EQ_PATH` = `F:\everquest_rof2`,
branch `agent/s42` at `cb44a47`, port 8055. Each case is a Controls request with only the fields shown; every other
control is at its default. The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "verticality": "dramatic"}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 8, "verticality": "dramatic"}, "seed": 15}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 3}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12, "verticality": "dramatic"}, "seed": 2}` |

Each passed the gate and the Format_Checker on its first build, with no warnings. Seeds are not swapped; a, c and e
are step 40's cases a, d and b.

The **gap** is the open ground from the portal straight out to where the ground first rises steeper than 40° (the
Rim's foot), along the portal's row. **Spawn to way in** is the straight distance from the Spawn to the opening's
centre. Stock's targets ([task 1](../pillars/P-7-engaging/slices/S-42-entrance-gap/cards/01-survey.md), the `entrance_gap`
block in `styles/outdoor.json`): the gap is 352 u and the walk from the arrival is 708 u, the medians of 86 ways in to
stock's outdoor dungeons. "Before" is base `4da01f7`, measured from the same request's plan.

| Case | Build | Time | Polygons | Way in | Opening, w × h | Zone (u) | Spawn (x, y, z) | Gap, before → now | Spawn to way in, before → now |
|---|---|---|---|---|---|---|---|---|---|
| a | `gen_1796025716_10c81b` | 4.5 s | 11,028 | cliff opening E | 74 × 85 | 1800 × 2400 (was 1200 × 1800) | (800, 180, −1) | 160 → **800** | 216 → **781** |
| b | `gen_1796025721_89d091` | 3.4 s | 13,294 | cliff opening W | 57 × 34 | 1800 × 2400 (was 1500 × 2100) | (−640, 180, −11) | 160 → **480** | 128 → **424** |
| c | `gen_1796025724_09acb9` | 32.2 s | 157,256 | cliff opening W | 249 × 185 | 7800 (was 7500) | (−3640, 360, −9) | 160 → **480** | 161 → **424** |
| d | `gen_1796025756_1cb63e` | 11.7 s | 66,300 | cliff opening W | 237 × 177 | 5100 (was 4800) | (−2290, 270, −7) | 160 → **480** | 625 → **772** |
| e | `gen_1796025768_3bc5eb` | 11.9 s | 68,560 | Mouth W | 134 × 123 (was 134 × 89) | 5100 (was 4800) | (−2290, 270, 2) | 360 → **480** | 382 → **477** |

The way in keeps its kind and opening size in every case; only e's Mouth grew taller. Over 450 plans (human, giant
and dragon at 5, 12 and 30 rooms, 50 seeds each) the gap went from 140–980 u (median 300) to 420–1300 u (median 620),
none under 352 u, and the Spawn to way in from 122–1032 u (median 378) to 349–1309 u (median 616), with no way in
changing kind.

</details>
