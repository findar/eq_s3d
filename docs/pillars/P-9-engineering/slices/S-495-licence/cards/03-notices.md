# 3 — The notices travel with the code

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-495-Req-3](../requirements.md#s-495-req-3).

## Done when
- [ ] The site's code bundle ([`scripts/build_pages.py`](../../../../../../scripts/build_pages.py)) holds `LICENSE`, `LICENSE-LEVELS.md` if there is one, `CREDITS.md` and `README.md`.
- [ ] The page has a small "Licence and credits" link to a plain page that shows them, with three.js's whole MIT notice taken from the installed package at build time, not typed in.
- [ ] `scripts/check_install.py` also checks that the installed package carries the licence and the credits.
- [ ] `python scripts/build_pages.py` builds the site, and the link works in it. A test builds the Python bundle alone and finds the files in it.
- [ ] Lint exits 0.

## Pitfalls
- The commit hook refuses two words about the web tools: see "Commits and branches" in [`AGENTS.md`](../../../../../../AGENTS.md).
- The page is small on a phone: the link goes where the other small links are.

## Result
