# Archive — S-64 Test hygiene

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Each PFS entry is read where it sits: 20 MB stock `.eqg` reads 1.8-9.7 s to 0.3-0.7 s, every entry byte-identical | `5558eb52` |
| 2 | `test_versions` makes its own decor rebuild (order-free); `test_zoneplan_normalisation` asserts the outdoor no-size rule; P-1-17 found fixed by step 46 | `c2ed6311` |

## Decisions

1. **Test hygiene is step 64** (the user, 2026-11-30: "Keep on going maximum speed ahead"). Opened from open items whose files no step in flight owns.
2. **P-1-17 needed no change here**: `96c1f547` (S-46-cli-planner/3) already fixed and pinned "cave outdoor dungeon"; it was never marked fixed. Task 2 re-ran it at thorough three times.
3. **An unset size on a landscape zone is a valid plan** (`""`, its area drawn; step 35): `test_zoneplan_normalisation` asserts that exact domain rather than the four sizes (P-1-26).

## Follow-ups

- `analyzer/zonelist.py` still inflates the name block from `data[offset:]` (one copy of the archive tail per file it lists); `_inflate_chunks(data, size, offset)` reads it in place (outside task 1's Owns).
- `test_versions.py::test_two_rebuilds_at_once_take_two_numbers` failed once in file order while a thorough run and another agent's sweep loaded the machine, and passed in six later runs (file order and random); the message was cut off. Suspect its 60 s build barrier timing out under load; unconfirmed.
