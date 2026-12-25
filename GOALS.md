# Goals

What the project is for and what to work on now. The owner sets this file; an agent reads it
and never edits it unless the owner asks. Every new slice and every small change names what it
serves from this page ([`AGENTS.md`](AGENTS.md#what-to-work-on)); "keep working" alone is not a
reason to open work.

## North star

These hold for the life of the project. The detail is in
[`AGENTS.md`](AGENTS.md#north-star-intent-from-the-user-dont-drift-from-these).

| ID | Goal |
|---|---|
| <a id="g-1"></a>G-1 | **Looks hand-made.** A level is hard to tell from a hand-built one; natural geometry over clean architecture. The Classic to PoP EverQuest look is the first style, not the only one. |
| <a id="g-2"></a>G-2 | **Walkable.** Every build can be walked end to end, and the walk gate proves it. |
| <a id="g-3"></a>G-3 | **Made from controls.** No manual modelling, no API key needed, a fresh seed every build. |
| <a id="g-4"></a>G-4 | **A starting point for a person.** The output loads and is easy to finish by hand. |
| <a id="g-5"></a>G-5 | **One generator, many outputs.** A build is a neutral scene. An EverQuest `.eqg` is one export of it and a glTF scene for game engines is another. The generator installs and runs as a library, with no EverQuest install and no EverQuest art. |

## First release

Set 2026-12-25. The first release is dungeons only. It is done when:

- all twelve dungeon themes build with no gap a player can see out of, and with roofs and floors that
  match their walls;
- all twelve pass a blind look: viewers who don't know the project judge pictures of random builds
  ([the first one](docs/acceptance/RESULTS-2026-12-25-blind.md));
- it installs as a package;
- a level opens in the EverQuest RoF2 client and in Godot.

Cities and wilderness are not part of it, and stay marked as early.

## Priorities now

Set 2026-12-12, Priority 0 added 2026-12-21, phase 4d added to it 2026-12-22; the owner changes them. Work is opened only for these, highest first, top down
([working order](docs/pillars/README.md#working-order)).

| ID | Priority | Level |
|---|---|---|
| <a id="priority-0"></a>Priority 0 | **The re-architecture** in [`docs/REARCHITECTURE.md`](docs/REARCHITECTURE.md), phases 0 to 4c: safety nets, the client proof, a neutral scene with an EverQuest and a glTF export, the prompt layer removed, props and texture sheets from asset packs. Phases 5 to 9 open only when the owner says so. Phase 4d (themes as data, and the brief an art tool reads) is open too: its step 1 (with its additions, [step 472](docs/pillars/P-9-engineering/slices/S-472-brief-layouts/tasks.md) and [step 473](docs/pillars/P-9-engineering/slices/S-473-brief-structure/tasks.md)) runs now beside phase 5; steps 2 to 8 run at phase 5's stop after its step 4, before phase 5 step 5 edits `generators/semantics.py`; then come the first four steps of [`docs/research/builders_and_history.md`](docs/research/builders_and_history.md). While a phase holds a file, no other priority's work edits it. | High |
| <a id="priority-1"></a>Priority 1 | **Layouts that feel hand-made, at the graph level:** how rooms join, loops, junctions, hubs. [Step 430](docs/pillars/P-5-look-and-feel/slices/S-430-junctions/tasks.md) (corridor junctions) is done. All eight of [step 390](docs/pillars/P-7-engaging/slices/S-390-layout-review/design.md#proposals-ranked)'s proposals were taken (2026-12-12), in its order: 1, 3 and 8 done in [step 432](docs/pillars/P-7-engaging/slices/S-432-deep-climax/tasks.md) and [step 438](docs/pillars/P-7-engaging/slices/S-438-climax-room-branch-band/tasks.md); then [step 372](docs/pillars/P-7-engaging/slices/S-372-rule-features/tasks.md)'s graph layer (its questions answered 2026-12-16); then 2 (a grammar per theme), 4 (Districts that keep their loops) and 6 (drops); 5 (stock-sized dungeons) after a timing run; 7 (halls that vary) last. | High |
| <a id="priority-2"></a>Priority 2 | **Test zones for look and feel:** one zone that shows every liquid ([step 424](docs/pillars/P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md), after step 421), and one that shows every wall, floor, ceiling and doorway material we add ([step 431](docs/pillars/P-5-look-and-feel/slices/S-431-material-test-zone/tasks.md)). | High |
| <a id="priority-3"></a>Priority 3 | **The look queue** in [`docs/acceptance/LOOKS.md`](docs/acceptance/LOOKS.md). A failed look files an item; it is fixed when its layer's turn comes. No new look-and-feel slice opens until fewer than 10 looks wait. | Normal |
| <a id="priority-4"></a>Priority 4 | **Low:** the prompt-to-client loop ([P-3-1](docs/pillars/P-3-rof2-eqemu/OPEN.md#p-3-1)), and room or decor tuning toward stock bands. Opened only when nothing above has ready work, and never from a follow-up. | Low |

## Not wanted

- Writing Classic `.s3d`; `.eqg` is enough.
- Building a level from a text prompt, and chat edits from text. Controls and edit ops only.
- Textures made by an AI model inside eq_s3d or in a work session. A pack made by a separate art pipeline is welcome, whatever made its pictures.
- Props or any other art copied from an EverQuest install.
- Creatures, loot or spawn data. A build says what each room suits; it places nothing.

## When nothing serves a priority

The lead stops opening work and reports what it would do next, for the owner to pick. It does
not open a slice from an open item that serves no priority here.
