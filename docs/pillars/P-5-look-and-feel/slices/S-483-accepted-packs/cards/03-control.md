# 3 — The page's control and the link key

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
The page's part of [S-483-Req-3](../requirements.md#s-483-req-3): an "Art pack" select in the Textures group of [`web/index.html`](../../../../../../web/index.html), filled from `/api/controls` (`pack`), with "None" first and chosen; the request carries `pack` only when one is chosen; [`web/src/address.ts`](../../../../../../web/src/address.ts) reads and writes the link key `pack` (`TOP_FIELDS`, `TOP_KEYS`), so `?...&pack=painted_all&generate=1` builds with the pack and the address bar after a build keeps it; the result panel's Textures line names the pack. A line beside the control says that Recipe textures draw no pack.

## Done when
- [ ] `python -m pytest tests/test_pack_control.py -q` passes. Run under node as [`tests/test_texture_control.py`](../../../../../../tests/test_texture_control.py) runs `address.ts`, it shows: the `pack` key round trips (address to control to address); a link with no `pack` leaves the control at None and the request without a `pack` field; a `pack` value that is not in the list is a warning naming the key, not dropped silently.
- [ ] `python -m pytest tests/test_web_panel.py tests/test_web_warnings.py tests/test_look_focus.py tests/test_texture_control.py -q` passes with no test changed.
- [ ] `cd web; npx vite build` succeeds.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.
- [ ] No Python a build runs is touched, so no corpus run: `git diff --stat master -- . ":!web" ":!tests/test_pack_control.py"` is empty.

## Pitfalls
- The list comes from `/api/controls`, never from the HTML ([P-1-4](../../../../P-1-web-app/OPEN.md#p-1-4) was that mistake).
- Movement keys stay suppressed while a form field has the focus ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Web viewer").
- A commit message may not hold the frontend tool's name or the words for its local server ([`AGENTS.md`](../../../../../../AGENTS.md), "Commits and branches").
- Not looked at on the page by a person: say so in the Result; the smoke run (task 7) and the look (task 9) use it.

## Result
✔ 73fa2d19 · quick ✔ 6122 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone); not looked at on the page by a person
