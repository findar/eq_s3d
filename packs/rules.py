"""
packs/rules.py
--------------
What ``rules/packs.toml`` says: a pack's limits, and what each kind of Prop is like by default.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

PACKS_FILE = Path(__file__).resolve().parent.parent / "rules" / "packs.toml"
#: Where a Prop attaches; ``raised`` stands on another Prop, as a cup on a table.
MOUNTS = ("floor", "wall", "ceiling", "raised")


@dataclass(frozen=True)
class Limits:
    triangles: int
    triangles_most: int
    texture: int
    file_mb: int
    longest: float
    shortest: float


@dataclass(frozen=True)
class Kind:
    """One kind of Prop: its Category, and what a model of it is unless its manifest says."""

    name: str
    category: str
    mount: str
    solid: bool
    middle: float
    sink: float
    least: float


@dataclass(frozen=True)
class PackRules:
    limits: Limits
    kinds: Dict[str, Kind]


def load_rules(path: Path = PACKS_FILE) -> PackRules:
    """The file, checked: a ``ValueError`` names what is wrong in it."""
    with open(path, "rb") as f:
        data = tomllib.load(f)
    try:
        for key in data["limits"]:
            _number(data["limits"][key], f"limits.{key}")
        limits = Limits(**{f.name: data["limits"].pop(f.name) for f in fields(Limits)})
        if data["limits"]:
            raise ValueError(f"limits: no such limit as {', '.join(data['limits'])}")
        kinds: Dict[str, Kind] = {}
        for category, table in data["kinds"].items():
            for name, own in table.items():
                if name in kinds:
                    raise ValueError(f"kinds: {name} is in two categories")
                kinds[name] = _kind(name, category, {**data["defaults"], **own})
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{path.name}: something is missing, misspelt or misshapen: {e}") from e
    except ValueError as e:
        raise ValueError(f"{path.name}: {e}") from e
    return PackRules(limits, kinds)


def _kind(name: str, category: str, values: Dict[str, Any]) -> Kind:
    where = f"kinds.{category}.{name}"
    if values["mount"] not in MOUNTS:
        raise ValueError(f"{where}: mount is one of {', '.join(MOUNTS)}, not {values['mount']!r}")
    if not isinstance(values["solid"], bool):
        raise ValueError(f"{where}: solid is true or false, not {values['solid']!r}")
    for key in ("middle", "sink", "least"):
        _number(values[key], f"{where}.{key}")
    return Kind(name, category, **values)


def _number(value: Any, where: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError(f"{where}: a number from 0 up, not {value!r}")


@lru_cache(maxsize=1)
def default_rules() -> PackRules:
    return load_rules()
