# 3 — The notices travel with the code

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-495-Req-3](../requirements.md#s-495-req-3).

## Done when
- [ ] The site's code bundle ([`scripts/build_pages.py`](../../../../../../scripts/build_pages.py)) holds `LICENSE`, `LICENSE-LEVELS.md` if there is one, `CREDITS.md` and `README.md`.
- [ ] The page has a "Licence and credits" button (`secondary`, in the header's first group, after "Art packs", with no new style) that opens `./licence.html` in a new tab, as that button does. `build_pages.py` writes `web/dist/licence.html` after the web build, which empties that folder, and with `--skip-web` too: our licence and credits, and three.js's whole MIT notice from `web/node_modules/three/LICENSE`, not typed in.
- [ ] `scripts/check_install.py` also checks that `eq_s3d-*.dist-info/licenses/` in the new environment holds `LICENSE` and `CREDITS.md`, where [task 2](02-licence.md)'s `license-files` puts them, and its docstring says what `--offline` now needs. It passes.
- [ ] `python scripts/build_pages.py` builds the site: `web/dist/licence.html` holds "three.js authors", and `web/dist/index.html` names `./licence.html`.
- [ ] `tests/test_pages_bundle.py` calls `build_pages.build_python_bundle` on a temporary file and finds `LICENSE`, `CREDITS.md` and `README.md` in it (and `LICENSE-LEVELS.md` if there is one).
- [ ] `.github/workflows/pages.yml` also runs on a change to `LICENSE*`, `CREDITS.md` and `README.md`.
- [ ] Lint exits 0.

## Pitfalls
- The commit hook refuses two words about the web tools: see "Commits and branches" in [`AGENTS.md`](../../../../../../AGENTS.md).

## Result
