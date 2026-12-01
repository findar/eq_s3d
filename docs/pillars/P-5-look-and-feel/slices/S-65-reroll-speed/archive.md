# Archive — S-65 Reroll speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `check_room_props` keeps the reached floor, its links and each wall's and Prop's cover per walk surface: a room view reroll 4.8-6.9 s to 0.5-0.6 s, same verdict over 20 decor builds | `98a2bf84` |

## Decisions

1. **Reroll speed is step 65** (the user, 2026-11-30: "Keep on going maximum speed ahead"). Opened from open items whose files no step in flight owns.
2. **The room gate keeps its floor per walk surface** (task 1): samples, edges, each mesh triangle's and each model's covered samples and block components, held weakly like the kept verdict; each is the union or join of what the old code worked out at once, so the verdict is the same.
3. **`test_room_tools`' CUT build pins its spec** (task 1), as `test_decor_cut_drop` does: step 38 task 2 moved seed 2's layout and its build stopped cutting a Prop, so the module failed on master in its fixture since step 59 merged.

## Follow-ups

- The staged chain test (`test_room_tools`) starts from seed 2, which no longer cuts a Prop, so it no longer shows the chain dropping one; a seed-only chain can't take the pinned spec.
- A build's first reroll still pays its one-time loads (stock models, the floor and its blocks): about 6.7 s on the pinned outdoor dungeon. Warming the floor when the build is opened would move that off the first click.
