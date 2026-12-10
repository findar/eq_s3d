# Step 404: Hewn raised floor

[Step 404](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-404-Req-1](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/requirements.md#s-404-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/cards/03-look.md)).

## What changed

In stock hewn dungeons like Kaesora, Guk and Sebilis, part of the floor in many rooms rises up: a
broad stretch along a wall that climbs gently above the rest of the room. Our hewn rooms had
that bump too, but it was so low that it hardly showed. Now a hewn room's floor can rise
higher, about as high as a body is tall at the most, so a player sees a raised part and walks
up onto it. Rough and built rooms don't change.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 404.1 A hewn room with a raised side (seed 9)

Go to **room_0**, the hewn room you start in. Part of its floor, along a wall away from the
doors, rises above the middle of the room. **room_4** (a hewn hub shaped like a cross) and
**room_11** (a hewn room with a block in it) have one too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=flat&room_count=12&finish=5&seed=9&generate=1&focus=room_0)

- [ ] **[MUST]** Does part of room_0's floor rise up above the middle of the room, so you can see
      it is higher?
- [ ] **[MUST]** Can you walk up onto the raised part and back down again without getting stuck
      or sliding?
- [ ] **[MUST]** Is the floor flat where you stand at the start and in each doorway?
- [ ] **[SHOULD]** Does the raised part climb gently, like worn rock, and not as a sharp step?
- [ ] **[SHOULD]** Do room_4 and room_11 have a raised part too?

## 404.2 A raised floor and a dais in one room (seed 9)

Go to **room_6**, a hewn room with a dais (a raised platform with steps) at its far end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=flat&room_count=12&finish=5&seed=9&generate=1&focus=room_6)

- [ ] **[MUST]** Can you walk up the dais's steps and onto its top?
- [ ] **[MUST]** Does the dais sit on the floor with no gap under it, where the floor around it
      rises?
- [ ] **[SHOULD]** Is there still room to stand on the dais without your head touching the
      ceiling?

## Known, not this step

- A dais in a hewn room is still small: it covers less of the room than a stock one, so the
  room survey doesn't count it as raised floor on its own. The rising floor carries the count.

<details>
<summary>Reference</summary>

The change: `rules/walls/hewn.toml` `floor_relief_h` from `[0.0, 0.5]` to `[0.0, 0.8]` (a hewn
floor rises up to 0.8 H, 4.8 u for a human, the top of stock's 4.9 u floor relief band).
`add_relief` keeps the floor flat in the room's Core and every Throat and climbs no edge over
`MAX_GRADE` (0.45), so the raised part is a gentle rise the walk agent climbs.

The link was built the way the server builds it (`ZonePlan.from_controls`, then
`generate_validated` at the pinned seed): it validates first try. With `finish=5` each room draws
its own finish near 5, so most rooms are hewn and room_5 is rough.

Raised rooms at seed 9 (room survey: floor over 2 u above the room's median, on at least 0.08
of it):

| Room | Before (share, rise) | After (share, rise, highest) |
|---|---|---|
| room_0 entrance | 0.11, 2.6 u | 0.17, 3.8 u, 4.9 u |
| room_6 chamber, dais | 0.19, 4.0 u | 0.22, 4.3 u, 6.5 u |
| room_4 hub (cross) | - | 0.10, 2.6 u |
| room_11 chamber, plinth | - | 0.09, 2.5 u |

The zone's raised share went from 0.17 to 0.33 (stock hewn: 0.15 to 0.65).

</details>
