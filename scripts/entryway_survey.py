r"""Stock entryways: the passage from a dungeon's zone-in to its first room (step 346, task 1).

The user, 2026-12-07: "almost every everquest dungeon has some kind of entryway, usually a
Z or L shape connecting to the first room." This measures it, read only, on the client's
files and the local EQEmu database.

**Arrivals.** Where a player lands: the zone's safe point (``zone.safe_x/y/z``) and every
zone-in from another zone (``zone_points`` rows whose target is this zone; a target of
999999 keeps the player's coordinate and is skipped), read from the ``peq`` database on
``F:\emu\server`` as ``entrance_gap_survey.arrivals_from_db`` does. Zone-ins within ``SAME``
u of one already kept are the same arrival. The **primary** arrival is the zone's front
door (``FRONT``: the zone-in from the outdoor zone a player walks in from, the one nearest
the safe point when that zone has several lines in); the safe point where no front door is
named or it lands on no floor. The server's frame is tried both ways round onto the mesh (x
and y swapped, as the WLD is, or not) and the one whose arrivals land nearer the floor is
kept (``frame``).

**Floor.** The zone's floor faces (``stair_survey.floor_info``: floor-wound, slope <= 40
deg, not passable; ``.s3d`` via ``stair_survey.load_s3d``, ``.eqg`` with its placed objects
via ``stair_well_survey.load_eqg_placed``) on step 6's layered 4 u raster
(``dungeon_topology_survey.Floor``), **every** walked piece kept (the arrival's may not be
the largest: kaesora's temple). Per arrival it is split into chambers and passage
(``dungeon_topology_survey.split``) at the **room width**: ``ROOM_RATIO`` times the
passage's width at the arrival (the widest floor within ``LOCAL`` u), never under
``WIDTH`` (40 u, step 6's threshold) nor over ``ROOM_CAP``. The card's "first space much
wider than the passage": Permafrost's and Chardok's entry halls are 40 u wide, and at a
fixed 40 u they read as rooms.

**The walk.** An arrival snaps to the floor node under it (within ``SNAP`` u in plan, at most
``DROP`` u under it). On a chamber node the player is dropped in a room: shape ``room``.
Otherwise its passage piece (connected passage floor) is walked to the **first room**: the
chamber whose contact with the piece is nearest the arrival along the floor. The path runs
from the passage's **back end** to that room's mouth (its edge as the split grows it back
out, up to half the room width into the passage: lengths read short by up to that). The back
end is the passage node farthest from the mouth among those *behind* the arrival (their way
to the mouth passes within ``BEHIND`` u of the arrival): the dead end the zone line sits in,
or the arrival itself when nothing lies behind it. The path is the centre-hugging cheapest
path (``tunnel_survey._centre_path``). The **entryway** is the part of it with no fork:
from the arrival it is cut at the first fork ahead (``end`` = ``fork``; a ring of floor
round the path splits into three or more ways on, ``arms``) and the first fork behind
(``back`` = ``fork``), so a cave whose first room is far off keeps only its zone-in's own
passage. It is smoothed and simplified as the tunnel survey does (``tunnel_survey.smooth`` /
``rdp``, tolerance ``EPS`` of the median width).

**Measures**, per entryway:

- *shape*, from the plan turns of ``TURN`` deg or more (signed, from the runs' fitted
  headings, ``tunnel_survey._heading``): none ``straight``; one ``L``; two of opposite hand
  ``Z``, of the same hand ``U``; three or more ``winding``. ``room`` when the arrival is in
  a chamber, ``none`` when its passage reaches no chamber.
- *legs*: the polyline's run lengths (u); *length*: their sum; *turns*: the signed turn
  angles (deg, left positive);
- *width*: p50 (and p10) of twice the distance to the floor's edge along the path;
- *height*: p50 of the headroom over the path (the first solid, non-vertical face more
  than ``MIN_HEAD`` u over the floor), ``-`` where none is within ``MAX_HEAD``;
- *rise*: the path's floor height range (u); a passage rising ``STAIR_RISE`` u or more is
  marked ``+stair``;
- *at*: where the arrival sits along the entryway (0 = the back end, 1 = the mouth);
- *back*: what is at the back end: ``zoneline`` (a WLD zoneline region, ``DRNTP``, over a
  back-end node, or a ``zone_points`` trigger of this zone within ``NEAR_END`` u), ``door``
  (an EQEmu ``doors`` row within ``NEAR_END`` u), ``dead end``, ``fork`` (cut at a fork
  behind the arrival), or ``open`` (the arrival is the back end);
- *end*: ``room`` (the entryway reaches the first room) or ``fork``; *to room*: the whole
  path's length to the first room;
- *room*: the first room's side (u, the square root of its floor area).

Per zone it prints a row per arrival, then the shares of the primary arrivals' shapes and
p10/p50/p90 bands over them, per race group (``RACE``). ``--plots DIR`` draws each zone's
floor near the entryway, the path and the polyline, to ``DIR/<zone>.png``. ``--json FILE``
keeps the rows.

Usage::

    python scripts/entryway_survey.py --eq-path F:\everquest_rof2
    python scripts/entryway_survey.py --zones befallen,guktop --plots %TEMP%\entry

``--eq-path`` defaults to ``$EQ_PATH``.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from analyzer.traverse import AgentModel  # noqa: E402
from dungeon_topology_survey import CELL, LAYER_GAP, Floor, _samples, split  # noqa: E402
from tunnel_survey import _centre_path, _heading, rdp, smooth  # noqa: E402

#: The zones and their resident race group (``race_size_survey.ZONE_RACE`` where it names
#: one; "default" is a human-sized builder: crypts, keeps, castles, temples).
RACE = {
    # Classic
    "befallen": "default", "guktop": "froglok", "gukbottom": "froglok",
    "soldunga": "kobold", "soldungb": "dragon", "unrest": "default", "mistmoore": "default",
    "najena": "default", "crushbone": "orc", "kedge": "default", "permafrost": "goblin",
    "runnyeye": "goblin", "cazicthule": "lizardman", "blackburrow": "gnoll", "paw": "gnoll",
    "highkeep": "default", "hole": "default", "qcat": "default",
    # Kunark
    "kaesora": "iksar", "sebilis": "iksar", "karnor": "iksar", "charasis": "iksar",
    "chardok": "sarnak", "droga": "goblin", "nurga": "goblin", "dalnir": "iksar",
    # Velious
    "kael": "giant", "velketor": "default", "crystal": "default", "frozenshadow": "default",
    # Luclin / PoP-era dungeons on s3d
    "akheva": "default", "grimling": "default", "ssratemple": "default", "vexthal": "default",
    "griegsend": "default", "warrens": "kobold", "necropolis": "dragon",
    # GoD (still .s3d)
    "inktuta": "default", "txevu": "default", "ikkinz": "default", "tacvi": "default",
    "qvic": "default",
    # .eqg
    "anguish": "default", "dranikcatacombsa": "default", "frostcrypt": "default",
    "dragoncrypt": "dragon",
}
EQG = ("anguish", "dranikcatacombsa", "frostcrypt", "dragoncrypt")

#: The front door: the outdoor zone a player walks in from (its zone-in is the primary
#: arrival; the safe point where none is named or it lands on no floor). Runnyeye's is
#: Misty Thicket (the Lake of Ill Omen side is the back door); Lower Guk's is Upper Guk.
FRONT = {
    "befallen": "commons", "guktop": "innothule", "gukbottom": "guktop",
    "soldunga": "lavastorm", "soldungb": "lavastorm", "unrest": "cauldron",
    "mistmoore": "lfaydark", "najena": "lavastorm", "crushbone": "gfaydark",
    "kedge": "cauldron", "permafrost": "everfrost", "runnyeye": "misty",
    "cazicthule": "feerrott", "blackburrow": "qeytoqrg", "paw": "southkarana",
    "highkeep": "highpass", "hole": "paineel", "qcat": "qeynos",
    "kaesora": "fieldofbone", "sebilis": "trakanon", "karnor": "dreadlands",
    "charasis": "overthere", "chardok": "burningwood", "droga": "frontiermtns",
    "nurga": "frontiermtns", "dalnir": "warslikswood", "kael": "eastwastes",
    "velketor": "greatdivide", "crystal": "eastwastes", "frozenshadow": "iceclad",
    "akheva": "maiden", "ssratemple": "thegrey", "vexthal": "umbral",
    "griegsend": "dawnshroud", "warrens": "paineel", "necropolis": "westwastes",
    "frostcrypt": "valdeholm", "txevu": "qvic", "qvic": "txevu",
}

WIDTH = 40.0        # chamber split width (u), step 6's: the least a room's width
ROOM_RATIO = 2.0    # a room is floor at least this many times the passage's width
LOCAL = 12.0        # the passage's width is read within this of the arrival (u, plan)
ROOM_CAP = 2 * WIDTH   # the room width never asks more than this (u)
SNAP = 16.0         # an arrival snaps to floor this near in plan (u)
DROP = 40.0         # and at most this far under it (u)
RISE_OVER = 8.0     # or this far over it (a safe z a few u under the floor)
MIN_PIECE = 60      # snap only to walked pieces of at least this many nodes (960 u2:
                    # kaesora's zone-in temple is a piece of its own, under 200)
SAME = 40.0         # arrivals this near in plan are one (u)
BEHIND = 2 * CELL   # a node is behind the arrival when its way out passes this near it (u)
EPS = 0.35          # polyline tolerance, a share of the median width (tunnel survey's)
TURN = 45.0         # a turn this sharp or sharper counts for the shape (deg)
STAIR_RISE = 12.0   # a passage rising this much is a stair (u, four of our 3 u steps)
MIN_HEAD = 2.0      # headroom: a face at least this over the floor (u)
MAX_HEAD = 200.0    # and at most this (u)
HEAD_PTS = 48       # path points the headroom is read at
NEAR_END = 40.0     # a zone line or door this near the back end stands at it (u, plan)
FORK_ARM = 24.0     # a way on from a fork runs at least this far past the ring's inside (u)
NO_COORD = 999999.0
SHAPES = ("straight", "L", "Z", "U", "winding", "room", "none")

DEFAULT_CONFIG = Path(r"F:\emu\server\eqemu_config.json")
MYSQL = (r"C:\Program Files\MariaDB 10.11\bin\mysql.exe", "mysql")


# ---------------------------------------------------------------------------
# Server data (read only)
# ---------------------------------------------------------------------------

def _query(sql: str, config: Path = DEFAULT_CONFIG):
    exe = next((m for m in MYSQL if shutil.which(m) or Path(m).exists()), None)
    if exe is None or not config.exists():
        return None
    db = json.loads(config.read_text())["server"]["database"]
    env = dict(os.environ, MYSQL_PWD=str(db.get("password", "")))
    try:
        r = subprocess.run([exe, "-h", str(db.get("host", "127.0.0.1")),
                            "-P", str(db.get("port", 3306)), "-u", str(db["username"]),
                            str(db["db"]), "-B", "-N", "-e", sql],
                           capture_output=True, text=True, env=env, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return [line.split("\t") for line in r.stdout.splitlines()]


def server_data(zones, config: Path = DEFAULT_CONFIG) -> dict | None:
    """``{zone: {"safe": [x, y, z] | None, "zone_in": [(src, [x, y, z]), ...],
    "zone_out": [[x, y, z], ...], "doors": [(name, [x, y, z]), ...]}}`` in the server's
    frame, or None when the database can't be read."""
    names = ",".join(f"'{z}'" for z in zones if z.isalnum())
    rows = _query(
        f"SELECT 's', z.short_name, '', z.safe_x, z.safe_y, z.safe_z FROM zone z "
        f"WHERE z.version = 0 AND z.short_name IN ({names}); "
        f"SELECT 'i', z.short_name, p.zone, p.target_x, p.target_y, p.target_z FROM zone_points p "
        f"JOIN zone z ON z.zoneidnumber = p.target_zone_id AND z.version = 0 "
        f"WHERE p.version = 0 AND p.target_instance = 0 AND z.short_name IN ({names}); "
        f"SELECT 'o', p.zone, '', p.x, p.y, p.z FROM zone_points p "
        f"WHERE p.version = 0 AND p.zone IN ({names}); "
        f"SELECT 'd', d.zone, d.name, d.pos_x, d.pos_y, d.pos_z FROM doors d "
        f"WHERE d.version = 0 AND d.zone IN ({names});", config)
    if rows is None:
        return None
    out: dict = {}
    for k, z, src, x, y, zz in rows:
        p = [float(x), float(y), float(zz)]
        a = out.setdefault(z, {"safe": None, "zone_in": [], "zone_out": [], "doors": []})
        if k == "s":
            a["safe"] = p
        elif k == "i":
            if max(abs(v) for v in p) < NO_COORD - 1 and src != z:
                a["zone_in"].append((src, p))
        elif k == "o":
            if any(abs(v) > 0.5 for v in p[:2]) and max(abs(v) for v in p) < NO_COORD - 1:
                a["zone_out"].append(p)
        else:
            a["doors"].append((src, p))
    return out


def arrivals(data: dict) -> list:
    """``[(label, server xyz), ...]``: the safe point first, then each zone-in from another
    zone not within ``SAME`` u of one already kept."""
    out = []
    if data.get("safe") is not None:
        out.append(("safe", list(data["safe"])))
    for src, p in data.get("zone_in", []):
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > SAME for _, q in out):
            out.append((f"from {src}", list(p)))
    return out


def front_door(zone: str, data: dict, arr: list) -> int | None:
    """Index in ``arr`` of the zone's front door: the zone-in from ``FRONT[zone]`` nearest
    the safe point (several zone lines from one zone land in different places), or the
    arrival it was merged into; None when the zone has no front door named or none lands."""
    src = FRONT.get(zone)
    pts = [p for s, p in data.get("zone_in", []) if s == src]
    if not pts or not arr:
        return None
    safe = data.get("safe") or pts[0]
    p = min(pts, key=lambda q: math.hypot(q[0] - safe[0], q[1] - safe[1]))
    return int(np.argmin([math.hypot(q[0] - p[0], q[1] - p[1]) for _, q in arr]))


def room_width(floor: Floor, k: int) -> float:
    """The chamber width for an arrival at node ``k``: ``ROOM_RATIO`` times the passage's
    width there (the widest floor within ``LOCAL`` u in plan, on its level), never under
    ``WIDTH`` nor over ``ROOM_CAP`` (an arrival standing in a room, its floor already that
    wide, is in that room), rounded up to a raster cell so near arrivals share one split."""
    near = (np.hypot(*(floor.xy - floor.xy[k]).T) <= LOCAL) & (np.abs(floor.z - floor.z[k]) < 8.0)
    w0 = float((2 * floor.dist[near]).max())
    return min(ROOM_CAP, max(WIDTH, CELL * math.ceil(ROOM_RATIO * w0 / CELL)))


def to_mesh(p, swap: bool) -> np.ndarray:
    return np.array([p[1], p[0], p[2]] if swap else [p[0], p[1], p[2]], float)


# ---------------------------------------------------------------------------
# Floor
# ---------------------------------------------------------------------------

class AllFloor(Floor):
    """``dungeon_topology_survey.Floor`` with every walked piece kept (the arrival's need
    not be the largest), and each node's piece and that piece's size."""

    def __init__(self, tris: np.ndarray, agent: AgentModel):
        pts = _samples(tris, CELL / 2)
        ij = np.floor(pts[:, :2] / CELL).astype(np.int64)
        order = np.lexsort((pts[:, 2], ij[:, 1], ij[:, 0]))
        ij, z = ij[order], pts[order, 2]
        new_col = np.ones(len(z), bool)
        new_col[1:] = (ij[1:] != ij[:-1]).any(1)
        new_node = new_col.copy()
        new_node[1:] |= (z[1:] - z[:-1]) > LAYER_GAP
        node = np.cumsum(new_node) - 1
        n = int(node[-1]) + 1
        self.ij = ij[new_node]
        self.z = np.bincount(node, z, n) / np.bincount(node, None, n)
        self.xy = (self.ij + 0.5) * CELL
        self.n = n
        cols: dict = defaultdict(list)
        for k, (ci, cj) in enumerate(self.ij):
            cols[(int(ci), int(cj))].append(k)
        tan = math.tan(math.radians(agent.walkable_slope_deg))
        rows, colz, wts = [], [], []
        nbrs = [(di, dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
        for k, (ci, cj) in enumerate(self.ij):
            for di, dj in nbrs:
                d = math.hypot(di, dj) * CELL
                lim = agent.max_step_up + d * tan
                best = None
                for m in cols.get((int(ci) + di, int(cj) + dj), ()):
                    dz = abs(self.z[m] - self.z[k])
                    if dz <= lim and (best is None or dz < best[1]):
                        best = (m, dz)
                if best is not None:
                    rows.append(k)
                    colz.append(best[0])
                    wts.append(d)
        g = coo_matrix((wts, (rows, colz)), shape=(n, n)).tocsr()
        self.graph = g.maximum(g.T)
        _, self.piece = connected_components(self.graph, directed=False)
        self.piece_size = np.bincount(self.piece)[self.piece]
        self.boundary = np.diff(self.graph.indptr) < 8
        dist = dijkstra(self.graph, directed=False,
                        indices=np.nonzero(self.boundary)[0], min_only=True)
        self.dist = dist + CELL / 2


def snap(floor: Floor, p: np.ndarray, min_piece: int = MIN_PIECE):
    """The floor node under arrival ``p`` (mesh frame) and its score (plan distance plus
    the height off), or (None, inf)."""
    d = np.hypot(*(floor.xy - p[:2]).T)
    dz = p[2] - floor.z
    big = getattr(floor, "piece_size", np.full(floor.n, floor.n)) >= min_piece
    ok = (d <= SNAP) & (dz <= DROP) & (dz >= -RISE_OVER) & big
    if not ok.any():
        return None, math.inf
    score = d + np.where(dz >= 0, 0.25 * dz, 2.0 * -dz)
    score[~ok] = np.inf
    k = int(np.argmin(score))
    return k, float(score[k])


# ---------------------------------------------------------------------------
# The walk
# ---------------------------------------------------------------------------

def _sub(floor: Floor, nodes: np.ndarray):
    return floor.graph[nodes][:, nodes]


def signed_turns(path: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """Signed turn (deg, left positive) between consecutive runs of the polyline."""
    ang = np.array([_heading(path, i, j) for i, j in zip(keep, keep[1:])])
    return np.degrees((np.diff(ang) + np.pi) % (2 * np.pi) - np.pi)


def shape_of(turns, turn: float = TURN) -> str:
    t = [a for a in turns if abs(a) >= turn]
    if not t:
        return "straight"
    if len(t) == 1:
        return "L"
    if len(t) == 2:
        return "Z" if t[0] * t[1] < 0 else "U"
    return "winding"


def arms(floor: Floor, k: int, r_in: float, r_out: float) -> int:
    """How many ways lead on from node ``k``: the pieces of the floor ring between ``r_in``
    and ``r_out`` u (along the floor) round it that reach its outer edge. A passage gives 2,
    a dead end 1, a fork 3 or more; a niche shallower than the ring is not a way."""
    d = dijkstra(floor.graph, directed=False, indices=k, limit=r_out + CELL)
    ring = np.nonzero(np.isfinite(d) & (d > r_in))[0]
    if not len(ring):
        return 0
    _, lab = connected_components(_sub(floor, ring), directed=False)
    far = d[ring] >= r_out - 1.5 * CELL
    return len(set(lab[far].tolist()))


def first_fork(floor: Floor, path: np.ndarray, start: int = 0) -> int | None:
    """The first index of ``path`` from ``start`` on where the passage forks (``arms`` >= 3
    with the ring sized by the local width), or None."""
    xy = floor.xy[path]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    for i in range(start, len(path)):
        w = 2 * floor.dist[path[i]]
        r_in = max(w, 2 * CELL)
        r_out = r_in + max(w, FORK_ARM)
        if arc[i] - arc[start] < r_out or arc[-1] - arc[i] < r_in:
            continue
        if arms(floor, int(path[i]), r_in, r_out) >= 3:
            return i
    return None


def walk(floor: Floor, chamber: np.ndarray, a: int) -> dict:
    """The entryway from node ``a`` (see the module doc): its path (floor nodes, back end
    first), the arrival's place on it, the first room, and whether a dead end is behind."""
    if chamber[a] >= 0:
        return {"shape": "room", "room_id": int(chamber[a])}
    passage = chamber < 0
    pidx = np.nonzero(passage & (floor.piece == floor.piece[a]))[0] \
        if hasattr(floor, "piece") else np.nonzero(passage)[0]
    sub = _sub(floor, pidx)
    _, lab = connected_components(sub, directed=False)
    local = {int(n): i for i, n in enumerate(pidx)}
    nodes = pidx[lab == lab[local[a]]]
    loc = {int(n): i for i, n in enumerate(nodes)}
    g = _sub(floor, nodes)
    # Contacts: passage nodes with a chamber neighbour, per chamber.
    gc = floor.graph[nodes].tocoo()
    nb = gc.col
    ch = chamber[nb]
    contacts: dict = defaultdict(set)
    for r, c in zip(gc.row[ch >= 0], ch[ch >= 0]):
        contacts[int(c)].add(int(r))
    if not contacts:
        return {"shape": "none"}
    ai = loc[a]
    d_a = dijkstra(g, directed=False, indices=ai)
    first = min(contacts, key=lambda c: min(d_a[list(contacts[c])]))
    mouth = np.array(sorted(contacts[first]))
    if not np.isfinite(d_a[mouth]).any():
        return {"shape": "none"}
    d_room = dijkstra(g, directed=False, indices=mouth, min_only=True)
    behind = np.isfinite(d_a) & (d_a + d_room[ai] <= d_room + BEHIND)
    cand = np.nonzero(behind)[0]
    back = int(cand[np.argmax(d_room[cand])]) if len(cand) else ai
    path = _centre_path(floor, nodes, np.array([back]), mouth)
    if path is None:
        return {"shape": "none"}
    return {"path": path, "arrival": a, "room_id": first, "back": int(nodes[back]),
            "rooms_touched": len(contacts), "back_is_arrival": d_a[back] <= BEHIND}


def headroom(tris: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """Headroom over each floor point: the nearest solid face over it, more than
    ``MIN_HEAD`` u up and at most ``MAX_HEAD`` (NaN where none)."""
    out = np.full(len(pts), np.nan)
    lo, hi = tris[:, :, :2].min(1), tris[:, :, :2].max(1)
    for k, p in enumerate(pts):
        sel = np.nonzero((lo[:, 0] <= p[0]) & (hi[:, 0] >= p[0]) &
                         (lo[:, 1] <= p[1]) & (hi[:, 1] >= p[1]))[0]
        if not len(sel):
            continue
        t = tris[sel]
        x1, y1 = t[:, 0, 0], t[:, 0, 1]
        x2, y2 = t[:, 1, 0], t[:, 1, 1]
        x3, y3 = t[:, 2, 0], t[:, 2, 1]
        det = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        good = np.abs(det) > 1e-9
        det = np.where(good, det, 1.0)
        l1 = ((y2 - y3) * (p[0] - x3) + (x3 - x2) * (p[1] - y3)) / det
        l2 = ((y3 - y1) * (p[0] - x3) + (x1 - x3) * (p[1] - y3)) / det
        l3 = 1 - l1 - l2
        inside = good & (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        z = l1 * t[:, 0, 2] + l2 * t[:, 1, 2] + l3 * t[:, 2, 2]
        up = z[inside] - p[2]
        up = up[(up > MIN_HEAD) & (up <= MAX_HEAD)]
        if len(up):
            out[k] = up.min()
    return out


def measure(floor: Floor, chamber: np.ndarray, w: dict, roof_tris: np.ndarray = None,
            zoneline_nodes: np.ndarray = None, zone_out=(), doors=()) -> dict:
    """The measures of an entryway ``w`` (from :func:`walk`)."""
    if "path" not in w:
        return {"shape": w["shape"],
                "room": float(math.sqrt((chamber == w["room_id"]).sum()) * CELL)
                if "room_id" in w else float("nan")}
    path = w["path"]
    full = np.linalg.norm(np.diff(floor.xy[path], axis=0), axis=1).sum()
    ka = int(np.argmin(np.hypot(*(floor.xy[path] - floor.xy[w["arrival"]]).T)))
    fork = first_fork(floor, path, ka)
    if fork is not None:
        path = path[:fork + 1]
    # Behind the arrival too: a passage that forks behind it is the dungeon's, not the
    # zone-in's dead end, and the entryway starts at that fork.
    rev = first_fork(floor, path[:ka + 1][::-1], 0)
    behind_fork = rev is not None
    if behind_fork:
        cut = ka - rev
        path = path[cut:]
        ka -= cut
    xy = smooth(floor.xy[path])
    width = 2 * floor.dist[path]
    eps = max(CELL, EPS * float(np.median(width)))
    keep = rdp(xy, eps)
    line = xy[keep]
    legs = np.linalg.norm(np.diff(line, axis=0), axis=1)
    turns = signed_turns(xy, keep) if len(keep) > 2 else np.zeros(0)
    z = floor.z[path]
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    out = {
        "end": "room" if fork is None else "fork",
        "to_room": float(full),
        "shape": shape_of(turns),
        "shape_60": shape_of(turns, 60.0),
        "legs": [round(float(v), 1) for v in legs],
        "turns": [round(float(v)) for v in turns],
        "length": float(legs.sum()),
        "width": float(np.median(width)), "width_p10": float(np.percentile(width, 10)),
        "rise": float(z.max() - z.min()),
        "at": float(arc[ka] / arc[-1]) if arc[-1] > 0 else 0.0,
        "room": float(math.sqrt((chamber == w["room_id"]).sum()) * CELL),
        "rooms_touched": w["rooms_touched"],
        "line": line.tolist(), "smoothed": xy,
    }
    if roof_tris is not None and len(roof_tris):
        pick = np.unique(np.linspace(0, len(path) - 1, min(HEAD_PTS, len(path))).astype(int))
        h = headroom(roof_tris, np.c_[floor.xy[path[pick]], floor.z[path[pick]]])
        out["height"] = float(np.nanmedian(h)) if np.isfinite(h).any() else float("nan")
    else:
        out["height"] = float("nan")
    b = w["back"]
    bxy = floor.xy[b]
    near_back = np.hypot(*(floor.xy - bxy).T) <= NEAR_END
    if behind_fork:
        back = "fork"
    elif w["back_is_arrival"]:
        back = "open"
    elif zoneline_nodes is not None and (zoneline_nodes & near_back).any():
        back = "zoneline"
    elif any(math.hypot(*(np.asarray(p[:2]) - bxy)) <= NEAR_END for p in zone_out):
        back = "zoneline"
    elif any(math.hypot(*(np.asarray(p[:2]) - bxy)) <= NEAR_END for _, p in doors):
        back = "door"
    else:
        back = "dead end"
    out["back"] = back
    on_path = [n for n, p in doors
               if np.hypot(*(floor.xy[path] - np.asarray(p[:2])).T).min() <= 16.0]
    out["doors"] = on_path
    return out


# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------

def load_zone(eq_path: Path, zone: str):
    import stair_survey as ss
    if zone in EQG or not (eq_path / f"{zone}.s3d").exists():
        import stair_well_survey as sw
        return sw.load_eqg_placed(eq_path, zone)[0]
    return ss.load_s3d(eq_path, zone)


def zoneline_mask(eq_path: Path, zone: str, floor: Floor) -> np.ndarray | None:
    """Floor nodes inside a WLD zoneline region (``DRNTP``), 3 u over the floor."""
    if not (eq_path / f"{zone}.s3d").exists():
        return None
    from site_survey import region_of, regions
    nodes, kinds = regions(eq_path, zone)
    zl = [r for r, k in kinds.items() if k == "zoneline"]
    if nodes is None or not zl:
        return np.zeros(floor.n, bool)
    return np.isin(region_of(nodes, np.c_[floor.xy, floor.z + 3.0]), zl)


def survey_zone(eq_path: Path, zone: str, data: dict, agent: AgentModel) -> dict:
    import stair_survey as ss
    z = load_zone(eq_path, zone)
    isfloor, _slope, _area = ss.floor_info(z)
    tri = z.verts[z.faces]
    floor = AllFloor(tri[isfloor], agent)
    chamber, _ = split(floor, WIDTH)
    n = ss._normals(z.verts, z.faces)
    nz = np.abs(n[:, 2]) / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    roof = tri[~z.passable & (nz > 0.17)]
    arr = arrivals(data)
    # The frame: the server's x/y swapped onto the mesh (the WLD's) or not.
    best = None
    for swap in (True, False):
        sc = [snap(floor, to_mesh(p, swap))[1] for _, p in arr]
        tot = sum(min(s, 100.0) for s in sc)
        if best is None or tot < best[0]:
            best = (tot, swap)
    swap = best[1]
    zl = zoneline_mask(eq_path, zone, floor)
    zone_out = [to_mesh(p, swap) for p in data.get("zone_out", [])]
    doors = [(nm, to_mesh(p, swap)) for nm, p in data.get("doors", [])]
    splits = {WIDTH: chamber}
    rows = []
    for i, (label, p) in enumerate(arr):
        k, sc = snap(floor, to_mesh(p, swap))
        row = {"zone": zone, "race": RACE.get(zone, "default"), "arrival": label,
               "server": [round(v, 1) for v in p], "_i": i}
        if k is None:
            row["shape"] = "off floor"
            rows.append(row)
            continue
        width = room_width(floor, k)
        if width not in splits:
            splits[width] = split(floor, width)[0]
        ch = splits[width]
        w = walk(floor, ch, k)
        m = measure(floor, ch, w, roof, zl, zone_out, doors)
        row.update({key: v for key, v in m.items() if key not in ("smoothed",)})
        row["room_width"] = width
        row["_smoothed"] = m.get("smoothed")
        row["_node"] = k
        row["_chamber"] = ch
        rows.append(row)
    pi = front_door(zone, data, arr)
    primary = next((r for r in rows if r["_i"] == pi and r["shape"] != "off floor"), None) \
        if pi is not None else None
    if primary is None:
        primary = next((r for r in rows if r["shape"] != "off floor"), None)
    if primary is not None:
        primary["primary"] = True
    return {"zone": zone, "frame": "swap" if swap else "as is", "rows": rows,
            "floor": floor, "chamber": chamber}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _p(v, qs=(10, 50, 90)) -> str:
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if not len(v):
        return "-"
    return "/".join(f"{np.percentile(v, q):.0f}" for q in qs)


def row_text(r: dict) -> str:
    if "legs" not in r:
        extra = f" room {r['room']:.0f}" if np.isfinite(r.get("room", np.nan)) else ""
        return f"  {r['zone']:<16} {r['arrival']:<20} {r['shape']}{extra}"
    stair = "+stair" if r["rise"] >= STAIR_RISE else ""
    legs = "/".join(f"{v:.0f}" for v in r["legs"])
    turns = ",".join(f"{v:+d}" for v in r["turns"]) or "-"
    h = f"{r['height']:.0f}" if np.isfinite(r["height"]) else "-"
    return (f"  {r['zone']:<16} {r['arrival']:<20} {r['shape'] + stair:<14} "
            f"len {r['length']:4.0f}  legs {legs:<22} turns {turns:<16} "
            f"w {r['width']:3.0f} ({r['width_p10']:.0f})  h {h:>3}  rise {r['rise']:3.0f}  "
            f"at {r['at']:.2f}  back {r['back']:<9} end {r['end']:<4} "
            f"to room {r['to_room']:4.0f} room {r['room']:.0f}"
            + (f"  doors {','.join(r['doors'])}" if r.get("doors") else ""))


def summary(rows: list) -> list:
    prim = [r for r in rows if r.get("primary")]
    lines = [f"\nPrimary arrivals: {len(prim)} zones"]
    for s in SHAPES:
        k = sum(r["shape"] == s for r in prim)
        if k:
            lines.append(f"  {s:<9} {k:3d}  {100 * k / len(prim):3.0f} %")
    walked = [r for r in prim if "legs" in r]
    lines.append("  counting only turns of 60 deg or more: " + ", ".join(
        f"{s} {sum(r.get('shape_60', r['shape']) == s for r in prim)}" for s in SHAPES))
    lines.append(f"  with +stair:{sum(r['rise'] >= STAIR_RISE for r in walked)}")
    lines.append(f"  back end: " + ", ".join(
        f"{b} {sum(r['back'] == b for r in walked)}"
        for b in ("zoneline", "door", "dead end", "open", "fork")))
    lines.append(f"  far end: " + ", ".join(
        f"{e} {sum(r['end'] == e for r in walked)}" for e in ("room", "fork")))
    lines.append("\nBands over the walked primaries (p10/p50/p90):")
    for key in ("length", "to_room", "width", "height", "rise", "room"):
        lines.append(f"  {key:<8} {_p([r[key] for r in walked])}")
    at = np.array([r["at"] for r in walked])
    lines.append(f"  at       " + "/".join(f"{np.percentile(at, q):.2f}" for q in (10, 50, 90))
                 if len(at) else "  at       -")
    lines.append(f"  shape by race: " + "; ".join(
        f"{race} " + ",".join(r["shape"] for r in prim if r["race"] == race)
        for race in sorted({r["race"] for r in prim})))
    legs = [v for r in walked for v in r["legs"]]
    lines.append(f"  leg      {_p(legs)}  ({len(legs)} legs)")
    turns = [abs(v) for r in walked for v in r["turns"] if abs(v) >= TURN]
    lines.append(f"  turn     {_p(turns)}  ({len(turns)} turns >= {TURN:.0f} deg)")
    by = defaultdict(list)
    for r in walked:
        by[r["race"]].append(r)
    lines.append("\nPer race (n: length, width, height p10/p50/p90):")
    for race, rs in sorted(by.items()):
        lines.append(f"  {race:<10} {len(rs):2d}: {_p([r['length'] for r in rs]):<12} "
                     f"{_p([r['width'] for r in rs]):<10} {_p([r['height'] for r in rs])}")
    return lines


def plot(res: dict, out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    floor = res["floor"]
    pts = [r for r in res["rows"] if r.get("_node") is not None]
    if not pts:
        return
    fig, axes = plt.subplots(1, len(pts), figsize=(7 * len(pts), 7), dpi=80, squeeze=False)
    for ax, r in zip(axes[0], pts):
        chamber = r["_chamber"]
        c = floor.xy[r["_node"]]
        near = (np.abs(floor.xy - c) <= 260).all(1) & (np.abs(floor.z - floor.z[r["_node"]]) < 60)
        ax.scatter(*floor.xy[near].T, s=5, marker="s", linewidths=0,
                   c=np.where(chamber[near] >= 0, "#e8c48a", "#bbbbbb"))
        if r.get("_smoothed") is not None:
            ax.plot(*np.asarray(r["_smoothed"]).T, color="tab:blue", lw=1)
            ax.plot(*np.asarray(r["line"]).T, color="tab:red", lw=2, marker="o", ms=4)
        ax.plot(*c, "k*", ms=14)
        ax.set_aspect("equal")
        ax.set_title(f"{res['zone']} {r['arrival']}: {r['shape']}")
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eq-path", type=Path, default=os.environ.get("EQ_PATH"))
    ap.add_argument("--zones", default=",".join(RACE))
    ap.add_argument("--plots", type=Path, help="write <zone>.png here")
    ap.add_argument("--json", type=Path, help="write the rows here")
    args = ap.parse_args(argv)
    if args.eq_path is None:
        ap.error("--eq-path or $EQ_PATH is required")
    zones = [z for z in args.zones.split(",") if z]
    data = server_data(zones)
    if data is None:
        print("the EQEmu database can't be read: no arrivals, nothing to walk")
        return 1
    agent = AgentModel()
    rows = []
    for zone in zones:
        if not ((args.eq_path / f"{zone}.s3d").exists() or (args.eq_path / f"{zone}.eqg").exists()):
            print(f"  {zone:<16} not in the install")
            continue
        if zone not in data or not arrivals(data[zone]):
            print(f"  {zone:<16} no arrival in the database")
            continue
        try:
            res = survey_zone(args.eq_path, zone, data[zone], agent)
        except Exception as e:  # noqa: BLE001 - report the zone and go on
            print(f"  {zone:<16} failed: {type(e).__name__}: {e}")
            continue
        print(f"{zone} (frame {res['frame']}):", flush=True)
        for r in res["rows"]:
            print(("* " if r.get("primary") else "  ") + row_text(r)[2:], flush=True)
        if args.plots:
            plot(res, args.plots / f"{zone}.png")
        rows += res["rows"]
    for line in summary(rows):
        print(line)
    if args.json:
        keep = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
        args.json.write_text(json.dumps(keep, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
