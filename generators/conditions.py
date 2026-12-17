"""
generators/conditions.py
------------------------
One condition model for rule entries (rule design change 1): a ``when`` table says which zones
and rooms an entry applies to. It is the topology rules' own ``when`` (``Condition``), widened
so a rule about a room can also test its kind, room type, tags, wing and the zone's element.

A key with one name holds when the fact is that name; a list holds when it is any of them; a
number or comparison (``race_scale = ">=1.5"``) compares. ``tag`` tests a set: the room's tags.
More conditions make an entry more specific, and where entries compete the most specific wins
(:func:`most_specific`), as in CSS.
"""

from __future__ import annotations

from typing import Any, Iterable, List, Mapping, Sequence, Tuple, TypeVar

from generators.topology.ruleset import ROOM_WHEN_KEYS, WHEN_KEYS, Condition

#: Every key a room's ``when`` may test: the zone's (theme, race, race_scale, zone_type,
#: room_count) and the room's own.
ALL_KEYS: Tuple[str, ...] = tuple(WHEN_KEYS) + tuple(ROOM_WHEN_KEYS)

#: What each ``when`` key tests, in a line: the rule editor's tooltip for it in every rule file.
WHEN_HELP = {
    "theme": "Holds when the zone's dungeon theme is this one (a list: any of them)",
    "race": "Holds when the zone's race is this one (a list: any of them)",
    "race_scale": "The race's size: a number, a list, or a comparison like \">=1.5\"",
    "zone_type": "Holds when the zone is of this type: dungeon, city, wilderness or outdoor_dungeon",
    "room_count": "The zone's room count: a whole number or a comparison like \">=20\"",
    "element": "Holds when the zone's elemental tint is this one: lava, ice or water",
    "kind": "Holds when the room's graph kind is this one (entrance, chamber, hall, and so on)",
    "type": "Holds when the room's type is this one (a list: any of them)",
    "tag": "Holds when the room carries this tag (rules/tags/tags.toml)",
    "wing": "Holds when a topology rule put the room in this wing",
}

T = TypeVar("T")


def parse_when(chk, raw: Any, where: str, keys: Sequence[str] = ALL_KEYS,
               required: Sequence[str] = ()) -> Tuple[Condition, ...]:
    """The ``when`` table at ``raw``, checked by ``chk`` (a ``_Checker``)."""
    conds = tuple(chk.when(raw, where, keys))
    have = {c.key for c in conds}
    for k in required:
        if k not in have and isinstance(raw, dict) and k not in raw:
            chk.fail(where, f"when.{k}", "nothing", "the condition (required here)", raw=True)
    return conds


def holds(conds: Iterable[Condition], facts: Mapping[str, Any]) -> bool:
    """Whether every condition holds for ``facts`` (key -> value; ``tag`` -> a set)."""
    return all(c.holds(facts.get(c.key)) for c in conds)


def specificity(conds: Sequence[Condition]) -> int:
    return len(conds)


def most_specific(entries: Sequence[Tuple[Sequence[Condition], T]], facts: Mapping[str, Any]) -> List[T]:
    """Of ``entries`` (conditions, value), the values whose conditions hold for ``facts`` and
    are the most specific, in the order written."""
    hit = [(specificity(c), v) for c, v in entries if holds(c, facts)]
    if not hit:
        return []
    top = max(n for n, _ in hit)
    return [v for n, v in hit if n == top]


def room_facts(*, theme: str = "", race: str = "", zone_type: str = "", element: str = "",
               kind: str = "", room_type: str = "", tags: Iterable[str] = (), wing: str = "",
               race_scale: Any = None, room_count: Any = None) -> Mapping[str, Any]:
    """The facts a room's ``when`` is tested against. An empty fact never matches."""
    out = {"theme": theme or None, "race": race or None, "zone_type": zone_type or None,
           "element": element or None, "kind": kind or None, "type": room_type or None,
           "tag": frozenset(tags or ()), "wing": wing or None}
    if race_scale is not None:
        out["race_scale"] = race_scale
    if room_count is not None:
        out["room_count"] = room_count
    return out
