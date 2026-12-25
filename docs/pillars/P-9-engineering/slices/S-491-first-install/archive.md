# Archive — S-491 First install

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `f79195b0` | `pip install .` gives an `eq-s3d` command; [`scripts/check_install.py`](../../../../../scripts/check_install.py) proves an installed copy builds what the checkout builds, on GitHub too |
| 3 | `edaba165` | The page, the help and the README mark cities, wilderness and outdoor dungeons as early |

Merged in `31846766` and `0477cb8a`.

## Decisions

1. Opening (2026-12-25): the package takes the exact versions [`requirements.txt`](../../../../../requirements.txt) pins, because numpy, scipy and Pillow decide a build's bytes and it lives in an environment of its own until phase 8.
2. Opening (2026-12-25): it needs Python 3.12 or newer. The pinned numpy and scipy do, so the README's and the plan's "3.11" could not have worked.
3. Task 1: an install leaves out `server/`, `scripts/`, the gallery pictures and `styles/generated/`. A new data folder a build reads goes in `pyproject.toml`'s include list and `install.yml`'s paths, and `tests/test_install.py` fails until it does.
4. Task 1: only `scripts/check_install.py` without `--offline` (GitHub's run) proves the five libraries are enough; `--offline` borrows the system's.

## Follow-ups

## Notes
