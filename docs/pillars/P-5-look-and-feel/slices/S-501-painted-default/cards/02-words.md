# 2 — The words, the page and the installed copy

Index entry: [`tasks.md`](../tasks.md) task 2. Same branch as task 1, in a commit of its own after it.

## Goal
[S-501-Req-3](../requirements.md#s-501-req-3) and [S-501-Req-4](../requirements.md#s-501-req-4).

## Done when
- [x] **The page.** The Textures field's tooltip says what each choice draws: Default, the accepted painted pictures, and our own generated ones where none is painted; Recipe, our own only; Library, the stock pictures. The Art pack field lists the packs there are, with the painted one chosen, and no "None": Recipe is the way to see a zone without it.
- [x] **The server and the command line.** `/api/controls` gives the painted pack as the default. A request, a link or a saved build with no `pack` draws the default; one with `pack=painted_all` draws the same zone, and is the same build. `--textures` and `--pack` say so in their help.
- [x] **Old links.** A link with `pack=painted_all`, one with no `pack`, and one with `textures=recipe` all open: three cases in `tests/test_pack_request.py`.
- [x] **The baseline page** still says how many of a theme's surfaces are painted, and calls the rest our own generated ones.
- [x] **The licence page.** The header's "Licence and credits" button opens its page on a local server too. Today only `scripts/build_pages.py` writes `licence.html`, so there the button answers "not found". One function makes the page's text, for the site and for the server, in a file of its own under `server/`; a test asks the server for `/licence.html` and finds our licence, our credits and three.js's notice (or, where `web/node_modules` is missing, a line that says so).
- [x] **The blind look.** `scripts/blind_look.py build` names no pack: it judges what a person gets.
- [x] **The installed copy.** `python scripts/check_install.py` passes, online (without the network it needs a newer setuptools wheel than Python brings: its docstring says so), its small dungeon draws the painted pictures (say how you saw it), and the wheel is under its limit.
- [x] [`packs/painted_all/SOURCE.md`](../../../../../../packs/painted_all/SOURCE.md) no longer says that no build reads it. [`docs/GUIDE.md`](../../../../../GUIDE.md), [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md) and [`README.md`](../../../../../../README.md) say what a build draws by default, in a sentence each.
- [x] `cd web; npx vite build` passes, and the page is opened: a default temple, looked at, with the console clean.
- [x] Lint exits 0; `python scripts/check_links.py` is clean. The branch's one quick tier, under the lock.

## Pitfalls
- A commit message may not contain the words "Vite" or "dev server".
- The site deploys what `.github/workflows/pages.yml` lists: check that the painted pack is in it (step 483 added it for the asked pack).

## Result

✔ c85c013e, 8724de7c, a0ddad40 · quick 6402 passed; `check_install.py` and the site's smoke test passed on GitHub on `9a1c75fd`, the first on Python 3.12 and 3.13: the installed copy builds the checkout's own dungeon, and that one draws the painted pictures. Gate and full: lead batch
