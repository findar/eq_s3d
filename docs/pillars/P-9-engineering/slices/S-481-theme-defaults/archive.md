# Archive — S-481 A default for a theme with no row

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23). The default is a name, `default = "fortress"`, not a table of its own: a table would become a Purpose and change shipped builds. Lights, decor, Sets and the scales' theme Layers get no default row: "each has a default" is read as "each has a stated default", and the check says what no row means in each. The check lists and exits 0; a test pins the shipped answer. It lives in `generators/theme_rules.py` with `scripts/theme_defaults.py`. `purpose_light`'s `KeyError` stays. Theme names in example text of error messages are step 7's to rule on. `tests/test_add_theme.py` gains no check here.
2. The purposes file's default (task 1). `rules/rooms/purposes.toml` has a top-level key, `default = "fortress"`, above its first table. `parse_purposes` takes it as optional; a `default` that is not a string, or names no `[purposes.<theme>]` table of the file, is refused at `top level`, field `default`, and the file is then checked as one with no default. With a default, a theme of `VALID_DUNGEON_THEMES` with no table is not refused; with none it is refused as before, word for word (`purposes.<theme>`). `Purposes` gains `default` (the name, or `""`) and `theme(name)`: the theme's own table, else the default's as a copy whose `name` is the asked name, else `KeyError`. `kind_types` asks through `theme`, so it answers for any name when the file has a default, and a `[[purpose]]` entry whose `when` names the default theme does not hold for a theme leaning on it. `Purposes.themes` is still the file's own tables (12). The template has a field `default` (`type = "text"`, `kind = "theme"`).

## Follow-ups

## Notes
