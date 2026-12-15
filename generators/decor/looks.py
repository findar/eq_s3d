"""
generators/decor/looks.py
-------------------------
How a room's tags filter the catalogue's models (rule design change 2): the decor side of
``generators/tags.py``. A model's looks come from ``rules/tags/tags.toml`` (the stock zones it is
placed in, or its own line under ``[models]``); a room's tags say which looks it prefers,
requires or excludes.
"""

from __future__ import annotations

from typing import Dict, Iterable

from generators.tags import Looks, default_tags, looks_for

_LOOKS: Dict[str, frozenset] = {}


def room_looks(tags: Iterable[str]) -> Looks:
    """How a room's tags filter models; a filter that passes everything when it has none."""
    tags = tuple(tags or ())
    return looks_for(default_tags(), tags) if tags else Looks()


def model_looks(m) -> frozenset:
    """A catalogue model's looks, worked out once per model."""
    got = _LOOKS.get(m.key)
    if got is None:
        got = _LOOKS[m.key] = default_tags().looks_of(m.key, (m.observed or {}).get("zones") or {})
    return got
