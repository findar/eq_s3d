# 1 — The cap is 60

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-458-Req-1](../requirements.md#s-458-req-1). Raise the room cap from 30 to 60 everywhere it lives ([design](../design.md#the-cap)): one constant in `ai/schema.py` (`MAX_ROOMS`) that the clamp, the JSON schema's `maximum`, the rule planner's clamps, `main.py`'s `--rooms` and the LLM planner's text read; the page's room input `max`.

## Done when
- [x] `python -m pytest tests/test_schema.py tests/test_rule_planner.py tests/test_main_cli.py -q` green (or the files that hold those tests), with a test that 60 rooms survive `validate`, 61 clamps to 60, and `--rooms 60` parses.
- [x] `cd web; npx vite build` clean.
- [x] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bands past 30 are task 2; until then a zone past 30 is unbounded, which is right.

## Result
✔ 01c431f2, 9311e761 · 287 passed; quick ✔ 6124 passed (the 12 failing are other sessions' and the fixed property test); gate ✔ 6b33db2c 920 passed; full ✔ 6b33db2c 8503 passed (the 15 failing also fail at cf256b68, before this slice)
