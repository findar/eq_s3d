"""
generators/doors.py
-------------------
The doors rule file, ``rules/doors/themes.toml``, for the rule editor (its check and its names).

Builds pack our own door (:mod:`generators.door_model`, step 423), and its frames' textures are
the file's [doorways] (``transitions.load_doorways``). Its [themes] and [wide] tables named the
stock door models each dungeon theme took (``rules/doors/catalogue.json``, step 55), which no
build reads since asset packs (S-465); they are still checked, against that catalogue, while the
rule editor's doors template names them.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Mapping

ROOT = Path(__file__).resolve().parents[1]
#: The stock door catalogue the [wide] table's models are checked against (step 55 task 1).
CATALOGUE = ROOT / "rules" / "doors" / "catalogue.json"
#: The doors rule file: [themes], [wide] and the doorway frames' [doorways].
THEMES = ROOT / "rules" / "doors" / "themes.toml"


@lru_cache(maxsize=None)
def _catalogue_file(path: str) -> Mapping[str, dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))["models"]


def load_catalogue(path: Path = CATALOGUE) -> Mapping[str, dict]:
    """The stock door catalogue's models, by key (read once)."""
    return _catalogue_file(str(path))


def load_door_themes(path: Path = THEMES) -> Mapping[str, dict]:
    """``rules/doors/themes.toml`` checked: [themes] by dungeon theme, each ``zones`` (stock
    zone short names), optional ``kin`` (other dungeon themes) and ``open``; [wide] ``models``
    (catalogue keys); and the [doorways] table (``transitions.load_doorways``). Raises
    ``RuleSetError`` naming every failure."""
    from ai.schema import VALID_DUNGEON_THEMES
    from generators.topology.ruleset import _Checker, _one_of, _read_toml
    from generators.transitions import load_doorways
    path = Path(path)
    chk = _Checker(path.name)
    data = _read_toml(path, chk) or {}
    chk.raise_if_failed()
    chk.keys(data, "top level", ("themes", "wide", "doorways"), required=("themes", "doorways"))
    themes = chk.table(data.get("themes", {}), "top level", "themes", "[themes]") or {}
    for theme, body in themes.items():
        where = f"themes.{theme}"
        if theme not in VALID_DUNGEON_THEMES:
            chk.fail("themes", theme, "an unknown theme", _one_of(VALID_DUNGEON_THEMES), raw=True)
        tbl = chk.table(body, "themes", theme, '{ zones = ["highkeep"] }')
        if tbl is None:
            continue
        chk.keys(tbl, where, ("zones", "kin", "open"), required=("zones",))
        chk.names(tbl.get("zones", []), where, "zones", "zone")
        for k in chk.names(tbl.get("kin", []), where, "kin", "theme"):
            if k not in VALID_DUNGEON_THEMES or k == theme:
                chk.fail(where, "kin", k, "another dungeon theme: " + _one_of(VALID_DUNGEON_THEMES))
        if not isinstance(tbl.get("open", False), bool):
            chk.fail(where, "open", tbl.get("open"), "true or false")
    wide = data.get("wide")
    if wide is not None:
        tbl = chk.table(wide, "top level", "wide", '[wide] models = ["DNDOOR202"]') or {}
        chk.keys(tbl, "wide", ("models",))
        known = load_catalogue()
        for m in chk.names(tbl.get("models", []), "wide", "models", "door model"):
            if m not in known:
                chk.fail("wide", "models", m, "a door model in rules/doors/catalogue.json")
    chk.raise_if_failed()
    load_doorways(path)
    return themes


# The rule editor's entry for this module's rule files (generators/rule_registry.py).
from generators.rule_registry import RuleFamily as _RuleFamily  # noqa: E402

RULE_FAMILY = _RuleFamily(
    name="doors", title="Doors and doorways", order=100,
    files=lambda: [THEMES],
    check=lambda folder, name: load_door_themes(folder / name),
    keys={"kin": "theme", "models": "door_model"},
    names=lambda: {"door_model": tuple(sorted(load_catalogue()))},
)
