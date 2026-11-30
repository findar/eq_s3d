# 1 — Catalogue stock doors

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
Measure which door models stock zones use: model name, its width and height (from the model's own mesh in the
client files under `EQ_PATH`), and the zones (so a theme) that use it. The local EQEmu database
([GUIDE](../../../../../GUIDE.md)) holds stock `doors` rows; read it, don't change it. Write the catalogue as rule data.

## Done when
- [x] The catalogue lists each model with its size and themes; the survey command and counts in the commit.
- [x] A test checks every catalogue model exists in the client files; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never copy anything into `F:\everquest_rof2`; never commit client art.

## Result
✔ 67e835e · 78 door models from 14447 stock rows; full suite 4780 passed
