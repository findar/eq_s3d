# 6 — The baseline page

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-483-Req-7](../requirements.md#s-483-req-7): a fourth page of the site, `web/baseline.html` with `web/src/baseline.ts`, entered in [`web/vite.config.ts`](../../../../../../web/vite.config.ts)'s inputs (the in-browser Python is injected into it, as into the rules page). It reads `pack` from its address (the first of `/api/controls`'s `pack` values when left out), asks `/api/pack_baseline` for the themes, then for one row at a time, and fills a table as rows arrive: the theme in plain words (`/api/controls` `words`), "N of M from the pack", the names not painted yet, and a link that opens the viewer on that zone with the pack and `generate=1`. A last line sums the rows. A row whose request fails says so and the rest go on. The viewer's bar gets a link to the page.

## Done when
- [ ] `cd web; npx vite build` succeeds and `web/dist/baseline.html` exists.
- [ ] `python scripts/build_pages.py --base ./` succeeds; `web/dist/baseline.html` loads the in-browser Python (it holds the `boot` script) and `web/dist/py/eq_s3d.zip` holds `packs/painted_all/pack.toml` and `styles/pack_baseline.json`: `python -c "import zipfile; n = zipfile.ZipFile('web/dist/py/eq_s3d.zip').namelist(); assert 'packs/painted_all/pack.toml' in n and 'styles/pack_baseline.json' in n"`.
- [ ] `python -m pytest tests/test_web_panel.py tests/test_web_warnings.py -q` passes with no test changed.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.
- [ ] No Python is touched: `git diff --stat master -- . ":!web"` is empty for this task's commits.

## Pitfalls
- The row's link is built from the row's controls with `address.ts`'s keys; don't write the key names twice if the page can import them.
- The page writes no theme's name: rows come from the route.
- On the site each row waits on Python in the page: show which row is being counted, and never block the table on the slowest row.
- A commit message may not hold the frontend tool's name or the words for its local server ([`AGENTS.md`](../../../../../../AGENTS.md), "Commits and branches").
- `web/node_modules` is shared with the main checkout; change no package ([`AGENTS.md`](../../../../../../AGENTS.md), "Parallel agents").
- Not looked at by a person: task 7's smoke run opens it, and the look (task 9) starts from it.

## Result
✔ 13875d04 · quick ✔ 6134 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone). Seen in a browser on the pages build served locally.
