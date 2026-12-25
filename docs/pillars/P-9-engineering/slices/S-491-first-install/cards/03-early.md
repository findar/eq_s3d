# 3 — What is early says so

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-491-Req-5](../requirements.md#s-491-req-5). [The first release](../../../../../../GOALS.md#first-release) is dungeons only. A city, a wilderness and an outdoor dungeon (rooms under a wilderness hill) still build and can be walked, but nobody has finished how they look. Whoever picks one should know before they judge it.

## Done when
- [ ] One place says which types are early: `EARLY_ZONE_TYPES` in [`generators/zone_types.py`](../../../../../../generators/zone_types.py), with a comment that gives the reason. `zone_type_listing()` gives each entry `early`, true or false.
- [ ] The page's list reads "City (early)", "Wilderness (early)" and "Outdoor dungeon (early)", each with the tooltip "Early: it builds and can be walked, but its look isn't finished. The first release is dungeons." The three fixed options in [`web/index.html`](../../../../../../web/index.html) say the same, for when the list can't be fetched. The values don't change, so every link still works.
- [ ] `python main.py generate --help` says so in the line for `--zone-type`, from the same constant.
- [ ] [`README.md`](../../../../../../README.md), "What it does": one sentence after the zone types.
- [ ] Three tests compare a whole entry of the list and now hold `"early": True` for the wilderness: `test_zone_types_and_themes_listings_are_identical` and `test_zone_types_lists_wilderness_as_enabled` in `tests/test_server.py`, and `test_wilderness_is_offered` in `tests/test_wilderness_build.py`. The first of them also holds `early` false for `dungeon` and true for the other three.
- [ ] `python -m pytest tests/test_server.py tests/test_hygiene.py tests/test_outdoor_dungeon_controls.py tests/test_wilderness_build.py tests/test_cli_controls.py -q -n 0 -m "not slow and not gate"` passes; in `web`, `npx tsc --noEmit` finds nothing new and the page builds.
- [ ] You opened the built page and saw the four names in the list.

## Pitfalls
- Don't switch any type off, and don't change the default: `dungeon`.
- The commit hook refuses two words about the web tools: see "Commits and branches" in [`AGENTS.md`](../../../../../../AGENTS.md).

## Result
