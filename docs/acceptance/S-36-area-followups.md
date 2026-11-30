# Step 36: Area follow-ups

[Step 36](../pillars/P-7-engaging/slices/S-36-area-followups/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md). Passed
by the user on 2026-11-29 ("36 passes").

## What changed

Some outdoor dungeons sit under a hill with a cliff on the side you walk up to. The way in is a
cave mouth in that cliff (a **cliff opening**). For giants and dragons, the cliff used to be too
short, so the way in was a wide, low slot. Now a giant's or dragon's cliff is about twice as tall,
and every cliff opening is at least about half as tall as it is wide. The cliff also no longer
sticks out past the edge of the hill.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

## 36.1 A giant's cave mouth in a tall cliff

A giant dungeon of 30 rooms. The way in is on your **left** (west): a cave mouth 300 wide and
185 tall in a cliff about 209 tall. A tunnel leads down into the hill to the first room. This
build takes about 40 seconds.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=7&generate=1)

- [ ] **[MUST]** Does the way in look like a tall, giant-sized cave mouth in a cliff, not a
      letterbox slot?
- [ ] **[MUST]** Is the rock over the opening solid, with no gap of sky?
- [ ] **[MUST]** Fly up and look at the hill. Does it slope up to the top of the cliff, rather
      than the cliff standing alone like a wall? Does a cliff this tall look right for giants?
- [ ] **[MUST]** Can you walk through the tunnel to the first room (room_0) and back without
      jumping?

## 36.2 A dragon's cave mouth

A dragon dungeon of 12 rooms. The way in is on your **left** (west): a cave mouth 237 wide and
177 tall. Its tunnel is the longest of these tests.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=dragon&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** Does it look like the same kind of cave mouth as test 36.1, sized for a dragon?
- [ ] **[MUST]** Walk the tunnel in and out. Does it feel like a passage into the hill, not a
      hallway to nowhere? Is there nothing you have to jump?

## 36.3 A human cave mouth beside them

A small human dungeon of 5 rooms. The way in is on your **right** (east): a small cave mouth, its
tunnel climbing up to the first room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&seed=1&generate=1)

- [ ] **[MUST]** Compared with tests 36.1 and 36.2, do all three look like the same kind of cave
      mouth, each sized for its race?

## 36.4 The map shows the way in

For each test above, the map shows where the way in is.

- No separate link: use the links from tests 36.1, 36.2 and 36.3, then click **Map**.

- [ ] **[MUST]** Does the green arrow point through the way in, on the same side as in the 3D
      view (west, west, east)?
- [ ] **[MUST]** When you point at the arrow, does it say "Cliff opening" with its size?

## Known, not this step

- **Two old tests moved to step 37.** This step's tests d and e became cliff openings in step 37.
  See [step 37's tests 37.1 and 37.3](S-37-entrance-followups.md).
- **Test 36.1 shows a quality warning** (one room has 6 hallways where 5 is the usual most). It
  comes from the room layout, which this step didn't change.

## Reference

<details>
<summary>Request bodies and measurements</summary>

Tests 36.1, 36.2 and 36.3 are cases a, b and c below.

From each build's `.spec.json`, area and map. Each case is one Controls request with only the
fields shown, every other control at its default (fortress, graph, moderate, Decor none). The
opening's height over its width is h/w; stock's p10 is 0.48. "Before" is `6707ae7`, the slice's
opening commit.

| Case | Request body | Opening, w × h (h/w) | Tunnel, run | Room 0 floor | Before |
|---|---|---|---|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 7}` | 300 × 185 u (0.62), W | 40 × 55 u, 253 u | −126 u | 300 × 86 u (0.29) |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 3}` | 237 × 177 u (0.75), W | 40 × 52.5 u, 287 u | −109 u | 237 × 68 u (0.29) |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon"}, "seed": 1}` | 74 × 85 u (1.14), E | 18 × 15 u, 118 u | 47 u | the same |

Hills: a radius 3279 u, b and the old e 1920 u, c 250 u. Rooms: a 30 (floors −402 to −112 u),
b 12 (−375 to −95 u), c 5 (−66 to 47 u). Rebuilt on `c20e6aa`: a 38.9 s, b 12.2 s, c 2.3 s, the
same openings.

</details>
