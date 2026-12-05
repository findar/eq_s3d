"""
generators/wilderness/biome.py
------------------------------
Biome kits (wilderness spec task 7, Requirement 11).

A biome is DATA, not a generator: ``styles/biomes.json`` names, per biome, the
ground-texture layers, the region materials, a water-presence flag, the
sky/fog tint and a vegetation-kit id. :func:`load_biome_kit` reads one entry;
:func:`ground_materials` applies it over the shared terrain core, choosing a
material per fine quad from the cell's region kind and, on the playable plains,
its slope, height and moisture (distance to water).

The vegetation-kit id is carried only (trees are roadmap step 2).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, Mapping, Optional, Tuple

import numpy as np
from scipy.ndimage import distance_transform_cdt

from generators.field.noise import _value_noise_3d

BIOMES_PATH = Path(__file__).resolve().parents[2] / "styles" / "biomes.json"

Color = Tuple[int, int, int]


@dataclass(frozen=True)
class KitMaterial:
    """One material a kit can put on the ground."""

    material: str
    color: Color
    description: str


@dataclass(frozen=True)
class BiomeKit:
    """One biome's entry from ``styles/biomes.json``."""

    name: str
    description: str
    water: bool
    sky_tint: Color
    fog_tint: Color
    fog_range: Tuple[float, float]
    ambient_light: Tuple[float, float, float]
    vegetation_kit: str
    ground: Mapping[str, KitMaterial]   # grass / dry / dirt / mud / rock
    regions: Mapping[str, KitMaterial]  # Node_Type (+ water_surface) -> material
    rules: Mapping[str, float]

    def materials(self) -> Dict[str, KitMaterial]:
        """Every material the kit can emit, by material name."""
        out: Dict[str, KitMaterial] = {}
        for m in (*self.ground.values(), *self.regions.values()):
            out.setdefault(m.material, m)
        return out

    def advisory(self) -> Dict[str, object]:
        """The look the binary can't carry (sky/fog tint, vegetation kit): advisory
        data, re-derived from the biome name rather than stored on the spec."""
        return {"sky_tint": list(self.sky_tint), "fog_tint": list(self.fog_tint),
                "fog_range": list(self.fog_range), "vegetation_kit": self.vegetation_kit}


def _material(d: Mapping) -> KitMaterial:
    return KitMaterial(material=d["material"], color=tuple(d["color"]),
                       description=d.get("description", ""))


@lru_cache(maxsize=None)
def _table(path: str) -> Dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_")}


def biome_names(path: Optional[Path] = None) -> Tuple[str, ...]:
    return tuple(sorted(_table(str(path or BIOMES_PATH))))


def load_biome_kit(biome: str, path: Optional[Path] = None) -> BiomeKit:
    """The kit for ``biome`` (from ``BIOMES_PATH`` unless ``path`` is given).
    Raises ``KeyError`` naming the known biomes."""
    table = _table(str(path or BIOMES_PATH))
    if biome not in table:
        raise KeyError(f"no biome kit {biome!r}; known: {', '.join(sorted(table))}")
    d = table[biome]
    return BiomeKit(
        name=biome,
        description=d.get("description", ""),
        water=bool(d.get("water", False)),
        sky_tint=tuple(d["sky_tint"]),
        fog_tint=tuple(d["fog_tint"]),
        fog_range=tuple(float(x) for x in d["fog_range"]),
        ambient_light=tuple(float(x) for x in d["ambient_light"]),
        vegetation_kit=d["vegetation_kit"],
        ground={k: _material(v) for k, v in d["ground"].items()},
        regions={k: _material(v) for k, v in d["regions"].items()},
        rules={k: float(v) for k, v in d.get("rules", {}).items()},
    )


# Step 248 (S-248-Req-1): how far, in quads, a ground boundary may wander off
# its exact contour, and the noise's feature size in quads.
EDGE_WANDER = 1.5
EDGE_SCALE = 2.5
# Raw value noise spreads thinly (std ~0.3); the gain stretches it toward
# the full [-1, 1] so a boundary actually uses its wander.
EDGE_GAIN = 2.0


def _edge_noise(shape: Tuple[int, int], seed: int, salt: int) -> np.ndarray:
    """Smooth value noise in [-1, 1] per quad, features ``EDGE_SCALE`` quads
    across with a finer octave on top; vectorised over the whole grid. A quad's
    value is a function of the seed and its own (i, j) only (step 258)."""
    i, j = np.meshgrid(np.arange(shape[0], dtype=np.float64),
                       np.arange(shape[1], dtype=np.float64), indexing="ij")
    s = (seed + salt * 7919) & 0x7FFFFFFF
    n = (_value_noise_3d(i / EDGE_SCALE, j / EDGE_SCALE, np.zeros_like(i), s) * (2 / 3)
         + _value_noise_3d(i * 2 / EDGE_SCALE, j * 2 / EDGE_SCALE, np.full_like(i, 0.5), s + 1)
         * (1 / 3))
    return np.clip(n.astype(np.float64) * EDGE_GAIN, -1.0, 1.0)


def _warp_source(shape: Tuple[int, int], seed: int) -> Tuple[np.ndarray, np.ndarray]:
    """Per quad, the quad it reads its soft layer from (step 258): itself moved
    by up to ``EDGE_WANDER`` quads along each axis by two smooth noise fields,
    rounded to a quad and clamped to the grid. Moving where a quad LOOKS moves
    every boundary by the same smooth stroke without changing how much of each
    layer there is (on average), and depends on nothing but the seed and the
    quad's place, so an edit re-draws only the quads within the wander of it."""
    i, j = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing="ij")
    si = np.rint(i + EDGE_WANDER * _edge_noise(shape, seed, 4)).astype(np.int64)
    sj = np.rint(j + EDGE_WANDER * _edge_noise(shape, seed, 5)).astype(np.int64)
    return np.clip(si, 0, shape[0] - 1), np.clip(sj, 0, shape[1] - 1)


def _quad_fields(h: np.ndarray, resolution: float) -> Tuple[np.ndarray, np.ndarray]:
    """Per quad, its slope (the steeper of its two triangles, a-b-c and a-c-d,
    the TER's split, from the quad's own corners: a vertex gradient would bleed
    a neighbouring rim wall onto the plains cell beside it) and mean height."""
    ha, hb, hc, hd = h[:-1, :-1], h[1:, :-1], h[1:, 1:], h[:-1, 1:]
    slope = np.maximum(np.hypot(hb - ha, hc - hb), np.hypot(hc - hd, hd - ha)) / resolution
    return slope, (ha + hb + hc + hd) / 4.0


def ground_materials(kit: BiomeKit, node_type: np.ndarray, heights: np.ndarray,
                     resolution: float, seed: int = 0,
                     reference: Optional[np.ndarray] = None) -> np.ndarray:
    """Per fine QUAD (shape ``(nx-1, ny-1)``), the material name its two
    triangles use.

    Region kinds other than ``plains`` take the kit's region material. Plains
    quads are layered: rock above ``rock_slope``, dirt above ``dirt_slope``,
    mud within ``wet_distance`` cells of water, dry grass above the zone's dry
    line, grass everywhere else. The dry line is the ``dry_height_quantile`` of
    the ``reference`` heights' plains (the landscape as synthesized; the given
    ``heights`` when omitted), so an edit moves ground through the line rather
    than moving the line.

    The dirt, mud and dry lines wander up to ``EDGE_WANDER`` quads off their
    exact contours (step 248): each soft quad takes its layer from a quad
    nearby (``_warp_source``), by smooth noise seeded from the zone's ``seed``
    and each quad's place (step 258). Rock is exact. Every quad's material
    depends only on the heights within ``EDGE_WANDER`` quads of it, so a local
    terrain edit re-draws only the ground beside it.
    """
    h = np.asarray(heights, dtype=np.float64)
    node = node_type[:-1, :-1]
    slope, quad_h = _quad_fields(h, resolution)

    out = np.empty(node.shape, dtype=object)
    fallback = kit.ground["grass"].material
    for kind in np.unique(node):
        mat = kit.regions.get(kind)
        out[node == kind] = mat.material if mat else fallback

    plains = node == "plains"
    if not plains.any():
        return out
    r = kit.rules
    # Rock is exact: a steep face is rock wherever it is steep.
    rock = slope > r.get("rock_slope", np.inf)
    soft = plains & ~rock

    ref_h = quad_h if reference is None else _quad_fields(
        np.asarray(reference, dtype=np.float64), resolution)[1]
    dry_cut = np.quantile(ref_h[plains], r.get("dry_height_quantile", 1.0))
    wet_src = np.isin(node, ("water", "river"))
    wet_n = int(r.get("wet_distance", 0))
    exact = np.full(node.shape, "grass", dtype=object)
    exact[quad_h > dry_cut] = "dry"
    if wet_n > 0 and wet_src.any():
        # Mud: distance to water in quads (city-block, as the old 4-connected
        # dilation).
        wet_d = distance_transform_cdt(~wet_src, metric="taxicab")
        exact[wet_d <= wet_n] = "mud"
    exact[slope > r.get("dirt_slope", np.inf)] = "dirt"

    # Step 248's wander as a warp (step 258): a soft quad shows the exact layer
    # of its source quad when that quad is soft ground too, else its own.
    si, sj = _warp_source(node.shape, seed)
    layer = np.where(soft[si, sj], exact[si, sj], exact)
    layer[rock] = "rock"
    for name, mat in kit.ground.items():
        out[plains & (layer == name)] = mat.material
    return out
