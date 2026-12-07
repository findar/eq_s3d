r"""Measure the floor features of stock Classic to PoP dungeons (step 320, task 1, S-320-Req-1).

The user, 2026-12-06, on seed 2031's room 3 (a forge's sunk lava pool, step 246): "the room
3 lava feature looks interesting, consider more features like that." This reads, READ ONLY
from the install, how often stock dungeons break a floor with a feature of that kind, how big
and how deep:

- **liquid pieces**: lava, water and slime. A piece is a connected patch (``CELL`` grid) of
  up-facing faces with a point just under them inside a liquid region (0x29 region types
  tagged ``LA``/``LAVA``, ``WT``/``WATE``, ``SL``, in the fragment's name or its user data,
  as ``lava_survey`` reads lava). Per piece: area, width (twice the widest inscribed radius),
  length (area / width), the bank (the solid floor within ``RING`` u of its edge, median
  height over the surface). A piece over ``LAKE`` u^2 is a lake or a flood, not a feature; a
  piece whose bank is under ``SUNK`` u is **flush** (a sheet at the floor), else **sunk**.
  Longer than ``LONG`` widths it is a **channel**, else a **pool**.
- **dry patches**: the solid walkable floor (up-facing, not passable, no liquid on it),
  rastered on the ``CELL`` grid with every level kept, then split into patches: neighbouring
  samples join when they are within ``STEP`` u in height, so a ramp stays one patch and a
  stair, a dais's edge or a pit's side splits it. For each patch, from each edge cell outward
  in the four directions, the first floor sample of another patch within ``REACH`` cells and
  ``WINDOW`` u in height is its neighbour there; none is a wall. A patch with at least
  ``ENCLOSED`` of its edge probes on floor is **enclosed** when ``RIM`` of those neighbours
  stand ``DROP`` u or more over it (a **depression**) or under it (a **raised** patch). A
  depression with liquid over half its cells is a liquid piece's bed and is not counted again.
  - depression: a **fissure** (no wider than ``FISSURE`` u and ``LONG`` widths long), a
    **channel** (``LONG`` widths long), a **pit** (``PIT`` u deep or more: a one-way drop
    for a player), else a **sunken floor**.
  - raised: a **dais** (rising ``DROP`` to ``DAIS_MAX`` u), else a **ledge** (higher:
    a balcony, a wall top or a beam; counted apart and not a floor feature).
- Patches under ``MIN_AREA`` u^2 are slivers (a step, a sill) and skipped, as is anything but a
  fissure narrower than ``MIN_WIDTH``; a patch over ``MAX_AREA`` is a room's floor.

**Lava** gets a section of its own (the user, 2026-12-06, on step 246's pools: "lava vents
looks great, would love more novel lava related features"), over every Classic to PoP zone
with lava regions (``LAVA_ZONES``): the lava pieces by shape (pool, channel, fissure, river,
lake) and the spots under ``MIN_AREA``; lava-material faces by name (``_crust_and_falls``:
the bed, lavafalls, a walkable crust, hot walls); floor standing in or over lava
(``_over_lava``: islands, bridges, platforms); and placed objects of a lava kind (steam
vents, basalt columns, fire wells, braziers; ``_objects``). Lavastorm ships only as a later
``.eqg`` remake, read for its lava regions and objects (``lavastorm_eqg``).

Per zone the counts per 10 000 u^2 of solid floor (a generated room is about 6 000 u^2:
seed 2031's rooms are 48 x 79 to 136 x 117 u), and per kind the area, width and depth
(p10/p50/p90). Zones are grouped by the project theme they read as (``THEMES``).

Limits: a sunken floor entered by a ramp is one patch with its rim and is not seen; a pit
deeper than ``WINDOW`` is not seen from its rim. Placed objects (``_obj.s3d``) are not read:
only the zone mesh is.

Usage::

    python scripts/floor_feature_survey.py --eq-path F:\everquest_rof2
    python scripts/floor_feature_survey.py --zones soldungb cazicthule --lava-zones soldungb --md
"""

from __future__ import annotations

import argparse
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from lava_survey import _raster, _up, zone_faces  # noqa: E402
from site_survey import _frags, _name, _user_data, region_of  # noqa: E402

#: Classic to PoP indoor dungeons in the install, each with the project theme
#: (``generators.semantics.ARCHETYPES``) it reads as most.
THEMES = {
    # Classic
    "befallen": "tomb", "blackburrow": "warren", "guktop": "sunken_ruin", "gukbottom": "sunken_ruin",
    "najena": "wizard_lair", "paw": "warren", "permafrost": "ice_keep", "qcat": "corrupted_sanctum",
    "runnyeye": "mine_delve", "soldunga": "lava_forge", "soldungb": "lava_forge",
    "soltemple": "temple", "unrest": "tomb", "highkeep": "fortress", "cazicthule": "temple",
    "hole": "sunken_ruin",
    # Kunark
    "kaesora": "tomb", "chardok": "fortress", "karnor": "fortress", "sebilis": "sunken_ruin",
    "kurn": "tomb", "droga": "warren", "charasis": "temple", "veeshan": "cave",
    # Velious
    "sleeper": "temple", "velketor": "ice_keep", "crystal": "cave", "necropolis": "tomb",
    "kael": "fortress",
    # Luclin
    "akheva": "temple", "ssratemple": "temple", "paludal": "cave", "fungusgrove": "cave",
    "vexthal": "temple", "soldungc": "lava_forge", "acrylia": "fortress", "dalnir": "mine_delve",
    # PoP
    "codecay": "tomb", "solrotower": "lava_forge", "poinnovation": "fortress",
}

CELL = 2.0          # plan raster (u)
STEP = 1.5          # two neighbouring floor samples this close in height are one patch (u)
REACH = 4           # an edge probe looks this many cells out for the neighbouring floor
WINDOW = 60.0       # ... within this height of the patch (u)
ENCLOSED = 0.4      # this share of a patch's edge probes must find floor (the rest is wall)
RIM = 0.8           # this share of the found neighbours stand over (or under) the patch
DROP = 2.5          # ... by this much or more (u): a step a player notices
PIT = 12.0          # a depression this deep is a pit: 2 H, no step back out (u)
FISSURE = 8.0       # a long depression no wider than this is a fissure (u)
LONG = 3.0          # this many widths long is a channel
DAIS_MAX = 16.0     # a raised patch rising more than this is a ledge, not a dais (u)
MIN_AREA = 24.0     # smaller patches are slivers (u^2)
MIN_WIDTH = 6.0     # a dais, pit or sunken floor narrower than this is a sill or a wall top (u)
MAX_AREA = 20000.0  # bigger patches are a room's floor (u^2)
RING = 12.0         # a liquid piece's bank is read this far from its edge (u)
LAKE = 6000.0       # a liquid piece this big is a lake or a flood, not a floor feature (u^2)
SUNK = 3.0          # a liquid piece whose bank stands this far over it is sunk (u)
VENT_MIN = 4.0      # a lava spot this big (u^2) but under MIN_AREA is a vent or a glowing crack
CRUST_MAT = ("LAVA", "MAGMA", "MOLT", "EMBER", "CRUST")   # a lava material's name holds one
BED_MAT = ("UNDER",)                                       # UNDERLAVA1: the bed under a sheet
FALL_MAT = ("FALL", "LAVAF")                               # LAVAFALL1, VELAVAF1
FALL_CELL = 4.0     # lava-drawn steep faces group on this plan grid (u)
FALL_SPAN = 8.0     # a group this tall is a lavafall (u)
ISLAND = 0.6        # this share of a patch's edge probes on lava, none under it: an island
NEAR_LAVA = 16.0    # an object this close to a lava sheet stands by the lava (u)
#: Placed objects of a lava kind, by name words (``objects.wld``).
LAVA_OBJECTS = {"steam vent": ("STEAM",), "basalt column": ("BASALT",),
                "fire well or pillar": ("FWELL", "FPILR", "FIREPIT", "SLFIRE"),
                "brazier": ("BRAZ",)}
#: Classic to PoP zones with lava regions (a scan of every ``.s3d`` for ``LA`` region tags),
#: read for the lava section. Lavastorm ships only as a later ``.eqg`` remake
#: (``lavastorm_eqg``).
LAVA_ZONES = ("soldunga", "soldungb", "soltemple", "soldungc", "solrotower", "veeshan",
              "necropolis", "templeveeshan", "fearplane", "pofire", "skyfire")
TAGS = (("LA", "lava"), ("WT", "water"), ("WATE", "water"), ("SL", "slime"))


def liquid_kind(name: str, user_data: str) -> str | None:
    """'lava', 'water', 'slime' or None for a 0x29 region type: its tag is in its name or,
    under a ``Z0001_ZONE``-style name, in its user data."""
    for t in (user_data.upper(), name.upper()):
        for pre, kind in TAGS:
            if t.startswith(pre):
                return kind
    return None


def liquid_regions(data: bytes):
    """(BSP nodes, {1-based region index: liquid kind})."""
    nodes, kinds = None, {}
    for fid, b, _size, s in _frags(data):
        if fid == 0x21:
            (n,) = struct.unpack_from("<I", data, b + 4)
            nodes = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("d", "<f4"),
                                                        ("r", "<u4"), ("l", "<u4"),
                                                        ("rt", "<u4")]), count=n, offset=b + 8)
        elif fid == 0x29:
            nref, _flags, n = struct.unpack_from("<iII", data, b)
            k = liquid_kind(_name(s, nref), _user_data(data, b, n))
            if k:
                for r in struct.unpack_from(f"<{n}I", data, b + 12):
                    kinds[r + 1] = k
    return nodes, kinds


def _width(cells: np.ndarray) -> float:
    """Twice the widest inscribed radius of a set of (i, j) cells (u)."""
    lo = cells.min(0)
    m = np.zeros(tuple(cells.max(0) - lo + 3), bool)
    m[cells[:, 0] - lo[0] + 1, cells[:, 1] - lo[1] + 1] = True
    return 2 * float(ndimage.distance_transform_edt(m).max()) * CELL


def _samples(raster: dict):
    """Every floor sample: (i, j, z) arrays, a level within 1 u of another kept once."""
    ii, jj, zz = [], [], []
    for (i, j), zs in raster.items():
        last = None
        for z in sorted(zs):
            if last is None or z - last > 1.0:
                ii.append(i), jj.append(j), zz.append(z)
                last = z
    return np.array(ii), np.array(jj), np.array(zz)


def _patches(ii, jj, zz):
    """Each sample's patch label: neighbours (4-way) within ``STEP`` in height join."""
    at = defaultdict(list)
    for k, (i, j) in enumerate(zip(ii.tolist(), jj.tolist())):
        at[(i, j)].append(k)
    rows, cols = [], []
    for (i, j), ks in at.items():
        for nb in ((i + 1, j), (i, j + 1)):
            for k2 in at.get(nb, ()):
                for k in ks:
                    if abs(zz[k] - zz[k2]) <= STEP:
                        rows.append(k), cols.append(k2)
    n = len(zz)
    g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
    return connected_components(g, directed=False)[1], at


def _liquid_pieces(tri, area, surface, kind_of_face, fl_raster):
    """Each liquid piece: kind, area, width, length, bank over the surface (u)."""
    out, cover, by_kind = [], {}, {}
    for kind in ("lava", "water", "slime"):
        sel = surface & (kind_of_face == kind) & (area > 0)
        if not sel.any():
            continue
        sc = _raster(tri[sel], CELL)
        by_kind[kind] = {key: max(zs) for key, zs in sc.items()}
        for key, zs in sc.items():
            cover[key] = max(max(zs), cover.get(key, -1e9))
        keys = np.array(list(sc.keys()))
        lz = np.array([max(v) for v in sc.values()])
        i0, j0 = keys.min(0)
        shape = tuple(keys.max(0) - keys.min(0) + 1)
        grid = np.zeros(shape, bool)
        zg = np.full(shape, np.nan)
        grid[keys[:, 0] - i0, keys[:, 1] - j0] = True
        zg[keys[:, 0] - i0, keys[:, 1] - j0] = lz
        lab, n = ndimage.label(grid)
        ring = int(RING / CELL)
        for k in range(1, n + 1):
            m = lab == k
            a = float(m.sum() * CELL * CELL)
            if a < MIN_AREA:
                if a >= VENT_MIN:
                    out.append({"kind": kind, "area": a, "width": np.nan, "length": np.nan,
                                "bank": np.nan, "spot": True})
                continue
            ci, cj = np.nonzero(m)
            w = _width(np.column_stack([ci, cj]))
            surf = float(np.nanmedian(zg[m]))
            bank = []
            if a <= LAKE:
                bi, bj = np.nonzero(ndimage.binary_dilation(m, iterations=ring) & ~grid)
                for i, j in zip(bi + i0, bj + j0):
                    cand = [z for z in fl_raster.get((int(i), int(j)), ()) if surf - 4 <= z <= surf + 60]
                    if cand:
                        bank.append(min(cand) - surf)
            out.append({"kind": kind, "area": a, "width": w, "length": a / max(w, 1e-9),
                        "bank": float(np.median(bank)) if bank else np.nan})
    return out, cover, by_kind


def _crust_and_falls(tri, area, nz, up, passable, mats) -> dict:
    """Lava-drawn faces that are not a lava sheet, by material name: a **bed** (``BED_MAT``:
    the solid floor under a sheet), a **fall** (``FALL_MAT``, steep: lava running down a wall,
    grouped on a ``FALL_CELL`` plan grid; a group spanning ``FALL_SPAN`` u or more is a
    lavafall), a **crust** (any other lava material, solid and walkable: hot or cooled lava
    rock underfoot, by area and pieces) and **hot walls** (the same, steep: lava-veined rock)."""
    lavamat = np.array([any(k in m for k in CRUST_MAT) for m in mats])
    bed = np.array([any(k in m for k in BED_MAT) for m in mats])
    fall = np.array([any(k in m for k in FALL_MAT) for m in mats])
    crust = up & ~passable & lavamat & ~bed & ~fall & (area > 0)
    steep_any = (np.abs(nz) < 0.707) & (area > 0)
    out = {"crust": float(area[crust].sum()), "crust_pieces": 0, "falls": 0, "fall_spans": [],
           "bed": float(area[up & bed & ~passable].sum()),
           "hot_walls": float(area[steep_any & ~passable & lavamat & ~bed & ~fall].sum())}
    if crust.any():
        keys = np.array(list(_raster(tri[crust], CELL).keys()))
        if len(keys):
            lo = keys.min(0)
            g = np.zeros(tuple(keys.max(0) - lo + 1), bool)
            g[keys[:, 0] - lo[0], keys[:, 1] - lo[1]] = True
            lab, _n = ndimage.label(g)
            sizes = np.bincount(lab.ravel())[1:] * CELL * CELL
            out["crust_pieces"] = int((sizes >= MIN_AREA).sum())
    steep = fall & steep_any
    if steep.any():
        t = tri[steep]
        c = np.floor(t.mean(1)[:, :2] / FALL_CELL).astype(int)
        lo = c.min(0)
        g = np.zeros(tuple(c.max(0) - lo + 1), bool)
        g[c[:, 0] - lo[0], c[:, 1] - lo[1]] = True
        lab, n = ndimage.label(g, structure=np.ones((3, 3)))
        which = lab[c[:, 0] - lo[0], c[:, 1] - lo[1]]
        for k in range(1, n + 1):
            zs = t[which == k][:, :, 2]
            span = float(zs.max() - zs.min())
            if span >= FALL_SPAN:
                out["falls"] += 1
                out["fall_spans"].append(span)
    return out


def _objects(eq_path: Path, zone: str, lava_cover: dict) -> dict:
    """Placed objects (``objects.wld``) of a lava kind (``LAVA_OBJECTS``): how many, and how
    many stand within ``NEAR_LAVA`` u (plan) of a lava sheet."""
    from scipy.spatial import cKDTree
    from room_feature_survey import placed_objects
    objs = placed_objects(eq_path, zone)
    keys = np.array(list(lava_cover.keys()), float)
    tree = cKDTree((keys + 0.5) * CELL) if len(keys) else None
    out = {}
    for label, words in LAVA_OBJECTS.items():
        pts = [(x, y) for x, y, _z, n in objs if any(w in n.upper() for w in words)]
        near = 0
        if pts and tree is not None:
            d, _ = tree.query(np.array(pts))
            near = int((d <= NEAR_LAVA).sum())
        out[label] = (len(pts), near)
    return out


def _over_lava(acc: list, group, cells, ii, jj, zz, a, lava_cover, probes) -> None:
    """A floor patch standing with lava round it or under it: an **island** (lava on
    ``ISLAND`` of its edge probes, none under it), a **bridge** (lava under half its cells,
    ``LONG`` widths long) or a **platform** over lava (lava under half its cells)."""
    if not probes:
        return
    zmed = float(np.median(zz[group]))
    under = [zmed - lava_cover[c] for c in cells if c in lava_cover and 0 < zmed - lava_cover[c] <= WINDOW]
    edge_lava, edge_z = 0, []
    for i, j in cells:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in cells:
                continue
            for s_ in range(1, REACH + 1):
                lz = lava_cover.get((i + di * s_, j + dj * s_))
                if lz is not None and -1.0 <= zmed - lz <= WINDOW:
                    edge_lava += 1
                    edge_z.append(lz)
                    break
    w = _width(np.array(sorted(cells)))
    length = a / max(w, 1e-9)
    if len(under) >= 0.5 * len(cells):
        kind = "bridge" if length >= LONG * w else "platform"
        acc.append({"kind": kind, "area": a, "width": w, "length": length,
                    "depth": float(np.median(under))})
    elif not under and edge_lava >= ISLAND * probes and w >= MIN_WIDTH:
        acc.append({"kind": "island", "area": a, "width": w, "length": length,
                    "depth": zmed - float(np.median(edge_z))})


def measure(eq_path: Path, zone: str) -> dict:
    data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    nodes, kinds = liquid_regions(data)
    tri, passable, _mats = zone_faces(data)
    area, nz = _up(tri)
    cen = tri.mean(1)
    up = nz > 0.7
    reg = region_of(nodes, cen - [0, 0, 0.5]) if kinds else np.zeros(len(tri), np.int64)
    kind_of_face = np.array([kinds.get(int(r), "") for r in reg])
    surface = up & (kind_of_face != "") & passable
    floor = up & ~passable & (area > 0)
    fl = _raster(tri[floor], CELL)
    out = {"zone": zone, "theme": THEMES.get(zone, ""), "floor": float(area[floor].sum())}
    liquids, cover, by_kind = _liquid_pieces(tri, area, surface, kind_of_face, fl)
    out["spots"] = [p for p in liquids if p.get("spot")]
    out["liquids"] = [p for p in liquids if not p.get("spot")]
    lava_cover = by_kind.get("lava", {})
    if lava_cover:
        out["lava"] = _crust_and_falls(tri, area, nz, up, passable, _mats)
        out["lava"]["objects"] = _objects(eq_path, zone, lava_cover)
        out["lava"]["over"] = []

    ii, jj, zz = _samples(fl)
    lab, at = _patches(ii, jj, zz)
    feats = []
    order = np.argsort(lab, kind="stable")
    bounds = np.flatnonzero(np.diff(lab[order])) + 1
    for group in np.split(order, bounds):
        a = len(group) * CELL * CELL
        if a < MIN_AREA or a > MAX_AREA:
            continue
        me = lab[group[0]]
        cells = set(zip(ii[group].tolist(), jj[group].tolist()))
        found, probes = [], 0
        for k in group:
            i, j, z = int(ii[k]), int(jj[k]), zz[k]
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + di, j + dj) in cells:
                    continue
                probes += 1
                for s in range(1, REACH + 1):
                    hit = [zz[k2] - z for k2 in at.get((i + di * s, j + dj * s), ())
                           if lab[k2] != me and abs(zz[k2] - z) <= WINDOW]
                    if hit:
                        found.append(min(hit, key=abs))
                        break
        if lava_cover and a >= MIN_AREA:
            _over_lava(out["lava"]["over"], group, cells, ii, jj, zz, a, lava_cover, probes)
        if not probes or len(found) < ENCLOSED * probes:
            continue
        found = np.array(found)
        up_share, down_share = (found >= DROP).mean(), (found <= -DROP).mean()
        arr = np.array(sorted(cells))
        w = _width(arr)
        length = a / max(w, 1e-9)
        if up_share >= RIM:
            depth = float(np.median(found[found >= DROP]))
            zmed = float(np.median(zz[group]))
            wet = sum(1 for c in cells if zmed < cover.get(c, -1e9) <= zmed + depth + 2)
            if wet >= 0.5 * len(cells):
                continue
            if w <= FISSURE and length >= LONG * w:
                kind = "fissure"
            elif w < MIN_WIDTH:
                continue
            elif length >= LONG * w:
                kind = "channel"
            elif depth >= PIT:
                kind = "pit"
            else:
                kind = "sunken_floor"
            feats.append({"kind": kind, "area": a, "width": w, "length": length, "depth": depth})
        elif down_share >= RIM and w >= MIN_WIDTH:
            rise = float(-np.median(found[found <= -DROP]))
            feats.append({"kind": "dais" if rise <= DAIS_MAX else "ledge", "area": a, "width": w,
                          "length": length, "depth": rise})
    out["dry"] = feats
    return out


def _q(vals, fmt="{:.0f}"):
    v = np.array([x for x in vals if np.isfinite(x)])
    if not len(v):
        return "-"
    return "/".join(fmt.format(x) for x in np.percentile(v, (10, 50, 90)))


def liquid_class(p: dict) -> str:
    """'<kind> lake' or '<kind> river' (over ``LAKE``), else
    '<kind> <sunk|flush> <pool|channel|fissure>'."""
    long = p["length"] >= LONG * p["width"]
    if p["area"] > LAKE:
        return f"{p['kind']} {'river' if long else 'lake'}"
    lie = "sunk" if np.isfinite(p["bank"]) and p["bank"] >= SUNK else "flush"
    shape = ("fissure" if p["width"] <= FISSURE else "channel") if long else "pool"
    return f"{p['kind']} {lie} {shape}"


def lavastorm_eqg(eq_path: Path, zone: str = "lavastorm") -> dict:
    """Lavastorm ships only as a later ``.eqg`` remake: its lava regions (``ALV_``, from its
    ``.zon``) and placed objects by name, read for what the remake does with lava."""
    import re
    from collections import Counter
    from core.zon import ZonFile
    arc = PfsArchive.from_file(eq_path / f"{zone}.eqg")
    zon = next(f for f in arc.list_files() if f.endswith(".zon"))
    z = ZonFile.from_bytes(arc.get(zon))
    alv = [r for r in z.regions if r.name.upper().startswith("ALV")]
    pools = [r for r in alv if "POOL" in r.name.upper()]
    names = Counter(re.sub(r"\d+.*$", "", (getattr(o, "model_name", None) or getattr(o, "name", "")).lower())
                    for o in z.objects)
    return {"regions": len(alv), "pool_boxes": len(pools),
            "pool_z": (min(r.center_z for r in pools), max(r.center_z for r in pools)) if pools else None,
            "objects": {k: n for k, n in names.items()
                        if any(w in k for w in ("steam", "bridge", "obspire", "obshard", "fire", "lava",
                                                "volcano", "rock_column"))}}


DRY = ("pit", "sunken_floor", "channel", "fissure", "dais")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--zones", nargs="*", default=list(THEMES))
    ap.add_argument("--lava-zones", nargs="*", default=list(LAVA_ZONES))
    ap.add_argument("--md", action="store_true", help="print the tables as Markdown")
    a = ap.parse_args(argv)
    seen = {}

    def get(z):
        if z not in seen:
            seen[z] = measure(a.eq_path, z)
        return seen[z]

    rows = [get(z) for z in a.zones if (a.eq_path / f"{z}.s3d").exists()]
    per10k = lambda n, fl: 1e4 * n / max(fl, 1.0)  # noqa: E731
    head = ["zone", "theme", "floor (k u2)", "liquid pieces (feature / lake)", *DRY, "ledge"]
    print("| " + " | ".join(head) + " |" if a.md else " ".join(head))
    if a.md:
        print("|" + "---|" * len(head))
    for r in rows:
        feat = [p for p in r["liquids"] if p["area"] <= LAKE]
        lakes = len(r["liquids"]) - len(feat)
        kinds = defaultdict(int)
        for p in feat:
            kinds[p["kind"]] += 1
        liq = ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) or "-"
        cells = [r["zone"], r["theme"], f"{r['floor'] / 1e3:.0f}", f"{liq} / {lakes}"]
        for k in (*DRY, "ledge"):
            n = sum(f["kind"] == k for f in r["dry"])
            cells.append(f"{n} ({per10k(n, r['floor']):.2f})")
        print("| " + " | ".join(cells) + " |" if a.md else " ".join(cells))

    print()
    # Per theme: features per 10k u2 of floor.
    by_theme = defaultdict(list)
    for r in rows:
        by_theme[r["theme"]].append(r)
    head = ["theme", "zones", "floor (k u2)", "liquid sunk", "liquid flush", *DRY]
    print("| " + " | ".join(head) + " |" if a.md else " ".join(head))
    if a.md:
        print("|" + "---|" * len(head))
    for th, rs in sorted(by_theme.items()):
        fl = sum(r["floor"] for r in rs)
        liq = [liquid_class(p) for r in rs for p in r["liquids"]]
        sunk = sum(" sunk " in c for c in liq)
        flush = sum(" flush " in c for c in liq)
        cells = [th, str(len(rs)), f"{fl / 1e3:.0f}", f"{per10k(sunk, fl):.2f}", f"{per10k(flush, fl):.2f}"]
        for k in DRY:
            cells.append(f"{per10k(sum(f['kind'] == k for r in rs for f in r['dry']), fl):.2f}")
        print("| " + " | ".join(cells) + " |" if a.md else " ".join(cells))

    print()
    # Per kind over every zone: count, sizes, depth.
    head = ["feature", "count", "zones", "area u2", "width u", "length/width", "depth or bank u"]
    print("| " + " | ".join(head) + " |" if a.md else " ".join(head))
    if a.md:
        print("|" + "---|" * len(head))
    groups = defaultdict(list)
    for r in rows:
        for p in r["liquids"]:
            groups[liquid_class(p)].append((r["zone"], p, p["bank"]))
        for f in r["dry"]:
            groups[f["kind"]].append((r["zone"], f, f["depth"]))
    for k in sorted(groups):
        g = groups[k]
        cells = [k, str(len(g)), str(len({z for z, _, _ in g})), _q([p["area"] for _, p, _ in g]),
                 _q([p["width"] for _, p, _ in g]),
                 _q([p["length"] / max(p["width"], 1e-9) for _, p, _ in g], "{:.1f}"),
                 _q([d for _, _, d in g], "{:.1f}")]
        print("| " + " | ".join(cells) + " |" if a.md else " ".join(cells))

    if not a.lava_zones:
        return 0
    print()
    # Lava: what each lava zone does with it.
    lrows = [get(z) for z in a.lava_zones if (a.eq_path / f"{z}.s3d").exists()]
    head = ["zone", "pools / channels / fissures (sunk+flush)", "rivers / lakes", "spots under 24 u2",
            "crust u2 (pieces)", "hot walls u2", "lavafalls (span p50 u)", "islands", "bridges", "platforms",
            "steam vents (by lava)", "basalt columns", "fire wells/pillars", "braziers"]
    print("| " + " | ".join(head) + " |" if a.md else " ".join(head))
    if a.md:
        print("|" + "---|" * len(head))
    over_all = defaultdict(list)
    for r in lrows:
        lv = r.get("lava")
        if not lv:
            continue
        cls = [liquid_class(p) for p in r["liquids"] if p["kind"] == "lava"]
        n = lambda word: sum(c.endswith(word) for c in cls)  # noqa: E731
        over = lv["over"]
        for f in over:
            over_all[f["kind"]].append(f)
        ob = lv["objects"]
        cells = [r["zone"], f"{n('pool')} / {n('channel')} / {n('fissure')}", f"{n('river')} / {n('lake')}",
                 str(sum(p["kind"] == "lava" for p in r["spots"])),
                 f"{lv['crust']:.0f} ({lv['crust_pieces']})", f"{lv['hot_walls']:.0f}",
                 f"{lv['falls']} ({_q(lv['fall_spans'], '{:.0f}').split('/')[1] if lv['fall_spans'] else '-'})",
                 *(str(sum(f["kind"] == k for f in over)) for k in ("island", "bridge", "platform")),
                 *(f"{ob[k][0]} ({ob[k][1]})" if k == "steam vent" else str(ob[k][0]) for k in LAVA_OBJECTS)]
        print("| " + " | ".join(cells) + " |" if a.md else " ".join(cells))
    print()
    head = ["over lava", "count", "area u2", "width u", "length/width", "height over lava u"]
    print("| " + " | ".join(head) + " |" if a.md else " ".join(head))
    if a.md:
        print("|" + "---|" * len(head))
    for k, g in sorted(over_all.items()):
        cells = [k, str(len(g)), _q([f["area"] for f in g]), _q([f["width"] for f in g]),
                 _q([f["length"] / max(f["width"], 1e-9) for f in g], "{:.1f}"),
                 _q([f["depth"] for f in g], "{:.1f}")]
        print("| " + " | ".join(cells) + " |" if a.md else " ".join(cells))
    if (a.eq_path / "lavastorm.eqg").exists():
        print()
        print(f"lavastorm (.eqg remake): {lavastorm_eqg(a.eq_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
