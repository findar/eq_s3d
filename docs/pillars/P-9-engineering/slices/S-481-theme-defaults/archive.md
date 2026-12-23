# Archive — S-481 A default for a theme with no row

## What landed

## Decisions

1. The lead's rulings at opening (2026-12-23). The default is a name, `default = "fortress"`, not a table of its own: a table would become a Purpose and change shipped builds. Lights, decor, Sets and the scales' theme Layers get no default row: "each has a default" is read as "each has a stated default", and the check says what no row means in each. The check lists and exits 0; a test pins the shipped answer. It lives in `generators/theme_rules.py` with `scripts/theme_defaults.py`. `purpose_light`'s `KeyError` stays. Theme names in example text of error messages are step 7's to rule on. `tests/test_add_theme.py` gains no check here.

## Follow-ups

## Notes
