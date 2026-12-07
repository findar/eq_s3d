r"""Measure the stock hidden walls: drawn like a wall, walked through (step 325, task 1).

A hidden wall is a near-vertical face the client draws with a wall's texture but does not
collide with. In a WLD zone (``<zone>.s3d``) that is a 0x36 polygon with the passable flag
``0x10``; in an ``.eqg`` it is a polygon with ``0x01`` set (``core.ter.FLAG_PASSABLE``:
``azone`` skips those when it builds collision). Read only.

Per zone (``--zones``, default Mistmoore and Lower Guk):

1. **Candidates.** Passable faces within ``VERT`` of vertical whose material has a bitmap, the
   bitmap is not a water / fall / smoke / web one (``NOT_WALL``), and the same bitmap is also on
   solid near-vertical faces of the zone ("drawn with a wall texture": ``wall_share``, the share
   of that bitmap's vertical area that is solid, at least ``WALL_SHARE``).
2. **Pieces.** Candidate faces joined by shared (welded) corners or lying within ``JOIN`` u of
   each other on one plane are one piece: its width (along the wall), height, area, normal,
   bitmap(s) and the WLD render method of its material.
3. **Sides.** From the piece's foot-centre lifted ``EYE`` u, rays go out along both normals
   to the first solid face (``depth``), and a fan of ``FAN`` horizontal rays from a point
   ``PROBE`` u out on each side gives that side's open space (``room``: median ray length).
   The side with the smaller room is "behind". Floor under each probe (solid, within
   ``FLOOR_DROP`` u) says whether a player stands there.
4. **Faces and backs (one way).** Each passable face is matched against coincident faces
   (same corners): a reversed twin that is passable means the wall is drawn from both sides;
   a reversed solid twin means a passable face backed by a solid one; none means the face is
   drawn from its front only (the client culls back faces, so from behind it is see-through).
   ``facing`` names which side (front = the normal's side, as the vertex winding gives it;
   WLD winds faces so the computed normal points AWAY from the viewer, like its floors) can
   see the texture.
5. **The other way round.** On step 6's floor raster (``dungeon_topology_survey.Floor``), the
   nodes under the piece (within ``CUT`` u of its plane, across its width) are removed and the
   walk distance from one side's probe to the other's is measured: ``inf`` means the hidden
   wall is the only way between them; otherwise ``detour`` is that distance over the straight
   ``2 * PROBE``. The raster joins any floor nodes that touch, so a thin solid wall between two
   floors would read as open; WLD walls are rarely that thin, but a short detour is worth a
   look before believing it.
6. **The server.** When ``--maps`` holds the zone's EQEmu ``.map`` (V2: collidable and
   non-collidable triangle sets), each piece's faces are looked up in both: a hidden wall the
   server also treats as open sits in the non-collidable set only.

``--scan`` runs steps 1 and 2 over every zone ``.s3d`` (and ``.eqg``) in ``--eq-path`` and
prints the zones with pieces, so the detailed pass can pick more zones.

Usage::

    python scripts/hidden_wall_survey.py --eq-path F:\everquest_rof2 --maps F:\emu\server\maps\base
    python scripts/hidden_wall_survey.py --eq-path F:\everquest_rof2 --scan
    python scripts/hidden_wall_survey.py --eq-path F:\everquest_rof2 --zones mistmoore --pieces
"""

from __future__ import annotations

import argparse
import math
import re
import struct
import sys
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from core.pfs import PfsArchive  # noqa: E402
from core.wld import _parse_mesh  # noqa: E402

ZONES = ("mistmoore", "gukbottom")
WLD_PASSABLE = 0x10      # 0x36 polygon flag: non-solid
EQG_PASSABLE = 0x01      # core.ter.FLAG_PASSABLE
VERT = 0.3               # |normal z| under this: a wall face
WALL_SHARE = 0.5         # the bitmap's vertical area that is solid, at least
NOT_WALL = re.compile(r"WATER|FALL|SMOK|SMKE|WEB|LAVA|FIRE|SKY|GLASS|BUBBL|CURT|SPARK|MIST|FOG",
                      re.IGNORECASE)
JOIN = 1.0               # u: candidate faces this close on one plane join a piece
PLANE_DOT = 0.9          # |cos| between two faces' normals on one plane
VENEER = 4.0             # u: a side whose solid face is nearer than this is no way through
MIN_AREA = 4.0           # u^2: smaller pieces are slivers
EYE = 4.0                # u above the piece's foot
PROBE = 12.0             # u out from the face, each side
FAN = 16                 # rays round each probe
FLOOR_DROP = 30.0        # u: floor under a probe within this
CUT = 6.0                # u: raster nodes this close to the plane are the wall's own floor
FAR = 600.0              # u: a ray that hits nothing this near


# ---------------------------------------------------------------------------
# Faces
# ---------------------------------------------------------------------------

def _wld_faces(data: bytes):
    """Every zone triangle of a WLD: (T,3,3) corners, passable, bitmap stem, render method."""
    from prop_catalogue import _Wld
    w = _Wld(data)
    tris, passable, bitmap, method = [], [], [], []
    for i in range(1, len(w.frags)):
        fid, b, size = w.frags[i]
        if fid != 0x36:
            continue
        m = _parse_mesh(data, b, b + size, w.old)
        if m is None or not m.polygons:
            continue
        mats = []
        try:
            bms = w.material_bitmaps(b)
            (ml,) = w.i32(b + 8)
            _f, lb, _s = w.frag(ml, 0x31)
            (n,) = w.i32(lb + 8)
            for k, mref in enumerate(w.i32(lb + 12, n)):
                _f, mb, _s = w.frag(mref, 0x30)
                (rm,) = struct.unpack_from("<I", data, mb + 8)
                bm = bms[k] if k < len(bms) and bms[k] else None
                mats.append((Path(bm[0]).stem.upper() if bm else "", rm))
        except ValueError:
            mats = []
        v = np.asarray(m.vertices, float)
        tex = m.polygon_textures if len(m.polygon_textures) == len(m.polygons) else None
        for k, (a, b2, c, flag) in enumerate(m.polygons):
            if max(a, b2, c) >= len(v):
                continue
            t = tex[k] if tex is not None else -1
            bm, rm = mats[t] if 0 <= t < len(mats) else ("", 0)
            tris.append(v[[a, b2, c]])
            passable.append(bool(flag & WLD_PASSABLE))
            bitmap.append(bm)
            method.append(rm)
    return (np.asarray(tris, float).reshape(-1, 3, 3), np.asarray(passable, bool),
            np.asarray(bitmap, object), np.asarray(method, np.int64))


def _eqg_faces(path: Path):
    """Every zone triangle of an .eqg's terrain models (.ter / .mod)."""
    from core.ter import FLAG_PASSABLE, TerFile
    arc = PfsArchive.from_file(path)
    tris, passable, bitmap, method = [], [], [], []
    for name in arc.list_files():
        if not name.lower().endswith(".ter"):
            continue
        try:
            t = TerFile.from_bytes(arc.get(name))
        except Exception:   # noqa: BLE001 - a model the reader doesn't take
            continue
        v = np.array([(p.x, p.y, p.z) for p in t.vertices], float)
        mats = []
        for mat in t.materials:
            tex = ""
            for prop in mat.properties:
                if prop.value_s and prop.name.lower().startswith("e_texturediffuse"):
                    tex = Path(prop.value_s).stem.upper()
            mats.append(tex)
        for p in t.polygons:
            if max(p.v1, p.v2, p.v3) >= len(v):
                continue
            tris.append(v[[p.v1, p.v2, p.v3]])
            passable.append(bool(p.flags & FLAG_PASSABLE))
            bitmap.append(mats[p.material] if 0 <= p.material < len(mats) else "")
            method.append(0)
    assert FLAG_PASSABLE == EQG_PASSABLE
    return (np.asarray(tris, float).reshape(-1, 3, 3), np.asarray(passable, bool),
            np.asarray(bitmap, object), np.asarray(method, np.int64))


def load_faces(eq_path: Path, zone: str):
    s3d = eq_path / f"{zone}.s3d"
    if s3d.exists():
        data = PfsArchive.from_file(s3d).get(f"{zone}.wld")
        if data is None:
            raise FileNotFoundError(f"{s3d.name} has no {zone}.wld")
        return "s3d", _wld_faces(data)
    return "eqg", _eqg_faces(eq_path / f"{zone}.eqg")


def normals(tris: np.ndarray):
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    return n / np.maximum(2 * area, 1e-12)[:, None], area


# ---------------------------------------------------------------------------
# Candidates and pieces
# ---------------------------------------------------------------------------

def candidates(tris, passable, bitmap, method):
    """Mask of hidden-wall faces and the wall share of each bitmap."""
    nrm, area = normals(tris)
    vert = np.abs(nrm[:, 2]) < VERT
    share = {}
    for bm in set(bitmap[passable & vert]):
        on = vert & (bitmap == bm)
        tot = area[on].sum()
        share[bm] = float(area[on & ~passable].sum() / tot) if tot else 0.0
    ok = np.array([bool(bm) and not NOT_WALL.search(bm) and share.get(bm, 0) >= WALL_SHARE
                   for bm in bitmap], bool)
    return passable & vert & ok & (area > 1e-6), share


def pieces(tris: np.ndarray, idx: np.ndarray):
    """Group candidate faces (indices ``idx``) into planar pieces: corners within ``JOIN`` u
    of each other (WLD regions share no vertices) on parallel planes (either winding), so a
    box of hidden faces splits into its sides."""
    nrm, _area = normals(tris)
    if len(idx) == 0:
        return []
    parent = list(range(len(idx)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    cell = defaultdict(list)
    for k, i in enumerate(idx):
        for p in tris[i]:
            cell[tuple(np.floor(p / JOIN).astype(int))].append(k)
    for k, i in enumerate(idx):
        for p in tris[i]:
            c = np.floor(p / JOIN).astype(int)
            for d in np.ndindex(3, 3, 3):
                for o in cell.get(tuple(c + np.array(d) - 1), ()):
                    if (o != k and np.min(np.linalg.norm(tris[idx[o]] - p, axis=1)) <= JOIN
                            and abs(float(nrm[idx[o]] @ nrm[i])) > PLANE_DOT):
                        a, b = find(k), find(o)
                        if a != b:
                            parent[a] = b
    groups = defaultdict(list)
    for k in range(len(idx)):
        groups[find(k)].append(int(idx[k]))
    return list(groups.values())


def describe(tris, nrm, area, bitmap, method, faces):
    t = tris[faces]
    a = area[faces]
    ref = nrm[faces][int(a.argmax())]
    sign = np.where(nrm[faces] @ ref < 0, -1.0, 1.0)   # either winding counts the same way
    n = (nrm[faces] * (a * sign)[:, None]).sum(0)
    n[2] = 0.0
    n /= max(np.linalg.norm(n), 1e-9)
    along = np.array([-n[1], n[0], 0.0])
    pts = t.reshape(-1, 3)
    s = pts @ along
    foot = pts[:, 2].min()
    centre = pts.mean(0)
    return {
        "faces": faces, "area": float(a.sum()),
        "width": float(s.max() - s.min()), "height": float(pts[:, 2].max() - foot),
        "normal": n, "along": along, "foot": float(foot), "top": float(pts[:, 2].max()),
        "centre": np.array([centre[0], centre[1], foot + EYE]),
        "s_range": (float(s.min()), float(s.max())),
        "bitmaps": sorted(set(bitmap[faces])),
        "methods": sorted({f"0x{int(m):08X}" for m in method[faces]}),
    }


# ---------------------------------------------------------------------------
# Rays against the solid faces
# ---------------------------------------------------------------------------

class Solid:
    """Solid triangles, bucketed on a coarse XY grid for ray casts."""
    GRID = 64.0

    def __init__(self, tris: np.ndarray):
        self.t = tris
        lo = np.floor(tris[:, :, :2].min(1) / self.GRID).astype(int)
        hi = np.floor(tris[:, :, :2].max(1) / self.GRID).astype(int)
        self.cells = defaultdict(list)
        for k in range(len(tris)):
            for i in range(lo[k, 0], hi[k, 0] + 1):
                for j in range(lo[k, 1], hi[k, 1] + 1):
                    self.cells[(i, j)].append(k)

    def _near(self, o, d, length):
        pts = o[:2] + np.outer(np.linspace(0, length, int(length / (self.GRID / 2)) + 2), d[:2])
        ks = set()
        for p in pts:
            c = np.floor(p / self.GRID).astype(int)
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    ks.update(self.cells.get((c[0] + di, c[1] + dj), ()))
        return np.fromiter(ks, int) if ks else np.zeros(0, int)

    def cast(self, o, d, length=FAR) -> float:
        """Distance along unit ``d`` from ``o`` to the first solid face (Moller-Trumbore)."""
        return self.hit(o, d, length)[0]

    def hit(self, o, d, length=FAR):
        """(distance, solid face index or -1) of the first solid face along ``d``."""
        ks = self._near(o, d, length) if abs(d[2]) < 0.99 else self._column(o)
        best = (length, -1)
        if len(ks) == 0:
            return best
        t = self.t[ks]
        e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        p = np.cross(d, e2)
        det = (e1 * p).sum(1)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        s = o - t[:, 0]
        u = (s * p).sum(1) * inv
        q = np.cross(s, e1)
        v = (q @ d) * inv
        dist = (q * e2).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (dist > 1e-3)
        if hit.any():
            k = int(np.argmin(np.where(hit, dist, np.inf)))
            if dist[k] < best[0]:
                best = (float(dist[k]), int(ks[k]))
        return best

    def _column(self, o):
        c = np.floor(o[:2] / self.GRID).astype(int)
        return np.asarray(self.cells.get((c[0], c[1]), ()), int)


def sides(piece, solid: Solid, fmt: str):
    """Each side's depth to the first solid face, open room and floor. Where that solid face
    is nearer than ``VENEER`` (the piece is a passable face backed by a solid one), also
    which way the backing face is drawn (``backing_seen``: 'from the piece' when its seen
    side faces the piece, else 'from beyond') and what lies past it (``beyond``: depth to the
    next solid face, its room, its floor), the one-way case if the client collided with one
    side of a face only."""
    out = {}
    n = piece["normal"]
    view = -1.0 if fmt == "s3d" else 1.0
    for name, sgn in (("front", 1.0), ("back", -1.0)):
        d = sgn * n
        o = piece["centre"] + d * 0.25
        depth, k = solid.hit(o, d)
        probe = piece["centre"] + d * min(PROBE, max(depth / 2, 1.0))
        rays = [solid.cast(probe, np.array([math.cos(a), math.sin(a), 0.0]))
                for a in np.linspace(0, 2 * math.pi, FAN, endpoint=False)]
        drop = solid.cast(probe, np.array([0.0, 0.0, -1.0]), FLOOR_DROP + EYE)
        side = {"depth": depth, "room": float(np.median(rays)),
                "floor": drop <= FLOOR_DROP + EYE, "probe": probe}
        if depth < VENEER and k >= 0:
            t = solid.t[k]
            fn = np.cross(t[1] - t[0], t[2] - t[0])
            fn /= max(np.linalg.norm(fn), 1e-12)
            # seen from the side view * fn points to; the piece lies along -d from the face
            side["backing_seen"] = "from the piece" if view * float(fn @ -d) > 0 else "from beyond"
            o2 = o + d * (depth + 0.25)
            d2 = solid.cast(o2, d)
            p2 = o2 + d * min(PROBE, max(d2 / 2, 1.0))
            rays2 = [solid.cast(p2, np.array([math.cos(a), math.sin(a), 0.0]))
                     for a in np.linspace(0, 2 * math.pi, FAN, endpoint=False)]
            side["beyond"] = {"depth": d2, "room": float(np.median(rays2)),
                              "floor": solid.cast(p2, np.array([0.0, 0.0, -1.0]),
                                                  FLOOR_DROP + EYE) <= FLOOR_DROP + EYE}
        out[name] = side
    return out


def faces_and_backs(tris, passable, nrm, piece, index, fmt):
    """Which side of the piece shows its texture, and whether a solid face backs it.

    The client draws a zone face from one side only (back faces are culled). A WLD face is
    seen from the side its computed normal points AWAY from (its floors wind down, LESSONS);
    an EQG face from the side its normal points to. ``seen_front`` / ``seen_back``: the area
    the front (+normal) / back side sees, over the larger of the two, so a wall drawn on both
    sides reads 1.0 / 1.0 and a one-sided one 1.0 / 0.0. ``solid_twin``: the share of the
    piece's area with a coincident solid face (either winding), a passable face backed by a
    solid one."""
    n = piece["normal"]
    _, area = normals(tris[piece["faces"]])
    view = -1.0 if fmt == "s3d" else 1.0
    front = back = twin = 0.0
    for f, a in zip(piece["faces"], area):
        if view * float(nrm[f] @ n) > 0:
            front += a
        else:
            back += a
        if any(not passable[g] for g in index.get(_key(tris[f]), ()) if g != f):
            twin += a
    top = max(front, back, 1e-9)
    return {"seen_front": front / top, "seen_back": back / top,
            "solid_twin": twin / max(front + back, 1e-9)}


def _key(t):
    return tuple(sorted(tuple(np.round(p, 1)) for p in t))


# ---------------------------------------------------------------------------
# The server's map
# ---------------------------------------------------------------------------

def load_server_map(path: Path):
    """(collidable, non-collidable) triangles of an EQEmu V2 ``.map``, or None."""
    if not path.exists():
        return None
    raw = path.read_bytes()
    (version,) = struct.unpack_from("<I", raw, 0)
    if version != 0x02000000:
        return None
    _size, _full = struct.unpack_from("<II", raw, 4)
    buf = zlib.decompress(raw[12:])
    vc, ic, nvc, nic = struct.unpack_from("<4I", buf, 0)
    pos = 40
    verts = np.frombuffer(buf, "<f4", vc * 3, pos).reshape(-1, 3).astype(float)
    pos += vc * 12
    ind = np.frombuffer(buf, "<u4", ic, pos).reshape(-1, 3)
    pos += ic * 4
    nverts = np.frombuffer(buf, "<f4", nvc * 3, pos).reshape(-1, 3).astype(float)
    pos += nvc * 12
    nind = np.frombuffer(buf, "<u4", nic, pos).reshape(-1, 3)
    return verts[ind], nverts[nind]


def _centroid_set(tris: np.ndarray, swap: bool):
    c = tris.mean(1)
    if swap:
        c = c[:, [1, 0, 2]]
    return {tuple(x) for x in np.round(c).astype(int)}


def server_view(smap, tris, passable, pieces_):
    """Per piece: share of its faces in the server's collidable / non-collidable sets."""
    col, nc = smap
    solid_c = np.round(tris[~passable].mean(1)).astype(int)
    probe = solid_c[:: max(1, len(solid_c) // 2000)]
    best = None
    for swap in (False, True):
        cs = _centroid_set(col, swap)
        hit = sum(tuple(x) in cs for x in probe) / max(len(probe), 1)
        if best is None or hit > best[0]:
            best = (hit, swap)
    hit, swap = best
    cs, ns = _centroid_set(col, swap), _centroid_set(nc, swap)
    out = []
    for p in pieces_:
        c = np.round(tris[p["faces"]].mean(1)).astype(int)
        out.append((sum(tuple(x) in cs for x in c) / len(c), sum(tuple(x) in ns for x in c) / len(c)))
    return hit, swap, out


# ---------------------------------------------------------------------------
# The in-game map
# ---------------------------------------------------------------------------

MAP_NEAR = 3.0           # u: a map line this near the piece's foot line draws it
MAP_DZ = 30.0            # u: map lines within this of the piece's height count


LABEL_NEAR = 60.0        # u: map labels this near a piece are printed with it


def map_lines(eq_path: Path, zone: str):
    """The zone's EQ map lines in world XY, (L, 2, 3), and its labels as (world xyz, text),
    from step 6's map sets."""
    from dungeon_topology_survey import load_map
    from generators.eqmap import map_to_world
    _src, lines, labels = load_map(eq_path, zone)
    out = [(map_to_world(ln.x1, ln.y1, ln.z1), map_to_world(ln.x2, ln.y2, ln.z2)) for ln in lines]
    labs = [(np.array(map_to_world(lb.x, lb.y, lb.z)), lb.text) for lb in labels]
    return np.asarray(out, float).reshape(-1, 2, 3), labs


def near_labels(labels, p) -> list:
    return sorted({t for xyz, t in labels
                   if np.linalg.norm(xyz[:2] - p["centre"][:2]) < LABEL_NEAR
                   and abs(xyz[2] - p["foot"]) < MAP_DZ})


def map_drawn(lines: np.ndarray, p) -> float:
    """Share of the piece's width the map draws a line along (0: the map shows a gap)."""
    if len(lines) == 0:
        return math.nan
    zl = lines[:, :, 2]
    near = lines[(np.abs(zl - p["foot"]).min(1) < MAP_DZ)]
    if len(near) == 0:
        return 0.0
    a, b = near[:, 0, :2], near[:, 1, :2]
    ab = b - a
    lo, hi = p["s_range"]
    c = p["centre"][:2] - p["along"][:2] * (p["centre"][:2] @ p["along"][:2])
    hits = 0
    samples = np.linspace(lo, hi, 7)[1:-1]
    for s in samples:
        q = c + p["along"][:2] * s
        t = np.clip(((q - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
        d = np.linalg.norm(a + ab * t[:, None] - q, axis=1)
        hits += bool(d.min() < MAP_NEAR)
    return hits / len(samples)


# ---------------------------------------------------------------------------
# Detour on the floor raster
# ---------------------------------------------------------------------------

def detours(eq_path: Path, zone: str, pieces_):
    """Per piece: (detour, front area, back area) on the floor raster with the floor under
    the piece cut out, or None when a side's probe has no walked floor near it. ``detour``
    is the walk between the two probes over their straight distance (``inf``: the hidden
    wall is the only way). The areas (u^2) are the floor each probe still reaches; with no
    other way, the smaller one is what lies behind."""
    from scipy.sparse.csgraph import connected_components, dijkstra
    from analyzer.traverse import AgentModel
    from dungeon_topology_survey import CELL, load_floor
    floor = load_floor(eq_path, zone, AgentModel())
    xyz = np.c_[floor.xy, floor.z]
    out = []
    for p in pieces_:
        n, al = p["normal"], p["along"]
        across = (xyz - p["centre"]) @ n
        s = xyz @ al
        lo, hi = p["s_range"]
        margin = CELL + 2            # a raster cell past each jamb, so the cut can't leak
        under = ((np.abs(across) < CUT) & (s > lo - margin) & (s < hi + margin)
                 & (xyz[:, 2] > p["foot"] - CUT) & (xyz[:, 2] < p["top"]))
        ends, straight = [], 0.0
        for side in ("front", "back"):
            q = p["sides"][side]["probe"] - np.array([0, 0, EYE])
            straight += float(np.linalg.norm(q - p["centre"]))
            d = np.linalg.norm(xyz - q, axis=1) + np.where(under, 1e9, 0)
            k = int(d.argmin())
            ends.append(k if d[k] < 2 * PROBE else None)
        if None in ends:
            out.append(None)
            continue
        keep = np.nonzero(~under)[0]
        pos = {int(k): i for i, k in enumerate(keep)}
        g = floor.graph[keep][:, keep]
        _nc, lab = connected_components(g, directed=False)
        sizes = np.bincount(lab) * CELL * CELL
        a, b = pos[ends[0]], pos[ends[1]]
        dist = dijkstra(g, directed=False, indices=a)[b] if lab[a] == lab[b] else math.inf
        out.append((float(dist / max(straight, 1.0)), float(sizes[lab[a]]), float(sizes[lab[b]])))
    return out


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def survey(eq_path: Path, zone: str, maps: Path = None, walk: bool = True) -> dict:
    fmt, (tris, passable, bitmap, method) = load_faces(eq_path, zone)
    nrm, area = normals(tris)
    mask, share = candidates(tris, passable, bitmap, method)
    groups = pieces(tris, np.nonzero(mask)[0])
    ps = [describe(tris, nrm, area, bitmap, method, g) for g in groups]
    ps = [p for p in ps if p["area"] >= MIN_AREA]
    solid = Solid(tris[~passable])
    index = defaultdict(list)
    for k in range(len(tris)):
        index[_key(tris[k])].append(k)
    for p in ps:
        p["sides"] = sides(p, solid, fmt)
        p["backs"] = faces_and_backs(tris, passable, nrm, p, index, fmt)
        p["share"] = {bm: share.get(bm, 0.0) for bm in p["bitmaps"]}
    r = {"zone": zone, "format": fmt, "faces": len(tris), "passable": int(passable.sum()),
         "pieces": ps, "server": None}
    if maps is not None:
        smap = load_server_map(maps / f"{zone}.map")
        if smap is not None:
            r["server"] = server_view(smap, tris, passable, ps)
    try:
        lines, labels = map_lines(eq_path, zone)
    except Exception:   # noqa: BLE001 - no map set has the zone
        lines, labels = np.zeros((0, 2, 3)), []
    for p in ps:
        p["map"] = map_drawn(lines, p)
        p["labels"] = near_labels(labels, p)
    if walk and ps and fmt == "s3d":
        for p, d in zip(ps, detours(eq_path, zone, ps)):
            p["detour"], p["reach"] = (d[0], d[1:]) if d else (None, None)
    return r


def _verdict(p) -> str:
    f, b = p["sides"]["front"], p["sides"]["back"]
    small = min(f["room"], b["room"])
    d = p.get("detour")
    if min(f["depth"], b["depth"]) < VENEER:
        return "veneer (a solid face just behind: no way through)"
    if p["height"] < 6 or p["width"] < 3:
        return "too small to walk through (trim)"
    if not (f["floor"] and b["floor"]):
        return "no floor one side (a drop or a ledge)"
    if "detour" not in p:
        return "not walked (--no-walk)"
    if d is None:
        return "off the walked floor"
    if math.isinf(d):
        behind = min(p["reach"])
        whole = max(p["reach"])
        kind = "secret room" if behind < 0.1 * whole else "link between two parts"
        return f"only way: {kind} ({behind:.0f} u^2 behind, {whole:.0f} u^2 in front)"
    return f"shortcut (way round {d:.1f}x)" if d > 3 else f"an open way beside it ({d:.1f}x)"


def print_report(r: dict, verbose: bool) -> None:
    print(f"\n== {r['zone']} ({r['format']}): {r['faces']} faces, {r['passable']} passable, "
          f"{len(r['pieces'])} hidden-wall pieces")
    if r["server"] is not None:
        hit, swap, _ = r["server"]
        print(f"   server map: {hit:.0%} of solid faces found ({'x/y swapped' if swap else 'x/y as is'})")
    for i, p in enumerate(r["pieces"]):
        if not verbose and _kind(p) in NOT_A_WAY:
            continue
        f, b = p["sides"]["front"], p["sides"]["back"]
        c = p["centre"]
        srv = ""
        if r["server"] is not None:
            colh, nch = r["server"][2][i]
            srv = f" server: {colh:.0%} collidable, {nch:.0%} open"
        bk = p["backs"]
        backs = (f"texture seen from front {bk['seen_front']:.0%}, from back {bk['seen_back']:.0%}, "
                 f"solid twin {bk['solid_twin']:.0%}")
        print(f" [{i}] at ({c[0]:.0f}, {c[1]:.0f}, {p['foot']:.0f}) {p['width']:.0f} x {p['height']:.0f} u "
              f"({p['area']:.0f} u^2), {'/'.join(p['bitmaps'])} {'/'.join(p['methods'])} "
              f"wall share {min(p['share'].values()):.0%}")
        print(f"      front: depth {f['depth']:.0f} room {f['room']:.0f} floor {f['floor']}; "
              f"back: depth {b['depth']:.0f} room {b['room']:.0f} floor {b['floor']}; "
              f"detour {p.get('detour')}; {_verdict(p)}")
        print(f"      faces: {backs};{srv}; map line along it {p['map']:.0%}")
        if p["labels"]:
            print(f"      map labels near: {'; '.join(p['labels'])}")
        for name in ("front", "back"):
            sd = p["sides"][name]
            if "beyond" in sd:
                by = sd["beyond"]
                print(f"      {name} backed by a solid face {sd['depth']:.1f} u away, seen {sd['backing_seen']}; "
                      f"beyond it: depth {by['depth']:.0f} room {by['room']:.0f} floor {by['floor']}")
    kinds = defaultdict(list)
    for p in r["pieces"]:
        kinds[_kind(p)].append(p)
    print("   summary:")
    for k, ps in sorted(kinds.items()):
        one = sum(1 for p in ps if min(p["backs"]["seen_front"], p["backs"]["seen_back"]) < 0.5)
        drawn = [p["map"] for p in ps if not math.isnan(p["map"])]
        print(f"     {k:28s} {len(ps):3d}  widths {sorted(round(p['width']) for p in ps)}  "
              f"heights {sorted(round(p['height']) for p in ps)}  drawn one side only {one}  "
              f"on the map {sum(m >= 0.5 for m in drawn)}/{len(drawn)}")


NOT_A_WAY = ("veneer", "too small to walk through", "off the walked floor", "no floor one side")


def _kind(p) -> str:
    return _verdict(p).split(" (")[0].split(":")[0]


def _scan_one(args):
    eq_path, zone = args
    try:
        fmt, (tris, passable, bitmap, method) = load_faces(eq_path, zone)
    except Exception as e:   # noqa: BLE001
        return zone, None, str(e)
    if len(tris) == 0:
        return zone, None, "no faces"
    nrm, area = normals(tris)
    mask, _share = candidates(tris, passable, bitmap, method)
    groups = pieces(tris, np.nonzero(mask)[0]) if mask.sum() < 4000 else []
    ps = [describe(tris, nrm, area, bitmap, method, g) for g in groups]
    ps = [p for p in ps if p["area"] >= MIN_AREA]
    return zone, (fmt, len(ps), sorted({bm for p in ps for bm in p["bitmaps"]}),
                  [round(p["width"]) for p in ps], [round(p["height"]) for p in ps]), None


def zone_names(eq_path: Path):
    out = set()
    for f in eq_path.glob("*.s3d"):
        s = f.stem.lower()
        if "_obj" in s or "_chr" in s or s.startswith(("gequip", "global")) or "_amr" in s:
            continue
        out.add(s)
    for f in eq_path.glob("*.eqg"):
        out.add(f.stem.lower())
    return sorted(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--eq-path", type=Path, default=Path(r"F:\everquest_rof2"))
    ap.add_argument("--maps", type=Path, default=None, help="EQEmu maps/base folder (read only)")
    ap.add_argument("--zones", nargs="*", default=list(ZONES))
    ap.add_argument("--scan", action="store_true", help="count pieces in every zone")
    ap.add_argument("--no-walk", action="store_true", help="skip the floor-raster detour")
    ap.add_argument("--pieces", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args(argv)
    if a.scan:
        names = zone_names(a.eq_path)
        with ProcessPoolExecutor(a.jobs) as ex:
            res = list(ex.map(_scan_one, [(a.eq_path, z) for z in names]))
        hits = [(z, r) for z, r, e in res if r and r[1]]
        print(f"{len(names)} zones read, {sum(1 for _z, r, _e in res if r)} with faces, "
              f"{len(hits)} with hidden-wall pieces")
        for z, (fmt, n, bms, ws, hs) in sorted(hits, key=lambda x: -x[1][1]):
            print(f"  {z:18s} {fmt} {n:3d} pieces  widths {ws[:8]} heights {hs[:8]}  {', '.join(bms[:5])}")
        return 0
    for z in a.zones:
        print_report(survey(a.eq_path, z, a.maps, walk=not a.no_walk), a.pieces)
    return 0


if __name__ == "__main__":
    sys.exit(main())
