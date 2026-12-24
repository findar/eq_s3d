# 1 — The relief table in the wall styles

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-488-Req-1](../requirements.md#s-488-req-1): the rule data says which walls are natural and how far they lean. An optional `[relief]` table in a wall style, with `materials`, `depth_h`, `knee`, `knee_from_h`, `max_lean` and `foot_lean` ([`design.md`](../design.md#which-walls-are-natural)). `rough` and `hewn` get one, `built` does not. The loader checks it like the other tables and names the file, table and field of a wrong value. Nothing reads it yet, so no build changes.

## Done when
- [x] Every style loads, and a wrong or missing field, a family no recipe has, and a `max_lean` of 11.5 degrees or more are each refused by name: `python -m pytest tests/test_wall_styles.py tests/test_rule_templates.py -q` passes.
- [x] No build changed: `python scripts/equiv.py check --fast` is all the same.
- [x] No theme's name is in the code: `python scripts/check_parts.py` passes.
- [x] The guide's "Wall styles" section in [`docs/TOPOLOGY_RULES.md`](../../../../../TOPOLOGY_RULES.md) has the table, and `python scripts/check_links.py` is clean.
- [x] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- Tests it will move: [`tests/test_wall_styles.py`](../../../../../../tests/test_wall_styles.py) checks the list of allowed tables and the error text. [`tests/test_rule_templates.py`](../../../../../../tests/test_rule_templates.py) fails until every field is in [`rules/_templates/walls.toml`](../../../../../../rules/_templates/walls.toml), with a type and a line of help; it needs no edit itself.
- Don't add a file to `rules/walls/`: each file there is read as a style.
- The rule editor builds its form from the template. If a form test lists a style's fields, name it in the integration note.

## Result
✔ da013f6e · quick ✔ 6165 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
