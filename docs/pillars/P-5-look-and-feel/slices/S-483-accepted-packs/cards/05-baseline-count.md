# 5 — The baseline count and its route

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-483-Req-6](../requirements.md#s-483-req-6), as [`design.md`](../design.md), "The baseline", says. A new module `generators/pack_baseline.py`: `themes()` (the dungeon themes' names from `ai.themes.themes()`), `plan(theme)` (the theme's pinned zone: a dungeon of the rooms and seed in the new `styles/pack_baseline.json`) and `row(theme, pack)` (the plan's controls for a link, the names of the zone's surface materials the pack draws and of those it does not). In [`server/app.py`](../../../../../../server/app.py): `GET /api/pack_baseline?pack=<name>` (the themes, the rooms, the pack) and `GET /api/pack_baseline?pack=<name>&theme=<theme>` (one row); a pack that is not offered or a theme that is not one is a 400.

`styles/pack_baseline.json`: `{"rooms": 12, "seed": <n>, "seeds": {}}`. Pick the first seed from 1 at which the most themes build with the pack and pass both gates; a theme that fails at it gets its own first passing seed under `seeds`, by name. That table is data a person may read; no code names a theme.

## Done when
- [ ] `python -m pytest tests/test_pack_baseline.py -q -m "not slow"` passes: the route lists as many themes as `ai.themes.themes()` has; a row's two lists share no name and together are the spec's surface materials; an unknown pack or theme is a 400; a theme file added through `EQ_S3D_THEMES` gets a row at the common seed (in a child process, as [`tests/test_theme_list.py`](../../../../../../tests/test_theme_list.py) does, without editing it).
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_pack_baseline.py -q` passes, with the `slow` test: for every theme, the pinned zone built through `/api/generate` with the pack answers 200 at its pinned seed (both gates pass), and the row's two lists are the build's own: the surface materials of its sidecar's Texture_Manifest (every entry whose mode is not `vegetation`, `sites`, `decor` or `ladder`), those with `"texture_mode": "pack"` against the rest.
- [ ] The commit body has the table the page will show: each theme, its seed, "N of M from the pack" and the names not painted.
- [ ] `python scripts/heavy.py run -- python scripts/equiv.py check --fast`: every case the same, nothing recorded again.
- [ ] `python scripts/check_parts.py` is clean, with the new module in the `app` part of [`scripts/parts.toml`](../../../../../../scripts/parts.toml) and no new recorded violation; `python scripts/lint.py` is clean.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.

## Pitfalls
- A build may name a material its spec does not (check a corridor's doorway sheet, a hidden wall, a covered floor). Where it does, add it as the build does. If the lists can't match without building, stop and report: the count then comes from builds, and the page's design goes back to the lead ([`design.md`](../design.md), question 10).
- A spec made outside `asked_pack` lacks the bands the pack's walls carry (wizard lair's frieze and panel at seed 1); make it inside.
- A pinned seed that fails the walk gate answers 503, not a retry: that is why each theme's seed is proven.
- The 12 builds with a pack are no shared build; build each once for the module and say why in the test's opening lines. [`tests/conftest.py`](../../../../../../tests/conftest.py) is held by step 484.
- After a layout change the pinned zones move ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A layout change moves every open look's rooms"): the slow test is what says a seed stopped passing.
- No new layout number: the seed and room count are not the texture sheet's, so [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) is unchanged.
- [`rules/`](../../../../../../rules) is being reshaped by another agent; the file goes in `styles/`.

## Result
✔ 2be7f649 · quick ✔ 6134 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone). Counted from the zone's mesh, not the spec alone (archive Decision 7). `scripts/lint.py` not run: ruff and mypy are not on the machine.
