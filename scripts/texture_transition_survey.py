r"""Measure how stock zones change texture between areas (texture transitions step 247, task 1).

Where one surface meets another (a path beside grass, a city floor beside its street,
ground beside rock) a zone either lets the two textures meet at a hard seam or softens
the line. This reads the install (read only) and counts the ways, per zone.

**Zones.** ``.s3d`` (Classic-PoP): the zone mesh in ``<zone>.wld``, each face's texture
the first bitmap of its material (0x36 -> 0x31 -> 0x30 -> 0x05 -> 0x04 -> 0x03), its
vertex colours from the 0x36 colour list, the placed objects from ``objects.wld``.
``.eqg`` with a ``.ter`` (GoD on): the ``.ter`` mesh, each face's texture its material
(and the material's shader). ``EQTZ`` zones (no ``.ter``): the ``.dat`` terrain's per-tile
texture layers. Era: ``prop_catalogue.ZONE_ERA`` for ``.s3d`` (``later`` when not
listed); ``.eqg`` zones are grouped by format (``ter`` version 1-2, version 3, ``eqtz``).
Type: ``city`` by ``decor_survey.CITY_ZONES``; else ``dungeon`` when a ceiling covers at
least half the floor (:func:`covered_share`), ``outdoor`` otherwise.

**Mesh measures** (``.s3d`` and ``.ter``; visible, collidable faces only, points welded
to 0.01 u). A face is **floor** when it is walkable (within the walk gate's 40 deg of
level), **steep** between that and ``WALL_DEG``, **wall** past it. A **seam** is a shared
edge whose two faces have different textures. Per zone:

- ``seam``: floor|floor, floor|wall, wall|wall seam length; ``seam_density`` the floor
  seam length per 1000 u^2 of floor.
- **transition textures** (:func:`transition_textures`): a floor texture laid as a band
  between two others. Geometric: at least ``EDGE_SHARE`` of its floor faces border
  another floor texture, it borders at least two, it covers under ``EDGE_MAX_AREA``
  of the floor, and it is narrow: twice its area over its seam length (a band's width) is
  at most ``BAND_CELLS`` of the zone's median floor edge (its grid step). Named
  (:func:`name_kind`): ``blend`` (a ``trans``/``blend``/``mix``/``edge`` name, one ground
  word ``2`` another, or two ground words: ``hhdrockgrass``), ``piece`` (a path
  family's shaped tile: ``spathtol``, ``cpath45``, ``spathend``), ``set`` (a numbered
  family of four or more floor textures: ``drymud1..9``). On ``.ter`` a material whose
  shader blends two diffuse textures (``MPLBlend``) is a transition by technique.
  ``soft_share``: the share of floor seam length with a transition texture on one side;
  ``named_share`` the same for named (or blend-technique) transitions only. A geometric
  band can be a feature (a path) rather than a transition, so the two are kept apart.
- ``crease_share``: floor seam length where the two faces fold more than ``CREASE_DEG``
  (the change sits on a slope break); ``axis_share``: seam edges within ``AXIS_DEG`` of
  a world axis (a grid-laid line).
- **seam chains** (:func:`seam_chains`): the floor seam edges joined end to end. A chain
  is a ``loop`` (closed: an island patch), ``threshold`` (both ends on a wall, its ends
  at most ``THRESHOLD_SPAN`` apart: across a doorway or passage), ``walled`` (both ends
  on walls, wider), or ``open`` (an end in the open); by length.
- ``slope_keyed``: the rate (by length) of texture changes on edges between a floor and a
  steep face, over the rate between two floor faces: above 1, texture follows slope.
- ``wraps``: the share of floor|wall edges where the floor's texture carries on up the
  wall (no seam at the wall's foot: a cave's one rock texture).
- wall seams: ``wall_level_share`` (wall|wall seam length running level: a trim band or
  course line) and ``wall_corner_share`` (of the upright wall seams, those on a corner
  folding more than ``CORNER_DEG``, so the change hides in the corner or jamb).
- ``uv_shared``: floor seam edges whose two faces share the same two (unwelded)
  vertices, so both textures are laid in one UV frame across the line.
- vertex colour (``.s3d``, and ``.ter`` version 3): ``seam_lum``, the mean brightness at
  floor seam vertices over the floor's mean (under 1: seams are shaded darker), only where
  the floor carries vertex lighting at all (mean at least ``MIN_LUM``: ``vertex_lit``);
  ``seam_contrast``, the brightness step across a floor seam over the step across a
  same-texture floor edge.
- objects (``.s3d``): ``object_lift``, the share of floor seam length with a placed
  object within ``NEAR`` u over the share of floor area with one (above 1: objects
  gather on texture lines: rubble, trim, plants at the edge).

**EQG techniques** (:func:`ter_techniques`): each ``.ter`` material by its shader and
properties: ``blend`` (two diffuse textures, per-vertex weight in the second UV's u with
the tiling in the first, as ``core/ter.py`` names them since step 268: :func:`blend_weights`
checks that), ``palette`` (``DTP``: a
colour map and an index map choosing among up to ten detail textures), ``terrain``
(``MaxTerrain``: detail textures under one coverage map), ``coverage`` (one texture with a
zone-scale overlay map breaking its repeat), ``plain``. ``blend_band``: the mean edge length
of blend faces whose weight changes across them (how wide the fade is).

**EQTZ layers** (:func:`eqtz_layers`): tiles, layers per tile, mask size, and the share of
mask pixels between 0 and 255 (a soft painted edge).

What it misses: a ``.eqg`` zone's placed models (its buildings and many of its floors) are
not in its mesh; a texture's painted content is not looked at (a transition tile is found
by where it lies, and its name); doorway trim in a separate object is only seen as an
object near the seam.

Usage::

    python scripts/texture_transition_survey.py --eq-path F:\everquest_rof2
    python scripts/texture_transition_survey.py --eq-path F:\everquest_rof2 --zones gfaydark,beastdomain --detail
    python scripts/texture_transition_survey.py --eq-path F:\everquest_rof2 --json %TEMP%\transitions.json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import struct
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.ter import FLAG_PASSABLE, TerFile  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402
from core.zon import ZonText  # noqa: E402

FLOOR_DEG = 40.0          # the walk gate's slope cap: a floor face is within this of level
WALL_DEG = 75.0           # a face steeper than this is a wall
CREASE_DEG = 10.0         # a floor seam folding more than this sits on a slope break
AXIS_DEG = 10.0           # a seam edge this near a world axis is grid-laid
CORNER_DEG = 20.0         # an upright wall seam folding more than this is on a corner
LEVEL_RISE = 0.3          # a wall seam edge rising under this share of its length runs level
UPRIGHT_RISE = 0.7        # and over this share, upright
EDGE_SHARE = 0.5          # transition: this share of its floor faces border another texture
EDGE_MAX_AREA = 0.25      # transition: under this share of the zone's floor
BAND_CELLS = 3.0          # transition: its width (2 area / seam) at most this many grid steps
THRESHOLD_SPAN = 40.0     # a threshold chain's ends lie this close (u): a doorway's width
NEAR = 12.0               # an object this near a seam is at it (u)
CEILING_MIN, CEILING_MAX = 4.0, 250.0   # a ceiling this far over a floor covers it (u)
COVER_CELL = 16.0         # the covered-share raster (u)
DUNGEON_COVER = 0.5       # a zone whose floor is this covered is a dungeon
SET_MIN = 4               # a numbered family of this many floor textures is a tile set
MIN_LUM = 0.05            # a floor this dark on average carries no vertex lighting (0..1)

_COS_FLOOR = math.cos(math.radians(FLOOR_DEG))
_COS_WALL = math.cos(math.radians(WALL_DEG))

#: Ground words: a name holding two of them (``hhdrockgrass``, ``xgrasdir``) paints both.
#: Spellings of one word share a concept.
GROUND_WORDS = {
    "grass": "grass", "gras": "grass", "dirt": "dirt", "drt": "dirt", "dir": "dirt",
    "sand": "sand", "rock": "rock", "stone": "rock", "mud": "mud", "path": "path",
    "pat": "path", "snow": "snow", "ice": "ice", "moss": "moss", "gravel": "gravel",
    "cobble": "cobble", "coble": "cobble", "brick": "brick", "marble": "marble",
    "road": "road", "lava": "lava", "ash": "ash", "earth": "earth", "clay": "clay",
    "bone": "bone", "rubble": "rubble",
}
_WORD_RE = re.compile("|".join(sorted(GROUND_WORDS, key=len, reverse=True)))
BLEND_NAME = re.compile(r"trans|tran$|blend|blnd|mix|edge|border")
#: ``a2b``: one ground word to another (``beastgrass2dirt``), not ``pq2hhpath``.
A2B = re.compile(r"([a-z]+)2([a-z]+)")
#: A path family's shaped tiles, after ``path``: turn left/right, 45, end, T, Y, left/right hand.
PIECE_SUFFIX = re.compile(r"-?(to[lr]|45\d?|end|t|y\d?|[lr]h)")


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------

def stem(name: str) -> str:
    """A texture or material name, lowercased, without extension or ``_MDF``."""
    s = name.lower().rsplit("/", 1)[-1]
    s = re.sub(r"\.(bmp|dds|tga|png)$", "", s)
    return re.sub(r"_mdf$", "", s)


def ground_concepts(s: str) -> set:
    return {GROUND_WORDS[m.group(0)] for m in _WORD_RE.finditer(s)}


def name_kind(s: str, family: List[str]) -> Optional[str]:
    """``blend``, ``piece`` or ``set`` when the name says it paints a transition, else
    None. ``family`` is the zone's other floor texture stems."""
    a2b = A2B.search(s)
    if (BLEND_NAME.search(s) or len(ground_concepts(s)) >= 2
            or (a2b and ground_concepts(a2b.group(1)) and ground_concepts(a2b.group(2)))):
        return "blend"
    i = s.find("path")
    if i >= 0 and PIECE_SUFFIX.fullmatch(s[i + 4:]):
        return "piece"
    root = re.sub(r"\d+$", "", s)
    if root != s and len(root) >= 2:
        n = sum(1 for o in family if re.sub(r"\d+$", "", o) == root and o != root)
        if n >= SET_MIN:
            return "set"
    return None


# ---------------------------------------------------------------------------
# Mesh
# ---------------------------------------------------------------------------

@dataclass
class Mesh:
    name: str
    verts: np.ndarray            # (N, 3) welded
    faces: np.ndarray            # (M, 3) welded
    orig: np.ndarray             # (M, 3) the unwelded vertex ids (one UV frame per id)
    tex: np.ndarray              # (M,) texture stem; '' = invisible
    floors_up: bool
    lum: Optional[np.ndarray] = None     # (N,) vertex brightness 0..1, welded mean
    blend: frozenset = frozenset()       # texture stems that blend by technique


def weld(verts: np.ndarray, faces: np.ndarray):
    """(welded verts, welded faces, inverse map)."""
    key = np.round(verts, 2)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    return uniq.astype(np.float64), inv[faces], inv


def _mean_by(inv: np.ndarray, values: np.ndarray, n: int) -> np.ndarray:
    s = np.bincount(inv, weights=values, minlength=n)
    c = np.bincount(inv, minlength=n)
    return s / np.maximum(c, 1)


def make_mesh(name, verts, faces, tex, floors_up, lum=None, blend=frozenset()) -> Mesh:
    """A :class:`Mesh` from unwelded arrays (faces index ``verts``)."""
    wv, wf, inv = weld(np.asarray(verts, float), np.asarray(faces, np.int64))
    wl = _mean_by(inv, np.asarray(lum, float), len(wv)) if lum is not None else None
    return Mesh(name, wv, wf, np.asarray(faces, np.int64), np.asarray(tex, object),
                floors_up, wl, frozenset(blend))


def face_normals(verts, faces):
    n = np.cross(verts[faces[:, 1]] - verts[faces[:, 0]], verts[faces[:, 2]] - verts[faces[:, 0]])
    area2 = np.linalg.norm(n, axis=1)
    return n / np.maximum(area2, 1e-12)[:, None], 0.5 * area2


def edge_pairs(faces: np.ndarray):
    """Every edge two faces share: (vertex pairs (E, 2), face pairs (E, 2)). An edge three
    or more faces share gives one pair per neighbouring two in sorted order."""
    m = len(faces)
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    e.sort(axis=1)
    f = np.tile(np.arange(m), 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[order], f[order]
    same = (e[1:] == e[:-1]).all(1) & (f[1:] != f[:-1])
    i = np.nonzero(same)[0]
    return e[i], np.stack([f[i], f[i + 1]], 1)


def covered_share(verts, faces, up, area, floor) -> float:
    """The share of floor area (by face centroid) with a ceiling face (facing down within
    the floor limit) ``CEILING_MIN``..``CEILING_MAX`` u over it in its ``COVER_CELL`` cell."""
    ceil = up < -_COS_FLOOR
    if not floor.any() or not ceil.any():
        return 0.0
    c = verts[faces].mean(1)
    cell = np.floor(c[:, :2] / COVER_CELL).astype(np.int64)
    cid = cell[:, 0] * 1_000_003 + cell[:, 1]
    _u, cid = np.unique(cid, return_inverse=True)
    key = cid.astype(np.float64) * 4e5 + (c[:, 2] + 1e5)
    ck = np.sort(key[ceil])
    fk = key[floor] + CEILING_MIN
    j = np.searchsorted(ck, fk)
    hit = np.zeros(len(fk), bool)
    ok = j < len(ck)
    hit[ok] = (ck[j[ok]] - fk[ok]) <= (CEILING_MAX - CEILING_MIN)
    hit &= np.floor(np.minimum(ck[np.minimum(j, len(ck) - 1)], 1e300) / 4e5) == np.floor(fk / 4e5)
    fa = area[floor]
    return float(fa[hit].sum() / max(fa.sum(), 1e-9))


def transition_textures(tex, floor, pairs, area, elen, cell) -> Dict[str, str]:
    """Floor textures laid as a band between others: stem -> how it was found
    (``geometric``, ``named:<kind>`` or ``geometric+named:<kind>``). ``elen`` is each
    pair's edge length, ``cell`` the zone's typical floor edge (its grid step)."""
    ff = floor[pairs[:, 0]] & floor[pairs[:, 1]]
    p = pairs[ff]
    diff = tex[p[:, 0]] != tex[p[:, 1]]
    touching = np.zeros(len(tex), bool)
    touching[p[diff].ravel()] = True
    neighbours = defaultdict(set)
    seam = Counter()
    for a, b, ln in zip(tex[p[diff, 0]], tex[p[diff, 1]], elen[ff][diff]):
        neighbours[a].add(b)
        neighbours[b].add(a)
        seam[a] += ln
        seam[b] += ln
    total = area[floor].sum()
    names = sorted({t for t in tex[floor] if t})
    out = {}
    for t in names:
        sel = floor & (tex == t)
        a_t = area[sel].sum()
        width = 2.0 * a_t / seam[t] if seam[t] else math.inf
        geo = (touching[sel].mean() >= EDGE_SHARE and len(neighbours[t]) >= 2
               and a_t < EDGE_MAX_AREA * total and width <= BAND_CELLS * cell)
        kind = name_kind(t, names)
        if kind and not neighbours[t]:
            kind = None
        if geo or kind:
            out[t] = "+".join(x for x in ("geometric" if geo else "",
                                           f"named:{kind}" if kind else "") if x)
    return out


def seam_chains(edges, lengths, verts, wall_vertex) -> dict:
    """Floor seam edges joined end to end; length by class (``loop``, ``threshold``,
    ``walled``, ``open``) and the count of thresholds."""
    out = {k: 0.0 for k in ("loop", "threshold", "walled", "open")}
    out["thresholds"] = 0
    if not len(edges):
        return out
    ids, inv = np.unique(edges.ravel(), return_inverse=True)
    e = inv.reshape(-1, 2)
    n = len(ids)
    g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
    ncomp, comp = connected_components(g, directed=False)
    deg = np.bincount(e.ravel(), minlength=n)
    clen = np.bincount(comp[e[:, 0]], weights=lengths, minlength=ncomp)
    ends = deg == 1
    for c in range(ncomp):
        vs = np.nonzero((comp == c) & ends)[0]
        if not len(vs):
            out["loop"] += clen[c]
            continue
        on_wall = wall_vertex[ids[vs]].all()
        if not on_wall:
            out["open"] += clen[c]
            continue
        p = verts[ids[vs], :2]
        span = float(np.max(np.linalg.norm(p[:, None] - p[None], axis=2)))
        if span <= THRESHOLD_SPAN:
            out["threshold"] += clen[c]
            out["thresholds"] += 1
        else:
            out["walled"] += clen[c]
    return out


def _share(num, den):
    return float(num / den) if den > 1e-9 else None


def measure_mesh(m: Mesh, objects: Optional[np.ndarray] = None, detail: bool = False) -> dict:
    """The mesh measures (module docstring) of one zone mesh."""
    vis = m.tex != ""
    faces, tex = m.faces[vis], m.tex[vis]
    orig = m.orig[vis]
    verts = m.verts
    nrm, area = face_normals(verts, faces)
    up = nrm[:, 2] * (1.0 if m.floors_up else -1.0)
    floor = up >= _COS_FLOOR
    wall = np.abs(nrm[:, 2]) <= _COS_WALL
    steep = (up > _COS_WALL) & ~floor
    vedges, pairs = edge_pairs(faces)
    a, b = pairs[:, 0], pairs[:, 1]
    elen = np.linalg.norm(verts[vedges[:, 0]] - verts[vedges[:, 1]], axis=1)
    diff = tex[a] != tex[b]
    ff = floor[a] & floor[b]
    fw = (floor[a] & wall[b]) | (wall[a] & floor[b])
    ww = wall[a] & wall[b]
    fseam = ff & diff
    floor_area = float(area[floor].sum())
    fe = faces[floor]
    fel = np.linalg.norm(verts[fe[:, 0]] - verts[fe[:, 1]], axis=1)
    cell = float(np.median(fel)) if len(fel) else 0.0
    trans = transition_textures(tex, floor, pairs, area, elen, cell)
    tset = set(trans) | set(m.blend)
    is_t = np.array([t in tset for t in tex], bool)
    soft = fseam & (is_t[a] | is_t[b])
    nset = {t for t, k in trans.items() if "named" in k} | set(m.blend)
    is_named = np.array([t in nset for t in tex], bool)
    cosd = np.einsum("ij,ij->i", nrm[a], nrm[b]).clip(-1, 1)
    fold = np.degrees(np.arccos(cosd))
    d = verts[vedges[:, 1]] - verts[vedges[:, 0]]
    bearing = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 90.0
    axis = (bearing <= AXIS_DEG) | (bearing >= 90.0 - AXIS_DEG)
    rise = np.abs(d[:, 2]) / np.maximum(elen, 1e-9)
    wseam = ww & diff
    upright = wseam & (rise >= UPRIGHT_RISE)
    wall_vertex = np.zeros(len(verts), bool)
    wall_vertex[faces[wall].ravel()] = True
    chains = seam_chains(vedges[fseam], elen[fseam], verts, wall_vertex)
    fs = steep[a] & floor[b] | floor[a] & steep[b]
    flat_rate = _share(elen[ff & diff].sum(), elen[ff].sum())
    slope_rate = _share(elen[fs & diff].sum(), elen[fs].sum())
    shared = (orig[a][:, :, None] == orig[b][:, None, :]).any(2).sum(1) >= 2
    seam_len = float(elen[fseam].sum())
    row = {
        "faces": int(len(faces)),
        "floor_area": round(floor_area, 1),
        "floor_textures": int(len(set(tex[floor]))),
        "covered": round(covered_share(verts, faces, up, area, floor), 3),
        "seam": {"floor_floor": round(seam_len, 1),
                 "floor_wall": round(float(elen[fw & diff].sum()), 1),
                 "wall_wall": round(float(elen[wseam].sum()), 1)},
        "seam_density": round(1000.0 * seam_len / floor_area, 2) if floor_area else None,
        "transitions": trans,
        "transition_area": _share(area[floor & is_t].sum(), floor_area),
        "soft_share": _share(elen[soft].sum(), seam_len),
        "named_share": _share(elen[fseam & (is_named[a] | is_named[b])].sum(), seam_len),
        "crease_share": _share(elen[fseam & (fold > CREASE_DEG)].sum(), seam_len),
        "axis_share": _share(elen[fseam & axis].sum(), seam_len),
        "chains": {k: (round(v, 1) if isinstance(v, float) else v) for k, v in chains.items()},
        "slope_keyed": (round(slope_rate / flat_rate, 2)
                        if slope_rate is not None and flat_rate else None),
        "flat_change_rate": flat_rate,
        "slope_change_rate": slope_rate,
        "wraps": _share(elen[fw & ~diff].sum(), elen[fw].sum()),
        "wall_level_share": _share(elen[wseam & (rise <= LEVEL_RISE)].sum(), elen[wseam].sum()),
        "wall_corner_share": _share(elen[upright & (fold > CORNER_DEG)].sum(),
                                    elen[upright].sum()),
        "uv_shared": _share(elen[fseam & shared].sum(), seam_len),
    }
    fl = np.unique(faces[floor].ravel())
    lit = m.lum is not None and fseam.any() and float(m.lum[fl].mean()) >= MIN_LUM
    row["vertex_lit"] = bool(lit)
    if lit:
        lum = m.lum
        sv = np.unique(vedges[fseam].ravel())
        row["seam_lum"] = _share(lum[sv].mean(), lum[fl].mean())
        flum = lum[faces].mean(1)
        same = ff & ~diff
        step_seam = np.abs(flum[a] - flum[b])[fseam].mean()
        step_same = np.abs(flum[a] - flum[b])[same].mean() if same.any() else 0.0
        row["seam_contrast"] = _share(step_seam, step_same)
    if objects is not None and len(objects) and fseam.any() and floor.any():
        tree = cKDTree(objects)
        mid = 0.5 * (verts[vedges[fseam, 0]] + verts[vedges[fseam, 1]])
        near_seam = np.isfinite(tree.query(mid, distance_upper_bound=NEAR)[0])
        cen = verts[faces[floor]].mean(1)
        near_floor = np.isfinite(tree.query(cen, distance_upper_bound=NEAR)[0])
        ps = _share(elen[fseam][near_seam].sum(), seam_len)
        pf = _share(area[floor][near_floor].sum(), floor_area)
        row["object_lift"] = round(ps / pf, 2) if ps is not None and pf else None
    if detail:
        pc = Counter()
        for x, y, ln in zip(tex[a[fseam]], tex[b[fseam]], elen[fseam]):
            pc[tuple(sorted((x, y)))] += ln
        row["top_pairs"] = [(f"{x}|{y}", round(v, 1)) for (x, y), v in pc.most_common(15)]
        fa = Counter()
        for t, ar in zip(tex[floor], area[floor]):
            fa[t] += ar
        row["top_floor"] = [(t, round(v / floor_area, 3)) for t, v in fa.most_common(12)]
    for k, v in list(row.items()):
        if isinstance(v, float):
            row[k] = round(v, 3)
    return row


# ---------------------------------------------------------------------------
# .s3d
# ---------------------------------------------------------------------------

def _wld_classes():
    from prop_catalogue import _Wld   # noqa: WPS433 - the WLD fragment walker
    return _Wld


def load_s3d(eq_path: Path, zone: str) -> Mesh:
    """The zone mesh of ``<zone>.s3d``: faces by bitmap stem ('' when the material has no
    bitmap or the face is passable), vertex brightness from the colour list."""
    data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    if data is None:
        raise FileNotFoundError(f"{zone}.s3d has no {zone}.wld")
    w = _wld_classes()(data)
    vs, fs, ts, ls = [], [], [], []
    base = 0
    for i in range(1, len(w.frags)):
        fid, b, size = w.frags[i]
        if fid != 0x36:
            continue
        mesh = _parse_mesh(data, b, b + size, w.old)
        if mesh is None or not mesh.polygons or not mesh.polygon_textures:
            continue
        try:
            bitmaps = w.material_bitmaps(b)
        except ValueError:
            continue
        v = np.asarray(mesh.vertices, float)
        p = np.asarray(mesh.polygons, np.int64)
        tx = np.asarray(mesh.polygon_textures, np.int64)
        ok = (p[:, :3] < len(v)).all(1)
        names = [stem(bm[0]) if bm else "" for bm in bitmaps]
        t = np.array([names[k] if 0 <= k < len(names) else "" for k in tx], object)
        t[(p[:, 3] & 0x10) != 0] = ""                       # passable
        pos = b + 76
        vc, tc, nc, cc = struct.unpack_from("<4H", data, pos)
        if cc == vc:
            cpos = pos + 20 + vc * 6 + tc * (4 if w.old else 8) + nc * 3
            col = np.frombuffer(data, np.uint8, 4 * cc, cpos).reshape(-1, 4)
            lum = col[:, :3].mean(1) / 255.0
        else:
            lum = np.full(len(v), np.nan)
        vs.append(v)
        fs.append(p[ok, :3] + base)
        ts.append(t[ok])
        ls.append(lum)
        base += len(v)
    if not fs:
        raise ValueError("no mesh")
    lum = np.concatenate(ls)
    has_lum = np.isfinite(lum).all()
    return make_mesh(zone, np.concatenate(vs), np.concatenate(fs), np.concatenate(ts),
                     floors_up=False, lum=lum if has_lum else None)


def s3d_objects(eq_path: Path, zone: str) -> np.ndarray:
    from decor_survey import placements
    return np.array([(o.x, o.y, o.z) for o in placements(eq_path, zone)], float).reshape(-1, 3)


# ---------------------------------------------------------------------------
# .eqg
# ---------------------------------------------------------------------------

def technique(mat) -> str:
    """A ``.ter`` material's transition technique (module docstring)."""
    props = {p.name for p in mat.properties}
    sh = mat.shader
    if "Blend" in sh:
        return "blend"
    if "DTP" in sh:
        return "palette"
    if "Terrain" in sh:
        return "terrain"
    if "e_TextureCoverage0" in props or "e_TextureCoverage" in props:
        return "coverage"
    return "plain"


def blend_weights(t: TerFile, index: int) -> dict:
    """For one blend material: the share of its vertices whose weight
    (the second UV's u) is 0 or 1, whether sv = 1 - su, and the mean edge length of its faces whose weight
    changes across them (the fade's width)."""
    rec = t.vertices.records
    mat = t.column("material")
    tri = np.stack([t.column("v1"), t.column("v2"), t.column("v3")], 1)[mat == index]
    if not len(tri):
        return {}
    vi = np.unique(tri)
    u, v = rec["su"][vi].astype(float), rec["sv"][vi].astype(float)
    binary = float(np.mean((np.abs(u) < 0.01) | (np.abs(u - 1) < 0.01)))
    fu = rec["su"][tri].astype(float)
    mixed = tri[(fu.max(1) - fu.min(1)) > 0.05]
    p = np.stack([rec["x"], rec["y"], rec["z"]], 1).astype(float)
    if len(mixed):
        e = np.concatenate([mixed[:, [0, 1]], mixed[:, [1, 2]], mixed[:, [2, 0]]])
        band = float(np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1).mean())
    else:
        band = None
    return {"binary": round(binary, 3), "v_is_1_minus_u": bool(np.allclose(u + v, 1, atol=0.02)),
            "mixed_faces": round(float(len(mixed) / len(tri)), 3),
            "band": round(band, 1) if band is not None else None}


def ter_techniques(t: TerFile) -> dict:
    """Material count per technique, the blends' weight check, and the shaders."""
    count = Counter()
    blends = {}
    used = set(np.unique(t.column("material")).tolist())
    for m in t.materials:
        if m.index not in used:
            continue
        k = technique(m)
        count[k] += 1
        if k == "blend":
            diffuse = [p.value_s for p in m.properties if p.name.startswith("e_TextureDiffuse")]
            blends[m.name] = {"textures": diffuse, **blend_weights(t, m.index)}
    return {"count": dict(count), "blends": blends}


def _archive(eq_path: Path, zone: str):
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    names = {f.name.lower(): f.name for f in arc.files}
    return arc, names


def load_ter(eq_path: Path, zone: str):
    """(Mesh, TerFile) of a ``.eqg`` zone's ``.ter``, or None when it has none."""
    arc, names = _archive(eq_path, zone)
    ter = sorted(n for n in names if n.endswith(".ter"))
    if not ter:
        return None
    t = TerFile.from_bytes(arc.get(names[ter[0]]))
    rec = t.vertices.records
    v = np.stack([rec["x"], rec["y"], rec["z"]], 1).astype(float)
    f = np.stack([t.column("v1"), t.column("v2"), t.column("v3")], 1)
    ok = (f < len(v)).all(1)
    mname = {m.index: stem(m.name) for m in t.materials}
    mat = t.column("material")
    tex = np.array([mname.get(k, "") for k in mat], object)
    tex[(t.column("flags") & FLAG_PASSABLE) != 0] = ""
    lum = None
    if t.version >= 3:
        c = t.column("color").astype(np.uint32)
        lum = (((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255)) / (3 * 255.0)
    blend = {stem(m.name) for m in t.materials if technique(m) == "blend"}
    # Floors are the side with the larger level area (stair_survey.load_eqg).
    nrm, area = face_normals(v, f[ok])
    up = area[nrm[:, 2] > _COS_FLOOR].sum() >= area[nrm[:, 2] < -_COS_FLOOR].sum()
    mesh = make_mesh(zone, v, f[ok], tex[ok], floors_up=bool(up), lum=lum, blend=blend)
    return mesh, t


def eqtz_layers(eq_path: Path, zone: str) -> Optional[dict]:
    """An ``EQTZ`` zone's terrain texture layers (``core.terrain_dat``'s layout, with the
    layers kept): tiles, layers per tile, mask sizes, soft pixel share, materials."""
    arc, names = _archive(eq_path, zone)
    zon = next((arc.get(names[n]) for n in names if n.endswith(".zon")), None)
    if zon is None or zon[:4] != b"EQTZ":
        return None
    h = ZonText.from_bytes(zon)
    data = arc.get(names.get(h.dat_name.lower(), ""))
    if data is None:
        return None
    q = h.quads_per_tile
    nv, nq = (q + 1) ** 2, q * q
    pos = 12

    def string():
        nonlocal pos
        e = data.index(b"\0", pos)
        s = data[pos:e].decode("latin1")
        pos = e + 1
        return s

    base = string()
    (count,) = struct.unpack_from("<I", data, pos)
    pos += 4
    per_tile, dims, mats = Counter(), Counter(), Counter()
    soft, cover = [], []
    for _ in range(count):
        pos += 12 + 4 * nv + 8 * nv + nq
        _water, n = struct.unpack_from("<fi", data, pos)
        pos += 8
        if n > 0:
            (b,) = struct.unpack_from("<b", data, pos)
            pos += 1 + (16 if b > 0 else 0) + 4
        (layers,) = struct.unpack_from("<I", data, pos)
        pos += 4
        per_tile[layers] += 1
        if layers > 0:
            mats["base:" + string()] += 1
            for _ in range(1, layers):
                mats[string()] += 1
                (dim,) = struct.unpack_from("<I", data, pos)
                pos += 4
                mask = np.frombuffer(data, np.uint8, dim * dim, pos)
                pos += dim * dim
                dims[dim] += 1
                soft.append(float(np.mean((mask > 0) & (mask < 255))))
                cover.append(float(mask.mean() / 255.0))
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        for _ in range(n):
            string()
            string()
            pos += 8 + 36 + 1
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        for _ in range(n):
            string()
            pos += 4
            string()
            pos += 8 + 48
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        for _ in range(n):
            string()
            string()
            pos += 1 + 8 + 40
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        for _ in range(n):
            string()
            pos += 8 + 40
    if pos != len(data):
        raise ValueError(f".dat read {pos} of {len(data)} bytes")
    tile_u = h.units_per_vert * q
    dim = dims.most_common(1)[0][0] if dims else None
    return {"base_texture": base, "tiles": count, "layers_per_tile": dict(sorted(per_tile.items())),
            "layered_tiles": round(sum(v for k, v in per_tile.items() if k >= 2) / max(count, 1), 3),
            "mask_dim": dim, "mask_u_per_px": round(tile_u / dim, 2) if dim else None,
            "soft_px": round(float(np.median(soft)), 3) if soft else None,
            "mask_cover": round(float(np.median(cover)), 3) if cover else None,
            "materials": dict(mats.most_common(12))}


# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------

NOT_ZONE = re.compile(r"_(obj|obj2|chr|chr2|amb|lit|assets|environmentemitters|lod|sky|\d+_obj)$|"
                      r"^(gequip|global|sky|lgequip|wolf|lavastorm_)", re.I)


def zone_list(eq_path: Path, only=None) -> list:
    out = []
    for p in sorted(eq_path.glob("*.s3d")):
        if not NOT_ZONE.search(p.stem):
            out.append((p.stem.lower(), "s3d"))
    for p in sorted(eq_path.glob("*.eqg")):
        if not NOT_ZONE.search(p.stem):
            out.append((p.stem.lower(), "eqg"))
    if only:
        out = [z for z in out if z[0] in only]
    return out


def era_of(zone: str, fmt: str, ter_version: Optional[int] = None) -> str:
    if fmt == "s3d":
        from prop_catalogue import ZONE_ERA
        return ZONE_ERA.get(zone, "later")
    if fmt == "eqtz":
        return "eqtz"
    return "ter_v3" if (ter_version or 0) >= 3 else "ter_v1_2"


def zone_type(zone: str, covered: Optional[float]) -> str:
    from decor_survey import CITY_ZONES
    if zone in CITY_ZONES:
        return "city"
    return "dungeon" if (covered or 0) >= DUNGEON_COVER else "outdoor"


def survey_zone(args) -> Optional[dict]:
    """One zone's row, None when the archive is not a zone, or {'zone', 'error'}."""
    eq_path, zone, fmt, detail = args
    try:
        if fmt == "s3d":
            try:
                mesh = load_s3d(eq_path, zone)
            except FileNotFoundError:
                return None
            objs = s3d_objects(eq_path, zone)
            row = measure_mesh(mesh, objs, detail)
            row.update(zone=zone, fmt="s3d", era=era_of(zone, "s3d"))
        else:
            got = load_ter(eq_path, zone)
            if got is None:
                lay = eqtz_layers(eq_path, zone)
                if lay is None:
                    return None
                return {"zone": zone, "fmt": "eqtz", "era": "eqtz", "type": "outdoor",
                        "eqtz": lay}
            mesh, t = got
            row = measure_mesh(mesh, None, detail)
            row.update(zone=zone, fmt="ter", era=era_of(zone, "ter", t.version),
                       ter_version=t.version, techniques=ter_techniques(t))
        row["type"] = zone_type(zone, row.get("covered"))
        return row
    except Exception as e:  # noqa: BLE001 - one bad archive doesn't stop the survey
        return {"zone": zone, "fmt": fmt, "error": f"{type(e).__name__}: {e}"}


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

ERA_ORDER = ("classic", "kunark", "velious", "luclin", "pop", "later", "ter_v1_2", "ter_v3",
             "eqtz")
MESH_KEYS = ("seam_density", "transition_area", "soft_share", "named_share", "crease_share",
             "axis_share",
             "slope_keyed", "wraps", "wall_level_share", "wall_corner_share", "uv_shared",
             "seam_lum", "seam_contrast", "object_lift")


def _med(vals):
    v = [x for x in vals if x is not None and np.isfinite(x)]
    return round(float(np.median(v)), 2) if v else None


def _chain_shares(r):
    c = r["chains"]
    tot = sum(c[k] for k in ("loop", "threshold", "walled", "open"))
    return {k: (c[k] / tot if tot else None) for k in ("loop", "threshold", "walled", "open")}


def summary(rows: list) -> dict:
    """Medians per (era, type) group, and counts of zones with each technique."""
    groups = defaultdict(list)
    for r in rows:
        if "error" in r:
            continue
        groups[(r["era"], r["type"])].append(r)
        groups[(r["era"], "all")].append(r)
        groups[("all_" + ("s3d" if r["fmt"] == "s3d" else "eqg"), r["type"])].append(r)
    out = {}
    for (era, typ), rs in sorted(groups.items(), key=lambda kv: (
            ERA_ORDER.index(kv[0][0]) if kv[0][0] in ERA_ORDER else 99, kv[0])):
        mesh = [r for r in rs if "seam" in r]
        g = {"zones": len(rs)}
        if mesh:
            for k in MESH_KEYS:
                g[k] = _med(r.get(k) for r in mesh)
            g["with_transitions"] = sum(1 for r in mesh if r["transitions"])
            g["named_kinds"] = dict(Counter(
                kind.split(":")[1] for r in mesh for kind in r["transitions"].values()
                if "named" in kind))
            g["geometric_named_overlap"] = _med(
                (sum(1 for k in r["transitions"].values() if "geometric+named" in k)
                 / max(1, sum(1 for k in r["transitions"].values() if "geometric" in k)))
                for r in mesh if any("geometric" in k for k in r["transitions"].values()))
            cs = [_chain_shares(r) for r in mesh]
            g["chains"] = {k: _med(c[k] for c in cs) for k in ("loop", "threshold", "walled", "open")}
            g["thresholds"] = _med(r["chains"]["thresholds"] for r in mesh)
        tech = [r["techniques"] for r in rs if "techniques" in r]
        if tech:
            g["technique_zones"] = {k: sum(1 for t in tech if t["count"].get(k)) for k in
                                    ("blend", "palette", "terrain", "coverage", "plain")}
            bands = [b["band"] for t in tech for b in t["blends"].values() if b.get("band")]
            g["blend_band"] = _med(bands)
            g["blend_binary"] = _med(b["binary"] for t in tech for b in t["blends"].values()
                                     if "binary" in b)
        lay = [r["eqtz"] for r in rs if "eqtz" in r]
        if lay:
            g["eqtz_layered"] = sum(1 for x in lay if x["layered_tiles"] > 0)
            g["layered_tiles"] = _med(x["layered_tiles"] for x in lay)
            g["soft_px"] = _med(x["soft_px"] for x in lay)
            g["mask_u_per_px"] = _med(x["mask_u_per_px"] for x in lay)
        out[f"{era}/{typ}"] = g
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eq-path", type=Path, default=None)
    ap.add_argument("--zones", default="", help="comma list (default: every zone)")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--detail", action="store_true", help="per zone: top seam pairs, floor textures")
    ap.add_argument("--json", type=Path, default=None, help="write every row and the summary")
    a = ap.parse_args(argv)
    eq = a.eq_path or os.environ.get("EQ_PATH")
    if eq is None or not Path(eq).is_dir():
        ap.error("set --eq-path or EQ_PATH")
    eq = Path(eq)
    only = {z.strip().lower() for z in a.zones.split(",") if z.strip()} or None
    jobs = [(eq, z, f, a.detail) for z, f in zone_list(eq, only)]
    with ProcessPoolExecutor(a.jobs) as ex:
        rows = [r for r in ex.map(survey_zone, jobs, chunksize=2) if r is not None]
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    s = summary(rows)
    fmt = Counter(r["fmt"] for r in rows)
    print(f"zones: {len(rows)} ({dict(fmt)}), unreadable: {len(errors)}")
    for e in errors[:10]:
        print(f"  ! {e['zone']}.{e['fmt']}: {e['error']}")
    for k, g in s.items():
        print(f"{k:22s} {json.dumps(g)}")
    if a.detail or only:
        for r in rows:
            print(f"\n== {r['zone']} ({r['fmt']}, {r['era']}, {r['type']})")
            print(json.dumps({k: v for k, v in r.items() if k not in ("zone", "fmt", "era", "type")},
                             indent=1))
    if a.json:
        a.json.write_text(json.dumps({"summary": s, "rows": rows, "errors": errors}, indent=1))
        print(f"wrote {a.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
