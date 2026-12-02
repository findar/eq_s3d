# Archive — S-121 Cut moves

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A stacked Prop moves with its base and a Group moves whole when one cuts floor, before either drops; 160 dense builds unchanged | `101de7e8` |
| 2 | A reroll judges a moving Prop on the room's own floor where the room-only check proves it (1030 real cuts, 0 wrong); the pinned throne reroll 0.74 to 0.65 s | `a1f27079` |

## Decisions

1. **Cut moves is step 121** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A Group moves whole** (task 1, `101de7e8`): a stacked Prop or a Group's member that cuts floor is tried with its
   whole Group at the anchor's next spots (`placement.group_moves`: every `floor_spots` spot, not `group`'s first 8, a
   full room takes few), each member carried as one piece, kept where no cut names any member; `moved` counts each
   member. Widened past Owns: `generators/decor/room_view.py` (`CutCheck` mirrors the build's move).
3. **A reroll's moving Prop's spots are judged on its room's floor first** (task 2, `a1f27079`): a spot
   `cuts_nothing_new` shows cuts nothing at all is kept without the whole floor (it would keep it: no cut at all),
   only while every other room's Prop is judged as built. `cuts_nothing_new` itself is unchanged.
4. **Which Prop moves still takes the whole floor** (task 2): the first verdict names it, and a cut seen on the room's
   floor alone can't be told from floor the walls (near Props) keep from the entrance, which the gate doesn't count. The
   pinned throne's reroll answers in 0.64 to 0.67 s anyway (the floor warm is quicker than step 112 measured).

## Follow-ups

- **No Prop cut floor at dense decor in 160 builds** (seeds 1-40 of dungeon, temple, city, outdoor dungeon): the Group
  move is checked on a said cut only.
- **Not looked at in 3D or in the page**: the Group move and the quicker reroll were checked through tests and the
  server only.
