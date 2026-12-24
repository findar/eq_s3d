# 2 — The request's field

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
The server's part of [S-483-Req-3](../requirements.md#s-483-req-3), in [`server/app.py`](../../../../../../server/app.py), the way `textures` is done there: `pack` is a top-level field of the `/api/generate` request; any value but `""` or an offered name is a 400 that lists the offered names; the build runs inside `builder.asked_pack(...)` beside `texture_mode`; the choice is saved with the request, is part of the warm key, and is named in the answer and the versions listing. `/api/controls` gains `pack`: `{"values": [...], "default": ""}` from `builder.offered_packs()`.

[`ai/schema.py`](../../../../../../ai/schema.py) is not edited: the field is the request's, not the plan's.

## Done when
- [ ] `python -m pytest tests/test_pack_request.py -q` passes. It shows:
  - `/api/controls` lists `painted_all` under `pack`;
  - a temple of 6 rooms asked for with `"pack": "painted_all"` answers 200, its answer names the pack, its sidecar has a material drawn as `pack`, and its saved request has `"pack": "painted_all"`;
  - a rooms reroll of that zone and an edit of it keep the pack (their sidecars still have a `pack` material) and the versions listing names it;
  - the same request with no `pack`, sent after it, has no `pack` material, and its saved request has no `pack` key;
  - a warmed build with the pack is not the answer to the same request without it;
  - `"pack": "nope"` is a 400 naming `painted_all`.
- [ ] `python -m pytest tests/test_texture_control.py tests/test_server.py tests/test_browser_bridge.py -q` passes with no test changed.
- [ ] `python scripts/heavy.py run -- python scripts/equiv.py check --fast`: every case the same, nothing recorded again.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` passes.

## Pitfalls
- Use `fullmatch`, never `match` with `^...$`, if the name is checked by pattern ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Use `fullmatch`"); checking it against the offered list is enough.
- The request is saved with `exclude_none`: leave `pack` out when none is asked, so an unasked build's `<name>.request.json` is the bytes it was.
- Reuse one built zone for the module's tests where a test only reads it ([`AGENTS.md`](../../../../../../AGENTS.md), "Reuse a shared build").
- Never start the server with a blocking shell call; the tests use the test client.

## Result
✔ 7b6843a9 · quick ✔ 6122 passed; batch `b9accc1c`: gate 889 passed, full 8578 passed, 1 failed (a tree timing test, passes alone)
