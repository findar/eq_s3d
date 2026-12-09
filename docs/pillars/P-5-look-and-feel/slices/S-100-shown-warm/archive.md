# Archive — S-100 Shown warm

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A build the page shows warms its room view (`/api/room_warm`): an older build shown 3 s before opens in 0.13 s, rerolls in 0.32 s | `90cd0eb6` |
| 2 | Short Feature tops face up (step 43), pinned by a built-temple test | `18535d99` |
| 3 | Acceptance: [step 100](../../../../acceptance/S-100-shown-warm.md) | `a6970bc2` |

## Decisions

1. **Shown warm is step 100** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No lid change: the short tops already face up, and the down lid stays under them** (task 2, `18535d99`). Checked
   against the code, step 43 (`1d6bd2b0`, waiting on its look) gives every plinth, boulder and short pillar an
   up-facing top on its down lid; 15 builds had none missing. Dropping the down lid changes the walk surface the gate
   reads (more standable faces and fewer solids on 6 temple builds), so the lid stays. The task adds a built-temple
   test instead. The Feature mesh writer is `generators/geometry.py` `MeshBuilder._add_solid`.
3. **A shown build warms through `POST /api/room_warm`** (task 1): `roomview.ts` `setBuild` sends it, fire and
   forget, when the shown build has rooms to open. The server answers 202 at once and warms in a thread as the start
   warms the newest build (`_warm_build`: inputs, kept models, floor joined); one warm per build at a time, and a
   build already warm starts nothing.

## Follow-ups

- **A room opened at once after a build is shown shares the CPU with its warm**: open 0.41 to 0.67 s, and a reroll
  sent at once still waits about 2 s, as before. Opened 3 s after the show: 0.13 s and 0.32 s. Letting an open
  that comes during the warm go first (pausing the warm) would cover it.
- **P-5-41 is fixed by step 43** (`1d6bd2b0`), which still waits on its look
  ([S-43 task 4](../S-43-feature-tops/tasks.md)); this step adds only a test. The close can mark P-5-41 fixed by it.
- **Not looked at in 3D or in the page**: the show call was timed through the server only, not clicked in the browser.
