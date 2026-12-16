"""
generators/doors.py
-------------------
The Door models a build with Gates packs (export spec task 5, Requirements 3.3, 5), and which
one each Gate's doorway takes (step 55, S-55-Req-1).

A Gate is a door at run time: an EQEmu ``doors`` row the SQL export writes (task 4), never
geometry or a ZON object (docs/LESSONS.md "Design calls"). The row names a model the client
must already hold for the zone, and no door model is global (S-17 archive decision 8), so a
build with Gates carries the ones its rows name, imported from the install at build time
through the decor importer (:class:`generators.decor.stock.Importer`), exactly as a Prop's
stock model is. Each packs as ``obj_<name>.mod`` (the stock ``OBJ_`` convention) plus its
textures, and is listed in the ZON's model table with no object placed; a row names it
``OBJ_<NAME>`` (:func:`model_name`).

**Which model** (:func:`pick`). The models are the stock door catalogue
(``rules/doors/catalogue.json``, ``scripts/door_survey.py``): stock swinging doors, each
measured in one frame, hinged at its origin with its latch on local ``-y`` after ``turn``.
A doors row's ``size`` is 100 per unit of scale (S-17 decision 9) and scales all three axes,
so a door fills its doorway jamb to jamb at one scale and its height follows. A doorway
``width`` x ``height`` takes one leaf, or two mirrored leaves meeting in the middle, scaled to
span it; its top meets the doorway's top and whatever is taller sinks below the floor
(placed, not cut), at most :data:`MAX_SINK` of the door's height. Of the zone's theme's models
the one that fits with the least :func:`stretch` is picked (step 105: its scale away from 1
either way plus its sunk share, so a giant's doorway takes the theme's widest door, not a
10-wide one at ``size`` 660; then one leaf, then the one stock uses most); with none that
fits, the best of the theme's ``kin`` (``rules/doors/themes.toml``, step 173); then ``BBDOOR1``
(:data:`DOOR_KEY`, the fallback); with that not fitting either, the best of every theme. A
theme marked ``open`` (:func:`leaves_open`, step 307: mine_delve, whose stock zones hold no
door wider than 14 in any era) skips all three: a doorway none of its own doors fits is left
open, not given a cave's or a temple's door. No door is scaled past :data:`MAX_SCALE` (step 171,
S-171-Req-1): a model that would have to grow more than that to span its doorway doesn't fit,
so a theme with no wide enough model of its own or its kin's takes the nearest wide model of
another theme (since step 173's wide doors, no theme at the doorways the layout cuts), and a doorway no stock door fits within the cap is left open (no
door, :func:`pick` returns ``None``).

**No install** (``EQ_PATH`` unset or missing): the build skips the Door models with the
warning :data:`NO_INSTALL`, as Decor does, and is otherwise the same build. Its bytes are
then those of the build before task 5. Nothing from the install is ever committed.
"""

from __future__ import annotations

import json
import math
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Tuple

from core.ter import TerFile

ROOT = Path(__file__).resolve().parents[1]
#: The stock door catalogue (step 55 task 1).
CATALOGUE = ROOT / "rules" / "doors" / "catalogue.json"
#: Which stock zones stand for each theme, each theme's ``kin`` (step 173), and whether a
#: doorway none of its own doors fits is left ``open`` (step 307).
THEMES = ROOT / "rules" / "doors" / "themes.toml"

#: The fallback Door model's catalogue key (S-17 archive decision 8).
DOOR_KEY = "BBDOOR1"
#: Its packed file name, and the ZON model table entry.
DOOR_FILE = "obj_bbdoor1.mod"
#: The name a ``doors`` row writes for it: the ``.mod`` file name without ``.MOD``, upper-cased.
DOOR_MODEL = "OBJ_BBDOOR1"
#: Its width in units (its y extent, hinge to latch) at ``size`` 100.
DOOR_WIDTH = 10.0
#: Its height in units (z extent) at ``size`` 100.
DOOR_HEIGHT = 10.05
#: Its thickness in units (x extent).
DOOR_THICKNESS = 1.0

#: At most this share of a door's height may sink below its doorway's floor. A door scaled to
#: its doorway's width is taller than the doorway when the model is taller for its width than
#: the doorway (generated doorways are 0.83 as tall as wide; stock doors 1.0 and up), and the
#: excess goes under the floor, out of sight, so the door stands floor to lintel. A quarter
#: keeps the model's middle, where stock doors carry their handle and bands, in view.
MAX_SINK = 0.25
#: A door's leaves: one, or two meeting in the middle (the second turned a half-turn).
LEAVES = (1, 2)
#: A half-turn in EQ heading units (512 a circle).
HALF_TURN = 256
#: A door's ``size`` is at most this many times its model's own (step 171, S-171-Req-1). The
#: themes' 20-wide doors span a giant's 66-wide doorway at 3.3 (step 105); a 10- or 14-wide
#: one would take 4.7 to 6.6, its handle and bands blown up past what the model was made as.
MAX_SCALE = 4.0

#: The warning a build with Gates gives when it has no install to copy the Door models from.
NO_INSTALL = "doors_none:no_install (EQ_PATH unset or missing), built with no Door model"
#: The warning prefix when the install holds no importable Door model.
NOT_IMPORTABLE = "doors_none:not_importable"


@lru_cache(maxsize=None)
def _catalogue_file(path: str) -> Mapping[str, dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))["models"]


def load_catalogue(path: Path = CATALOGUE) -> Mapping[str, dict]:
    """The stock door catalogue's models, by key (read once)."""
    return _catalogue_file(str(path))


@lru_cache(maxsize=None)
def _kin_file(path: str) -> Mapping[str, Tuple[str, ...]]:
    with open(path, "rb") as f:
        themes = tomllib.load(f)["themes"]
    return {k: tuple(v.get("kin", ())) for k, v in themes.items()}


def kin(theme: str, path: Path = THEMES) -> Tuple[str, ...]:
    """The themes whose doors suit ``theme`` next best (``rules/doors/themes.toml``)."""
    return _kin_file(str(path)).get(theme, ())


@lru_cache(maxsize=None)
def _open_file(path: str) -> frozenset:
    with open(path, "rb") as f:
        themes = tomllib.load(f)["themes"]
    return frozenset(k for k, v in themes.items() if v.get("open", False))


def leaves_open(theme: str, path: Path = THEMES) -> bool:
    """Whether a doorway none of ``theme``'s own doors fits is left open (step 307,
    S-307-Req-1): no door of another theme suits it. mine_delve: no stock mine zone, Classic
    to RoF2, holds a door that spans a giant's or dragon's doorway, and a cave's slab is not a
    mine's door."""
    return theme in _open_file(str(path))


def model_file(key: str, catalogue: Optional[Mapping[str, dict]] = None) -> str:
    """The packed file name of a door model: ``obj_<name>.mod``."""
    cat = catalogue if catalogue is not None else load_catalogue()
    name = cat[key]["name"] if key in cat else key
    return f"obj_{name.lower()}.mod"


def model_name(key: str, catalogue: Optional[Mapping[str, dict]] = None) -> str:
    """The name a ``doors`` row writes: the packed file name without ``.mod``, upper-cased."""
    return model_file(key, catalogue)[:-4].upper()


@dataclass(frozen=True)
class Pick:
    """A doorway's door: the model, its leaves, their ``size``, and how to stand them.

    ``turn`` (EQ heading units) turns the model so its latch lies on local ``-y``;
    ``thickness`` is its ``x`` interval after the turn and ``top``/``bottom`` its ``z``
    extent, all at ``size`` 100. ``sink`` is how far the door goes below the doorway's floor
    (units, at its size); ``fit`` is the door's height over the doorway's (1 or more)."""
    key: str
    model: str
    leaves: int
    size: int
    turn: int = 0
    thickness: Tuple[float, float] = (-DOOR_THICKNESS, 0.0)
    top: float = DOOR_HEIGHT
    bottom: float = 0.0
    sink: float = 0.0
    fit: float = 1.0

    @property
    def scale(self) -> float:
        return self.size / 100.0


def _fit(key: str, m: Mapping, width: float, height: float, leaves: int,
         catalogue: Mapping[str, dict]) -> Optional[Pick]:
    """Model ``m`` as ``leaves`` leaves spanning a ``width`` x ``height`` doorway, or None
    when it doesn't fit (shorter than the doorway, more than :data:`MAX_SINK` sunk, or
    scaled past :data:`MAX_SCALE`)."""
    size = int(round(100.0 * width / leaves / m["width"]))
    if size < 1 or size > 100.0 * MAX_SCALE:       # the cap; doors.size (uint16_t) is above it
        return None
    s = size / 100.0
    tall = (m["height"] - m["z0"]) * s
    if tall < height:
        return None
    sink = tall - height
    if sink > MAX_SINK * tall:
        return None
    return Pick(key, model_name(key, catalogue), leaves, size, int(m["turn"]),
                (float(m["thickness"][0]), float(m["thickness"][1])),
                float(m["height"]), float(m["z0"]), sink, tall / height)


def _best(keys, width: float, height: float, catalogue) -> Optional[Pick]:
    picks = []
    for k in keys:
        for n in LEAVES:
            p = _fit(k, catalogue[k], width, height, n, catalogue)
            if p is not None:
                picks.append(p)
    if not picks:
        return None
    return min(picks, key=lambda p: (round(stretch(p), 6), p.leaves,
                                     -catalogue[p.key]["rows"], p.key))


def stretch(p: Pick) -> float:
    """How far door ``p`` is from its model's own shape (step 105, S-105-Req-1): the
    log of its scale either way (a leaf near the model's own width scores 0) plus the log
    of its height over the doorway's (the sunk share; 0 floor to lintel). A 66-wide doorway
    scores a 20-wide square model at ``size`` 330 1.38 and a 10-wide one at 660 2.07."""
    return abs(math.log(p.scale)) + math.log(p.fit)


def pick(width: float, height: float, theme: str = "",
         catalogue: Optional[Mapping[str, dict]] = None) -> Optional[Pick]:
    """The door for a ``width`` x ``height`` doorway in a zone of dungeon theme ``theme``:
    the theme's best fit, else its :func:`kin`'s best fit, else ``BBDOOR1`` if it fits, else
    the best fit of any theme (the nearest wide model, when the theme's are all too narrow to
    span it within :data:`MAX_SCALE`), else ``None``: no stock door fits, and the doorway is
    left open. A theme that :func:`leaves_open` stops after its own: ``None`` when none fits."""
    cat = catalogue if catalogue is not None else load_catalogue()
    themed = sorted(k for k, m in cat.items() if theme and theme in m["themes"])
    if theme and leaves_open(theme):
        return _best(themed, width, height, cat)
    kindred = sorted(k for k, m in cat.items() if any(t in m["themes"] for t in kin(theme)))
    return (_best(themed, width, height, cat)
            or _best(kindred, width, height, cat)
            or _best([DOOR_KEY], width, height, cat)
            or _best(sorted(cat), width, height, cat))


def picks_for(spec, catalogue: Optional[Mapping[str, dict]] = None) -> Dict[str, Pick]:
    """Each Gate's door, by Gate id: its corridor's doorway (the corridor's width and
    height) in the zone's dungeon theme. Gates naming a corridor the spec lacks, or one
    with no finite positive size, get none (the SQL export refuses them by name), and so
    does a Gate whose doorway no stock door fits (left open)."""
    cors = {c.id: c for c in spec.corridors}
    out: Dict[str, Pick] = {}
    for g in spec.gates:
        cor = cors.get(g.corridor_id)
        if cor is None:
            continue
        try:
            w, h = float(cor.width), float(cor.height)
        except (TypeError, ValueError):
            continue
        if not (math.isfinite(w) and math.isfinite(h)) or w <= 0 or h <= 0:
            continue
        p = pick(w, h, spec.dungeon_theme, catalogue)
        if p is not None:
            out[g.id] = p
    return out


@dataclass
class DoorModel:
    """A packed Door model: its ``.mod`` (named ``model_file``) and its textures."""
    model: TerFile
    textures: Dict[str, bytes] = field(default_factory=dict)

    @property
    def model_file(self) -> str:
        return self.model.name


@dataclass
class DoorModels:
    """The Door models a build packs: one per model its doors rows name, by file name."""
    models: List[DoorModel] = field(default_factory=list)


def door_model(eq_path: Path | str, importer=None, key: str = DOOR_KEY) -> DoorModel:
    """The Door model ``key`` (default ``BBDOOR1``) imported from the install at ``eq_path``
    (``importer``: an existing :class:`~generators.decor.stock.Importer` to share its cache;
    a door catalogue key is the prop catalogue's key). Raises
    :class:`~generators.decor.stock.NotImportable` when the install can't give it."""
    from generators.decor.stock import Importer, _renamed

    stock = (importer or Importer(eq_path)).get(key)
    return DoorModel(_renamed(stock.ter, model_file(key)), dict(stock.textures))


def doors_for(spec, warnings: list, eq_path=None,
              importer_for: Optional[Callable] = None) -> Optional[DoorModels]:
    """The Door models for a build, or ``None``: when the spec has no Gates (the build is
    unchanged), or with a warning when there is no install or it can't give a model.
    ``importer_for(eq_path)`` returns the importer to use (the builder's shared one)."""
    if not spec.gates:
        return None
    from generators.decor.stock import NotImportable, eq_path_from_env

    eq = eq_path if eq_path is not None else eq_path_from_env()
    if eq is None:
        warnings.append(NO_INSTALL)
        return None
    importer = importer_for(eq) if importer_for else None
    keys = sorted({p.key for p in picks_for(spec).values()})
    try:
        models = [door_model(eq, importer, k) for k in keys]
    except NotImportable as e:
        warnings.append(f"{NOT_IMPORTABLE} ({e}), built with no Door model")
        return None
    return DoorModels(sorted(models, key=lambda d: d.model_file))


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
    name="doors", title="Doors and doorways", order=120,
    files=lambda: [THEMES],
    check=lambda folder, name: load_door_themes(folder / name),
    keys={"kin": "theme", "models": "door_model"},
    names=lambda: {"door_model": tuple(sorted(load_catalogue()))},
    hints={
        "themes": {"label": "Themes", "kind": "theme",
                   "help": "Which stock zones stand for each dungeon theme, for door models"},
        "themes.*": {"keys": ["zones", "kin", "open"], "new": {"zones": []}},
        "themes.*.kin": {"kind": "theme", "help": "Themes whose doors suit it next best"},
        "themes.*.open": {"type": "bool", "help": "Leave a doorway open when none of its doors fit"},
        "wide": {"label": "Wide doors"},
        "doorways": {"label": "Doorways", "help": "Each theme's doorway material"},
        # Help for each field: the editor's tooltips.
        "themes.*.zones": {"help": "Stock zone short names whose door models count as this theme's"},
        "wide.models": {"help": "Stock door models a giant's or dragon's wide doorway in these themes can take"},
    },
)
