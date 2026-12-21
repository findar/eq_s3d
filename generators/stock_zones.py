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

from .rule_registry import RuleFamily as _RuleFamily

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


def check(path: Path) -> dict:
    """Load a zone list and raise ``ValueError`` where a part names an unknown kind or setting."""
    data = load(path)
    for p in parts(data):
        if p.kind not in data.get("kinds", {}) or p.setting not in data.get("settings", {}):
            raise ValueError(f"{p.zone}: {p.part!r} has unknown kind {p.kind!r} or setting {p.setting!r}")
    return data


RULE_FAMILY = _RuleFamily(
    name="stock_zones", title="Stock zones", order=110,
    files=lambda: [PATH],
    check=lambda folder, name: check(folder / name),
    names=lambda: {"zone_kind": tuple(load().get("kinds", {})),
                   "zone_setting": tuple(load().get("settings", {}))},
)
