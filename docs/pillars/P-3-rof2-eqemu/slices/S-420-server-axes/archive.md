# Archive — S-420 Server axes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The export writes server x as the mesh's y and server y as its x (`sqlexport.to_server`), proven on five stock zones' maps against their terrain; a door's heading mirrored `(512 - h) % 512`; LESSONS corrected | `58d6ee15` |
| 2 | Acceptance file, tests 420.1 and 420.2 | `a4123e3d` |

## Decisions

1. **Server axes is step 420** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The server's frame is the build's with x and y swapped; door headings mirror** (task 1):
   `sqlexport.to_server`, (x, y) -> (y, x), heading -> (512 - h) % 512, proved on five stock EQG zones' server maps against their terrain and pinned against EQEmu's heading formula. The in-game map files were already right ((-y, -x), as stock), so `eqmap.py` is unchanged.

## Follow-ups

- `scripts/ladder_test_zone.py` prints its `#goto` spots (and writes them to its sidecar) in the build's x and y; the server wants (y, x). Not in task 1's Owns ([P-3-32](../../OPEN.md#p-3-32)).
- `docs/GUIDE.md`'s `#loc` row says "The server's x, y and z are the build's own, with no swap"; it should say the server's x is the build's y (and `#loc` prints y first). Not in task 1's Owns. Fixed by the lead at integration.
