# Archive — S-255 Narrow clamp

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow that leaves a lava pool no place bisects down to a share that seats it, naming the pool in the note; refused only when none does (lava forge seed 1 room_4: 25 % asked, 8 % taken) | `e8726efe`, `fe152ff1` |

## Decisions

1. **Narrow clamp is step 255** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A pool clamp bisects over whole shares, each try dressed** (task 1, `resize._pool_clamp`): a pool needs the room's new Outline, so each try is fitted, carried and dressed as the applied resize is (`_seated`); whole shares, since the note prints them, keep it to about five tries (~4 s for lava forge seed 1 room_4 at 25%). Pool fit isn't monotonic in the share (10% seats, 9% doesn't), so it settles where the bisection lands (8%), as the size clamp does.

## Follow-ups

- A pool clamp finds a seating share by bisection, not the largest one: lava forge seed 1 room_4 seats at 10% but clamps to 8%. A cheaper try (dressing only the pool's room, which `wall_styles` would need to offer) could make a downward scan affordable.
