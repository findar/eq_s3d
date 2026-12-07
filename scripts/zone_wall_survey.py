r"""Measure how stock outdoor zones bound their play area and their zone lines with invisible
walls (step 324, task 1, S-324-Req-1).

Reads each zone's ``<zone>.wld`` (READ ONLY: the install is never written). Every zone-mesh
face is put in one of four classes by its material and its polygon flag:

- **seen**: drawn and solid (the ground, cliffs, buildings);
- **ghost**: drawn but passable (the WLD 0x10 polygon flag: water surfaces, leaves);
- **wall**: NOT drawn but solid: the invisible wall. A material is not drawn when its
  render method (the 0x30 fragment's DWORD after its flags) is 0, or it has no bitmap
  (``M0000_MDF`` in every zone read);
- **none**: not drawn and passable.

The seen faces are rastered on a ``CELL`` u plan grid twice: the **ground** (the highest
face within 40 degrees of level over each cell, the walk gate's cap) and the **terrain**
(the highest face of any slope but plumb). A steep wall face (within 30 degrees of plumb)
**blocks** a cell when it spans a player's body there (from at most 6 u over the terrain to
at least 1 u over it). The **play area** is the biggest piece of ground walkable from cell to
cell (a rise under 40 degrees) without crossing a blocked cell. Per zone:

- areas per class, the wall materials, and the play area's share of the ground;
- **bound** walls: blocked cells within ``BOUND`` u of walkable ground (what a walking
  player runs into). Their length (u), how far they stand over the terrain and sink under
  it (p10/50/90, u), and **past**: the terrain within ``PAST`` u beyond the wall (not in the
  walkable piece it bounds) against the wall's own ground, as shares: ``level`` (within
  ``STEP`` u: the ground goes on past the wall as scenery), ``rise`` (a slope or mountain
  behind it), ``drop`` (a cliff top or shore), ``rim`` (no terrain past it);
- **off** walls: blocked cells farther up from walkable ground (on a mountainside): their
  length, height, distance from walkable ground and climb over it (u);
- walls over no terrain at all (u of plan length: over open sea or past the terrain's rim);
- the flat invisible faces: a **lid** (median height over the ground), a **floor** (under
  it) and **shelves** (near ground level), by area;
- **zone lines**: the ``DRNTP`` region types (a target zone id in the name, or ``zp<N>``,
  zone 255: the server's zone point N says where it goes), read where a player stands:
  the point ``HEAD`` u over each ground cell is tested against the BSP tree. Per line: its
  ground cells, the share in the play area, its plan size, its **outline** (what its border
  cells touch: play area, other walkable ground (scenery past a wall), a wall, a slope too
  steep to walk, no terrain), its **lead** (how far it reaches into the play area in front of
  the nearest bound wall, u), the distance from it to that wall, and how far its region
  reaches over the ground (stepping up the BSP test to ``REACH`` u).

``--plots DIR`` draws each zone's plan to ``DIR/<zone>.png``: terrain shaded by height, the
play area green, bound walls red, off walls pink, walls over no terrain blue, zone lines
purple. ``--json FILE`` keeps every number.

What it doesn't read: the server's zone points (the ``zone_points`` table of an EQEmu
database), placed objects (their own invisible faces), and the ``.eqg`` zones (no
``DRNTP`` regions; their zone lines are server-side only).

Usage::

    python scripts/zone_wall_survey.py --eq-path F:\everquest_rof2
    python scripts/zone_wall_survey.py --zones northkarana butcher --plots %TEMP%\zw
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402
from prop_catalogue import _Wld  # noqa: E402
from site_survey import _frags, _name, _user_data, region_of  # noqa: E402

#: Classic-Velious outdoor zones in the install as ``.s3d``, the Karanas first (the user's
#: example). Commonlands, Misty, Lavastorm, Highpass and Kithicor ship as ``.eqg`` in RoF2.
ZONES = ("northkarana", "southkarana", "eastkarana", "qey2hh1", "qeytoqrg", "ecommons",
         "butcher", "everfrost", "lakerathe", "steamfont", "nektulos", "rathemtn",
         "feerrott", "innothule", "oasis", "nro", "sro", "gfaydark", "lfaydark", "cauldron",
         "tox", "swampofnohope", "fieldofbone", "lakeofillomen", "burningwood",
         "dreadlands", "frontiermtns", "overthere", "emeraldjungle", "firiona",
         "greatdivide", "eastwastes", "iceclad", "westwastes", "cobaltscar", "wakening")
WLD_PASSABLE = 0x10
CELL = 8.0          # ground raster (u)
HEAD = 4.0          # a standing player's test point over the ground (u)
REACH = 400.0       # how far up a zone line's region is stepped (u)
STEEP_NZ = 0.5      # |nz| under this: within 30 degrees of plumb
FLOOR_NZ = 0.766    # |nz| over this: within 40 degrees of level (the walk gate's cap)
BOUND = 24.0        # a wall this near walkable ground bounds it (u)
PAST = 36.0         # the terrain this far past a bound wall is what lies beyond it (u)
STEP = 24.0         # past terrain within this of the wall's ground is level (u)


# --- reading ----------------------------------------------------------------------------


def _materials(w: _Wld, mesh_b: int) -> list:
    """(name, drawn) per entry of the mesh's material list. Not drawn: render method 0
    or no bitmap."""
    (mat_list,) = w.i32(mesh_b + 8)
    if mat_list <= 0:
        return []
    _f, lb, _s = w.frag(mat_list, 0x31)
    (n,) = w.i32(lb + 8)
    out = []
    for mref in w.i32(lb + 12, n):
        _f, mb, _s = w.frag(mref, 0x30)
        (render,) = struct.unpack_from("<I", w.data, mb + 8)
        (bref,) = w.i32(mb + 24)
        out.append((w.name(mb), render != 0 and bref > 0))
    return out


def load_zone(eq_path: Path, zone: str) -> dict:
    """The zone mesh (vertices, faces, class per face, material per face) and its zone
    lines (``{region index (1-based): line name}``) and BSP nodes."""
    data = PfsArchive.from_file(eq_path / f"{zone}.s3d").get(f"{zone}.wld")
    if data is None:
        raise FileNotFoundError(f"{zone}.s3d has no {zone}.wld")
    w = _Wld(data)
    vs, fs, drawn, passable, mats = [], [], [], [], []
    base = 0
    for i in range(1, len(w.frags)):
        fid, b, size = w.frags[i]
        if fid != 0x36:
            continue
        mesh = _parse_mesh(data, b, b + size, w.old)
        if mesh is None or not mesh.polygons or not mesh.polygon_textures:
            continue
        ml = _materials(w, b)
        v = np.asarray(mesh.vertices, float)
        p = np.asarray(mesh.polygons, np.int64)
        tx = np.asarray(mesh.polygon_textures, np.int64)
        ok = (p[:, :3] < len(v)).all(1) & (tx >= 0) & (tx < len(ml))
        vs.append(v)
        fs.append(p[ok, :3] + base)
        drawn.append(np.array([ml[k][1] for k in tx[ok]], bool))
        mats.append(np.array([ml[k][0] for k in tx[ok]], object))
        passable.append((p[ok, 3] & WLD_PASSABLE) != 0)
        base += len(v)
    nodes, lines = None, {}
    for fid, b, _size, s in _frags(data):
        if fid == 0x21:
            (n,) = struct.unpack_from("<I", data, b + 4)
            nodes = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("d", "<f4"),
                                                        ("r", "<u4"), ("l", "<u4"),
                                                        ("rt", "<u4")]),
                                  count=n, offset=b + 8)
        elif fid == 0x29:
            nref, _flags, n = struct.unpack_from("<iII", data, b)
            name, user = _name(s, nref), _user_data(data, b, n)
            tag = next((t for t in (name, user) if t.upper().startswith("DRNTP")), None)
            if tag:
                for r in struct.unpack_from(f"<{n}I", data, b + 12):
                    lines[r + 1] = tag.upper()
    d, ps = np.concatenate(drawn), np.concatenate(passable)
    cls = np.where(d, np.where(ps, "ghost", "seen"), np.where(ps, "none", "wall"))
    return {"v": np.concatenate(vs), "f": np.concatenate(fs), "cls": cls,
            "mat": np.concatenate(mats), "nodes": nodes, "lines": lines}


# --- geometry ---------------------------------------------------------------------------


def _normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    nz = np.abs(n[:, 2]) / np.maximum(2 * area, 1e-9)
    return nz, area


def ground_raster(v, f, origin, shape):
    """Highest up-facing face over each ``CELL`` cell (NaN where none)."""
    z = np.full(shape, -np.inf)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    lo = np.floor((np.minimum(np.minimum(a, b), c)[:, :2] - origin) / CELL).astype(int)
    hi = np.floor((np.maximum(np.maximum(a, b), c)[:, :2] - origin) / CELL).astype(int)
    for t in range(len(f)):
        i0, j0 = np.maximum(lo[t], 0)
        i1, j1 = np.minimum(hi[t], np.array(shape) - 1)
        if i1 < i0 or j1 < j0:
            continue
        gx, gy = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px = origin[0] + (gx + 0.5) * CELL
        py = origin[1] + (gy + 0.5) * CELL
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = a[t], b[t], c[t]
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-9:
            continue
        l1 = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
        l2 = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not inside.any():
            continue
        zz = l1 * az + l2 * bz + l3 * cz
        sub = z[i0:i1 + 1, j0:j1 + 1]
        np.maximum(sub, np.where(inside, zz, -np.inf), out=sub)
    z[~np.isfinite(z)] = np.nan
    return z


# --- measuring ----------------------------------------------------------------------------


def _line_target(tag: str) -> str:
    """The target zone id, or ``zp<N>`` when the line names the server's zone point N
    (zone id 255: the server's ``zone_points`` row says where it goes)."""
    m = re.match(r"DRNTP(\d{5})(\d{6})?", tag)
    if not m:
        return "?"
    zid = int(m.group(1))
    return f"zp{int(m.group(2))}" if zid == 255 and m.group(2) else str(zid)


def _sample(v, f, step):
    """Points over each face of ``f`` about ``step`` u apart, and the face of each."""
    pts, own = [], []
    for t, tri in enumerate(v[f]):
        e = max(np.linalg.norm(tri[1] - tri[0]), np.linalg.norm(tri[2] - tri[0]),
                np.linalg.norm(tri[2] - tri[1]))
        k = max(1, int(np.ceil(e / step)))
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij")
        keep = (i + j) <= k
        a, b = i[keep] / k, j[keep] / k
        pts.append(tri[0] + a[:, None] * (tri[1] - tri[0]) + b[:, None] * (tri[2] - tri[0]))
        own.append(np.full(len(a), t))
    if not pts:
        return np.zeros((0, 3)), np.zeros(0, int)
    return np.concatenate(pts), np.concatenate(own)


def _pct(x, qs=(10, 50, 90)):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return [round(float(np.percentile(x, q))) for q in qs] if len(x) else None


def measure(zone: str, z: dict, plot_dir: Path | None = None) -> dict:
    v, f, cls, mat = z["v"], z["f"], z["cls"], z["mat"]
    nz, area = _normals(v, f)
    out = {"zone": zone, "faces": {}, "area": {}}
    for k in ("seen", "ghost", "wall", "none"):
        out["faces"][k] = int((cls == k).sum())
        out["area"][k] = round(float(area[cls == k].sum()))
    out["wall_materials"] = sorted({str(m) for m in mat[cls == "wall"]})
    seen = cls == "seen"
    sv = v[np.unique(f[seen])]
    lo, hi = sv[:, :2].min(0), sv[:, :2].max(0)
    out["extent"] = [round(float(x)) for x in (*lo, *hi)]
    origin = lo - 2 * CELL
    shape = tuple(np.ceil((hi - lo) / CELL).astype(int) + 5)
    ground = ground_raster(v, f[seen & (nz > FLOOR_NZ)], origin, shape)
    has = np.isfinite(ground)
    g0 = np.where(has, ground, 0.0)
    # the terrain of any slope (not plumb): what a wall on a mountainside stands on
    terrain = ground_raster(v, f[seen & (nz > 0.1)], origin, shape)
    near_t = ndimage.grey_dilation(np.where(np.isfinite(terrain), terrain, -np.inf), size=3)
    ga = np.where(np.isfinite(terrain), terrain, near_t)
    ga[~np.isfinite(ga)] = np.nan

    def cell_of(xy):
        ij = np.floor((xy - origin) / CELL).astype(int)
        return np.clip(ij[:, 0], 0, shape[0] - 1), np.clip(ij[:, 1], 0, shape[1] - 1)

    # --- invisible walls: where a steep wall face crosses a player's body over the terrain
    steep = (cls == "wall") & (nz < STEEP_NZ)
    flat = (cls == "wall") & (nz >= STEEP_NZ)
    wmin = np.full(shape, np.inf)
    wmax = np.full(shape, -np.inf)
    pts, _own = _sample(v, f[steep], CELL / 2)
    if len(pts):
        i, j = cell_of(pts[:, :2])
        np.minimum.at(wmin, (i, j), pts[:, 2])
        np.maximum.at(wmax, (i, j), pts[:, 2])
    with np.errstate(invalid="ignore"):
        blocked = np.isfinite(ga) & (wmin <= ga + 6.0) & (wmax >= ga + 1.0)
    # wall over no terrain at all (out past the terrain's rim, or over open sea)
    out["wall_over_nothing"] = round(float((np.isfinite(wmax) & ~np.isfinite(ga)).sum() * CELL))

    # --- the play area: the largest piece of ground walkable without crossing a wall
    walk = has & ~blocked
    idx = -np.ones(shape, int)
    idx[walk] = np.arange(int(walk.sum()))
    rows, cols = [], []
    lim = CELL * np.tan(np.radians(40.0))
    for di, dj in ((1, 0), (0, 1)):
        a = walk[:-di or None, :-dj or None] & walk[di:, dj:]
        a &= np.abs(g0[:-di or None, :-dj or None] - g0[di:, dj:]) <= lim
        ii, jj = np.nonzero(a)
        rows.append(idx[ii, jj])
        cols.append(idx[ii + di, jj + dj])
    n = int(walk.sum())
    r, c = np.concatenate(rows), np.concatenate(cols)
    _k, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)),
                                   directed=False)
    big = np.bincount(lab).argmax()
    play = np.zeros(shape, bool)
    play[walk] = lab == big
    out["ground_cells"] = int(has.sum())
    out["play_share"] = round(float(play.sum() / max(has.sum(), 1)), 3)

    # --- each wall cell: beside walkable ground ("bound") or up off it ("off")
    dist, near_ix = ndimage.distance_transform_edt(~walk, return_indices=True)
    dist = dist * CELL
    play_g = g0[near_ix[0], near_ix[1]]                 # the nearest walkable cell's ground
    kind = np.full(shape, "", object)
    kind[blocked & (dist <= BOUND)] = "bound"
    kind[blocked & (dist > BOUND)] = "off"
    # past a bound wall: the terrain within PAST u of it that is not in the biggest walkable
    # piece beside it (its inside), against the wall's own ground
    comp = -np.ones(shape, int)
    comp[walk] = lab
    size = np.bincount(lab)
    past = np.full(shape, np.nan)
    other = np.argwhere(np.isfinite(terrain) & ~blocked)
    bc = np.argwhere(kind == "bound")
    if len(other) and len(bc):
        og = terrain[other[:, 0], other[:, 1]]
        oc = comp[other[:, 0], other[:, 1]]
        for (a, b), ix in zip(bc, cKDTree(other).query_ball_point(bc, PAST / CELL)):
            if not ix:
                continue
            ix = np.asarray(ix)
            cs = oc[ix]
            pieces = cs[cs >= 0]
            inside = pieces[np.argmax(size[pieces])] if len(pieces) else -2
            beyond = ix[cs != inside]
            if len(beyond):
                past[a, b] = np.median(og[beyond])
    walls = {}
    m = kind == "bound"
    if m.any():
        d = past[m] - ga[m]
        walls["bound"] = {
            "length": round(float(m.sum() * CELL)),
            "stands": _pct((wmax - ga)[m]), "sinks": _pct((ga - wmin)[m]),
            "past": _pct(d),
            "level": round(float((np.abs(d) <= STEP).sum() / m.sum()), 2),
            "rise": round(float((d > STEP).sum() / m.sum()), 2),
            "drop": round(float((d < -STEP).sum() / m.sum()), 2),
            "rim": round(float((~np.isfinite(d)).sum() / m.sum()), 2),
        }
    m = kind == "off"
    if m.any():
        walls["off"] = {
            "length": round(float(m.sum() * CELL)),
            "stands": _pct((wmax - ga)[m]),
            "from_play": _pct(dist[m]),
            "climb": _pct((ga - play_g)[m]),
        }
    out["walls"] = walls

    # --- the flat invisible faces: a lid over the zone, a floor under it, shelves between
    flats = {"lid": [0.0, []], "floor": [0.0, []], "shelf": [0.0, []]}
    if flat.any():
        cen = v[f[flat]].mean(1)
        i, j = cell_of(cen[:, :2])
        gg = ga[i, j]
        rel = cen[:, 2] - gg
        top = np.nanmax(ground)
        for t in range(len(cen)):
            if cen[t, 2] >= top + 50 or (np.isfinite(rel[t]) and rel[t] > 150):
                key = "lid"
            elif not np.isfinite(rel[t]) or rel[t] < -10:
                key = "floor"
            else:
                key = "shelf"
            flats[key][0] += float(area[flat][t])
            flats[key][1].append(rel[t])
    out["flats"] = {k: {"area": round(a), "over_ground": _pct(x, (50,))}
                    for k, (a, x) in flats.items() if a}

    # --- zone lines where a player stands
    lines = z["lines"]
    gi, gj = np.nonzero(has)
    gxy = np.stack([origin[0] + (gi + 0.5) * CELL, origin[1] + (gj + 0.5) * CELL], 1)
    gz = ground[gi, gj]
    reg = region_of(z["nodes"], np.column_stack([gxy, gz + HEAD]))
    tag = np.full(shape, "", object)
    tag[gi, gj] = [lines.get(int(x), "") for x in reg]
    rows = []
    edge_cells = np.argwhere(kind == "bound")
    to_wall = ndimage.distance_transform_edt(kind != "bound") * CELL
    etree = cKDTree(edge_cells) if len(edge_cells) else None
    for t in sorted(set(lines.values())):
        m = tag == t
        if not m.any():
            rows.append({"line": t, "target": _line_target(t), "cells": 0})
            continue
        ci = np.argwhere(m)
        xy = origin + (ci + 0.5) * CELL
        bl, bh = xy.min(0), xy.max(0)
        # the line's outline: what each of its border cells touches outside it
        border = ndimage.binary_dilation(m, np.ones((3, 3), bool)) & ~m
        tf = np.isfinite(terrain)
        touch = {"play": int((border & play).sum()),
                 "walk": int((border & walk & ~play).sum()), "wall": int((border & blocked).sum()),
                 "slope": int((border & tf & ~walk & ~blocked).sum()),
                 "none": int((border & ~tf & ~blocked).sum())}
        tot = max(sum(touch.values()), 1)
        # how far up its region reaches over its ground
        steps = np.arange(HEAD, REACH + 1, 16.0)
        gl = ground[m]
        sample = np.column_stack([np.repeat(xy, len(steps), 0),
                                  np.repeat(gl, len(steps)) + np.tile(steps, len(xy))])
        inside = np.array([lines.get(int(x), "") == t for x in region_of(z["nodes"], sample)])
        reach = np.where(inside.reshape(len(xy), len(steps)), steps, 0).max(1)
        rows.append({
            "line": t, "target": _line_target(t), "cells": int(m.sum()),
            "in_play": round(float((m & play).sum() / m.sum()), 2),
            "size": [round(float(x)) for x in (bh - bl + CELL)],
            "touch": {k: round(n / tot, 2) for k, n in touch.items()},
            "wall_gap": None if etree is None else round(float(etree.query(ci)[0].min() * CELL)),
            "reach": round(float(np.median(reach))),
            # how deep the line reaches into the play area in front of its wall
            "lead": round(float(to_wall[m & play].max())) if (m & play).any() else None,
            "box": [round(float(x)) for x in (*bl, *bh)],
        })
    out["lines"] = rows
    if plot_dir is not None:
        _plot(zone, plot_dir, origin, terrain, play, kind, tag,
              np.isfinite(wmax) & ~np.isfinite(ga))
    return out


def _plot(zone, plot_dir, origin, ground, play, kind, tag, floating):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plot_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 12))
    ext = (origin[0], origin[0] + ground.shape[0] * CELL,
           origin[1], origin[1] + ground.shape[1] * CELL)
    ax.imshow(ground.T, origin="lower", extent=ext, cmap="Greys_r", alpha=0.7)
    over = np.zeros(ground.shape + (4,))
    over[play] = (0.2, 0.7, 0.2, 0.25)
    over[tag != ""] = (0.63, 0.25, 0.75, 0.9)
    thick = np.ones((5, 5), bool)
    over[ndimage.binary_dilation(floating, thick)] = (0.2, 0.2, 1, 1)
    over[ndimage.binary_dilation(kind == "off", thick)] = (1, 0.6, 0.8, 1)
    over[ndimage.binary_dilation(kind == "bound", thick)] = (1, 0, 0, 1)
    ax.imshow(over.transpose(1, 0, 2), origin="lower", extent=ext, interpolation="nearest")
    ax.set_title(f"{zone}: play area green, invisible walls red (bound) / "
                 "pink (off the play area) / blue (over no terrain), zone lines purple", fontsize=9)
    fig.savefig(plot_dir / f"{zone}.png", dpi=90)
    plt.close(fig)


# --- report -------------------------------------------------------------------------------


def _f(x):
    if x is None:
        return "-"
    if isinstance(x, list):
        return "/".join(str(y) for y in x)
    return str(x)


def report(rows: list) -> str:
    """Three markdown tables: per zone, its walls, its zone lines."""
    out = ["| zone | wall area (u^2) | materials | play share | bound (u) | off (u) "
           "| over no terrain (u) | lid over ground | floor under | shelf area (u^2) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        w, fl = r["walls"], r["flats"]
        out.append("| " + " | ".join(_f(x) for x in (
            r["zone"], r["area"]["wall"], " ".join(r["wall_materials"]) or "-", r["play_share"],
            w.get("bound", {}).get("length", 0), w.get("off", {}).get("length", 0),
            r["wall_over_nothing"],
            fl.get("lid", {}).get("over_ground"), fl.get("floor", {}).get("over_ground"),
            fl.get("shelf", {}).get("area", 0))) + " |")
    out += ["", "| zone | bound: stands p10/50/90 | sinks | past (+ rises) | level/rise/drop/rim "
            "| off: stands | from walkable | climb over it |",
            "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        b, o = r["walls"].get("bound"), r["walls"].get("off")
        out.append("| " + " | ".join(_f(x) for x in (
            r["zone"], b and b["stands"], b and b["sinks"], b and b["past"],
            b and [b["level"], b["rise"], b["drop"], b["rim"]],
            o and o["stands"], o and o["from_play"], o and o["climb"])) + " |")
    out += ["", "| zone | line (target id) | ground cells | in play | size (u) "
            "| outline: play/other walk/wall/slope/none | lead (u) | nearest edge wall (u) | region over ground (u) |",
            "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        for ln in r["lines"]:
            if not ln.get("cells"):
                out.append(f"| {r['zone']} | {ln['target']} | 0 | | | | | | |")
                continue
            t = ln["touch"]
            out.append("| " + " | ".join(_f(x) for x in (
                r["zone"], ln["target"], ln["cells"], ln["in_play"], ln["size"],
                [t["play"], t["walk"], t["wall"], t["slope"], t["none"]], ln["lead"], ln["wall_gap"],
                ln["reach"])) + " |")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--zones", nargs="*", default=list(ZONES))
    ap.add_argument("--plots", type=Path, default=None)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args(argv)
    rows = []
    for zone in args.zones:
        if not (args.eq_path / f"{zone}.s3d").exists():
            print(f"{zone}: no .s3d", file=sys.stderr)
            continue
        try:
            rows.append(measure(zone, load_zone(args.eq_path, zone), args.plots))
            print(f"{zone}: done", file=sys.stderr)
        except (FileNotFoundError, ValueError) as e:
            print(f"{zone}: {e}", file=sys.stderr)
    print(report(rows))
    if args.json:
        args.json.write_text(json.dumps(rows, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
