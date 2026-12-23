# Archive — S-479 Structure for ribbed and coffered vaults

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `bba97494` | `generators/textures/structure.py` gives a structure for a ribbed and a coffered vault: its pieces, and five arrays saying where its ribs or rails and its bosses are; the format document names them |

## Decisions

- **Where, not how high** (task 1): the brief says where a rib's middle line and a boss's middle are, and three widths. How far a rib stands and its shape are the art tool's.
- **Only a vault of mouldings has the five arrays** (task 1): they are written after the eight every file has, so no other texture's file changes and a reader that knows only the eight still reads every file.
- **A ribbed vault's pieces run under its ribs** (task 1): the web's courses are given across the whole tile, for a tool to draw a ground and raise the ribs over it. A coffer is one piece with no joint.
- **A doorway sheet has no structure** (task 1): it is a pack picture with no recipe, so there is no layout to give. An art tool lays it by its own rule.

## Follow-ups

## Notes

- Over the 12 dungeon themes and no theme (2 seeds), 47 of 92 slots have a structure, up from 45: the fortress's ribbed vault and the wizard's lair's coffered one. Without one: cave rock 23, liquid 13, doorway sheet 4, trim 2, bones 2, ice 1.
- No file under `tests/fixtures/brief/tomb/` changed: the tomb's ceiling is a barrel vault.
- The art pipeline already raises ribs and bosses from these arrays (procedural-asset-pipeline `167e000`).
