"""
packs/sheets.py
---------------
A pack's texture art (S-466): the ``[textures]`` and ``[picks]`` tables of its ``pack.toml``,
read by :func:`read` into :class:`Sheets`. ``packs/__init__.py`` has the manifest's format.

Here a picture is refused only for what the pack alone shows: a path out of its folder, a file
that isn't there or can't be read, a side that isn't a power of two, or one over the size cap.
Whether it fits its slot (the slot its material takes, the slot's tile size) needs the texture
sheet, so ``scripts/check_pack.py`` checks that.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple

import numpy as np

from .fields import NAME, NAMES, Fault, Table
from .gltf import Refused, contents, inside, pixels
from .rules import Limits

#: A material name, as a build and the brief write it (``slots.json``'s ``file`` without ``.png``).
MATERIAL = re.compile(r"[a-z][a-z0-9_]*")
#: A material's wear variants, each its own picture (``<theme>_abandoned_wall``).
VARIANTS = ("abandoned", "ruined")
#: The room surfaces a ``[picks]`` table maps to a picture.
SURFACES = ("floor", "wall", "ceiling")
#: The most world units a liquid's ``repeat`` may say one repeat of its picture covers.
MOST_REPEAT = 200
_PICKS = "picks"
_MATERIALS = ("a material's name: lower-case letters, digits and _, from a letter, as the brief "
              "names its file")


@dataclass(frozen=True)
class Picture:
    """One picture of the pack: its file, from the pack's folder, and its pixels (read-only)."""

    file: str
    pixels: np.ndarray                  # (H, W, 4) uint8 RGBA, top row first

    @property
    def size(self) -> Tuple[int, int]:
        """Width and height, in pixels."""
        return int(self.pixels.shape[1]), int(self.pixels.shape[0])


@dataclass(frozen=True)
class Named:
    """A ``[textures]`` entry: the picture a material is drawn with, as it is."""

    material: str                       # its key: the material it fills
    slot: str                           # the texture sheet's slot kind it says it fills
    picture: Picture
    materials: Tuple[str, ...] = ()     # more materials the same picture fills
    frames: Tuple[Picture, ...] = ()    # a liquid's loop after ``picture``
    frame_ms: int = 0
    variants: Dict[str, Picture] = field(default_factory=dict)     # by a VARIANTS name
    repeat: Optional[float] = None      # a liquid's: the units one repeat of its picture covers

    @property
    def fills(self) -> Tuple[str, ...]:
        """Every material it fills, its own first."""
        return (self.material, *self.materials)

    @property
    def pictures(self) -> Tuple[Tuple[str, Picture], ...]:
        """Each of its pictures with the field that names it."""
        return (("file", self.picture), *(("frames", f) for f in self.frames),
                *self.variants.items())


@dataclass(frozen=True)
class Picks:
    """``[picks]``: pictures chosen by rule (the library's way). A stem is a picture's file name
    without ``.png``; ``None`` (``""`` in the manifest) is no picture."""

    tint: float
    natural: Tuple[str, ...]
    surfaces: Dict[str, Optional[str]]
    ground: Dict[str, Optional[str]]
    liquids: Dict[str, Optional[str]]
    large: Dict[str, str]
    recolours: Dict[str, Tuple[float, float, float]]
    cover: Dict[str, str]
    themes: Dict[str, Dict[str, Optional[str]]]
    pictures: Dict[str, Picture]        # by stem: every PNG at the top of the pack's folder


@dataclass(frozen=True)
class Sheets:
    """A pack's texture art: none, for a pack of models only."""

    named: Dict[str, Named] = field(default_factory=dict)          # by its key
    picks: Optional[Picks] = None

    def __bool__(self) -> bool:
        return bool(self.named) or self.picks is not None

    def for_material(self, material: str) -> Optional[Named]:
        """The named picture that fills ``material``, or None."""
        found = self.named.get(material)
        if found is None:
            found = next((n for n in self.named.values() if material in n.materials), None)
        return found


def read(folder: Path, textures: Mapping[str, Any], picks: Mapping[str, Any],
         faults: List[Fault], limits: Limits) -> Sheets:
    """The pack's sheets, its faults filed."""
    named: Dict[str, Named] = {}
    filled: Dict[str, str] = {}
    for key, entry in textures.items():
        if not MATERIAL.fullmatch(key):
            faults.append(Fault(key, "", _MATERIALS))
        elif not isinstance(entry, dict):
            faults.append(Fault(key, "", 'write the slot it fills, as in { slot = "surface" }'))
        else:
            made = _named(folder, key, Table(key, entry, faults), limits)
            if made is None:
                continue
            for material in made.fills:
                if material in filled:
                    faults.append(Fault(key, "materials" if material != key else "",
                                        f"{material} is filled twice: {filled[material]} fills it too"))
                filled.setdefault(material, key)
            named[key] = made
    return Sheets(named, _picks(folder, Table(_PICKS, picks, faults), limits) if picks else None)


def _picture(folder: Path, file: str, limits: Limits) -> Picture:
    """``file`` in the pack's folder; Refused when it can't be had."""
    found = inside(folder, file)
    got = pixels(contents(found, limits), limits)
    got.flags.writeable = False
    return Picture(found.relative_to(folder).as_posix(), got)


def _named(folder: Path, key: str, entry: Table, limits: Limits) -> Optional[Named]:
    before = len(entry.faults)
    slot = entry.name("slot", "the texture sheet's slot for it, as the brief's slots.json names "
                              'its kind: slot = "surface"')
    file = entry.text("file", "", f"{key}.png")
    materials = tuple(entry.get("materials", (), f"a list of more materials it fills: {_MATERIALS}",
                                lambda v: isinstance(v, list) and all(
                                    isinstance(x, str) and MATERIAL.fullmatch(x) for x in v)))
    frames = entry.get("frames", [], 'a list of its loop\'s files after the first, as in '
                                     'frames = ["water_f02.png"]',
                       lambda v: isinstance(v, list) and bool(v) and all(
                           isinstance(x, str) and x for x in v))
    frame_ms = entry.get("frame_ms", 0 if not frames else None,
                         "each frame's time in milliseconds, a whole number over 0",
                         lambda v: isinstance(v, int) and not isinstance(v, bool) and 0 < v < 1e6)
    if "frame_ms" in entry.data and not frames:
        entry.fault("frame_ms", "only a loop has a frame time: write its frames too")
    repeat = entry.get("repeat", 0, "the units one repeat of the picture covers, a number over "
                                    f"0 and at most {MOST_REPEAT}, as in repeat = 40",
                       lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
                       and 0 < v <= MOST_REPEAT)
    variants = {v: entry.text(v, "its file in the pack's folder") for v in VARIANTS
                if v in entry.data}
    entry.rest()

    def get(name: str, path: str) -> Optional[Picture]:
        try:
            return _picture(folder, path, limits)
        except Refused as e:
            entry.fault(name, str(e))
        except OSError as e:
            entry.fault(name, f"{path!r} can't be read ({e.strerror or e})")
        return None

    picture = get("file", file) if file else None
    loop = tuple(get("frames", f) for f in frames)
    worn = {v: get(v, f) for v, f in variants.items() if f}
    if len(entry.faults) > before or picture is None:
        return None
    return Named(key, slot, picture, materials, tuple(f for f in loop if f), frame_ms or 0,
                 {v: p for v, p in worn.items() if p}, float(repeat) or None)


def _picks(folder: Path, table: Table, limits: Limits) -> Picks:
    pictures: Dict[str, Picture] = {}
    for path in sorted(folder.glob("*.png")):
        try:
            pictures[path.stem] = _picture(folder, path.name, limits)
        except Refused as e:
            table.fault(path.name, str(e))
        except OSError as e:
            table.fault(path.name, f"it can't be read ({e.strerror or e})")

    def stem(where: str, value: Any, blank: bool) -> Optional[str]:
        """A stem in the pack, or None for ``""`` where ``blank`` allows it."""
        if blank and value == "":
            return None
        if not isinstance(value, str) or not value:
            table.fault(where, f"{value!r} won't do: write a picture's file name without .png"
                               + (', or "" for none' if blank else ""))
        elif value not in pictures:
            table.fault(where, f"there is no picture {value + '.png'!r} in the pack's folder")
        return value if isinstance(value, str) and value else None

    def stems(name: str, blank: bool, keys: Optional[Tuple[str, ...]] = None,
              data: Optional[Mapping[str, Any]] = None, where: str = "",
              stem_keys: bool = False) -> Dict[str, Any]:
        """Table ``name`` of ``[picks]``: a name (one of ``keys``, or a stem) to a stem."""
        where = where or name
        if data is None:
            data = table.get(name, {}, "a table of names to pictures, as in "
                                       '{ dirt = "floor_ground_dirt" }', lambda v: isinstance(v, dict))
        out: Dict[str, Any] = {}
        for key, value in data.items():
            if keys is not None and key not in keys:
                table.fault(f"{where}.{key}", f"no such surface: there are {', '.join(keys)}")
            elif stem_keys and stem(f"{where}.{key}", key, False) is None:
                continue
            elif keys is None and not stem_keys and not NAME.fullmatch(key):
                table.fault(f"{where}.{key}", NAMES)
            else:
                out[key] = stem(f"{where}.{key}", value, blank)
        return out

    tint = float(table.get("tint", 0.0, "a number from 0 (no tint) to 1", lambda v: (
        isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1)))
    natural = table.get("natural", [], "a list of the pictures that are natural ground or rock, "
                                       'as in ["wall_rock"]', lambda v: isinstance(v, list))
    natural = tuple(s for s in (stem(f"natural[{i}]", v, False) for i, v in enumerate(natural)) if s)
    surfaces = stems("surfaces", True, SURFACES)
    ground = stems("ground", True)
    liquids = stems("liquids", True)
    large = {k: v for k, v in stems("large", False, stem_keys=True).items() if v is not None}
    cover = {k: v for k, v in stems("cover", False).items() if v is not None}
    recolours: Dict[str, Tuple[float, float, float]] = {}
    for key, value in table.get("recolours", {}, "a table of names to [hue turn, saturation, "
                                                 "value], as in { drygrass = [-0.25, 0.8, 1.3] }",
                                lambda v: isinstance(v, dict)).items():
        if not NAME.fullmatch(key):
            table.fault(f"recolours.{key}", NAMES)
        elif (isinstance(value, list) and len(value) == 3
              and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in value)
              and -1 <= value[0] <= 1 and min(value[1:]) >= 0):
            recolours[key] = (float(value[0]), float(value[1]), float(value[2]))
        else:
            table.fault(f"recolours.{key}", f"{value!r} won't do: write [hue turn from -1 to 1, "
                                            "saturation scale, value scale], as in [-0.25, 0.8, 1.3]")
    themes: Dict[str, Dict[str, Optional[str]]] = {}
    for key, value in table.get("themes", {}, "a table of themes, each a table of surfaces to "
                                              "pictures", lambda v: isinstance(v, dict)).items():
        if not NAME.fullmatch(key):
            table.fault(f"themes.{key}", NAMES)
        elif not isinstance(value, dict):
            table.fault(f"themes.{key}", f"{value!r} won't do: write its surfaces' pictures, as in "
                                         '{ floor = "floor_stone", wall = "wall_stone" }')
        else:
            themes[key] = stems("themes", True, SURFACES, value, f"themes.{key}")
    table.rest()
    return Picks(tint, natural, surfaces, ground, liquids, large, recolours, cover, themes, pictures)
