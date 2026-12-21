"""
generators/decor/looks.py
-------------------------
How a room's tags filter the catalogue's models (rule design change 2): the decor side of
``generators/tags.py``. A pack's model's looks are its manifest's own; a stock model's come
from ``rules/tags/tags.toml`` (the stock zones it is placed in, or its own line under
``[models]``); a room's tags say which looks it prefers,
requires or excludes.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping

from generators.tags import Looks, default_tags, looks_for

_LOOKS: Dict[str, frozenset] = {}


def room_looks(tags: Iterable[str]) -> Looks:
    """How a room's tags filter models; a filter that passes everything when it has none."""
    tags = tuple(tags or ())
    return looks_for(default_tags(), tags) if tags else Looks()


def model_looks(m) -> frozenset:
    """A catalogue model's looks, worked out once per model: a pack's model's own
    (``observed.looks``, its manifest's ``looks``), else from the stock zones it is placed in."""
    got = _LOOKS.get(m.key)
    if got is None:
        obs = m.observed or {}
        got = _LOOKS[m.key] = (frozenset(obs["looks"]) if "looks" in obs
                               else default_tags().looks_of(m.key, obs.get("zones") or {}))
    return got


def room_facts(ctx) -> Mapping[str, Any]:
    """The facts a room's ``[[when]]`` recipes test (``generators.conditions.room_facts``):
    its theme, race, zone type, kind, room type and tags."""
    from generators.conditions import room_facts as facts
    return facts(theme=getattr(ctx, "theme", ""), race=getattr(ctx, "race", ""),
                 zone_type=getattr(ctx, "zone_type", ""), kind=getattr(ctx, "kind", ""),
                 room_type=getattr(ctx, "room_type", ""), tags=getattr(ctx, "tags", ()))
