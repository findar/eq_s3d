"""The texture sheet (the user, Dec 19, 2026): every kind of texture a build draws (a slot),
how its tile is laid out and what it must match, read from ``styles/texture_sheet.json``.

The generator takes its layout numbers from here (a doorway frame's stone scale and strips,
``recipes.frame_params``; a matched tile's carving sizes, ``matched``), so the brief an artist
gets (``scripts/texture_brief.py``) is written from the same numbers the build uses and can't
drift from it. Every material a build names must match a slot (``slot_of``):
``tests/test_texture_sheet.py`` fails on one that doesn't, so a new kind of texture part (a
stair's trim, a decoration's sheet) is added to the sheet when it is added to the generator."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

SHEET_PATH = Path(__file__).resolve().parents[2] / "styles" / "texture_sheet.json"
#: The layouts a slot may take: how its tile is drawn and how the brief pictures it.
LAYOUTS = ("none", "tile", "frame_strips", "frieze", "panel", "trim_band")
#: How a slot's tile repeats on the mesh.
REPEATS = ("none", "both", "across", "strips")


class SheetError(ValueError):
    """``styles/texture_sheet.json`` is malformed (the message names the field)."""


def _is_share(value: Any) -> bool:
    """Whether *value* is a share of light: a number over 0 and at most 1."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value <= 1


def _check_inside(section: Any) -> None:
    """Check the sheet's ``inside`` section; raise ``SheetError`` naming the bad field."""
    shades = section.get("shade") if isinstance(section, dict) else None
    if not isinstance(shades, dict) or not shades:
        raise SheetError("inside.shade: expected a share of light for each rock family")
    for family, share in shades.items():
        channels = share if isinstance(share, list) else [share] * 3
        if len(channels) != 3 or not all(_is_share(c) for c in channels):
            raise SheetError(f"inside.shade.{family}: expected a number over 0 and at most 1, "
                             f"or one each for red, green and blue")


def parse_sheet(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Check a sheet document; raise ``SheetError`` naming the bad field."""
    if not isinstance(doc, dict):
        raise SheetError("sheet: expected an object")
    if not isinstance(doc.get("tile_px"), int) or doc["tile_px"] <= 0:
        raise SheetError("tile_px: expected a positive whole number")
    for part, keys in (("frame", ("scale", "quoin_short", "draft_min", "min_strips")),
                       ("matched", ("frieze_px", "panel_px", "min_pitch", "min_fit")),
                       ("liquid", ("dungeon_repeat",))):
        sec = doc.get(part)
        if not isinstance(sec, dict):
            raise SheetError(f"{part}: expected an object")
        for k in keys:
            if not isinstance(sec.get(k), (int, float)) or sec[k] <= 0:
                raise SheetError(f"{part}.{k}: expected a positive number")
    _check_inside(doc.get("inside"))
    vault = doc.get("vault")
    panels = vault.get("panels") if isinstance(vault, dict) else None
    if not isinstance(panels, dict):
        raise SheetError("vault.panels: expected an object")
    for layout, n in panels.items():
        if not isinstance(n, int) or n <= 0:
            raise SheetError(f"vault.panels.{layout}: expected a positive whole number")
    slots = doc.get("slots")
    if not isinstance(slots, list) or not slots:
        raise SheetError("slots: expected a non-empty list")
    kinds = set()
    for i, s in enumerate(slots):
        where = f"slots[{i}]"
        if not isinstance(s, dict):
            raise SheetError(f"{where}: expected an object")
        for k in ("kind", "match", "name", "what"):
            if not isinstance(s.get(k), str) or not s[k]:
                raise SheetError(f"{where}.{k}: expected text")
        if s["kind"] in kinds:
            raise SheetError(f"{where}.kind: {s['kind']!r} named twice")
        kinds.add(s["kind"])
        try:
            re.compile(s["match"])
        except re.error as e:
            raise SheetError(f"{where}.match: {e}") from None
        if s.get("layout") not in LAYOUTS:
            raise SheetError(f"{where}.layout: must be one of {', '.join(LAYOUTS)}")
        if s.get("repeats") not in REPEATS:
            raise SheetError(f"{where}.repeats: must be one of {', '.join(REPEATS)}")
        fams = s.get("families")
        if fams is not None and (not isinstance(fams, list) or not all(isinstance(f, str) for f in fams)):
            raise SheetError(f"{where}.families: expected a list of recipe family names")
        if s.get("matches") not in (None, "wall"):
            raise SheetError(f"{where}.matches: only 'wall' is known")
    return doc


@lru_cache(maxsize=1)
def load_sheet(path: Optional[str] = None) -> Dict[str, Any]:
    p = Path(path) if path else SHEET_PATH
    return parse_sheet(json.loads(p.read_text(encoding="utf-8")))


def frame_rules() -> Dict[str, float]:
    """A laid doorway frame's numbers (``frame`` in the sheet)."""
    return load_sheet()["frame"]


def liquid_rules() -> Dict[str, float]:
    """A liquid's numbers where no pack gives its own (``liquid`` in the sheet)."""
    return load_sheet()["liquid"]


def matched_rules() -> Dict[str, float]:
    """A wall's matched tiles' numbers (``matched`` in the sheet)."""
    return load_sheet()["matched"]


def inside_shade(family: str) -> Any:
    """The share of its rock's light a dark copy keeps in rock of recipe family *family*
    (``inside`` in the sheet): one number, or one each for red, green and blue."""
    return load_sheet()["inside"]["shade"][family]


def ossuary_rules() -> Dict[str, Dict[str, float]]:
    """A bone room's layout numbers (``ossuary`` in the sheet): the shelved wall's,
    the sill's and the stone cornice's."""
    return load_sheet()["ossuary"]


def vault_panels(layout: str) -> int:
    """How many panels a vault picture of *layout* holds along one side (``vault`` in the
    sheet): one where the sheet names none."""
    return load_sheet()["vault"]["panels"].get(layout, 1)


def slots() -> List[Dict[str, Any]]:
    return list(load_sheet()["slots"])


def slot_of(name: str) -> Optional[Dict[str, Any]]:
    """The first slot whose ``match`` finds Material_Name *name*, or ``None`` (a material the
    sheet doesn't cover yet: add a slot for it)."""
    for s in load_sheet()["slots"]:
        if re.search(s["match"], name):
            return s
    return None
