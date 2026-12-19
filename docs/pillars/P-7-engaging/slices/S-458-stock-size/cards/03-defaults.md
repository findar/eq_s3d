# 3 — Stock-sized defaults

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-458-Req-3](../requirements.md#s-458-req-3). `_SIZE_ROOMS` medium 16, large 24, huge 40 (small 3), and the page's room input starts at 16 ([design](../design.md#stock-sized-defaults)).

## Done when
- [ ] `python -m pytest tests/test_rule_planner.py tests/test_district_races_words.py -q` green (or the files that pin a size's count); tests that pinned a size's old count re-pinned, none loosened.
- [ ] `cd web; npx vite build` clean.
- [ ] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). A test that builds at an explicit count doesn't move; if one does, find out why.

## Result
