# 9 — Close the holes the phase check found

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
[S-461-Req-1](../requirements.md#s-461-req-1). Close the holes in [the phase check](../archive.md#the-phase-check-task-7) that are in the checkers themselves, before any code moves.

## Done when
- [x] The fast list runs the pipeline, the export and the server, and an archive's container is compared: `python scripts/equiv.py check --fast` passes.
- [x] A new folder of modules, an empty list, a reversed range, a `Move:` that changes a check and a missing mypy each fail: `python -m pytest tests/test_equiv.py tests/test_check_parts.py tests/test_check_commits.py`.

## Pitfalls
- A re-record may add only the new field: compare old and new records field by field.

## Result
✔ 57 cases, 37 of them fast; the re-record adds the archive's own hash and nothing else
