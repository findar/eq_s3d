# 1 — The page

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-511-Req-1](../requirements.md#s-511-req-1) to [S-511-Req-4](../requirements.md#s-511-req-4). `decorations.html`, a sister of `textures.html`.

## Done when
- [ ] Every model of the packs a decorated build reads is on the page once, under its style (the words a person uses: "Warren", "Common"), then its kind; a count beside each style; the filter takes name, kind, style and where it goes (floor, wall, ceiling). A test holds the list against the packs.
- [ ] Each card shows the piece itself, lit evenly, whole and centred, with its name, its size in units, and where it goes. Cards are drawn by one shared renderer as they come into view: no more than one WebGL context for the grid, whatever the number of pieces.
- [ ] Clicking a card opens the piece large: drag to turn, wheel or pinch to come nearer, arrow keys for the piece before or after, Escape to close. A plain figure as tall as a person (6 units) can be shown beside it, and is at first. The address holds the open piece, so that a link opens it.
- [ ] Flames play their frames and add light as in a dungeon; cut-out pictures have clean edges; no piece is black, unlit or missing a picture.
- [ ] The list is written when the site is built, from `packs/`; nothing is committed that has to be refreshed after a delivery. The models are copied beside the page; no Python starts on it.
- [ ] Reached from the viewer, the textures page and the rule editor; each of those and this one link to each other.
- [ ] `npx vite build` and `python scripts/build_pages.py` work; `scripts/pages_smoke.py` opens the page, waits for a piece to draw and fails on a console error.
- [ ] Looked at, by pictures, on a wide window and a phone's width.

## Pitfalls
- Z is up in a pack's models or Y, by the glTF rule: check one against the viewer, not by guess.
- `made_props` are whole `.glb` files, `painted_props` are `.gltf` with pictures beside them.

## Result

Built 37c42b086 · quick ✔ 59 passed (the four gallery and web files). Not ticked: `scripts/pages_smoke.py` was not run (no Playwright on this machine); tick after its first run, in the Pages deploy.
