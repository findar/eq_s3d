"""
generators/textures/matched.py
------------------------------
A wall's matched tiles (the user, Dec 19: walls in matching tile sets, as EverQuest's are).

Classic EverQuest walls (Plane of Hate, Mistmoore, read from the RoF2 install for this) are
256 px opaque tiles of one masonry laid side by side on the wall's own polygons: plain block
tiles, and beside them tiles of the same blocks with a carving or a trim band painted in.
Nothing is cut out or laid over the wall; the carving is part of a tile of the same stone.

A masonry wall ``<set>_wall`` takes two such tiles, cut from its own picture (whatever drew
it: the texture pack or its recipe), so they are its stone, its colour and its grain:

- ``<set>_frieze_wall``: the wall with a carved band (a frieze course) over a whole number of
  its courses, its ends on the wall's bed joints, in a well-known running pattern (a Greek
  key, dentils, a guilloche, a brick dogtooth course: the user's rule that patterned work
  follows known layouts) that repeats a whole number of times across the tile;
- ``<set>_panel_wall``: the wall with a carved panel, a dressed slab in a moulded border
  with one carving (a laurel wreath, a shield, a crescent moon in a ring of runes, a funerary urn), its top and foot on bed
  joints.

``layout`` finds the wall picture's courses (the dark mortar rows that come round at one
pitch) and places the band and the panel on them; ``carve`` paints them. The geometry lays a
band or panel piece over exactly the carved rows (``MeshBuilder._set_walls``), so a piece
shows nothing but the carving and its edges fall on the wall's own joints.
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Callable, Dict, Optional, Tuple

import numpy as np

SIZE = 256
#: The set suffixes of a wall's matched tiles, and the kind each is.
MATCHED_SUFFIXES = {"_frieze": "frieze", "_panel": "panel"}
#: The motifs each kind paints (a wall recipe's ``frieze`` and ``panel`` parameters).
FRIEZES = ("meander", "dentil", "guilloche", "dogtooth")
PANELS = ("wreath", "shield", "moon", "urn")
from .sheet import matched_rules as _matched_rules
#: A frieze is about this tall (px), in whole courses; a panel about this square (the texture
#: sheet's ``matched``, ``styles/texture_sheet.json``).
FRIEZE_PX, PANEL_PX = _matched_rules()["frieze_px"], _matched_rules()["panel_px"]
#: One Greek key on its running foot line (``#`` the raised fret), the way a temple frieze cuts it.
KEY = ["#########.",
       "#.......#.",
       "#.#####.#.",
       "#.#...#.#.",
       "#.#.###.#.",
       "#.#.....#.",
       "#.#######.",
       "#.........",
       "##########"]
#: The finest course pitch (px) read as courses, and how well the joints must fit one.
MIN_PITCH, MIN_FIT = _matched_rules()["min_pitch"], _matched_rules()["min_fit"]


def matched_of(name: str) -> Optional[Tuple[str, str]]:
    """``(wall material, kind)`` for a matched tile's Material_Name, else ``None``."""
    tex_set, _, surface = name.rpartition("_")
    if surface != "wall":
        return None
    for suffix, kind in MATCHED_SUFFIXES.items():
        if tex_set.endswith(suffix) and len(tex_set) > len(suffix):
            return f"{tex_set[: -len(suffix)]}_wall", kind
    return None


@lru_cache(maxsize=256)
def ledge_span(trim: str) -> int:
    """How many of its wall's tiles a trim's tile is laid across: ``walls`` in its profile's block
    of the texture sheet's ``ossuary``; 0 for a trim whose block names none."""
    from .recipes import resolve
    from .sheet import ossuary_rules
    rec = resolve(trim)
    block = ossuary_rules().get(rec.params.get("profile")) if rec is not None and rec.family == "trim" else None
    return int(block.get("walls", 0)) if isinstance(block, dict) else 0


@lru_cache(maxsize=256)
def ledge_shift(wall: str, trim: str, course: int) -> float:
    """How far along itself (in its own tiles) a ledge's tile is laid so that its joints fall over
    the middle of a brick, never on the grout (S-487). The ledge *trim*'s tile spans several tiles
    of *wall* (``ledge_span``), whose bricks it stands on, and has a joint at its left edge; *course* counts the
    wall's courses from height 0 up to the ledge's foot. A bond steps each course along, so the
    shift differs by course. 0 for a wall not laid in blocks, or a trim that spans no tiles."""
    across = ledge_span(trim)
    from .painters import bond_layout
    from .recipes import resolve
    rec = resolve(wall)
    if not across or rec is None or rec.family not in ("brick", "dressed_stone") or "block" not in rec.params:
        return 0.0
    bond = rec.params.get("bond") or "running"
    _, dx, dy, _, width, _ = bond_layout(bond if isinstance(bond, str) else "running", *rec.params["block"])
    tops = np.unique(np.rint(np.arange(SIZE) - dy[:, 0] + 0.5).astype(int) % SIZE)
    # The wall's v runs down from height 0, so the course under the ledge's foot starts here.
    row = (int(tops[-course % len(tops)]) + 2) % SIZE
    middle = 0.5 - float(dx[row, 0]) + float(width[row, 0]) / 2
    return (middle / SIZE / across) % 1.0


def clear_stretch(wall: str, height: float, tile: float) -> float:
    """How much to stretch the bones of *wall* so that the band over them cuts no skull (S-487).
    The wall stands a whole tile on its ledge and rises *height* to the band; its tile is *tile*
    tall, both in world units. The scale to multiply its ``v`` by (under 1 lays the bones taller),
    for the nearest clear row of the tile (``ossuary.clear`` in the texture sheet); 1.0 for a
    wall that lists none."""
    from .recipes import resolve
    from .sheet import ossuary_rules
    rec = resolve(wall)
    clear = ossuary_rules()["clear"].get(rec.params.get("layout")) if rec is not None and rec.family == "bones" else None
    if clear is None or height <= 0 or tile <= 0:
        return 1.0
    # Heights over the ledge, in rows of skulls: a clear stretch is the same part of every row.
    pitch = SIZE / clear["rows"]
    low, high = -clear["to"] / pitch, -clear["from"] / pitch
    rows = height / tile * clear["rows"]
    fits = [min(max(rows, k + low), k + high) for k in range(math.floor(rows) - 1, math.floor(rows) + 4)]
    return min((f for f in fits if f > 0), key=lambda f: abs(f - rows)) / rows


def matched_name(wall: str, kind: str) -> str:
    """The matched tile of *kind* for wall material *wall* (``<set>_wall``)."""
    tex_set = wall[: -len("_wall")]
    return f"{tex_set}_{kind}_wall"


# ---------------------------------------------------------------------------
# Finding the courses
# ---------------------------------------------------------------------------

def courses(rgb: np.ndarray) -> Optional[Tuple[float, float]]:
    """``(pitch, offset)`` in px of the picture's bed joints (rows ``offset + k * pitch``),
    or ``None`` where its joints don't come round at one pitch (plaster, rock, rubble).

    A bed joint is a row dark across most of the tile (its darkest fifth of pixels over half
    the row). The pitch is the tile's height over a whole number of courses, and the one whose
    rows best meet the joints both ways: most of its rows on a joint, most joints on its rows.
    A pitch under ``MIN_PITCH`` px is no course the eye reads (a pack's small rubble)."""
    lum = rgb.astype(np.float64).mean(axis=2)
    frac = (lum < np.percentile(lum, 18)).mean(axis=1)
    rows = [y for y in range(SIZE) if frac[y] > 0.5]
    if not rows:
        return None
    runs: list = []
    for y in rows:
        if runs and y - runs[-1][-1] <= 1:
            runs[-1].append(y)
        else:
            runs.append([y])
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == SIZE - 1:
        runs[0] = [y - SIZE for y in runs.pop()] + runs[0]
    joints = np.array([np.mean(r) for r in runs])
    best = None
    for n in range(2, 33):
        pitch = SIZE / n
        if pitch < MIN_PITCH:
            break
        for o4 in range(int(pitch * 4)):
            comb = o4 / 4 + np.arange(n) * pitch
            d = np.abs((joints[:, None] - comb[None, :] + SIZE / 2) % SIZE - SIZE / 2)
            fit = float((d.min(axis=0) <= 2.0).mean() * (d.min(axis=1) <= 2.0).mean())
            if best is None or fit > best[0] + 1e-9:
                best = (fit, pitch, o4 / 4)
    if best is None or best[0] < MIN_FIT:
        return None
    _fit, pitch, off = best
    # The comb's offset onto the joints' own centres (the mean of their misses).
    comb = off + np.arange(round(SIZE / pitch)) * pitch
    d = (joints[:, None] - comb[None, :] + SIZE / 2) % SIZE - SIZE / 2
    near = d[np.arange(len(joints)), np.abs(d).argmin(axis=1)]
    near = near[np.abs(near) <= 2.0]
    if len(near):
        off = (off + float(near.mean())) % pitch
    return pitch, off


def _darkest(rgb: np.ndarray) -> np.ndarray:
    """Which pixels are the picture's darkest fifth: its joints. Kept by the picture's own bytes:
    a wall asks for each of its panels."""
    return _darkest_of(rgb.tobytes(), rgb.shape, rgb.dtype.str)


@lru_cache(maxsize=16)
def _darkest_of(raw: bytes, shape: Tuple[int, ...], kind: str) -> np.ndarray:
    lum = np.frombuffer(raw, dtype=kind).reshape(shape).astype(np.float64).mean(axis=2)
    return lum < np.percentile(lum, 18)


def perpends(rgb: np.ndarray, y0: float, y1: float, dark: Optional[np.ndarray] = None) -> np.ndarray:
    """The columns (px, their centres) of the upright joints in the course between rows *y0*
    and *y1*: columns dark (the picture's darkest fifth, *dark* where the caller has it) down
    most of the course, away from its bed joints."""
    dark = _darkest(rgb) if dark is None else dark
    rows = np.arange(int(np.ceil(y0)) + 3, int(np.floor(y1)) - 3) % SIZE
    if not len(rows):
        return np.zeros(0)
    cols = np.nonzero(dark[rows].mean(axis=0) > 0.5)[0]
    runs: list = []
    for x in cols:
        if runs and x - runs[-1][-1] <= 1:
            runs[-1].append(int(x))
        else:
            runs.append([int(x)])
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == SIZE - 1:
        runs[0] = [x - SIZE for x in runs.pop()] + runs[0]
    return np.array([np.mean(r) % SIZE for r in runs])


def off_the_perpends(rgb: np.ndarray, p0: float, p1: float, side: float, pitch: float,
                     middle: float = SIZE / 2, on_wall: bool = False,
                     allowed: Callable[[float], bool] = lambda move: True) -> float:
    """How far (px) to move a panel sideways from the column *middle* so that it sits in the
    bond as a mason sets it. Neither side carries on an upright joint of the course over it or
    the course under it (a joint running on through three courses reads as a crack), and a
    stone the panel cuts is not left as a sliver: a side falls on that course's own joint
    or well away from it. The panel takes rows *p0* to *p1* and is *side* px wide.

    In a tile, the move within a course's height either way that does both best. On a wall
    (*on_wall*), the move within half a stone either way, taking the joints over and under
    first and the slivers second. Either way the smallest such move, of those *allowed*, and
    none where the courses show no upright joints or no move is allowed."""
    def near(sides, at):
        """How far (px) each of *sides* stands from the nearest joint of *at*, round the tile."""
        if not len(at):
            return np.full(sides.shape, float(SIZE))
        return np.abs((sides[..., None] - at + SIZE / 2) % SIZE - SIZE / 2).min(axis=-1)

    dark = _darkest(rgb)
    beside = np.concatenate([perpends(rgb, p0 - pitch, p0, dark), perpends(rgb, p1, p1 + pitch, dark)])
    n = max(1, round((p1 - p0) / pitch))
    cut = [perpends(rgb, p0 + k * pitch, p0 + (k + 1) * pitch, dark) for k in range(n)]
    if not len(beside) and (on_wall or not any(len(c) for c in cut)):
        return 0.0
    # Half a stone: the two courses beside the panel hold ``len(beside)`` stones between them.
    reach = SIZE / len(beside) if on_wall else pitch
    moves = np.array(sorted(np.arange(-math.floor(reach), math.floor(reach) + 0.5, 1.0) if on_wall
                            else np.arange(-pitch, pitch + 0.5, 1.0), key=abs))
    sides = np.stack([middle - side / 2 + moves, middle + side / 2 + moves], axis=1)
    clear = near(sides, beside).min(axis=1)
    sliver = np.full(len(moves), float(SIZE))
    for at in cut:
        d = near(sides, at)
        sliver = np.minimum(sliver, np.where(d <= 1.5, float(SIZE), d).min(axis=1))   # on the joint: no sliver
    scored = [((round(c, 6), round(s, 6)) if on_wall else (round(min(c, s), 6),), move)
              for c, s, move in zip(clear.tolist(), sliver.tolist(), moves.tolist())]
    # The best first, the smallest move among equals. ``allowed`` reads the whole wall (over 50
    # moves a panel, 8 s of a 30-room temple's build when each was asked), so it is asked last.
    return next((move for _score, move in sorted(scored, key=lambda s: s[0], reverse=True)
                 if allowed(move)), 0.0)


def layout(rgb: np.ndarray) -> Optional[Dict[str, Tuple[float, ...]]]:
    """Where a wall picture's frieze and panel go, on its own courses: ``pitch`` and
    ``offset`` (the joints), ``frieze`` (top, bottom rows) and ``panel`` (top, bottom, left,
    right). The panel's sides break the upright joints of the courses over and under it.
    ``None`` where the picture shows no courses."""
    found = courses(rgb)
    if found is None:
        return None
    pitch, off = found
    n_f = max(1, round(FRIEZE_PX / pitch))
    n_p = max(2, round(PANEL_PX / pitch))
    # The frieze round the tile's middle joint, the panel likewise; each on joints.
    def on_joints(n):
        k = round((SIZE / 2 - n * pitch / 2 - off) / pitch)
        y0 = off + k * pitch
        return y0, y0 + n * pitch
    f0, f1 = on_joints(n_f)
    p0, p1 = on_joints(n_p)
    side = p1 - p0
    mid = SIZE / 2 + off_the_perpends(rgb, p0, p1, side, pitch)
    return {"pitch": (pitch,), "offset": (off,), "frieze": (f0, f1),
            "panel": (p0, p1, mid - side / 2, mid + side / 2)}


# ---------------------------------------------------------------------------
# Carving
# ---------------------------------------------------------------------------

def _blur(a: np.ndarray, r: int) -> np.ndarray:
    """A wrapped box blur of radius *r* along both axes."""
    out = a.astype(np.float64)
    for axis in (0, 1):
        acc = np.zeros_like(out)
        for d in range(-r, r + 1):
            acc += np.roll(out, d, axis=axis)
        out = acc / (2 * r + 1)
    return out


def _grit(rgb: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """The colour the wall's stone faces show, and their fine grain with the joints and the
    stone-to-stone tone taken out: what a piece of the same stone, dressed or cut larger,
    looks like up close. The joints (its darkest fifth) are filled from the face round them
    before the grain is read, so no joint or stone outline of the wall shows in it."""
    f = rgb.astype(np.float64)
    lum = f.mean(axis=2)
    face = lum >= np.percentile(lum, 20)
    colour = f[face].mean(axis=0)
    w = face.astype(np.float64)
    filled = f.copy()
    for r in (2, 4, 8):
        num = np.stack([_blur(f[..., c] * w, r) for c in range(3)], axis=2)
        den = _blur(w, r)[..., None]
        fill = num / np.maximum(den, 1e-6)
        filled = np.where(face[..., None], f, np.where(den > 1e-3, fill, filled))
    grain = filled - np.stack([_blur(filled[..., c], 5) for c in range(3)], axis=2)
    # Shuffled in small squares, so what is left of the wall's courses (a lip, a bevel's
    # light) is broken into grit and never lines up into the wall's pattern.
    q = 8
    rng = np.random.default_rng(int(colour.sum() * 13) % (2 ** 31))
    order = rng.permutation((SIZE // q) ** 2)
    cells = grain.reshape(SIZE // q, q, SIZE // q, q, 3).swapaxes(1, 2).reshape(-1, q, q, 3)[order]
    for k in range(len(cells)):                     # each square turned a random way
        cells[k] = np.rot90(cells[k], int(rng.integers(0, 4)))
    grain = cells.reshape(SIZE // q, SIZE // q, q, q, 3).swapaxes(1, 2).reshape(SIZE, SIZE, 3)
    return colour, np.clip(grain, -16.0, 16.0)


def stone_of(rgb: np.ndarray) -> np.ndarray:
    """A plain slab of the wall's own stone: its face colour with its own grain."""
    colour, grain = _grit(rgb)
    return colour[None, None, :] + grain * 0.65


def _dressed(rgb: np.ndarray) -> np.ndarray:
    """The wall's stone dressed smooth, as one carved slab: its own stone (``stone_of``), so a
    carving in a pack's gritty wall is as gritty as the wall round it."""
    return stone_of(rgb)


def frame_from_wall(structure: np.ndarray, wall: np.ndarray) -> np.ndarray:
    """A doorway frame in the wall's own stone (the user, Dec 19: frames use the wall's picture):
    *structure*, the frame's painted layout (its stones, joints, lips and the tone from stone to
    stone), carried as light and shade on a slab of the wall's stone (``stone_of``)."""
    s_lum = structure.astype(np.float64).mean(axis=2)
    face = s_lum >= np.percentile(s_lum, 20)
    # The frame's light and shade as strong as the wall's own (its stones' tones, lips and
    # joints), and the frame no brighter than the wall overall.
    rel = s_lum / max(float(s_lum[face].mean()), 1.0)
    w_lum = wall.astype(np.float64).mean(axis=2)
    gain = max(1.0, float(w_lum.std() / max(w_lum.mean(), 1.0)) / max(float(rel.std()), 1e-6))
    rel = 1.0 + (rel - 1.0) * min(gain, 2.0)
    out = stone_of(wall) * rel[..., None]
    out *= float(w_lum.mean()) / max(float(out.mean()), 1.0)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def cut_from_wall(blocks: np.ndarray, wall: np.ndarray) -> np.ndarray:
    """*blocks*' light and shade in one colour, the picture *wall*'s mean, so a frame is its
    wall's stone and each joint a darker shade of it (S-500-Req-4). On a wall brighter than the
    blocks their light and shade keep their own strength, so a pale wall's frame is no harsher."""
    from .procedural import with_mean
    luma = np.array([0.2126, 0.7152, 0.0722])
    colour = wall.reshape(-1, 3).mean(axis=0)
    light = blocks.astype(np.float64) @ luma
    mean = max(float(light.mean()), 1.0)
    hold = min(1.0, mean / max(float(colour @ luma), 1.0))
    out = np.clip(np.rint(colour * (1.0 + (light / mean - 1.0) * hold)[..., None]), 0, 255)
    return with_mean(out.astype(np.uint8), colour)


def _shade(h: np.ndarray, strength: float) -> np.ndarray:
    """Light a height field from the top left, as the walls' own lips are lit."""
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    # Rising toward the foot or the right (gy, gx > 0) is a face turned up or left: lit.
    return (gy + gx * 0.6) * strength + (h - 0.5) * 0.10


def _yx():
    return np.mgrid[0:SIZE, 0:SIZE].astype(np.float64)


def _frieze_height(motif: str, y0: float, y1: float) -> np.ndarray:
    """The band's carving between rows *y0* and *y1*: a height field (0 the sunk ground,
    1 the raised work), repeating a whole number of times across the tile."""
    Y, X = _yx()
    h = np.zeros((SIZE, SIZE))
    tall = y1 - y0
    fil = max(2.0, round(tall * 0.12))            # a fillet along the top and the foot
    inner0, inner1 = y0 + fil, y1 - fil
    ih = inner1 - inner0
    band = (Y >= y0) & (Y < y1)
    h[band & ((Y < inner0) | (Y >= inner1))] = 0.85
    yy = (Y - inner0) / max(ih, 1.0)              # 0..1 down the field
    inside = (Y >= inner0) & (Y < inner1)
    if motif == "meander":
        # The Greek key: a fret that turns three times into itself, each key standing on
        # one running line along the foot of the band that joins them (``KEY``, cells).
        rows, cols = len(KEY), len(KEY[0])
        reps = max(1, round(SIZE / (ih * cols / rows)))
        cw = SIZE / (reps * cols)
        cx = np.floor((X % (SIZE / reps)) / cw).astype(int).clip(0, cols - 1)
        cy = np.floor(yy * rows).astype(int).clip(0, rows - 1)
        on = np.array([[c == "#" for c in row] for row in KEY])
        h = np.where(inside & on[cy, cx], 0.9, h)
    elif motif == "dentil":
        # Dentils: a row of square blocks hung under a moulded fillet, each as wide as it is
        # tall, a third of that apart; the fillet's own lip shades the joint over them.
        top = 0.28
        tall = (1.0 - top) * ih
        reps = max(1, round(SIZE / (tall * 4 / 3)))
        p = SIZE / reps
        tx = X % p
        tooth = (yy >= top) & (tx >= p * 0.15) & (tx < p * 0.85)
        h = np.where(inside & (yy < top), 0.8, h)
        h = np.where(inside & tooth, 0.95, h)
        # The block's own faces: its foot in shadow, its left side lit.
        facets = np.where(inside & tooth & (yy > 0.86), -0.16, 0.0)
        facets = facets + np.where(inside & tooth & (tx < p * 0.15 + 2.5), 0.10, 0.0)
        facets = facets + np.where(inside & tooth & (tx > p * 0.85 - 2.5), -0.10, 0.0)
        facets = facets + np.where(inside & ~tooth & (yy >= top), -0.12, 0.0)
        return h, band, facets
    elif motif == "guilloche":
        # A guilloche: two strands plaited round a row of eyes, each going over at one
        # crossing and under at the next.
        reps = max(1, round(SIZE / (ih * 1.6)))
        p = SIZE / reps
        ph = (X % p) / p * 2 * np.pi
        cy_ = inner0 + ih / 2
        amp = ih * 0.33
        w = ih * 0.13
        da = np.abs(Y - (cy_ + amp * np.sin(ph)))
        db = np.abs(Y - (cy_ - amp * np.sin(ph)))
        ta = np.sqrt(np.clip(1 - (da / w) ** 2, 0, 1))
        tb = np.sqrt(np.clip(1 - (db / w) ** 2, 0, 1))
        # Which strand is on top at each crossing: by turns.
        k = np.floor((X % p) / (p / 2) + 0.25).astype(int) % 2
        over_a = k == 0
        lift_a = np.where(over_a, 1.0, 0.72)
        lift_b = np.where(over_a, 0.72, 1.0)
        ha, hb = 0.2 + 0.75 * ta * lift_a, 0.2 + 0.75 * tb * lift_b
        strand = np.where((ta > 0) | (tb > 0), np.maximum(np.where(ta > 0, ha, 0), np.where(tb > 0, hb, 0)), 0)
        eye = (((X % p - p * 0.25) ** 2 + (Y - cy_) ** 2) < (ih * 0.12) ** 2)
        eye |= (((X % p - p * 0.75) ** 2 + (Y - cy_) ** 2) < (ih * 0.12) ** 2)
        h = np.where(inside & (strand > 0), strand, h)
        # The strand going under is cut short beside the one over it: a dark line each side.
        under = np.where(over_a, (tb > 0) & (ta > 0) & (da < w * 1.25), (ta > 0) & (tb > 0) & (db < w * 1.25))
        h = np.where(inside & under, np.maximum(h, 0.9), h)
        edge_ = np.where(over_a, (tb > 0) & (np.abs(da - w) < 1.2), (ta > 0) & (np.abs(db - w) < 1.2))
        h = np.where(inside & edge_, 0.05, h)
        h = np.where(inside & eye, 0.7, h)
    elif motif == "dogtooth":
        # Dogtooth: a row of small square pyramids set corner up, each cut into four leaves
        # that meet at its point, the leaves' splits running down its diagonals.
        reps = max(1, round(SIZE / ih))
        p = SIZE / reps
        u = (X % p) / p - 0.5
        v = yy - 0.5
        r = np.abs(u) + np.abs(v)                         # a diamond: corner up
        tooth = inside & (r < 0.48)
        h = np.where(tooth, 0.2 + 0.75 * (1 - r / 0.48), h)
        lit = np.where(v < 0, np.where(u < 0, 0.30, 0.12), np.where(u < 0, -0.12, -0.30))
        split = (np.abs(u) < 0.025) | (np.abs(v) < 0.025)
        rib = tooth & (np.abs(np.abs(u) - np.abs(v)) < 0.022) & (r > 0.08)      # each leaf's midrib
        facets = np.where(tooth, lit, 0.0) - np.where(tooth & split, 0.22, 0.0) + np.where(rib, 0.12, 0.0)
        facets = facets - np.where(inside & ~tooth, 0.10, 0.0)
        return h, band, facets
    else:
        raise KeyError(f"frieze motif {motif!r}")
    return h, band, np.zeros((SIZE, SIZE))


def _panel_height(motif: str, y0, y1, x0, x1) -> Tuple[np.ndarray, np.ndarray]:
    """A panel's carving in its rect: a raised moulded border round a sunk field, and the
    motif standing in the field."""
    Y, X = _yx()
    h = np.zeros((SIZE, SIZE))
    rect = (Y >= y0) & (Y < y1) & (X >= x0) & (X < x1)
    side = min(y1 - y0, x1 - x0)
    bw = max(3.0, round(side * 0.09))
    inset = np.minimum(np.minimum(Y - y0, y1 - 1 - Y), np.minimum(X - x0, x1 - 1 - X))
    border = rect & (inset < bw)
    h[border] = 0.55 + 0.4 * np.sin(np.clip(inset[border] / bw, 0, 1) * np.pi)
    field = rect & ~border
    h[field] = 0.12
    cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
    r = (side / 2 - bw) * 0.86
    dy, dx = Y - cy, X - cx
    d = np.hypot(dy, dx)
    ang = np.arctan2(dy, dx)
    if motif == "wreath":
        # A laurel wreath: pairs of leaves round a ring, tied with a ribbon at its foot.
        ring = r * 0.72
        n = 14
        for k in range(n):
            t = math.pi / 2 + (k + 0.5) * (2 * math.pi - 0.9) / n + 0.45   # the foot left open
            for side in (-1, 1):
                ly = cy + (ring + side * r * 0.1) * math.sin(t)
                lx = cx + (ring + side * r * 0.1) * math.cos(t)
                ang = t + math.pi / 2 + side * 0.5
                ca, sa = math.cos(ang), math.sin(ang)
                ex, ey = (X - lx) * ca + (Y - ly) * sa, -(X - lx) * sa + (Y - ly) * ca
                leaf = (ex / (r * 0.17)) ** 2 + (ey / (r * 0.07)) ** 2
                h = np.where(field & (leaf < 1), np.maximum(h, 0.35 + 0.6 * np.sqrt(np.clip(1 - leaf, 0, 1))), h)
        stem = np.abs(d - ring) < r * 0.03
        h = np.where(field & stem & (h < 0.3) & (dy < r * 0.55), 0.6, h)
        bow = ((dx / (r * 0.16)) ** 2 + ((dy - ring) / (r * 0.09)) ** 2) < 1
        h = np.where(field & bow, 0.9, h)
    elif motif == "shield":
        # A heater shield with a chevron on it.
        hy, hx = r * 1.0, r * 0.78
        t = (dy + hy * 0.75) / (hy * 1.6)            # 0 at the top, 1 at the point
        half = hx * np.where(t < 0.5, 1.0, np.sqrt(np.clip(1 - (t - 0.5) * 2, 0, 1)))
        shield = (t >= 0) & (t <= 1) & (np.abs(dx) <= half)
        edge = shield & ((np.abs(dx) > half - bw * 0.8) | (t < 0.06))
        chev = shield & (np.abs(dy - (np.abs(dx) * -0.7 + hy * 0.25)) < r * 0.1)
        h = np.where(field & shield, 0.45, h)
        h = np.where(field & (edge | chev), 0.9, h)
    elif motif == "moon":
        # A seer's ring: two rings with rune marks between them round a crescent moon.
        for rr in (0.95, 0.70):
            h = np.where(field & (np.abs(d - r * rr) < r * 0.045), 0.85, h)
        for k in range(12):
            t = 2 * math.pi * k / 12
            ux, uy = math.cos(t), math.sin(t)
            along_ = dx * ux + dy * uy
            across = -dx * uy + dy * ux
            tick = (along_ > r * 0.76) & (along_ < r * 0.89) & (np.abs(across) < r * (0.035 if k % 3 else 0.07))
            h = np.where(field & tick, 0.8, h)
        outer = d < r * 0.5
        bite = np.hypot(dy + r * 0.08, dx - r * 0.2) < r * 0.42
        moon = outer & ~bite
        h = np.where(field & moon, 0.4 + 0.5 * np.sqrt(np.clip(1 - d / (r * 0.5), 0, 1)) + 0.1, h)
    elif motif == "urn":
        # A funerary urn on a foot, with a lid and two handles, as tomb reliefs carve them.
        body = ((dx / (r * 0.55)) ** 2 + ((dy - r * 0.05) / (r * 0.5)) ** 2)
        h = np.where(field & (body < 1), 0.35 + 0.55 * np.sqrt(np.clip(1 - body, 0, 1)), h)
        neck = (np.abs(dx) < r * 0.24) & (dy > -r * 0.62) & (dy < -r * 0.35)
        lid = ((dx / (r * 0.34)) ** 2 + ((dy + r * 0.68) / (r * 0.12)) ** 2) < 1
        knob = np.hypot(dx, dy + r * 0.86) < r * 0.08
        foot = (np.abs(dx) < r * (0.2 + 0.25 * np.clip((dy - r * 0.55) / (r * 0.35), 0, 1))) \
            & (dy > r * 0.5) & (dy < r * 0.9)
        h = np.where(field & (neck | foot), 0.7, h)
        h = np.where(field & (lid | knob), 0.85, h)
        for side in (-1, 1):
            hdl = np.abs(np.hypot(dx - side * r * 0.55, dy + r * 0.25) - r * 0.16) < r * 0.04
            h = np.where(field & hdl & (side * dx > r * 0.5), 0.8, h)
        band_ = (np.abs(dy + r * 0.05) < r * 0.04) & (body < 1)
        h = np.where(field & band_, 0.95, h)
    else:
        raise KeyError(f"panel motif {motif!r}")
    return h, rect


def carved_part(lay: Dict[str, Tuple[float, ...]], kind: str) -> Tuple[float, float, float, float]:
    """The part (x0, y0, x1, y1, in tile pixels) a *kind* carved at *lay* (``layout``) takes of
    its tile: a frieze's rows across the whole tile, or a panel's rect."""
    if kind == "frieze":
        y0, y1 = lay["frieze"]
        return (0.0, y0, float(SIZE), y1)
    y0, y1, x0, x1 = lay["panel"]
    return (x0, y0, x1, y1)


def carve(rgb: np.ndarray, kind: str, motif: str, lay: Dict[str, Tuple[float, ...]]) -> np.ndarray:
    """The wall picture *rgb* with its *kind* (``frieze`` or ``panel``) carved in at *lay*
    (``layout``): the carved rows become the wall's stone dressed smooth, lit as relief.
    Every other pixel is the wall's own, so the tile is the wall's tile with a carving."""
    facets = 0.0
    if kind == "frieze":
        h, where, facets = _frieze_height(motif, *lay["frieze"])
    else:
        h, where = _panel_height(motif, *lay["panel"])
    stone = _dressed(rgb)
    lit = stone * (1.0 + (_shade(h, 1.3) + facets)[..., None])
    # The sunk ground sits in shadow; the raised work keeps the stone's light.
    lit = lit * (0.86 + 0.14 * np.clip(h, 0, 1))[..., None]
    out = rgb.astype(np.float64).copy()
    out[where] = lit[where]
    # The carved course is set in the wall on joints: a mortar line along its edges.
    f = rgb.astype(np.float64)
    lum = f.mean(axis=2)
    mortar = f[lum <= np.percentile(lum, 8)].mean(axis=0)
    Y, X = _yx()
    if kind == "frieze":
        y0, y1 = lay["frieze"]
        edge = (np.abs(Y - y0) < 1.0) | (np.abs(Y - (y1 - 1)) < 1.0)
    else:
        y0, y1, x0, x1 = lay["panel"]
        rect = (Y >= y0) & (Y < y1) & (X >= x0) & (X < x1)
        inset = np.minimum(np.minimum(Y - y0, y1 - 1 - Y), np.minimum(X - x0, x1 - 1 - X))
        edge = rect & (inset < 1.0)
    out[edge] = mortar
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def joints(rgb: np.ndarray) -> Optional[Tuple[float, float, Tuple[float, ...]]]:
    """``(pitch, offset, columns)`` in px of a wall picture's masonry: its bed joints (rows
    ``offset + k * pitch``) and the columns where an upright joint stands in at least a third of
    the courses. ``None`` where the picture shows no courses."""
    found = courses(rgb)
    if found is None:
        return None
    pitch, off = found
    dark = _darkest(rgb)
    count = max(1, round(SIZE / pitch))
    seen = [c for k in range(count)
            for c in perpends(rgb, off + k * pitch, off + (k + 1) * pitch, dark)]
    groups: list = []
    for column in sorted(seen):
        if groups and column - groups[-1][-1] <= 3.0:
            groups[-1].append(column)
        else:
            groups.append([column])
    columns = tuple(float(np.mean(g)) for g in groups if len(g) * 3 >= count)
    return pitch, off, columns


@lru_cache(maxsize=16)
def _cached_joints(key: bytes, shape: Tuple[int, ...]):
    return joints(np.frombuffer(key, dtype=np.uint8).reshape(shape))


def joints_of(rgb: np.ndarray):
    """``joints`` of *rgb*, cached by its bytes."""
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    return _cached_joints(rgb.tobytes(), rgb.shape)


@lru_cache(maxsize=64)
def _cached_layout(key: bytes, shape: Tuple[int, ...]):
    return layout(np.frombuffer(key, dtype=np.uint8).reshape(shape))


def layout_of(rgb: np.ndarray):
    """``layout`` of *rgb*, cached by its bytes (the geometry and the painter ask alike)."""
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    return _cached_layout(rgb.tobytes(), rgb.shape)
