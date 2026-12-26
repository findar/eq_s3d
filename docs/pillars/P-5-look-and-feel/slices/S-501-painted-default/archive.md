# Archive — S-501 Painted pictures by default

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `affbd357`, `653cd5fa` | A dungeon built with no setting draws the accepted painted pictures; where nobody has painted one it draws our own, never a stock picture. The packs read are the asked one, `EQ_S3D_PACKS`' and then the painted one. The corpus, the material snapshot, the tomb's brief and the pins that held a default dungeon's picture recorded again |
| 2 | `c85c013e`, `8724de7c`, `a0ddad40` | The page's Art pack field has the painted pack chosen and no "None"; links made before open as they did; the help and the guides say what a build draws; the "Licence and credits" page opens on a local server too |

Merged in `5f1a491c`, with [step 498](../S-498-blind-look/tasks.md)'s redraw of a refused seed (`b44272dc`).

## Decisions

1. Opening (2026-12-25): the switch was listed for after the first release, together with the stock library's removal. The two are split. The release's own proof, the blind look, holds only for the pictures a build draws, so the switch comes first; the removal needs new pictures for cities and wilderness, and waits.
2. `packs/painted_all` read by default is not a pack asked for: Textures `library` leaves it out, a pack named by a request or `EQ_S3D_PACKS` stays.
3. The page sends no `pack` for the default, so a request and its link are the same with or without it.

## Follow-ups

## Notes
