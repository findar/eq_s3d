# Step 40: Three Levels and the cross move

[Step 40](../pillars/P-7-engaging/slices/S-40-levels/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

## What changed

When you pick **dramatic** height, an outdoor dungeon now goes **three floors down** into its hill.
Before, most only went two. Each floor is called a **Level**, and a slope or stair between two
floors is a **stair** here.

Some hills have a cliff on the side you walk up to. Before, the dungeon was sometimes laid out
next to the cliff instead of behind it, so its way in became a hole in the gentle slope beside
the cliff (a **Mouth**). Now the dungeon moves sideways to sit behind the cliff, so the way in
is a cave mouth in the cliff itself (a **cliff opening**).

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 40.1 A small dungeon goes three floors down

A small human dungeon of 5 rooms, with dramatic height. It used to have two floors. Now it has
three: 3 rooms on the top floor, 1 below that, and 1 at the bottom, joined by 2 stairs. The way
in is on your **right** (east), a small cave mouth in a cliff.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&verticality=dramatic&seed=1&generate=1)

- [ ] **[MUST]** Can you walk in, go down every stair to the bottom room, and come back up
      without jumping?
- [ ] **[MUST]** Does the bottom room feel like the bottom of the dungeon, not a room tucked
      just under the others?

## 40.2 A giant's dungeon on three floors

A giant dungeon of 12 rooms, with dramatic height. This hill has no cliff, so the way in is a
**Mouth** on your **left** (west) side. It now has three floors (7, 4 and 1 rooms) and 3 stairs.
A giant's floors are far apart, so its stairs are long.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=12&verticality=dramatic&seed=2&generate=1)

- [ ] **[MUST]** Walk from the first room (room_0) down to the bottom room and back. Do the long
      stairs look like stairs, not ramps into a pit?
- [ ] **[MUST]** Where one room sits over another, is there solid rock between them?

## 40.3 A dragon's big dungeon on three floors

A dragon dungeon of 30 rooms, with dramatic height. It now has three floors (16, 11 and 3 rooms)
and 8 stairs. Its way in, on your **left** (west), is now a tall cave mouth in the cliff. Before,
it was a low slot. This build takes about a minute.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=30&verticality=dramatic&seed=7&generate=1)

- [ ] **[MUST]** Find the 3 rooms on the bottom floor (use **Map** to find them). Do they feel
      like a real lower floor, or like a few rooms dropped below the rest? This is open item
      [P-7-19](../pillars/P-7-engaging/OPEN.md#p-7-19).
- [ ] **[MUST]** Is the way in a tall cave mouth, with solid rock over it and no gap of sky?

## 40.4 The dungeon moves sideways to meet the cliff

A giant dungeon of 30 rooms, with normal height. This is the same zone as
[step 37's test 37.4](S-37-entrance-followups.md#374-a-big-giant-dungeon-moved-to-meet-the-cliff). There, the way in
was a low Mouth on the slope south of the cliff. Now the dungeon sits behind the cliff, and the
way in, on your **left** (west), is a tall cave mouth in the cliff. This build takes about 45
seconds.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1)

- [ ] **[MUST]** Is the way in set into the cliff, with solid rock over it? Does the tunnel lead
      down into the hill without needing a jump?
- [ ] **[MUST]** Does it look better than step 37's low Mouth did? That was open item
      [P-7-46](../pillars/P-7-engaging/OPEN.md#p-7-46).

## 40.5 Three floors and still a cliff opening

A human dungeon of 8 rooms, with dramatic height. It now has three floors (4, 3 and 1 rooms) and
still keeps its small cave mouth in the cliff, on your **left** (west).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=8&verticality=dramatic&seed=15&generate=1)

- [ ] **[SHOULD]** Can you walk in and go down all three stairs without jumping?

## Known, not this step

- **One small dungeon lost its cliff opening.** A human dungeon of 12 rooms with dramatic height
  now gets a Mouth (on your right) where it used to get a cave mouth in the cliff. Its hill is
  small, and the three-floor dungeon can't move close enough to the cliff. This is open item
  [P-7-47](../pillars/P-7-engaging/OPEN.md#p-7-47). You can look at it if you like:
- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=12&verticality=dramatic&seed=1&generate=1)
- **Nothing here has been looked at in the 3D viewer yet.**

## Reference

<details>
<summary>Request bodies and measurements</summary>

Tests 40.1 to 40.5 are cases a, b, c, d and e below; the "known" zone is case f.

Every build ran through `/api/generate`, one at a time and alone (under `scripts/heavy.py`): rule
planner, no API key, `EQ_PATH` = `F:\everquest_rof2`, branch `agent/s40` at `0716d58`, port 8045.
Each case is a Controls request with only the fields shown. Every other control is at its default:
fortress at 12 and 30 rooms, no theme at 5 and 8, graph layout, Decor none, and Verticality
moderate where none is named. The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "verticality": "dramatic"}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12, "verticality": "dramatic"}, "seed": 2}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 30, "verticality": "dramatic"}, "seed": 7}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 8, "verticality": "dramatic"}, "seed": 15}` |
| f | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 12, "verticality": "dramatic"}, "seed": 1}` |

Each passed the gate and the Format_Checker on its first build, with no warnings. Seeds are not
swapped. Case d is step 37's case d.

Measures are from each build's `.spec.json` and its area. A **Level** is a storey of the dungeon
(Level 0 is the entrance's, then −1 and −2 below it); a **stair** is a corridor between two
Levels. A Tunnel's **run** is from the entrance room's wall to the portal along the Tunnel. "Base"
is `9dcacb1`, the slice's base, measured from the same request's plan.

| Case | Race, rooms | Build | Time | Vertices | Hill | Spawn |
|---|---|---|---|---|---|---|
| a | human, 5 | `gen_1796007491_830336` | 2.4 s | 8,574 | radius 250 u, scarp **E** | (460, 160, 0) |
| b | giant, 12 | `gen_1796007493_3b8c97` | 11.6 s | 75,798 | radius 2019 u, no scarp, W approach | (−2140, 260, 20.8) |
| c | dragon, 30 | `gen_1796007505_28a651` | 32.6 s | 175,050 | radius 3124 u, scarp **W**, face 201 u | (−3340, 340, 0) |
| d | giant, 30 | `gen_1796007537_14d5b9` | 30.9 s | 166,298 | radius 3279 u, scarp **W**, face 209 u | (−3490, 350, 0) |
| e | human, 8 | `gen_1796007568_377a88` | 3.0 s | 12,904 | radius 333 u, scarp **W** | (−490, 170, 0) |
| f | human, 12 | `gen_1796007571_3e722c` | 4.6 s | 15,142 | radius 442 u, scarp **E** | (800, 180, 0) |

| Case | Rooms by Level (0 / −1 / −2) | Stairs | Floors | Base `9dcacb1` |
|---|---|---|---|---|
| a | 3 / 1 / **1** | 2 | −171 to 47 u (Level 102 u) | 3 / 2, two Levels |
| b | 7 / 4 / **1** | 3 | −647 to −123 u (Level 262 u) | 8 / 4, two Levels |
| c | 16 / 11 / **3** | 8 | −650 to −118 u (Level 252 u) | 16 / 14, two Levels |
| d | 27 / 3 (moderate) | 3 | −407 to −117 u | 12 / 18 |
| e | 4 / 3 / **1** | 3 | −181 to 34 u (Level 102 u) | 6 / 2, two Levels |
| f | 1 / 7 / **4** | 2 | −154 to 50 u (Level 102 u) | 8 / 4, two Levels |

| Case | Way in | Opening, width × height (h/w) | Tunnel, run | Portal (x, y) | Entrance room floor, Apron floor | Base `9dcacb1` |
|---|---|---|---|---|---|---|
| a | cliff opening E | 74 × 85 u (1.14) | 18 × 15 u, 117 u | (340, −20) | room_0 47 u, 1.5 u | cliff opening 74 × 85 u, 124 u |
| b | Mouth W | 134 × 89 u (0.66) | 40 × 55 u, 195 u | (−1860, 0) | room_0 −137 u, −39 u | Mouth 134 × 123 u, 70 u |
| c | **cliff opening** W | **287 × 177 u (0.62)** | 40 × 52.5 u, **278 u** | (−3260, −400) | room_0 −132 u, 0 u | **Mouth** 287 × 76 u, 159 u to room_4 |
| d | **cliff opening** W | **249 × 185 u (0.74)** | 40 × 55 u, **270 u** | (−3410, 490) | room_0 −131 u, 0 u | **Mouth** 249 × 67 u (0.27), 121 u at (−2610, −1070) |
| e | cliff opening W | 57 × 34 u (0.59) | 18 × 15 u, 91 u | (−410, 70) | room_0 34 u, 0 u | cliff opening 57 × 34 u, 97 u |
| f | **Mouth** E | 74 × 59 u (0.80) | 18 × 15 u, 67 u | (200, 160) | room_0 50 u, 16.4 u | **cliff opening** 74 × 86 u, 308 u |

Planning time for case d (`plan_to_spec`): 14.4 s on the base, 16.1 s now.

Rebuilt on master `2ab1a06` through the server: a 6.5 s, b 27.2 s, c 62.7 s, e 8.2 s, f 9.6 s (the machine was
running other suites), the same Levels and ways in; d as step 37's rebuild.

</details>
