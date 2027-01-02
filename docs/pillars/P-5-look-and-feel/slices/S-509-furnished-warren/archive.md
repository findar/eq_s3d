# Archive — S-509 A furnished warren

## What landed

| Tasks | What landed | Merges |
|---|---|---|

## Decisions

1. Opening (2027-01-01): one theme goes all the way before the next is begun, and the warren is it: its pieces were the first made.
2. Opening: the page shows decorations with their pictures before anyone is asked to judge them.
3. Task 3: a pack of decorations lists its models in `props.json`; `ledger.json` stays the name of a texture pack's record, which tests and scripts look for. The pack is never edited here: the pipeline's `props.py deliver` writes it whole.

4. Task 4: a decorated build reads `painted_props`, `made_props`, then the fixture pack. For each kind a room asks for, and each set in turn, the models that mount there, suit the room's condition, fit and match its looks are pooled; the earlier pack wins among them, so a later pack still fills what an earlier one cannot (a ruined piece, a bone look, a smaller one).
5. Task 5: the warren has its own set and layer. In a warren only, a line mixes the models of its kind for stores and debris, a hide runner is taken before a cloth one in raw rock, and a throne takes a seat only as wide as itself (else it stands on the floor).
6. Task 5: a warren's rooms hold about 6 to 7 pieces at Normal; the layer takes rubble and stores down to stay near stock's band.
- The dark sides of walls and pieces facing away from every lamp stay as dark as they are: the owner chose it (2027-01-01).
- In raw rock a throne has no stand, the warren's least of all: a block on a mound reads as two seats, one on the other (2027-01-01).
7. Task 8: in raw rock a throne stands on a swell of the floor with no block, the ruler before it. The floor under the seat counts as taken for the roof rule, as the block did. A hide runner's pieces stay level, so beside a swell it begins at the swell's foot.

## Follow-ups

## Notes

- The painted pack has no hide runner, so a warren's runner is the fixture pack's; it stops where a dais rises.
- Some of the pack's stump chairs stand as tall as its tables; `made_props` rocks read grey and webs white in a brown cave.
- A totem with no flame counts as a light (`rules/packs.toml` category), so it gets a lamp.
