# 8 — The page says why a seed was refused

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-489-Req-8](../requirements.md#s-489-req-8). A dungeon is built at the seed that was asked for or not at all, so about one typed seed in 40 is refused. The page then shows an empty view and "error — see console". A visitor who opened a link can't tell what went wrong, and a phone has no console.

## How it is today
- [`server/app.py`](../../../../../../server/app.py), the generate route: a 503 whose one sentence says "every room reachable on foot", whatever the cause. Since task 4 the cause is mostly a gap, so the sentence is wrong.
- [`web/src/api.ts`](../../../../../../web/src/api.ts) `generateZone` puts the raw JSON into the error; `errorDetail`, in the same file, already reads the words out of it for every other request.
- [`web/src/main.ts`](../../../../../../web/src/main.ts) `failed` writes "<what> — see console" in the status line, and the words only in its tooltip. A rebuild, an edit and an old version that fail go the same way.
- Seen on the public site on 2026-12-25: a temple of 10 rooms, seed 7.

## Done when
- [x] **The server's words.** One function in `server/app.py` makes the sentence from the attempts' failed `checks`: `closed` a gap in a wall, floor or roof that a player could see out through; `traversability` a room that can't be reached on foot; `corridor_continuity` a passage that is broken; anything else a file the game can't read. A pinned seed: which seed, what was wrong with it, and to empty the seed box or type another number. No seed: how many levels were tried, the commonest fault, and to try again. A rebuild has no seed box: its words say to change the seed of what was rebuilt.
- [x] **A test in `tests/test_server.py`** makes the route fail with a `GenerationFailed` of each kind and reads the answer, with no zone built. It fails on the old code.
- [x] **The page's words.** They stand in the 3D view, where a player looks, on a phone too, and the next request takes them away. With no level open they are the only thing there. With one open it stays, as today, and they stand at its foot like the banner for a level outside its quality targets. The element is announced (`role="alert"`).
- [x] **The status line** says what wasn't done ("seed 7 not built", "rebuild not built"), and "see console" only where the server gave no words. `scripts/pages_smoke.py` stops waiting on either.
- [x] Looked at in a browser, desktop and phone size, with a refused seed on an empty page, one with a level open, and one that builds afterwards. A seed that is refused: `python main.py generate … --seed <n>` over a few, or the test's own failure served by hand. The commit body says what was seen.
- [x] `cd web; npx vite build` is clean. `python -m pytest tests/test_server.py tests/test_partial_rebuild.py tests/test_edit_route.py tests/test_versions.py -q -n 0`.

## Pitfalls
- The words go in as text, never as HTML: a plan's name can be in them.
- The site at GitHub Pages runs the same server in the browser ([`web/src/browser/`](../../../../../../web/src/browser/boot.ts)), and it answers 503 of its own when Python didn't start. Its words must show too.
- `web/dist` is not in git: build it to look, commit the sources.

## Result

✔ 9805099a · four files 165 passed; quick ✔ 6431 passed; gate and full: lead batch
