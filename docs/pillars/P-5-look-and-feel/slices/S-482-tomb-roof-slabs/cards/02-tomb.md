# 2 — The tomb's ceiling of roof slabs

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-482-Req-3](../requirements.md#s-482-req-3) and [S-482-Req-4](../requirements.md#s-482-req-4): `rules/themes/tomb.toml`'s ceiling row becomes a running bond of slabs 256 by 128 pixels, a step darker than the walls. The pinned builds, the material snapshot and the tomb brief's fixture that hold `tomb_ceiling` are recorded again, and a look is added to the running look list.

## Done when
- [ ] `python scripts/equiv.py check` (the full corpus) before recording: the commit body lists the cases that differ, and each is a build that draws `tomb_ceiling`.
- [ ] `python scripts/equiv.py record --force <those cases>`, then `python scripts/equiv.py check <those cases>` says the same.
- [ ] `python scripts/material_snapshot.py` written again; `python scripts/material_snapshot.py --check` clean.
- [ ] `python scripts/texture_brief.py --theme tomb --output <scratch>` copied into `tests/fixtures/brief/tomb/`; the commit says what changed there; `python -m pytest tests/test_theme_brief.py -q` passes.
- [ ] One `Behaviour:` commit; `python scripts/check_commits.py master..HEAD` clean; `python scripts/check_links.py` clean.
- [ ] Quick tier under `python scripts/heavy.py run`; gate and full: lead batch.

## Pitfalls
- Record only the cases the check lists ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture": never re-record to make a check pass).
- A layout change moves a look's rooms ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Geometry / fields"): this one changes a picture only, so room ids hold.

## Result

✔ `8aca431f` · quick ✔ 6049 passed, 7 xfailed (6048 in the run, then the one re-pinned test alone); gate and full: lead batch
