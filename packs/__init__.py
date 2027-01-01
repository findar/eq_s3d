"""
packs
-----
Asset packs: Props anyone made, read from a folder. :func:`load` gives a :class:`Pack` of scene
models, each with the facts placement chooses and stands it by; ``python scripts/check_pack.py
<folder>`` says what is wrong with one.

A pack is a folder with a ``pack.toml`` and glTF files (``.glb``, or ``.gltf``)::

    [pack]
    name = "tavern"
    source = "https://example.com/tavern-kit"
    author = "A. Modeller"
    licence = "CC0-1.0"

    [models]
    chair = { kind = "chair" }                      # its file is chair.glb
    old_lamp = { kind = "lantern", file = "props/lamp_02.glb", mount = "ceiling", scale = 0.5 }

``[pack]`` needs those four, and may say:

===============  =================================================================================
``may_commit``   true: the licence lets the files be in a public repository. Else false
``set``          the Set of every model that names none; else ``neutral``
``scale``        the ``scale`` of every model that names none
``front``        the ``front`` of every model that names none
===============  =================================================================================

A model needs its ``kind``, one of ``rules/packs.toml``, which also says what is taken for granted
about that kind. It may say:

===============  =================================================================================
``file``         its file in the pack's folder; else ``<its name>.glb``
``mount``        where it goes: ``floor``, ``wall``, ``ceiling`` or ``raised`` (on a table); else
                 its kind's
``scale``        how many metres one of the file's units is: 1 for a file in metres (the default,
                 and what glTF means), 0.01 for one drawn in centimetres
``front``        the side of the file its front is on: ``+z`` (the default, and what glTF means),
                 ``-z``, ``+x`` or ``-x``. A seat faces that way, and on a wall its back is to it
``solid``        false: a player walks through it; else its kind's. See-through surfaces never stop
                 a player
``set``          a culture or style. A room keeps to one, and ``neutral`` goes with any
``condition``    ``ruined`` or ``pristine``: a room never has both
``looks``        room tags it suits (``rules/tags/tags.toml``), as ``["ice"]``
``upside_down``  true: a ceiling model whose file has it standing up, to be turned over
``column``       true: a floor model made to reach a ceiling
``indoors``      true: not for open ground, where a player could get stuck in or under it
===============  =================================================================================

Everything else is measured from the mesh (``packs/measure.py``). Of the models of a kind that
suit a room, each is as likely as the next.

A pack may also hold texture art, under the same licence and source (``packs/sheets.py``), and
then needs no ``[models]``. ``[textures]`` names a picture for each material, by the material's
name as the artist's brief writes it (``scripts/texture_brief.py``'s ``slots.json``), drawn as
it is::

    [textures]
    temple_wall = { slot = "surface" }                  # its file is temple_wall.png
    temple_floor = { slot = "surface", file = "floors/t.png", abandoned = "floors/t_worn.png" }
    liquid_dark_water = { slot = "liquid", frames = ["water_f02.png"], frame_ms = 150, repeat = 40 }

===============  =================================================================================
``slot``         needed: the texture sheet's slot for the material, its ``kind`` in the brief
``file``         its picture in the pack's folder; else ``<its name>.png``
``materials``    more materials the same picture fills, as ``["liquid_water_deep"]``
``frames``       a liquid's loop after the first picture; ``frame_ms``, each frame's time
``repeat``       a liquid's: the units one repeat covers, at most 200; else 40 in a dungeon, 100 elsewhere
``abandoned``    the picture of its abandoned wear variant; ``ruined``, of its ruined one. A
                 variant with none takes the plain picture
===============  =================================================================================

A liquid is named by what a zone's liquid is drawn as, as the brief names it: ``liquid_lava``,
``liquid_dark_water``, ``liquid_slime`` (green slime alone), ``liquid_blood``, and so on, with
``_fall`` for water running down a shaft. ``liquid_water`` fills any water the packs have not
painted by its own name.

``[picks]`` holds tables that choose a picture by rule, the way the Kenney library does, from
every PNG at the top of the pack's folder, by its file name without ``.png`` (``""`` is none):
``tint`` (0 to 1), ``natural`` (a list), ``surfaces`` (``floor``, ``wall``, ``ceiling``),
``ground``, ``liquids``, ``large`` (a picture to its big-builder form), ``recolours`` (a name to
``[hue turn, saturation, value]``), ``cover`` and ``themes`` (a theme to its surfaces).

A model's flame is a blended material whose ``extras`` name the adding shader, and an animated one
names its loop (``packs/gltf.py``).

A picture's sides are each a power of two, at most the size cap of ``rules/packs.toml``.
``scripts/check_pack.py`` also checks it against the texture sheet: a named picture's slot is
the one its material takes, and it is the sheet's tile size square; a picked one's sides divide
the tile size.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scene import METRES_PER_UNIT, Model, Texture

from . import measure
from .fields import MANIFEST, NAME, NAMES, Fault, Table
from .gltf import Refused, contents, read
from .rules import MOUNTS, Kind, Limits, PackRules, default_rules
from .sheets import Named, Picks, Picture, Sheets
from .sheets import read as read_sheets

NEUTRAL = "neutral"
UNKNOWN = "unknown"
CONDITIONS = ("ruined", "pristine")
#: A side of a glTF file, Y up, as the side of the scene's model it becomes.
FRONTS = {"+z": "-y", "-z": "+y", "+x": "+x", "-x": "-x"}
_OPPOSITE = {"+x": "-x", "-x": "+x", "+y": "-y", "-y": "+y"}
#: Over this share of its surface solid a model is solid, and under the other passable.
SOLID, PASSABLE = 0.95, 0.05


class PackError(ValueError):
    """A pack that can't be used, with every fault found in it."""

    def __init__(self, folder: Path, faults: Sequence[Fault]) -> None:
        super().__init__("\n".join([f"{folder}: not a pack the tool can use", *map(str, faults)]))
        self.faults = list(faults)


@dataclass(frozen=True)
class PackModel:
    """A model and what is known of it. Lengths are units, in the model's own space: Z up, its
    origin where its file has it."""

    key: str                            # "<pack>.<name>"
    model: Model                        # a scene model, of kind "prop"
    # The manifest's, and its kind's.
    kind: str
    category: str
    mount: str
    set: str
    condition: str                      # one of CONDITIONS, or UNKNOWN
    looks: Tuple[str, ...]
    upside_down: bool
    column: bool
    indoors: bool
    front: str                          # the side its front is on: a key of measure.SIDES
    over: Optional[float]               # on a wall: its origin's height over the floor
    sink: float                         # on a floor: how deep its foot stands in it
    least_scale: float                  # the smallest it may be drawn, to fit
    # Measured.
    width: float                        # along X
    depth: float                        # along Y
    height: float                       # its top over its origin
    below: float                        # its bottom under its origin; under 0 when over it
    solid_share: float                  # of its surface, 0 to 1
    walk_in: bool
    outline: Optional[Tuple[Tuple[float, float], ...]]      # its solid plan about its middle
    points: Tuple[float, float]         # how far its foot and its top taper to a point
    back: float                         # its reach from its origin to the side behind its front

    @property
    def collision(self) -> str:
        return ("solid" if self.solid_share >= SOLID
                else "passable" if self.solid_share <= PASSABLE else "partial")

    @property
    def wall_side(self) -> str:
        """The side that goes to the wall it hangs on."""
        return _OPPOSITE[self.front]


@dataclass(frozen=True)
class Pack:
    name: str
    source: str
    author: str
    licence: str
    may_commit: bool
    models: Dict[str, PackModel]        # by key
    textures: Dict[str, Texture]        # by name: every picture its models use
    warnings: Tuple[Fault, ...] = ()
    sheets: Sheets = Sheets()           # its texture art: [textures] and [picks]


def load(folder: Path, rules: Optional[PackRules] = None) -> Pack:
    """The pack in ``folder``. A :class:`PackError` names everything wrong with it."""
    folder = Path(folder)
    rules = rules or default_rules()
    faults: List[Fault] = []
    try:
        path = folder / MANIFEST
        if not path.is_file():
            raise Refused(f"there is no {MANIFEST} in this folder")
        data = tomllib.loads(contents(path, rules.limits).decode("utf-8-sig"))
    except (ValueError, OSError, RecursionError) as e:
        raise PackError(folder, [Fault("", "", str(e))]) from e

    top = Table("", data, faults)
    head = Table("", top.table("pack"), faults)
    name = head.name("name", 'as in name = "tavern"')
    pack = {f: head.text(f, needed) for f, needed in (
        ("source", "where the pack came from: a web address, or a few words"),
        ("author", "who made it"),
        ("licence", 'what lets you use it, as in licence = "CC0-1.0"'))}
    may_commit = head.flag("may_commit", False)
    shared = _Shared(head.choice("front", FRONTS, "+z", _SIDES),
                     head.positive("scale", 1.0), head.name("set", default=NEUTRAL))
    head.rest()
    entries = top.table("models", needed=False)
    named, picks = top.table("textures", needed=False), top.table("picks", needed=False)
    top.rest()
    if not entries and not named and not picks and not faults:
        faults.append(Fault("", "models", "missing: under [models], a line for each model, as in "
                                          'chair = { kind = "chair" }; or [textures] for a pack '
                                          "of pictures"))
    sheets = read_sheets(folder, named, picks, faults, rules.limits)

    models: Dict[str, PackModel] = {}
    textures: Dict[str, Texture] = {}
    warnings: List[Fault] = []
    for key, entry in entries.items():
        if not NAME.fullmatch(key):
            faults.append(Fault(key, "", NAMES))
        elif not isinstance(entry, dict):
            faults.append(Fault(key, "", 'write what it is, as in { kind = "chair" }'))
        else:
            made = _model(folder, name, key, Table(key, entry, faults), shared, rules, textures,
                          warnings)
            if made is not None:
                models[made.key] = made
    if faults:
        raise PackError(folder, faults)
    return Pack(name, pack["source"], pack["author"], pack["licence"], may_commit, models, textures,
                tuple(warnings), sheets)


@dataclass(frozen=True)
class _Shared:
    """What the pack says for each model that doesn't."""

    front: str
    scale: float
    set: str


def _model(folder: Path, pack: str, name: str, entry: Table, shared: _Shared, rules: PackRules,
           textures: Dict[str, Texture], warnings: List[Fault]) -> Optional[PackModel]:
    """One entry's model, or None with its faults filed."""
    before = len(entry.faults)
    kind = rules.kinds.get(entry.choice(
        "kind", rules.kinds, None, f"what it is, one of the kinds in rules/packs.toml: "
                                   f"{', '.join(sorted(rules.kinds))}"))
    if kind is None:
        kind = Kind("", "", MOUNTS[0], True, 0.0, 0.0, 1.0)     # to check the other fields by
    mount = entry.choice("mount", MOUNTS, kind.mount, f"one of {', '.join(MOUNTS)}")
    front = FRONTS[entry.choice("front", FRONTS, shared.front, _SIDES)]
    file = entry.text("file", "", f"{name}.glb")
    scale = entry.positive("scale", shared.scale)
    set_ = entry.name("set", default=shared.set)
    condition = entry.choice("condition", CONDITIONS, UNKNOWN,
                             f"one of {', '.join(CONDITIONS)}, or leave it out")
    looks = entry.names("looks")
    upside_down, column, indoors = (entry.flag(f, False)
                                    for f in ("upside_down", "column", "indoors"))
    solid = entry.flag("solid", kind.solid)
    entry.rest()
    if upside_down and mount != "ceiling" and kind.name:
        entry.fault("upside_down", f"only a ceiling model is turned over, and this one's mount is "
                                   f"{mount}")
    if column and mount != "floor" and kind.name:
        entry.fault("column", f"only a floor model is a column, and this one's mount is {mount}")
    try:
        got = read(folder, file, scale / METRES_PER_UNIT, f"prop_{pack}", rules.limits)
        _fits(got.mesh.positions, rules.limits)
    except Refused as e:
        entry.fault("file", str(e))
        return None
    if len(entry.faults) > before:
        return None
    textures.update(got.textures)
    mesh = got.mesh
    if not solid:
        mesh.solid[:] = False
    if len(mesh.triangles) > rules.limits.triangles:
        warnings.append(Fault(name, "", f"{len(mesh.triangles)} triangles: under "
                                        f"{rules.limits.triangles} is better"))
    warnings += [Fault(name, "", note) for note in got.notes]
    low, high = mesh.positions.min(0), mesh.positions.max(0)
    width, depth, height = (high - low).tolist()
    top, below = float(high[2]), float(-low[2])
    over = None
    if mount == "wall":     # its middle at the kind's height, and its foot not under the floor
        over = max(kind.middle - (top - below) / 2, below, 0.5)
    return PackModel(
        key=f"{pack}.{name}", model=Model(f"prop_{pack}_{name}", "prop", mesh, got.materials),
        kind=kind.name, category=kind.category, mount=mount, set=set_,
        condition=condition, looks=looks, upside_down=upside_down, column=column, indoors=indoors,
        front=front, over=over,
        sink=kind.sink * height if mount == "floor" else 0.0, least_scale=kind.least,
        width=width, depth=depth, height=top, below=below,
        solid_share=measure.solid_share(mesh), walk_in=measure.walk_in(mesh),
        outline=measure.outline(mesh), points=measure.points(mesh),
        back=measure.reach(mesh, _OPPOSITE[front]))


def _fits(positions: Any, limits: Limits) -> None:
    size = (positions.max(0) - positions.min(0)).tolist()
    says = " x ".join(f"{v * METRES_PER_UNIT:.3g}" for v in size) + " metres"
    if max(size) > limits.longest:
        raise Refused(f"it is {says}, bigger than a Prop is: set its scale, as in scale = 0.01 "
                      "when it was drawn in centimetres")
    if max(size) < limits.shortest:
        raise Refused(f"it is {says}, too small to see: set its scale, as in scale = 100 to have "
                      "it a hundred times the size")


# -- the manifest's fields --------------------------------------------------------------------

_SIDES = ("the side its front is on, one of +z, -z, +x, -x as the file has them (glTF is Y up, so "
          "a side is never +y or -y)")


__all__ = ["CONDITIONS", "FRONTS", "MANIFEST", "MOUNTS", "NEUTRAL", "UNKNOWN", "Fault", "Named",
           "Pack", "PackError", "PackModel", "PackRules", "Picks", "Picture", "Sheets",
           "default_rules", "load"]
