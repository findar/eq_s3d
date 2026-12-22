# 1 — The pack format, its loader and its check

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-465-Req-1](../requirements.md#s-465-req-1) and [S-465-Req-2](../requirements.md#s-465-req-2), as [the plan's steps 1 to 3](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) list them. Nothing in a build calls it yet.

## Done when
- [x] `python -m pytest tests/test_packs.py`: a model's axes and scale (a known corner), node transforms baked, the base colour texture, each measured fact, and one refusal for every fault the plan names.
- [x] `python scripts/check_pack.py <folder>` exits 0 on a good pack and 1 on each bad one, naming the model and the fault.
- [x] The manifest has a home for every field placement reads of `Tags` and `Model` ([`generators/decor/catalogue.py`](../../../../../../generators/decor/catalogue.py)); the archive's Decisions list which home each took: manifest, measured, rule default, or gone.
- [x] The caps, the budget and the named defaults are in rule data; `python scripts/check_parts.py` shows `packs` importing only `model` and `scene`.
- [x] `python scripts/equiv.py check --fast` passes with no re-record; quick tier ✔; gate and full: lead batch.

## Pitfalls
- The loader runs in the browser page, on what the page already loads: no new package.
- The units: glTF is Y up in metres; the number for a metre is already in `exporters/gltf`. Keep it in one place.
- A manifest and its files come from strangers: a path that leaves the pack's folder, a huge count in a buffer view or a corrupt picture must be a refusal, not a crash or a read elsewhere.
- Measure as [`scripts/prop_catalogue.py`](https://github.com/findar/eq_s3d/blob/caa17cca/scripts/prop_catalogue.py) measures the stock models, or placement's distances change meaning.

## Result
✔ 1b2b3ef0 · quick 5919 passed; gate and full: lead batch
