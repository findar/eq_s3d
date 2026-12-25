# 2 — The licence, written in

Index entry: [`tasks.md`](../tasks.md) task 2. The lead writes the owner's answers into [`archive.md`](../archive.md#decisions) before this starts; where a line below says "if", go by them.

## Goal
[S-495-Req-2](../requirements.md#s-495-req-2).

## Done when
- [ ] `LICENSE` at the root holds the chosen licence's text, unchanged, from its official page, with the owner's copyright line. For PolyForm Noncommercial 1.0.0: the text from <https://polyformproject.org/licenses/noncommercial/1.0.0.txt>, and the line `Required Notice: Copyright <name> (<repository's address>)` above it.
- [ ] If the owner allows levels in games that are sold: a short `LICENSE-LEVELS.md` says so in plain words. It allows using the program to make levels for any game, and using, changing and selling those levels. It does not allow selling the program, or a service that runs it. The README and `LICENSE` point to it.
- [ ] [`README.md`](../../../../../../README.md)'s "License" section names the licence, says "source-available" and not "open source" if it forbids commercial use, says that revisions before the change stay MIT, and lists what it doesn't cover: the CC0 packs by folder, and the trademark line it has today.
- [ ] Every place that says MIT for our own work is settled: README.md, CREDITS.md, `packs/painted_all/SOURCE.md`, `packs/painted_all/pack.toml`. The painted pack keeps MIT unless the owner said otherwise.
- [ ] `pyproject.toml` has `license` as an SPDX expression and `license-files`, with `setuptools>=77.0.3`; `python scripts/check_install.py` passes.
- [ ] If the mushrooms go: `packs/stayretro_mushrooms/`, its credits row and its line in `scripts/parts.toml` are gone, and no theme or test names them. If they stay: its `SOURCE.md` records the page's request.
- [ ] `python -m pytest tests/test_packs.py -q -n 0` (or the files that cover packs) passes, and `python scripts/check_links.py` is clean.

## Pitfalls
- The licence's text is copied, never retyped or reflowed: a changed PolyForm text may not carry its name.
- This is not a legal opinion, and the README must not read like one.

## Result
