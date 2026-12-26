"""
generators/textures/packed.py
-----------------------------
Texture_Mode ``pack`` (S-466): a material a sheet pack names is drawn from the pack's own
picture, as it is: no tint, no recolour, no variety (``packs/sheets.py`` reads the pictures,
``scripts/check_pack.py`` checks each against its slot).

The pack gives pixels; the factory wraps them in DDS (``factory.PackProvider``), as every
provider still returns DDS until phase 5 turns the chain to pixels.

Which packs a build reads is the app's question (``generators.builder.pack_folders``). The
builder reads their sheets with :func:`read` (the ``[textures]`` and ``[picks]`` tables only: no
model is measured) and hands them to the factory for its thread (``factory.texture_packs``).
The first pack that names a material wins.

With no setting (S-501) a build reads the accepted painted pictures, :data:`DEFAULT_PACK`, after
any pack it is asked for and any :data:`PACKS_SETTING` names. Code that asks the factory outside
a build (a plan, a spec) is handed the same packs (:func:`default_packs`). A pack read only
because it is the default (``SheetPack.by_default``) stays out of Texture_Mode ``library``.

What a material takes (:func:`find`)
    Every rule below is tried for the whole name first, then for the name without its race's
    word (``goblin_temple_wall``: ``temple_wall``), then for that name with a tinted theme's
    name turned into its tint's (``lava_forge_wall``: ``lava_wall``), as a whole dungeon of that
    theme is named (S-501).

    The picture of the entry that fills it (its key, or one of its ``materials``). Else, for a
    wear variant (``<set>_abandoned_<surface>``, ``<set>_ruined_<surface>``), the entry that
    fills its plain material (the same name without the wear word): the variant's own picture, or the plain one
    where the entry has none, as the library takes the plain picture where Kenney has no
    ``_damaged`` one. A liquid's ``frames`` are its loop after the picture
    (``builder.painted_flips`` packs it).

    A rock surface no pack names takes its wall's picture (S-493): a natural set's roof
    (``<set>_ceiling``) its ``<set>_wall``'s, a rock floor (``<set>_rock_floor``) its
    ``<set>_rock_wall``'s.

``[picks]`` (pictures chosen by rule, the library's way) is not read here but by
``library.py``, from the texture library pack (:func:`library_pack`): the one pack in
:data:`LIBRARY_HOME` whose manifest has ``[picks]``, read in any process, since a plan and a
spec pick its pictures outside a build too (S-466 task 3). No code names its folder: the
sidecar records its pictures' paths from :data:`ROOT`, so the folder must not move.
"""

from __future__ import annotations

import hashlib
import os
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ai import themes as theme_files
from packs import MANIFEST, PackError
from packs.fields import Fault
from packs.rules import default_rules
from packs.sheets import VARIANTS, Named, Picture, Sheets
from packs.sheets import read as read_sheets

from .recipes import NATURAL, resolve as resolve_recipe


@dataclass(frozen=True)
class SheetPack:
    """A pack's texture art as a build reads it: its name, its folder and its sheets."""

    name: str
    folder: Path
    sheets: Sheets
    by_default: bool = False    # read only because it is DEFAULT_PACK: nobody named it


@dataclass(frozen=True)
class Found:
    """The picture a material is drawn with, and where it came from."""

    pack: SheetPack
    named: Named
    picture: Picture
    variant: str = ""                   # the VARIANTS name it was asked for as, or ""

    @property
    def token(self) -> Tuple:
        """What tells this picture from any other: two builds with different packs never
        share a cached texture (the pack and file alone don't: a pack's file can change)."""
        return (self.pack.name, str(self.pack.folder), self.picture.file,
                _digest(self.picture.pixels))


def _digest(pixels: np.ndarray) -> str:
    return hashlib.blake2b(np.ascontiguousarray(pixels).tobytes(), digest_size=16).hexdigest()


def read(folder: Path, by_default: bool = False) -> SheetPack:
    """The sheets of the pack in ``folder``: its ``[pack]`` name and its ``[textures]`` and
    ``[picks]``, read as ``packs.load`` reads them, with no model loaded. A
    :class:`packs.PackError` names what is wrong with them."""
    folder = Path(folder)
    rules = default_rules()
    try:
        data = tomllib.loads((folder / MANIFEST).read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as e:
        raise PackError(folder, [Fault("", "", str(e))]) from e
    head = data.get("pack") if isinstance(data.get("pack"), dict) else {}
    name = head.get("name") if isinstance(head.get("name"), str) else folder.name
    tables = [data.get(t) if isinstance(data.get(t), dict) else {} for t in ("textures", "picks")]
    faults: List[Fault] = []
    sheets = read_sheets(folder, tables[0], tables[1], faults, rules.limits)
    if faults:
        raise PackError(folder, faults)
    return SheetPack(name, folder, sheets, by_default)


#: The repository's root: the sidecar names a library picture by its path from here.
ROOT = Path(__file__).resolve().parents[2]
#: The accepted painted pictures: the pack a build reads with no setting (S-501).
DEFAULT_PACK = ROOT / "packs" / "painted_all"
#: The setting (the environment, else ``.env``) naming the pack folders a build reads too.
PACKS_SETTING = "EQ_S3D_PACKS"


def folders_named(setting: str) -> Tuple[Path, ...]:
    """The pack folders the text of :data:`PACKS_SETTING` names, separated by ``os.pathsep``
    (``;`` on Windows), each a pack (a folder with a ``pack.toml``) or a folder of packs; none
    when it is blank. A setting that names no pack is refused, naming it."""
    if not setting.strip():
        return ()
    out: List[Path] = []
    for part in filter(None, (p.strip() for p in setting.split(os.pathsep))):
        folder = Path(part)
        if (folder / MANIFEST).is_file():
            out.append(folder)
        elif folder.is_dir():
            out += sorted(d for d in folder.iterdir() if (d / MANIFEST).is_file())
    if not out:
        raise ValueError(f"{PACKS_SETTING}={setting.strip()!r} names no pack: a folder with a "
                         f"{MANIFEST}, or a folder of them")
    return tuple(dict.fromkeys(out))


@lru_cache(maxsize=None)
def _read_once(folder: Path, by_default: bool) -> SheetPack:
    return read(folder, by_default)


def default_packs(named: Sequence[Path]) -> Tuple[SheetPack, ...]:
    """The sheet packs read where no build has handed any to the factory: those in the folders
    ``named`` by the setting, then :data:`DEFAULT_PACK`."""
    return tuple(_read_once(f, f not in named)
                 for f in dict.fromkeys((*named, DEFAULT_PACK)))


#: Where the texture library pack is: the one pack here with ``[picks]``.
LIBRARY_HOME = ROOT / "assets" / "textures"


def library_folder() -> Path:
    """The texture library pack's folder: the one pack in :data:`LIBRARY_HOME` (a folder with a
    ``pack.toml``) whose manifest has ``[picks]``. A :class:`packs.PackError` when there is
    none, or more than one."""
    found = []
    for folder in sorted(d for d in LIBRARY_HOME.iterdir() if (d / MANIFEST).is_file()):
        try:
            data = tomllib.loads((folder / MANIFEST).read_text(encoding="utf-8-sig"))
        except (ValueError, OSError) as e:
            raise PackError(folder, [Fault("", "", str(e))]) from e
        if "picks" in data:
            found.append(folder)
    if len(found) != 1:
        raise PackError(LIBRARY_HOME, [Fault("", "", f"the texture library is the one pack here "
                                               f"with [picks]; there are {len(found)}")])
    return found[0]


@lru_cache(maxsize=1)
def library_pack() -> SheetPack:
    """The texture library pack (Texture_Mode ``library``, ``library.py``), read once per
    process. A :class:`packs.PackError` names what is wrong with it."""
    return read(library_folder())


def _variant_of(name: str) -> Optional[Tuple[str, str]]:
    """``(variant, plain material)`` of a wear variant's Material_Name, else None. The wear
    word ends the Texture_Set, before any words of the surface (``temple_abandoned_wall``,
    ``temple_abandoned_rock_floor``)."""
    words = name.split("_")
    for v in VARIANTS:
        if v in words[:-1]:
            at = words.index(v)
            return v, "_".join(words[:at] + words[at + 1:])
    return None


def find(packs: Sequence[SheetPack], name: str) -> Optional[Found]:
    """The picture that draws material ``name`` from ``packs`` (the first that names it), or
    None (see the module docstring)."""
    for other in _names_of(name):
        found = _find_as(packs, other)
        if found is not None:
            return found
    return None


def _names_of(name: str) -> Tuple[str, ...]:
    """The names material ``name`` is looked up by, best first: itself, itself without its
    race's word, and that with a tinted theme's name turned into its tint's."""
    plain = _without_race(name)
    return tuple(dict.fromkeys((name, plain, _as_tinted(plain))))


def _without_race(name: str) -> str:
    """``name`` without the race's word it starts with, or ``name`` itself."""
    from ..semantics import set_race        # here: semantics is far heavier than a pack

    race = set_race(name)
    return name[len(race) + 1:] if race else name


def _as_tinted(name: str) -> str:
    """``name`` as a whole tinted dungeon names it: the theme's name it starts with turned into
    the theme's elemental tint (``lava_forge_wall``: ``lava_wall``), or ``name`` itself."""
    for theme in theme_files.themes():
        if theme.tint and name.startswith(f"{theme.name}_"):
            return theme.tint + name[len(theme.name):]
    return name


def _find_as(packs: Sequence[SheetPack], name: str) -> Optional[Found]:
    """The picture ``packs`` have for ``name``: its own, else that of the first material
    standing in for it (``_stand_ins``) that has one."""
    for material in (name, *_stand_ins(name)):
        found = _find_own(packs, material)
        if found is not None:
            return found
    return None


def _find_own(packs: Sequence[SheetPack], name: str) -> Optional[Found]:
    """The picture ``packs`` have under exactly ``name``: the entry that fills it, or for a
    wear variant its plain material's."""
    for pack in packs:
        named = pack.sheets.for_material(name)
        if named is not None:
            return Found(pack, named, named.picture)
    variant = _variant_of(name)
    if variant is not None:
        v, plain = variant
        for pack in packs:
            named = pack.sheets.for_material(plain)
            if named is not None:
                return Found(pack, named, named.variants.get(v, named.picture), v)
    return None


def _stand_ins(name: str) -> Tuple[str, ...]:
    """The materials whose pictures serve rock surface ``name`` when it has none, the first
    with one winning: for a roof or a rock floor its rock wall's (S-493), and for a rock wall
    (or what asked for one) its set's rock floor's (S-500). Each is looked for by its own
    name alone, so a wall and a floor standing in for each other never run in a circle."""
    head, _, surface = name.rpartition("_")
    stand_ins: List[str] = []
    wall = name
    if surface == "ceiling" or (surface == "floor" and head.endswith("_rock")):
        wall = f"{head}_wall"
        if not _natural(wall):
            return ()
        stand_ins.append(wall)
    head, _, surface = wall.rpartition("_")
    floor = f"{head}_floor"
    if surface == "wall" and head.endswith("_rock") and floor != name:
        stand_ins.append(floor)
    return tuple(stand_ins)


def _natural(material: str) -> bool:
    """Whether ``material``'s picture is raw rock, earth or ice (``recipes.NATURAL``)."""
    recipe = resolve_recipe(material)
    return recipe is not None and recipe.family in NATURAL


def frames_rgba(found: Found) -> Optional[List[np.ndarray]]:
    """The loop of a liquid's picture, the picture first, or None where it has no frames. A
    variant takes no loop: only a plain entry's picture has one."""
    if not found.named.frames or found.picture is not found.named.picture:
        return None
    return [p.pixels for p in (found.picture, *found.named.frames)]
