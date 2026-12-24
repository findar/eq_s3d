"""A texture's structure, as numbers: which piece (stone, brick, slab, board) each pixel
belongs to, where the pixel sits in its piece, and how far it is from the piece's edge.

The brief writes it (``brief.write_brief``, ``structure/<material>.npz``) so that an art tool can
draw a texture's joints itself, exactly where the mesh expects them, and need not trust an image
model to keep them straight. It is geometry only: no bevel, light, colour or mark. How a
texture is shaded is the art tool's business, and nothing here stores a setting for it.

Two families are their shapes and no more (a wall of bones, a trim's profile), so for those
alone the file also carries the placeholder's own height (``RELIEF``, step 480): a guide to the
forms, not a demand.

Each family's structure comes from the same layout call its painter makes, with the recipe's own
numbers, so the joints given are the placeholder picture's joints. A family whose painter lays no
pieces, or whose layout isn't read out yet, gives ``None``.
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np

from .painters import SIZE, bond_layout, cells, seed_for

#: The arrays of a structure file, in the order they are written.
ARRAYS = ("piece", "dx", "dy", "piece_w", "piece_h", "edge", "joint", "carved")
#: What a vault of mouldings adds, written after ``ARRAYS`` (step 479): where its ribs or rails
#: and its bosses are. No other texture has them.
MOULDINGS = ("rib", "boss", "rib_w", "rib_foot", "boss_r")
#: What a wall of bones and a trim add, written last (step 480): the placeholder's own height
#: (0 at the ground, 1 at the highest point), what each pixel is, and where a bone is hollow.
#: No other texture has them.
RELIEF = ("relief", "kind", "hole")
#: ``kind``'s values.
GROUND, SKULL, BONE, STONE, WOOD = 0, 1, 2, 3, 4


def _bonded(bond: str, block, joint: float) -> Dict[str, np.ndarray]:
    ids, dx, dy, edge, width, height = bond_layout(bond, *block)
    return {"piece": ids, "dx": dx, "dy": dy, "piece_w": width, "piece_h": height, "edge": edge,
            "joint": joint}


def _bond_name(bond: Any) -> str:
    # ``painters.ashlar``: True is a running bond, False a stack bond, else the pattern's name.
    return "running" if bond in (True, None) else "stack" if bond is False else bond


def _blocks(params: Dict[str, Any], seed: int = 0) -> Dict[str, np.ndarray]:
    """Dressed stone or brick (``painters.stone._blocks``), and a doorway frame's strips
    (``painters.stone._as_frame``): each strip the first course of a stack-bond field of that
    strip's stones, the rest of the tile jamb stone."""
    joint = float(params["joint"])
    fr = params.get("frame")
    if not fr:
        return _bonded(_bond_name(params.get("bond")), params["block"], joint)
    along, band = fr["along"], fr["band"]
    out = _bonded("stack", [along, band], joint)
    for k, (name, (y0, y1)) in enumerate(sorted(fr["strips"].items())):
        block = [along, float(y1 - y0)] if name == "quoin" else [along, band]
        strip = _bonded("stack", block, joint)
        strip["piece"] = strip["piece"] + (k + 1) * SIZE * SIZE     # its own stones, not the field's
        for key in ("piece", "dx", "dy", "piece_w", "piece_h", "edge"):
            out[key] = np.array(out[key])
            out[key][y0:y1] = strip[key][0:y1 - y0]
    return out


def _irregular(n: int, seed: int, joint: float) -> Dict[str, np.ndarray]:
    """Irregular stones (``painters.stone._slabs``, layout ``natural``): the recipe's own random
    cells, drawn first from a new generator as the painter draws them. A stone's ``dx`` and ``dy``
    run from the top left corner of the box round it, worked out across the tile's edge, so a
    stone cut by the edge is one stone."""
    f1, f2, owner = cells(int(n), np.random.default_rng(seed), relax=2)
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)
    out = {"piece": owner, "edge": (f2 - f1) / 2, "joint": joint}
    count = int(owner.max()) + 1
    for key, pos in (("dx", x), ("dy", y)):
        # Each stone's centre as a circular mean, then each pixel's wrapped offset from it.
        ang = pos / SIZE * 2 * np.pi
        cs = np.bincount(owner.ravel(), np.cos(ang).ravel(), count)
        sn = np.bincount(owner.ravel(), np.sin(ang).ravel(), count)
        centre = (np.arctan2(sn, cs) / (2 * np.pi) * SIZE) % SIZE
        off = (pos - centre[owner] + SIZE / 2) % SIZE - SIZE / 2
        lo = np.full(count, np.inf)
        hi = np.full(count, -np.inf)
        np.minimum.at(lo, owner.ravel(), off.ravel())
        np.maximum.at(hi, owner.ravel(), off.ravel())
        out[key] = off - lo[owner]
        out["piece_w" if key == "dx" else "piece_h"] = (hi - lo)[owner] + 1
    return out


def _flagstone(params: Dict[str, Any], seed: int) -> Optional[Dict[str, np.ndarray]]:
    """Paving (``painters.stone.flagstone``): slabs laid in a bond, or irregular stones."""
    joint = float(params["joint"])
    if params.get("layout", "natural") == "natural":
        return _irregular(params["cells"], seed, joint)
    return _bonded(params["layout"], params["slab"], joint)


def _cobble(params: Dict[str, Any], seed: int) -> Optional[Dict[str, np.ndarray]]:
    """Cobbles or setts (``painters.stone.cobble``), whose gaps are drawn where the distance to a
    stone's edge is under three quarters of ``joint``."""
    joint = float(params["joint"]) * 1.5
    if params.get("layout", "natural") == "natural":
        return _irregular(params["cells"], seed, joint)
    return _bonded(params["layout"], params.get("sett", [32, 20]), joint)


def _vault(params: Dict[str, Any], seed: int) -> Optional[Dict[str, np.ndarray]]:
    """A vault's bricks or courses (``painters.crafted.vault``): a barrel vault in a running
    bond, a herringbone or coursed blocks, and a corbelled vault's courses. A ribbed or coffered
    vault is mouldings over pieces (``_ribbed``, ``_coffered``). A herringbone brick lies on a
    slant: its ``dx`` and ``dy`` run along its own length and width."""
    from .painters.crafted import _p
    p = _p("vault", params)
    if p["layout"] == "corbel":
        return _bonded("running", [72, 32], 5.0)
    if p["layout"] == "rib":
        return _ribbed()
    if p["layout"] == "coffered":
        return _coffered()
    if p["layout"] != "barrel":
        return None
    if p["bond"] == "running":
        # ``painters.crafted._running_bond(*block)``
        return _bonded("running", [int(v) for v in p["block"]], 3.6)
    if p["bond"] != "herringbone":
        return _bonded("running", [72, 32], 3.6)
    # ``painters.crafted._herringbone``, with the offsets it works out and doesn't return.
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    across_n = 6
    c = SIZE / (np.sqrt(2) * across_n)
    a, b = (x - y) / (np.sqrt(2) * c), (x + y) / (np.sqrt(2) * c)
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    fa, fb = a - i, b - j
    k = (i - j) % 4
    horiz = k < 2
    bi = np.where(horiz, np.where(k == 0, i, i - 1), i)
    bj = np.where(horiz, j, np.where(k == 3, j, j - 1))
    along = np.where(horiz, np.where(k == 0, fa, 1 + fa), np.where(k == 3, fb, 1 + fb))
    across = np.where(horiz, fb, fa)
    period = 2 * across_n
    ids = (((bi + bj) % period) * period + (bi - bj) % period) * 2 + horiz
    full = np.ones((SIZE, SIZE), np.float32)
    return {"piece": ids, "dx": c * along, "dy": c * across, "piece_w": full * 2 * c, "piece_h": full * c,
            "edge": c * np.minimum(np.minimum(along, 2 - along), np.minimum(across, 1 - across)), "joint": 3.6}


def _ribbed() -> Dict[str, np.ndarray]:
    """A ribbed vault (``painters.crafted.vault``, layout ``rib``): ribs across each 128 px bay
    and along its edges, a boss where the diagonals cross, and between the ribs a web laid in
    12 px courses whose joint is the first two rows of each. The pieces are the web's courses,
    given under the ribs too; ``rib`` and ``boss`` say where the mouldings lie over them."""
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    u, v = (x % 128) - 64, (y % 128) - 64
    diag = np.minimum(np.abs(u - v), np.abs(u + v)) / np.sqrt(2)
    rib = np.minimum(diag, np.minimum(64 - np.abs(u), 64 - np.abs(v)))
    pitch = 12
    course = (y // pitch).astype(int)
    # The joint's rows are y % 12 in (0, 1): its middle is one pixel below each course's top.
    # The last course is cut short by the tile, so the distance is taken round the tile.
    lines = np.arange(0, SIZE, pitch, dtype=np.float32) + 1.0
    edge = np.abs((y[..., None] + 0.5 - lines + SIZE / 2) % SIZE - SIZE / 2).min(axis=-1)
    full = np.ones((SIZE, SIZE), np.float32)
    return {"piece": course, "dx": x, "dy": y - course * pitch, "piece_w": full * SIZE, "piece_h": full * pitch,
            "edge": edge, "joint": 2.0, "rib": rib, "boss": np.hypot(u, v), "rib_w": 7.0, "rib_foot": 14.0,
            "boss_r": 9.0}


def _coffered() -> Dict[str, np.ndarray]:
    """A coffered vault (``painters.crafted.vault``, layout ``coffered``): 64 px coffers, each
    one piece with no joint, a rail along each coffer's border stepping down to a sunk field,
    and a rosette at the coffer's middle. ``rib`` is the distance in from the border."""
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    u, v = (x % 64) - 32, (y % 64) - 32
    inset = 32 - np.maximum(np.abs(u), np.abs(v))
    full = np.ones((SIZE, SIZE), np.float32)
    return {"piece": (y // 64).astype(int) * (SIZE // 64) + (x // 64).astype(int), "dx": x % 64, "dy": y % 64,
            "piece_w": full * 64, "piece_h": full * 64, "edge": inset, "joint": 0.0, "rib": inset,
            "boss": np.hypot(u, v), "rib_w": 5.0, "rib_foot": 13.0, "boss_r": 6.0}


def _polished(params: Dict[str, Any], seed: int = 0) -> Optional[Dict[str, np.ndarray]]:
    """Polished slabs laid in a bond (``painters.crafted.polished``), which draws a one-pixel
    joint where ``edge`` is under 1; one unbroken sheet has no pieces."""
    from .painters.crafted import _p
    p = _p("polished", params)
    if not p["layout"]:
        return None
    return _bonded(p["layout"], p["block"], 2.0)


def _timber(params: Dict[str, Any], seed: int = 0) -> Optional[Dict[str, np.ndarray]]:
    """A deck's boards (``painters.crafted.timber``, form ``deck``): one board a row, its butt
    joint stepped a fraction of the tile further along in each row."""
    from .painters.crafted import _p
    p = _p("timber", params)
    if p["form"] != "deck":
        return None
    n = int(p["stagger"])
    rows = 2 * n if 2 * n * 24 <= SIZE else n
    w = SIZE / rows
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    plank = np.minimum((y / w).astype(int), rows - 1)
    along = (x - (plank % n) * SIZE / n) % SIZE             # 0 at this row's butt joint
    across = y - plank * w
    edge = np.minimum(np.minimum(along, SIZE - along), np.minimum(across, w - across))
    return {"piece": plank.astype(np.int64), "dx": along, "dy": across,
            "piece_w": np.full((SIZE, SIZE), SIZE, np.float32), "piece_h": np.full((SIZE, SIZE), w, np.float32),
            "edge": edge, "joint": 2.0}


def _planks(params: Dict[str, Any], seed: int = 0) -> Dict[str, np.ndarray]:
    """Floor boards (``painters.natural.planks``): two boards a row, half a tile long, their butt
    joints stepped along from row to row. The painter draws a row's seam just under its top
    line; here a board's edge is the middle of that seam."""
    n = int(params.get("stagger", 3))
    rows = n * max(1, round(SIZE / params["width"] / n))
    h, seam = SIZE / rows, float(params["seam"])
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    yb = (y + h / 2 - seam / 2) % SIZE
    board = (yb // h).astype(int) % rows
    dy = yb - (yb // h) * h
    joints = (np.arange(rows) % n) * (SIZE / 2 / n) + SIZE / (8 * n)
    rel = (x - joints[board]) % SIZE
    dx = rel % (SIZE / 2)
    full = np.ones((SIZE, SIZE), np.float32)
    return {"piece": board * 2 + (rel < SIZE / 2), "dx": dx, "dy": dy, "piece_w": full * SIZE / 2,
            "piece_h": full * h, "edge": np.minimum(np.minimum(dx, SIZE / 2 - dx), np.minimum(dy, h - dy)),
            "joint": seam}


def _boxed(piece: np.ndarray, whole=(0,)) -> Dict[str, np.ndarray]:
    """Each pixel's place in the box round its piece, and the box's size, worked out across the
    tile's edge (as ``_irregular`` does). A piece in *whole* is the tile itself."""
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)
    count = int(piece.max()) + 1
    out = {}
    for key, pos in (("dx", x), ("dy", y)):
        ang = pos / SIZE * 2 * np.pi
        cs = np.bincount(piece.ravel(), np.cos(ang).ravel(), count)
        sn = np.bincount(piece.ravel(), np.sin(ang).ravel(), count)
        centre = (np.arctan2(sn, cs) / (2 * np.pi) * SIZE) % SIZE
        off = (pos - centre[piece] + SIZE / 2) % SIZE - SIZE / 2
        lo = np.full(count, np.inf)
        hi = np.full(count, -np.inf)
        np.minimum.at(lo, piece.ravel(), off.ravel())
        np.maximum.at(hi, piece.ravel(), off.ravel())
        size = (hi - lo)[piece] + 1
        for w in whole:
            off, size = np.where(piece == w, pos, off), np.where(piece == w, SIZE, size)
            lo[w] = 0
        out[key] = off - lo[piece]
        out["piece_w" if key == "dx" else "piece_h"] = size
    return out


def _to_edge(piece: np.ndarray) -> np.ndarray:
    """How far each pixel is from the nearest pixel of another piece, round the tile's edge."""
    from scipy.ndimage import distance_transform_edt
    t = np.tile(piece, (3, 3))
    inside = np.ones(t.shape, bool)
    for axis in (0, 1):
        for step in (1, -1):
            inside &= np.roll(t, step, axis) == t
    return distance_transform_edt(inside)[SIZE:2 * SIZE, SIZE:2 * SIZE] + 0.5


def _bones(params: Dict[str, Any], seed: int) -> Optional[Dict[str, np.ndarray]]:
    """A wall of bones (``painters.crafted.bones``: stacked, cemented, or a wall of skulls): one
    piece to a bone or skull, as the painter stamps them, and piece 0 the ground between (dark
    gaps, or mortar). No joint: the ground is what lies between two bones. A shelved wall's
    boards and upright are pieces too, of ``kind`` ``WOOD`` (S-487): no other family's file
    uses that kind."""
    from .painters.crafted import bones_wall
    wall = bones_wall(params, seed)
    if wall is None:
        return None
    bone = wall.ids >= 0
    piece = np.where(bone, wall.ids + 1, 0)
    wood = bone & (wall.kind == 2)
    whole = (0,) + tuple(int(v) for v in np.unique(piece[wood]))     # a board runs the tile's width
    return {"piece": piece, **_boxed(piece, whole=whole), "edge": _to_edge(piece), "joint": 0.0,
            "relief": wall.h / float(wall.h.max()),
            "kind": np.where(bone, np.where(wall.kind == 1, SKULL, np.where(wall.kind == 2, WOOD, BONE)), GROUND),
            "hole": wall.holes & bone}


def _trim(params: Dict[str, Any], seed: int) -> Optional[Dict[str, np.ndarray]]:
    """A trim whose profile is read out (``painters.crafted.trim``): a brick sill and a skull
    cornice. Every other profile gives ``None``."""
    from .painters.crafted import SILL, SKULL_COURSE, X, Y, _p, skull_course
    prof = _p("trim", params)["profile"]
    full = np.ones((SIZE, SIZE), np.float32)
    if prof == "sill":
        # A course of bricks on edge, ends out: each brick is one piece from the tile's top (its
        # top face, seen a little from above) down its end to the row its shadow starts at.
        # Piece 0 is the wall under it. The joint is between two bricks' sides.
        top, foot, n = SILL
        w = SIZE / n
        dx = X % w
        brick = Y < foot
        side = np.minimum(dx, w - dx)
        relief = np.where(Y < top, 0.7 + 0.3 * Y / top, 1.0) - np.where(side < 2.5, 0.2, 0.0)
        return {"piece": np.where(brick, np.floor(X / w).astype(int) % n + 1, 0),
                "dx": np.where(brick, dx, X), "dy": np.where(brick, Y, Y - foot),
                "piece_w": np.where(brick, w, SIZE), "piece_h": np.where(brick, foot, SIZE - foot),
                "edge": np.where(brick, side, Y - foot + 0.5), "joint": 5.0,
                "relief": np.where(brick, relief, 0.0), "kind": np.where(brick, STONE, GROUND),
                "hole": np.zeros((SIZE, SIZE), bool)}
    if prof == "skulls":
        # A stone course (S-487): a flat top, a rope, a band of carved skulls, a lower band. Each
        # stone of the course is a piece, from the tile's top to the course's foot; piece 0 is
        # the wall under it. A skull's sockets and nose, and the cuts of the rope, are hollows.
        foot, stone = SKULL_COURSE[3], SKULL_COURSE[5]
        h, holes, joint = skull_course()
        on = Y < foot
        side = np.minimum(X % stone, stone - X % stone)
        return {"piece": np.where(on, np.floor(X / stone).astype(int) + 1, 0),
                "dx": np.where(on, X % stone, X), "dy": np.where(on, Y, Y - foot),
                "piece_w": np.where(on, stone, SIZE), "piece_h": np.where(on, foot, SIZE - foot),
                "edge": np.where(on, side, Y - foot + 0.5), "joint": 3.0,
                "relief": np.where(on, h, 0.0), "kind": np.where(on, STONE, GROUND), "hole": holes & on}
    return None


_FAMILIES = {"planks": _planks, "dressed_stone": _blocks, "brick": _blocks, "flagstone": _flagstone, "cobble": _cobble,
             "polished": _polished, "timber": _timber, "vault": _vault, "bones": _bones, "trim": _trim}


def structure(entry) -> Optional[Dict[str, np.ndarray]]:
    """The structure of a brief ``Entry``'s texture (``ARRAYS``, then ``MOULDINGS`` for a vault
    of mouldings and ``RELIEF`` for a wall of bones or a trim), or ``None``. A carved band or panel is its wall's structure, with ``carved``
    marking the rows or the rect the carving takes (``brief.carving``); every other texture's
    ``carved`` is all zero."""
    make = _FAMILIES.get(entry.family or "")
    if make is None or entry.slot["layout"] == "none":
        return None
    found = make(entry.params, seed_for(entry.name))      # the seed the placeholder is painted with
    if found is None:
        return None
    carved = np.zeros((SIZE, SIZE), np.uint8)
    if entry.slot["layout"] in ("frieze", "panel"):
        from .brief import carving
        box = carving(entry)
        if box is None:
            return None
        x0, y0, x1, y1 = (int(round(v)) for v in box)
        carved[max(y0, 0):y1, max(x0, 0):x1] = 1
    return {"piece": np.ascontiguousarray(found["piece"], dtype=np.int32),
            **{k: np.ascontiguousarray(found[k], dtype=np.float32) for k in ("dx", "dy", "piece_w", "piece_h", "edge")},
            "joint": np.float32(found["joint"]), "carved": carved,
            **{k: np.ascontiguousarray(found[k], dtype=np.float32) if np.ndim(found[k]) else np.float32(found[k])
               for k in MOULDINGS if k in found},
            **({"relief": np.ascontiguousarray(found["relief"], dtype=np.float32),
                "kind": np.ascontiguousarray(found["kind"], dtype=np.uint8),
                "hole": np.ascontiguousarray(found["hole"], dtype=np.uint8)} if "relief" in found else {})}


def save(path: Path, arrays: Dict[str, np.ndarray]) -> None:
    """Write *arrays* as an ``.npz`` that ``numpy.load`` reads, with fixed dates in the archive so
    two runs give the same bytes (``numpy.savez`` stamps the time)."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for key in ARRAYS + tuple(k for k in MOULDINGS + RELIEF if k in arrays):
            buf = io.BytesIO()
            np.save(buf, np.asarray(arrays[key]), allow_pickle=False)
            info = zipfile.ZipInfo(f"{key}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, buf.getvalue())
