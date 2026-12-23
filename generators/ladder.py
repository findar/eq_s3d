"""
generators/ladder.py
--------------------
A procedural climbable ladder (step 242, S-242-Req-1), built as step 240 found stock
builds one (``docs/pillars/P-2-traversable/slices/S-240-ladders/design.md``, "How we'd
build one"): a marked model, not a ramp.

- **The mark is the name.** A GoD-on ``.mod`` has no callback, so the RoF2 client knows
  a ladder by its model name: stock names them ``OBJ_LADDER_*`` and the client's dll
  lists both ``OBJ_LADDER`` and ``LADDER``. :func:`model_stem` starts every name
  ``OBJ_LADDER_<RACE>``, so both strings are in it.
- **The model.** Two rails and rungs at the race's scale (3.5 u wide and 0.7 u deep for
  a human, as stock's ``LADDER14``; a rung every 1.75 u), the foot at the origin, the
  ladder running up +Z, the rungs along X. The climber stands on the -Y side facing +Y;
  the back (+Y) goes against the wall, ledge face or hatch edge. Every face is solid,
  as stock's. The wood is our own painting (no client art): the zone's own wood
  (step 302, :data:`LADDER_WOOD`), else the Site timber.
- **The zone's wood.** :data:`LADDER_WOOD` names each dungeon theme's ladder wood: a
  built theme's dressed planks (the ``planks`` recipe painter, in the theme's own wood
  colour, graded to the dungeon look as the theme's surfaces are), a dug or natural
  theme's rough logs (the Site ``crude_timber``, as a gnoll or orc camp's). No theme is
  built of metal today, so none takes a metal ladder. :func:`wood_texture` names the
  texture a theme's model wears and :func:`ladder_textures` paints it.
- **The slab.** One box in an invisible material (``SHADER_ALPHA`` over a fully
  transparent texture), :data:`SLAB_DEPTH` deep, as wide as the rails and as long as the
  ladder, over the rung face (-Y): the GoD-on model's own way to give the climb a flat,
  solid face so the player doesn't snag on the rungs. ``slab=False`` leaves it out
  (step 242 tries both in the client).
- **The lean.** A placement rotation, as Classic leans its ladders: :func:`lean_angles`
  tilts the top toward +Y (the wall) about the model's own X, in the ZON's
  (yaw, pitch, roll) radians as ``analyzer.footprints._rotation`` reads them.

:func:`measure` reads a model back (length foot to top, width, the slab), which is how
the tests and the test zone check what was written.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from core.ter import (
    MAGIC_MODEL,
    SHADER_ALPHA,
    SHADER_OPAQUE,
    Material,
    Polygon,
    TerFile,
    Vertex,
)
from ai.themes import themes as _theme_files
from generators.semantics import race_scale
from generators.textures.dds import rgba_to_dds
from generators.textures.sites import MATERIALS as SITE_MATERIALS, uv_scale

#: A human ladder's width, rail outside to rail outside (stock ``LADDER14``: 3.5 u).
WIDTH = 3.5
#: Its depth front to back (stock: 0.7 u).
DEPTH = 0.7
#: A rail's width across the ladder.
RAIL = 0.35
#: A rung's square section.
RUNG = 0.25
#: Rung spacing (design: 1.5-2 u for a human).
RUNG_STEP = 1.75
#: The lowest rung's height over the foot, at least.
FIRST_RUNG = 0.8
#: The invisible slab's depth (design: 0.3 u).
SLAB_DEPTH = 0.3
#: How far the top stands over the upper floor (stock's median: 0.1 u).
OVERSHOOT = 0.1

#: The wood texture of a ladder with no theme (the Site timber, step 242).
WOOD_TEXTURE = "ladder_timber.dds"
SLAB_TEXTURE = "ladder_slab.dds"
#: The slab's material name; stock's GoD-on slabs use ``alpha``.
SLAB_MATERIAL = "ladder_slab"
WOOD_MATERIAL = "ladder_wood"

MAT_WOOD = 0
MAT_SLAB = 1

#: The painters a ladder's wood comes from: the recipe ``planks`` family (dressed
#: boards) or a Site material (``timber``, ``crude_timber``).
PLANKS = "planks"


def _ladder_wood() -> Dict[str, Tuple[str, Optional[Tuple[int, int, int]]]]:
    """:data:`LADDER_WOOD` from the theme files. A wood no painter can paint is left out,
    so its theme takes the Site timber: planks with no colour, or a painter that is neither
    ``planks`` nor a Site material (the rule editor's check refuses both; a file in a
    setting's folder is not checked). A Site painter's colour, if a file gives one, is
    dropped."""
    out: Dict[str, Tuple[str, Optional[Tuple[int, int, int]]]] = {}
    for theme in _theme_files():
        if theme.wood is None:
            continue
        painter, rgb = theme.wood
        if painter == PLANKS:
            if rgb is not None:
                out[theme.name] = (PLANKS, (int(rgb[0]), int(rgb[1]), int(rgb[2])))
        elif painter in SITE_MATERIALS:
            out[theme.name] = (painter, None)
    return out


#: Each dungeon theme's ladder wood (S-302-Req-1): ``(painter, base colour)``, the ``[wood]``
#: of its theme file (``rules/themes/<name>.toml``, read by ``ai.themes``), in the files'
#: ``place`` order. The colour is the theme's own wood: oak in a fortress, pale frosted
#: boards in an ice keep, soot-black in a lava forge, waterlogged in a sunken ruin. A Site
#: painter keeps its own colour (``None``). A theme not named here (no theme, a city, a
#: theme whose file has no ``[wood]``) takes the Site timber.
LADDER_WOOD: Dict[str, Tuple[str, Optional[Tuple[int, int, int]]]] = _ladder_wood()

Vec = Tuple[float, float, float]


def _f32(v: float) -> float:
    return float(np.float32(v))


def ladder_width(race: str = "human") -> float:
    """The ladder's width for ``race`` (a human's 3.5 u times the race's scale)."""
    return WIDTH * race_scale(race)


def model_stem(race: str, length: float, slab: bool = True) -> str:
    """The ZON model stem: ``OBJ_LADDER_<RACE>_<length in tenths>`` (``_BARE`` without
    the slab), upper case as stock's ZON names are (``OBJ_LADDER_D.MOD``)."""
    r = "".join(c for c in (race or "human").upper() if c.isalnum()) or "HUMAN"
    stem = f"OBJ_LADDER_{r}_{int(round(length * 10)):04d}"
    return stem if slab else stem + "_BARE"


def model_file(race: str, length: float, slab: bool = True) -> str:
    """The archive file name: the stem, lower case, ``.mod``."""
    return model_stem(race, length, slab).lower() + ".mod"


def zon_model_name(race: str, length: float, slab: bool = True) -> str:
    """The name the ZON's model list carries (``OBJ_LADDER_HUMAN_0201.MOD``)."""
    return model_stem(race, length, slab) + ".MOD"


class Mesh:
    """Flat-shaded boxes and quads: three vertices a face, float32-exact, UVs in world
    units times the Site texel density. Shared by the ladder and the test zone's room."""

    def __init__(self) -> None:
        self.vertices: List[Vertex] = []
        self.polygons: List[Polygon] = []

    def quad(self, corners: Sequence[Vec], normal: Vec, material: int,
             uv: Optional[Sequence[Tuple[float, float]]] = None, flags: int = 0) -> None:
        """A planar quad facing ``normal`` (two triangles, wound so the right-hand
        normal is ``normal``). ``uv`` defaults to a projection on the quad's plane."""
        pts = [np.asarray(p, float) for p in corners]
        n = np.asarray(normal, float)
        n = n / np.linalg.norm(n)
        if np.dot(np.cross(pts[1] - pts[0], pts[2] - pts[0]), n) < 0:
            pts = pts[::-1]
            if uv is not None:
                uv = list(uv)[::-1]
        if uv is None:
            uv = _plane_uv(pts, n)
        idx = []
        for p, (u, v) in zip(pts, uv):
            self.vertices.append(Vertex(x=_f32(p[0]), y=_f32(p[1]), z=_f32(p[2]),
                                        nx=_f32(n[0]), ny=_f32(n[1]), nz=_f32(n[2]),
                                        u=_f32(u), v=_f32(v)))
            idx.append(len(self.vertices) - 1)
        a, b, c, d = idx
        self.polygons.append(Polygon(a, b, c, material=material, flags=flags))
        self.polygons.append(Polygon(a, c, d, material=material, flags=flags))

    def box(self, lo: Vec, hi: Vec, material: int, *, inward: bool = False,
            skip: Iterable[str] = ()) -> None:
        """An axis-aligned box from ``lo`` to ``hi``; its faces face out (``inward``:
        in, for a room's shell). ``skip`` names faces to leave out: ``-x +x -y +y -z +z``."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        s = -1.0 if inward else 1.0
        faces = {
            "-x": ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-s, 0, 0)),
            "+x": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (s, 0, 0)),
            "-y": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -s, 0)),
            "+y": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, s, 0)),
            "-z": ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -s)),
            "+z": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, s)),
        }
        skip = set(skip)
        for key, (corners, n) in faces.items():
            if key not in skip:
                self.quad(corners, n, material)


def _plane_uv(pts: Sequence[np.ndarray], n: np.ndarray) -> List[Tuple[float, float]]:
    """World-unit UVs on the face's plane: a floor or roof by x and y, a wall along
    its horizontal and down it (texture rows run top-down)."""
    s = uv_scale()
    if abs(n[2]) > 0.85:
        return [(p[0] * s, -p[1] * s) for p in pts]
    t = np.array([-n[1], n[0], 0.0])
    t /= np.linalg.norm(t)
    return [(float(p @ t) * s, -p[2] * s) for p in pts]


def rung_heights(length: float, race: str = "human") -> List[float]:
    """The rungs' centre heights: one at the top, then every rung step down while
    over :data:`FIRST_RUNG` (all scaled by the race)."""
    k = race_scale(race)
    out = []
    z = length - RUNG * k
    while z >= FIRST_RUNG * k - 1e-9:
        out.append(z)
        z -= RUNG_STEP * k
    return out[::-1]


def wood_texture(theme: str = "") -> str:
    """The wood texture a ladder in dungeon *theme* wears: ``ladder_<theme>.dds`` for
    a theme in :data:`LADDER_WOOD`, else the Site timber's :data:`WOOD_TEXTURE`."""
    return f"ladder_{theme}.dds" if theme in LADDER_WOOD else WOOD_TEXTURE


def ladder_model(length: float, race: str = "human", slab: bool = True,
                 theme: str = "") -> TerFile:
    """The ladder ``.mod``: rails and rungs ``length`` long from the foot (origin) up
    +Z, the slab over the rung face (-Y) unless ``slab`` is False, the wood the
    dungeon *theme*'s (:func:`wood_texture`). Pure in its arguments."""
    if not (length > 0 and math.isfinite(length)):
        raise ValueError(f"ladder length must be positive: {length!r}")
    k = race_scale(race)
    w, d, rail, rung = WIDTH * k, DEPTH * k, RAIL * k, RUNG * k
    m = Mesh()
    for side in (-1, 1):
        xo = side * w / 2
        x0, x1 = sorted((xo, xo - side * rail))
        m.box((x0, -d / 2, 0.0), (x1, d / 2, length), MAT_WOOD)
    inner = w / 2 - rail
    for z in rung_heights(length, race):
        m.box((-inner, -rung / 2, z - rung / 2), (inner, rung / 2, z + rung / 2), MAT_WOOD,
              skip=("-x", "+x"))
    materials = [Material(index=MAT_WOOD, name=WOOD_MATERIAL, shader=SHADER_OPAQUE)
                 .add_diffuse(wood_texture(theme))]
    if slab:
        m.box((-w / 2, -d / 2 - SLAB_DEPTH * k, 0.0), (w / 2, -d / 2, length), MAT_SLAB)
        materials.append(Material(index=MAT_SLAB, name=SLAB_MATERIAL, shader=SHADER_ALPHA)
                         .add_diffuse(SLAB_TEXTURE))
    return TerFile(name=model_file(race, length, slab), magic=MAGIC_MODEL, version=2,
                   materials=materials, vertices=m.vertices, polygons=m.polygons)


def wood_rgb(theme: str, seed: int) -> np.ndarray:
    """The (256, 256, 3) uint8 wood of a ladder in dungeon *theme* at *seed*: the
    theme's planks painted in its wood colour and graded to the dungeon look, the Site
    painter's own picture for a Site material, the Site timber for no theme."""
    from generators.textures.conformance import grade
    from generators.textures.painters import paint, seed_for
    from generators.textures.painters import natural  # noqa: F401  (planks)
    from generators.textures.recipes import load_recipes
    from generators.textures.sites import site_rgb

    painter, color = LADDER_WOOD.get(theme, ("timber", None))
    if painter != PLANKS:
        return site_rgb(painter, seed)
    params = load_recipes().families[PLANKS]
    rgb = paint(PLANKS, params, color, (seed_for(f"ladder_{theme}") ^ int(seed)) & 0x7FFFFFFF)
    return grade(rgb, "dungeon", PLANKS)


def ladder_textures(seed: int, theme: str = "") -> Dict[str, bytes]:
    """The textures a ladder model in dungeon *theme* names: its wood
    (:func:`wood_rgb`, under :func:`wood_texture`'s name) and the slab's fully
    transparent 8 x 8."""
    clear = rgba_to_dds(np.zeros((8, 8, 3), np.uint8), np.zeros((8, 8), np.uint8))
    return {wood_texture(theme): rgba_to_dds(wood_rgb(theme, seed)), SLAB_TEXTURE: clear}


def lean_angles(lean_deg: float) -> Tuple[float, float]:
    """(pitch, roll) in radians tilting the model's top ``lean_deg`` toward its +Y
    (its back: the wall it leans on), about its own X."""
    return 0.0, -math.radians(lean_deg)


def length_for(rise: float, lean_deg: float = 0.0, overshoot: float = OVERSHOOT) -> float:
    """The ladder length whose top stands ``overshoot`` over a floor ``rise`` above
    its foot when it leans ``lean_deg``."""
    return (rise + overshoot) / math.cos(math.radians(lean_deg))


@dataclass(frozen=True)
class Measure:
    """A ladder model read back: its length foot to top (the wood), its width, and
    its slab (``None`` without one): the slab's material, shader and whether solid."""
    length: float
    width: float
    depth: float
    slab_material: Optional[str]
    slab_shader: Optional[str]
    slab_solid: bool


def measure(model: TerFile) -> Measure:
    """Read a ladder model back from its triangles and materials."""
    v = np.array([(p.x, p.y, p.z) for p in model.vertices], float)
    names = {m.index: m for m in model.materials}
    slab_ids = {i for i, m in names.items() if m.shader == SHADER_ALPHA}
    wood = [p for p in model.polygons if p.material not in slab_ids]
    slab = [p for p in model.polygons if p.material in slab_ids]
    wi = sorted({i for p in wood for i in (p.v1, p.v2, p.v3)})
    lo, hi = v[wi].min(0), v[wi].max(0)
    mat = names[slab[0].material] if slab else None
    return Measure(length=float(hi[2] - lo[2]), width=float(hi[0] - lo[0]),
                   depth=float(hi[1] - lo[1]),
                   slab_material=mat.name if mat else None,
                   slab_shader=mat.shader if mat else None,
                   slab_solid=bool(slab) and all(p.flags & 1 == 0 for p in slab))
