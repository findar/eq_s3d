# 7 — The site: the deploy's paths and the smoke run

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-483-Req-4](../requirements.md#s-483-req-4). In [`.github/workflows/pages.yml`](../../../../../../.github/workflows/pages.yml): `packs/**` joins the paths that deploy the site, so a pack release alone reaches it. In [`scripts/pages_smoke.py`](../../../../../../scripts/pages_smoke.py), two more checks on the built site:

1. A dungeon asked for in the page with `pack` (the first name `/api/controls` offers) answers 200 and its sidecar has at least one material with `"texture_mode": "pack"`; the same request with no `pack` has none.
2. `baseline.html` shows one row for each theme `/api/controls` lists, the first row has its "N of M" numbers within the smoke run's time limit, and its link carries `pack=`.

## Done when
- [x] On a site built with `python scripts/build_pages.py --base /eq_s3d/` and served in the background from a folder that holds `web/dist` as `eq_s3d` (start `python -m http.server` with `Start-Process`, and stop it after), `python scripts/pages_smoke.py http://localhost:8080/eq_s3d/ --shot <scratch>/pages-smoke.png` exits 0 and prints both new checks as passed.
- [x] With the `pack` field taken out of the page's request by hand (not committed), the first check fails: say in the Result that this was tried.
- [ ] `python scripts/lint.py` is clean.
- [x] The Result says how much longer the smoke run takes with the two checks (the deploy's limit is 40 minutes).

## Pitfalls
- Never start the server with a blocking shell call ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Never start long-running processes").
- The smoke run needs `pip install playwright` and `playwright install chromium`; if they are not on the machine, stop and say so, don't install into the shared environment.
- Mark the tutorials as seen on the new page too, or its first-visit tour covers the table (`TOURS_SEEN_JS`).
- The deploy also runs on Linux, where a count could differ from this machine's: the check reads what the page shows, never a number written in the script.
- `exporters/` and `scene/` are not in the deploy's paths either. That is not this step's: note it in the Result for the lead.
- The screenshots go to a scratch folder under `F:\Dev Projects\eq_s3d-scratch`, deleted when done.

## Result
✔ 7e9331d8 · quick ✔ 6167 passed; gate and full: lead batch. Both checks passed twice; the first failed with the page's `pack` field taken out by hand, the second with `pack` taken out of the baseline link. They add 21 to 28 s and wait at most 600 s each. Proved with the real graphics driver (d3d11) through a scratch wrapper, not the deploy's software renderer, which stalls at the first frame on this machine; plain `python -m http.server` sends `.js` as `text/plain` here, so a scratch server sent the right types. Not checked: Linux and the real deploy. `scripts/lint.py`: nothing new from this change, 3 findings already on master. `exporters/` and `scene/` are not in the deploy's paths either (not this step's).
