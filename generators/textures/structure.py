"""A texture's structure, as numbers: which piece (stone, brick, slab, board) each pixel
belongs to, where the pixel sits in its piece, and how far it is from the piece's edge.

The brief writes it (``brief.write_brief``, ``structure/<material>.npz``) so that an art tool can
draw a texture's joints itself, exactly where the mesh expects them, and need not trust an image
model to keep them straight. It is geometry only: no height, bevel, light, colour or mark. How a
texture is shaded is the art tool's business, and nothing here stores a setting for it.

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

from .painters import SIZE, bond_layout

#: The arrays of a structure file, in the order they are written.
ARRAYS = ("piece", "dx", "dy", "piece_w", "piece_h", "edge", "joint", "carved")


def _bonded(bond: str, block, joint: float) -> Dict[str, np.ndarray]:
    ids, dx, dy, edge, width, height = bond_layout(bond, *block)
    return {"piece": ids, "dx": dx, "dy": dy, "piece_w": width, "piece_h": height, "edge": edge,
            "joint": joint}


def _bond_name(bond: Any) -> str:
    # ``painters.ashlar``: True is a running bond, False a stack bond, else the pattern's name.
    return "running" if bond in (True, None) else "stack" if bond is False else bond


def _blocks(params: Dict[str, Any]) -> Dict[str, np.ndarray]:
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


def _flagstone(params: Dict[str, Any]) -> Optional[Dict[str, np.ndarray]]:
    """Paving laid in a bond (``painters.stone._slabs``); irregular stones are drawn from the
    recipe's random cells, which aren't read out here."""
    if params.get("layout", "natural") == "natural":
        return None
    return _bonded(params["layout"], params["slab"], float(params["joint"]))


def _polished(params: Dict[str, Any]) -> Optional[Dict[str, np.ndarray]]:
    """Polished slabs laid in a bond (``painters.crafted.polished``), which draws a one-pixel
    joint where ``edge`` is under 1; one unbroken sheet has no pieces."""
    from .painters.crafted import _p
    p = _p("polished", params)
    if not p["layout"]:
        return None
    return _bonded(p["layout"], p["block"], 2.0)


def _timber(params: Dict[str, Any]) -> Optional[Dict[str, np.ndarray]]:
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


_FAMILIES = {"dressed_stone": _blocks, "brick": _blocks, "flagstone": _flagstone, "polished": _polished,
             "timber": _timber}


def structure(entry) -> Optional[Dict[str, np.ndarray]]:
    """The structure of a brief ``Entry``'s texture (``ARRAYS``), or ``None``. A carved band or
    panel is its wall's structure, with ``carved`` marking the rows or the rect the carving takes
    (``brief.carving``); every other texture's ``carved`` is all zero."""
    make = _FAMILIES.get(entry.family or "")
    if make is None or entry.slot["layout"] == "none":
        return None
    found = make(entry.params)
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
            "joint": np.float32(found["joint"]), "carved": carved}


def save(path: Path, arrays: Dict[str, np.ndarray]) -> None:
    """Write *arrays* as an ``.npz`` that ``numpy.load`` reads, with fixed dates in the archive so
    two runs give the same bytes (``numpy.savez`` stamps the time)."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for key in ARRAYS:
            buf = io.BytesIO()
            np.save(buf, np.asarray(arrays[key]), allow_pickle=False)
            info = zipfile.ZipInfo(f"{key}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, buf.getvalue())
