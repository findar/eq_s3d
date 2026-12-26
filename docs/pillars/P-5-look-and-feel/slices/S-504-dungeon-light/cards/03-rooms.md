# 3 — The rooms' lamps as picked

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-504-Req-3](../requirements.md#s-504-req-3) and [S-504-Req-4](../requirements.md#s-504-req-4). The values come from the pick ([`archive.md`](../archive.md), "Decisions"); the lead writes them here before the task starts.

## How it is today
Read on 2026-12-25: a room's light is a colour by its kind (`_WARM`, `_COLD`, `_ARCANE` and the rest in `generators/semantics.py`), times the kind's strength, times a fade by depth. `_room_light` compares colours by value, so a new colour must keep that working. The spec has one lamp a room; the entryway's, the Props' and the fill lights are added in `ZoneBuilder._lights`.

## Done when
- [ ] A rule file, `rules/lights/rooms.toml`, holds the room's own lamp by theme and the lamps that have a cause in the room, with the picked values. Its check refuses a theme it has no row for.
- [ ] The lamps with a cause are made in `ZoneBuilder._lights`, from the finished spec, so an edit of a room needs nothing of its own. No torch where a Prop in the room already bears a light.
- [ ] At most three lamps reach the middle of any one room's floor: the client lights a player by no more, and the page lights eight in all ([design](../design.md#how-the-client-lights-a-zone)).
- [ ] A zone with Districts keeps its light (`rules/lights/districts.toml`), pinned by a test.
- [ ] A test over every theme: under a room's own lamp the mean colour of each of its laid surfaces stays on the side, warm or cold, that it has in white light.
- [ ] The whole corpus is recorded again, and the commit says what moved: lamps alone.

## Result
