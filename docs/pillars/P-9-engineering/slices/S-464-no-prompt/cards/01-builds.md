# 1 — Nothing a controls build runs calls a planner or an AI

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-464-Req-1](../requirements.md#s-464-req-1), [S-464-Req-2](../requirements.md#s-464-req-2). The biome comes from the plan's fields, not from words in its description; the AI texture provider, its branches in `get_provider` and `prefer_ai` go; `scripts/generate_profile.py` plans from controls.

## Done when
- [x] Find out first what a controls request feeds `resolve_biome` and write it in the archive's Decisions: by reading, its description is empty, so it always gives plains with no tree density of its own.
- [x] `python scripts/equiv.py check --fast` passes with no re-record: if the wilderness cases hold it is a `Move:`, if not a `Behaviour:` for those cases alone.
- [x] `grep -rnE "openai|anthropic|import requests|prefer_ai"` over the code and `requirements.txt` finds only the planner files task 3 deletes.

## Pitfalls
- A saved zone whose biome was swapped (`biome_substitution` in its spec) still writes its sidecar.
- `textures.library` and the `ai` Texture_Mode's name in old saved manifests: a partial rebuild of such a zone must still take the parent's pictures.

## Result
✔ def953db · 71 passed
