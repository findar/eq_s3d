# 2 — The licence, written in

Index entry: [`tasks.md`](../tasks.md) task 2. The owner's answers are in [`archive.md`](../archive.md#decisions), decision 3.

## Goal
[S-495-Req-2](../requirements.md#s-495-req-2): PolyForm Noncommercial 1.0.0, in the name of Andrew Hodge.

## Done when
- [x] `LICENSE` at the root holds the licence's text, unchanged, from its official page: `curl -sSfL -o LICENSE https://polyformproject.org/licenses/noncommercial/1.0.0.txt` (the owner allowed this one download). The commit body gives the file's sha256 as fetched. Above the text stands the one line `Required Notice: Copyright Andrew Hodge (https://github.com/findar/eq_s3d)` and an empty line.
- [x] [`README.md`](../../../../../../README.md)'s "License" section says, in a few plain sentences: the licence's name, with a link to `LICENSE`; that the project is source-available (the words "open source" stay out, here and in the rest of the README); that anyone may use, change and share it for anything but business; that making levels for a game that is sold is business too, and whoever wants that asks first, by opening an issue; that every version published before the change stays under MIT; what the licence doesn't cover, which is the CC0 folders `packs/fixture/`, `packs/made_props/`, `packs/wildenza_psx/` and `assets/textures/kenney-retro-fantasy/`, and the painted pictures in `packs/painted_all/`, which say MIT themselves; and the trademark sentences it has today.
- [x] "Contributing" says in one sentence that a change sent in comes under the same licence.
- [x] `git grep -n -w MIT -- . ":!docs" ":!web/package-lock.json" ":!web/node_modules"` lists only the README's sentence about older versions, the painted pack's own lines (`SOURCE.md`, `pack.toml`, its row in [`CREDITS.md`](../../../../../../CREDITS.md)), and notices of other people's work. The commit body gives the list.
- [x] `pyproject.toml` has `license = "PolyForm-Noncommercial-1.0.0"` and `license-files = ["LICENSE", "CREDITS.md"]`, with `setuptools>=77.0.3` (older ones don't know the two fields together); `python scripts/check_install.py` passes, online.
- [x] **The mushrooms go.** `packs/stayretro_mushrooms/`, its row in `CREDITS.md` and its line in `scripts/parts.toml` are gone. `git grep -n -i stayretro -- . ":!docs"` finds nothing. The rules that ask for a `mushroom` stay: our own fixture pack makes one. Any place that lists the committed packs (the site's bundle, a test, a page of ours) no longer names it: say what you found.
- [x] `python -m pytest tests/test_packs.py -q -n 0`, or the files that cover packs, passes. `python scripts/check_links.py` is clean: a page under `docs/` that linked into the removed folder keeps its words and loses the link.

## Pitfalls
- The licence's text is copied, never retyped or reflowed: a changed PolyForm text may not carry its name. Git must not change its line ends: compare the committed blob's sha256 without your line with the fetched file's.
- This is not a legal opinion, and the README must not read like one.
- The painted pictures keep MIT until the owner says otherwise (asked on 2026-12-25).
- `check_install.py --offline` takes setuptools 67.6.1 from Python's own wheels, so it fails from here on unless `--wheels` names a folder with 77 or later. Run it online; [task 3](03-notices.md) says so in its docstring.

## Result

✔ c0dc79ba · 6238 passed (quick); 151 passed (pack files); check_install all passed; the MIT search also lists OPEN.md's open question about the painted pack (not this task's file)
