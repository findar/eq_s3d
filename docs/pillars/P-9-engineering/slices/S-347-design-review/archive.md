# Archive — S-347 Design review

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Design review is step 347** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The big files cost queueing, not conflicts** (task 1): of 683 merges 67 conflicted, 52 on `docs/acceptance/README.md`, 10 on the goldens in `tests/test_layout_engine.py`, 2 in code. Splits are judged by the `Owns` they free, and a pure move is proved by unchanged goldens.
3. **Measurements are rerun with `scripts/design_metrics.py`** (task 1), read only; the proposals' order is the user's choice ([task 3](cards/03-look.md)).

## Follow-ups

- Docs disagree with the code (task 1, design "Where the docs and the code disagree"): ARCHITECTURE module-map sizes, the `c3d9b99` stamps, "steps 1 to 35", zone lines "not built", P-2 ladders "none generated", P-1 CLI flags.
- The quick tier is 5,070 tests in 532 s, not the ~3,029 in ~210 s that `AGENTS.md` and the P-9 DESIGN say; 40 quick tests run over 17 s though `slow` means 10 s or more (task 1).
- Proposals 1 to 10 in [design.md](design.md#proposals-ranked) wait on the user's choice.
