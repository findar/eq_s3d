"""
generators/door_model.py
------------------------
Our own door (step 423, S-423-Req-1): a plain low-poly board door the export packs in the
zone's ``.eqg``, so every locked door the SQL writes draws in the client with no client art.

**How a row names it.** An EQG zone's ``doors`` row names a model packed in the zone's own
``.eqg`` by its file name, upper-cased, without ``.mod`` (the ``OBJ_`` is part of the file
name, not added): PEQ's stock arena rows (``F:/emu/backups/arena-stock/db/doors_arena.sql``)
name ``OBJ_ARENADOORRT``, ``OBJ_ARENADOORLT`` and ``OBP_TOWER``, and stock ``arena.eqg`` holds
``obj_arenadoorrt.mod``, ``obj_arenadoorlt.mod`` and ``obp_tower.mod``. EQEmu passes the name
through untouched (``zone/doors.cpp``: ``strn0cpy(m_door_name, door.name, 32)``). Stock packs a
door's ``.mod`` beside the zone's models and does NOT list it in the ZON (bazaar's
``bazaardoor.mod``, anguish's ``celldoor.mod``, guildhallsml's ``obj_guildhall_sml_door.mod``,
thundercrest's ``slide_door_left.mod``: in the archive, not in the ZON's model table; no stock
ZON lists a model it doesn't place), so neither does the build.

**The model.** One leaf in the frame the export's door placement already uses
(``generators.sqlexport``, "Door placement"; ``BBDOOR1``'s): the hinge edge on the model's
Z axis at the origin, the leaf running along local ``-y`` to its latch, :data:`THICKNESS`
deep on ``x`` in ``[-THICKNESS, 0]``, standing from ``z`` 0 to its top. Stock doors are made the
same way: arena's ``obj_arenadoorrt.mod`` runs x -0.38..7.79, z 0..16.4 (hinge at the origin,
foot at 0), thundercrest's ``slide_door_left.mod`` y 0..19.5, stillmoona's ``et_door01.mod``
x 0..28.7. A slab of vertical boards with two battens across each face: 52 triangles. Every
face is solid (no passable flag), as every face of arena's doors is.

**Its shape.** A doors row's ``size`` (per cent) scales all three axes, so one model fits only
doorways of its own height over width. Each doorway takes one leaf, or two meeting in the
middle when it is more than :data:`TWO_LEAVES` times as wide as tall (:func:`leaves_for`); the
leaf is :data:`WIDTH` wide at ``size`` 100 and as tall as the doorway's leaf is for its width
(:func:`aspect`, in hundredths, rounded up so the door never stops short of the lintel). So a
model is named by its shape, ``OBJ_EQSDOOR_<aspect in hundredths>`` (:func:`model_stem`), and a
zone packs one per shape its doorways have: every race's corridor is 3 H wide and 2.5 H tall
(``semantics.corridor_size``), so a race's dungeon has one, ``OBJ_EQSDOOR_084``.

**Its wood.** The zone theme's own boards, as its ladders wear (``generators.ladder``,
:func:`~generators.ladder.wood_rgb`): our own painting, under :func:`texture_name`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

from core.ter import MAGIC_MODEL, SHADER_OPAQUE, Material, TerFile

#: A leaf's width at ``size`` 100, hinge to latch (``BBDOOR1``'s: 10 u).
WIDTH = 10.0
#: The leaf's thickness at ``size`` 100 (``BBDOOR1``'s: 1 u).
THICKNESS = 1.0
#: A doorway more than this many times as wide as tall takes two leaves.
TWO_LEAVES = 1.5
#: The battens' depth off the slab, their height, and how far in from each edge they stop,
#: as shares of the leaf's width.
BATTEN_DEPTH = 0.03
BATTEN_HEIGHT = 0.08
BATTEN_INSET = 0.05
#: The battens' heights up the leaf, as shares of its height.
BATTEN_AT = (0.2, 0.8)
#: Texture repeats per unit (the planks texture holds eight boards: five across a leaf).
UV_PER_UNIT = 1.0 / 16.0
#: The model file name's stem.
PREFIX = "OBJ_EQSDOOR"
#: The material's name.
MATERIAL = "eqs_door_wood"
#: The most triangles a door model has (S-423 task 1).
MAX_TRIANGLES = 100
#: The longest name a doors row holds (EQEmu ``m_door_name[32]``, null included).
MAX_NAME = 31
#: A half-turn in EQ heading units (512 a circle).
HALF_TURN = 256


@dataclass(frozen=True)
class Pick:
    """A doorway's door: the model a doors row names, its leaves, their ``size``, and how to
    stand them.

    ``turn`` (EQ heading units) turns the model so its latch lies on local ``-y``;
    ``thickness`` is its ``x`` interval after the turn and ``top``/``bottom`` its ``z``
    extent, all at ``size`` 100. ``sink`` is how far the door goes below the doorway's floor
    (units, at its size); ``fit`` is the door's height over the doorway's (1 or more)."""
    key: str
    model: str
    leaves: int
    size: int
    turn: int = 0
    thickness: Tuple[float, float] = (-THICKNESS, 0.0)
    top: float = 10.05                  # BBDOOR1's height, the first door the export wrote
    bottom: float = 0.0
    sink: float = 0.0
    fit: float = 1.0

    @property
    def scale(self) -> float:
        return self.size / 100.0


def leaves_for(width: float, height: float) -> int:
    """1, or 2 for a doorway more than :data:`TWO_LEAVES` times as wide as tall."""
    return 2 if width > TWO_LEAVES * height else 1


def size_for(width: float, leaves: int) -> int:
    """A leaf's ``size`` (per cent of :data:`WIDTH`) spanning its share of ``width``."""
    return min(max(int(round(100.0 * width / leaves / WIDTH)), 1), 65535)   # uint16_t


def aspect(height: float, size: int) -> int:
    """The leaf's height over :data:`WIDTH` at ``size``, in hundredths, rounded up: the
    model at that ``size`` reaches at least ``height``."""
    return max(1, math.ceil(round(100.0 * height / (WIDTH * size / 100.0), 6)))


def model_stem(hundredths: int) -> str:
    """The name a doors row writes: ``OBJ_EQSDOOR_<hundredths>`` (three digits at least)."""
    return f"{PREFIX}_{int(hundredths):03d}"


def model_file(hundredths: int) -> str:
    """The packed file: the stem, lower case, ``.mod``."""
    return model_stem(hundredths).lower() + ".mod"


def texture_name(theme: str = "") -> str:
    """The wood texture the model wears in dungeon ``theme``."""
    return f"eqs_door_{theme}.dds" if theme else "eqs_door.dds"


def door_pick(width: float, height: float) -> Pick:
    """The door for a ``width`` x ``height`` doorway: our model of its shape, one leaf or
    two (:func:`leaves_for`), each sized to its share of the width; its top meets the
    doorway's top (``sqlexport.door_leaves``), what it has over the doorway's height (under
    1 % of it, from the rounding) is below the floor."""
    n = leaves_for(width, height)
    size = size_for(width, n)
    a = aspect(height, size)
    top = WIDTH * a / 100.0
    tall = top * size / 100.0
    return Pick("", model_stem(a), n, size, 0, (-THICKNESS, 0.0), top, 0.0,
                tall - height, tall / height)


def door_model(hundredths: int, theme: str = "") -> TerFile:
    """The door ``.mod`` of height ``hundredths`` / 100 of its width: a slab of vertical
    boards :data:`WIDTH` x :data:`THICKNESS`, hinged on the origin's Z axis and running along
    -y, with two battens across each face. Pure in its arguments."""
    from generators.ladder import Mesh

    w, t = WIDTH, THICKNESS
    h = w * hundredths / 100.0
    s = UV_PER_UNIT
    m = Mesh()
    # The slab: on its two faces (x = -t, x = 0) the boards run up the leaf (u along z);
    # on its edges and ends the plane's own projection.
    for x, nx in ((-t, -1.0), (0.0, 1.0)):
        corners = [(x, -w, 0.0), (x, 0.0, 0.0), (x, 0.0, h), (x, -w, h)]
        m.quad(corners, (nx, 0.0, 0.0), 0, uv=[(z * s, -y * s) for _x, y, z in corners])
    for y, ny in ((-w, -1.0), (0.0, 1.0)):
        m.quad([(-t, y, 0.0), (0.0, y, 0.0), (0.0, y, h), (-t, y, h)], (0.0, ny, 0.0), 0)
    for z, nz in ((0.0, -1.0), (h, 1.0)):
        m.quad([(-t, -w, z), (0.0, -w, z), (0.0, 0.0, z), (-t, 0.0, z)], (0.0, 0.0, nz), 0)
    # The battens: a board across each face (u along y, its boards running across).
    d, bh, inset = BATTEN_DEPTH * w, BATTEN_HEIGHT * w, BATTEN_INSET * w
    y0, y1 = -w + inset, -inset
    for at in BATTEN_AT:
        z0 = min(max(at * h - bh / 2, 0.0), h - bh)
        z1 = z0 + bh
        for xf, xo, nx in ((-t, -t - d, -1.0), (0.0, d, 1.0)):
            front = [(xo, y0, z0), (xo, y1, z0), (xo, y1, z1), (xo, y0, z1)]
            m.quad(front, (nx, 0.0, 0.0), 0, uv=[(y * s, -z * s) for _x, y, z in front])
            lo, hi = sorted((xf, xo))
            m.quad([(lo, y0, z1), (hi, y0, z1), (hi, y1, z1), (lo, y1, z1)], (0, 0, 1.0), 0)
            m.quad([(lo, y0, z0), (hi, y0, z0), (hi, y1, z0), (lo, y1, z0)], (0, 0, -1.0), 0)
            m.quad([(lo, y0, z0), (hi, y0, z0), (hi, y0, z1), (lo, y0, z1)], (0, -1.0, 0), 0)
            m.quad([(lo, y1, z0), (hi, y1, z0), (hi, y1, z1), (lo, y1, z1)], (0, 1.0, 0), 0)
    material = Material(index=0, name=MATERIAL, shader=SHADER_OPAQUE).add_diffuse(
        texture_name(theme))
    return TerFile(name=model_file(hundredths), magic=MAGIC_MODEL, version=2,
                   materials=[material], vertices=m.vertices, polygons=m.polygons)


def door_texture(seed: int, theme: str = "") -> bytes:
    """The door's wood (the theme's boards, ``ladder.wood_rgb``) as DDS."""
    from generators.ladder import wood_rgb
    from generators.textures.dds import rgba_to_dds
    return rgba_to_dds(np.ascontiguousarray(wood_rgb(theme, seed)))


def gate_doorways(spec) -> Dict[str, tuple]:
    """Each Gate's doorway ``(width, height)``, by Gate id: its corridor's, for a Gate naming
    a corridor the spec has with a finite positive size (the SQL export refuses the rest by
    name)."""
    cors = {c.id: c for c in spec.corridors}
    out: Dict[str, tuple] = {}
    for g in spec.gates:
        cor = cors.get(g.corridor_id)
        if cor is None:
            continue
        try:
            w, h = float(cor.width), float(cor.height)
        except (TypeError, ValueError):
            continue
        if math.isfinite(w) and math.isfinite(h) and w > 0 and h > 0:
            out[g.id] = (w, h)
    return out


@dataclass
class DoorBuild:
    """The door models a build packs (step 423): one per doorway shape its Gates have,
    ``models`` by archive file name, and their wood in ``textures``. Falsy with no Gates."""
    models: Dict[str, TerFile] = field(default_factory=dict)
    textures: Dict[str, bytes] = field(default_factory=dict)

    def __bool__(self) -> bool:
        return bool(self.models)


def doors_for(spec, seed: int) -> DoorBuild:
    """The door models and wood for ``spec``'s Gates (none without Gates)."""
    theme = spec.dungeon_theme or ""
    shapes: List[int] = sorted({aspect(h, door_pick(w, h).size)
                                for w, h in gate_doorways(spec).values()})
    out = DoorBuild()
    for a in shapes:
        out.models[model_file(a)] = door_model(a, theme)
    if out.models:
        out.textures[texture_name(theme)] = door_texture(seed, theme)
    return out


def measure(model: TerFile) -> Optional[dict]:
    """A door model read back: its bounds, triangle count and whether every face is solid."""
    if not len(model.vertices):
        return None
    v = np.array([(p.x, p.y, p.z) for p in model.vertices], float)
    return {"min": v.min(0).tolist(), "max": v.max(0).tolist(),
            "triangles": len(model.polygons),
            "solid": all(p.flags & 0x01 == 0 for p in model.polygons)}
