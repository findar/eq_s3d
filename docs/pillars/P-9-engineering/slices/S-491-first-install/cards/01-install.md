# 1 — It installs, and GitHub proves it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-491-Req-1](../requirements.md#s-491-req-1) to [S-491-Req-4](../requirements.md#s-491-req-4). The trial's `pyproject.toml` worked as it stands and is the start:

```toml
[build-system]
requires = ["setuptools>=67"]
build-backend = "setuptools.build_meta"

[project]
name = "eq-s3d"
version = "0.1.0"
requires-python = ">=3.12"

[project.scripts]
eq-s3d = "main:main"

[tool.setuptools]
py-modules = ["main"]

[tool.setuptools.packages.find]
include = ["ai*", "analyzer*", "core*", "exporters*", "generators*", "packs*", "scene*", "rules*", "styles*", "assets*"]
namespaces = true

[tool.setuptools.package-data]
"*" = ["*"]
```

A build loads five outside libraries: numpy, scipy, trimesh, Pillow and python-dotenv (`core/env.py`).

## Done when
- [ ] `pyproject.toml` has those tables, a one-line description, `readme`, and the five libraries at exactly [`requirements.txt`](../../../../../../requirements.txt)'s versions. It leaves out what no build reads: `assets/textures/generated/` (18 MB of gallery pictures) and any `__pycache__`. The wheel is under 30 MB.
- [ ] `python scripts/check_install.py` makes an environment in a temporary folder, installs the checkout into it, and from another empty folder, with `EQ_PATH` and `PYTHONPATH` unset, runs the installed `eq-s3d` command: a dungeon, a wilderness and a city, small, at pinned seeds, each with `--gltf`. For each: the command exits 0, the walk gate passed, the `.glb` opens in trimesh with faces in it, and no module of ours was loaded from the checkout. It then builds the same three from the checkout and compares: every entry of each `.eqg` is the same (the file's last four bytes are the write time), and so is the `.glb`. One line for each check, exit 1 on any failure, and it deletes what it made.
- [ ] `--offline` does it with nothing downloaded: the environment sees the system's libraries (`--system-site-packages`), and pip runs with `--no-index --no-deps --find-links` on a folder of wheels, by default Python's own `Lib/test/wheeldata` (it has setuptools 67.6.1 and wheel 0.43.0). This is how it runs on this machine, in at most 3 minutes.
- [ ] `.github/workflows/install.yml` runs it, without `--offline`, on windows-latest (`OPENBLAS_CORETYPE: Haswell`, as [`tests.yml`](../../../../../../.github/workflows/tests.yml) does, and why it does) with Python 3.12 and 3.13, on a push to master that changes `pyproject.toml`, `requirements.txt`, `main.py`, `scripts/check_install.py`, that file, or any of the installed folders, and by hand. It asks for `contents: read` only.
- [ ] `tests/test_install.py`, quick, with no install and no build: every top-level folder a module of the package looks up from the repository's root (`Path(__file__).resolve().parent.parent / "<folder>"` and the names built from it, read with `ast`) is one the package includes; every tracked file under `rules/` and `styles/` is covered; the five versions equal `requirements.txt`'s; the module list has every top-level package `main.py` reaches.
- [ ] `--edit`, which needs the server, says so in one line and exits 2 in an installed copy, where `server` isn't there. In the checkout it works as before.
- [ ] [`README.md`](../../../../../../README.md): an "Install it" part of at most 15 lines (its own environment and why, `pip install` from a checkout, one `eq-s3d generate` line, where the files go), and "Python 3.12 or newer" in place of 3.11.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. `python scripts/check_links.py` is clean.

## Pitfalls
- Download nothing on this machine: no pip from the network, no wheel from the web. GitHub's run is the one that installs from the network, and the lead reads it after the merge.
- Your temporary folder goes under `F:\Dev Projects\eq_s3d-scratch\s491\` (the C: drive is small); on GitHub, the system's.
- `python -I` still sees the folder of a script it runs: start the installed command itself, from an empty folder.
- `.gitignore` leaves out `build/`, `dist/` and `*.egg-info/`, and pip may make `build/` in the source folder: build from a copy, so the checkout stays clean and a second run can't pick up a stale one.
- Don't rename a package, and don't touch the 45 lookups: that is phase 7's helper.
- The commit hook refuses the words "Vite" and "dev server".

## Result

✔ f79195b0 · 6213 passed, 7 xfailed (quick); `check_install.py --offline` all passed in 113 s; GitHub's run: after the merge
