"""What each stock EverQuest zone is, part by part (rules/zones/stock_zones.toml).

Each zone part is one kind of place in one setting, lived in by its races. This is the list
commissioned textures and per-theme palettes are matched against; the generator's own dungeon
themes (rules/doors/themes.toml) are unchanged until the user decides to switch to it.
"""
from __future__ import annotations

import tomllib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "rules" / "zones" / "stock_zones.toml"


@dataclass(frozen=True)
class Part:
    zone: str
    part: str
    kind: str
    setting: str
    races: str
    race: str
    look: str


def load(path: Path = PATH) -> dict:
    with open(path, "rb") as f:
        return tomllib.load(f)


def parts(data: dict | None = None) -> list[Part]:
    data = data or load()
    return [Part(zone=z, **p) for z, entry in data["zones"].items() for p in entry["parts"]]


def by_kind_and_setting(data: dict | None = None) -> dict[tuple[str, str], list[Part]]:
    """Zone parts grouped by (kind, setting): the looks a texture set has to cover."""
    out: dict[tuple[str, str], list[Part]] = defaultdict(list)
    for p in parts(data):
        out[(p.kind, p.setting)].append(p)
    return dict(sorted(out.items()))
