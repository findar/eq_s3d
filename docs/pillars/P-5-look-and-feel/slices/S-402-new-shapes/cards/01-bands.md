# 1 — Part numbers as bands

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-402-Req-3](../requirements.md#s-402-req-3). Let any number in a template part (`at`, `radii`, `radius`, `from`, `to`, `reach`) be a `[low, high]` band as well as a number. A room draws each band once from its own random stream, after every draw it makes today, so a template with no bands draws exactly as before. Each band in a part is drawn on its own, so a dog bone's two ends can come out different sizes. The loader refuses a band whose low is above its high, or whose low end breaks `min_width_h`. Document the form in the `templates.toml` header and in `docs/TOPOLOGY_RULES.md`'s "Shape templates" section. Add a test helper that yields a template's corner draws (each band at its low and its high), so task 2's contract tests can walk them.

## Done when
- [x] `python scripts/record_rooms.py --check` and `python scripts/record_worlds.py --check` unchanged, and the goldens unchanged (today's five have no bands).
- [x] `pytest tests/test_shape_templates.py`: a temporary template with a banded part draws different proportions on different rooms, the same proportions for the same seed, and every draw inside its bands; a bad band (low above high, or a part narrower than `min_width_h` at its low end) is refused with the template and field named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 398's archive decision 3: today's five draw to the last bit and keep every random draw's order, so draw the bands after everything a room draws today, and only when the template has any.

## Result
✔ 1cc62417 · quick 5266 passed, 7 xfailed; gate and full: lead batch; batch 6bfe19c0 gate ✔ 855 passed, full 7573 passed, 3 failed (f9 hewn plain and hewn mine_delve: P-5-307, step 404; tomb golden recaptured in ecabc05a); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
