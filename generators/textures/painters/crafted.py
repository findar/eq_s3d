"""
generators/textures/painters/crafted.py
---------------------------------------
Dungeon craft families (S-430; docs/RESEARCH.md "Dungeon materials by
civilization, trim, raw materials and gems"):

* ``bones``  — ossuary walls (S-450): ``stack`` (the Paris hague, leg bones
  end on with skull courses), ``cemented`` (Évora and Faro, bones on their
  sides in mortar), ``skulls`` (Czermna and Rome's crypt, a wall of skulls)
  and ``shelves`` (Hallstatt, skulls on a shelf over stacked bones);
* ``relief`` — carved stone: ``glyph``, ``serpent``, ``figures``, ``leaf`` and
  ``niches`` (tiered burial niches, some sealed);
* ``vault``  — ceilings: ``barrel``, ``rib``, ``corbel``, ``coffered``;
* ``trim``   — edging strips: ``moulding``, ``dentil``, ``rope``, ``strap``;
* ``timber`` — raw wood: ``deck``, ``beam``, ``pole``. One neutral picture per
  form; the species (oak, pine, ebony...) is the material's base colour;
* ``metal``  — ``plate`` and ``sheet``, with rust, verdigris or tarnish; the
  metal (iron, bronze, copper, gold) is the base colour;
* ``gem``    — ``cluster`` (crystal wall) and ``inlay`` (gems set in stone);
* ``polished`` — dressed stone: veined marble, sandstone, serpentine,
  malachite.

Carved shapes are drawn as a height field and lit from the top left
(``_emboss``), which is how classic textures paint relief in: there are no
normal maps. Every pattern wraps at the tile edge.

No theme names these families yet. ``styles/texture_recipes.json`` names each
kept variant as a ``craft_<name>`` set of its own, so the material test zone
shows it in a room; a ``theme`` entry would wire one into generated dungeons.
``DEFAULTS`` holds their parameters, and the recipe file's families repeat them.
"""

from __future__ import annotations

import numpy as np

from . import SIZE, ashlar, bond_layout, cells, fbm, per_cell, register, shade, speckle, to_uint8
from ..sheet import ossuary_rules, vault_panels

DEFAULTS = {
    "bones": {"layout": "stack", "bands": 2},
    "relief": {"motif": "glyph", "depth": 1.0, "grain": 0.35},
    "vault": {"layout": "barrel", "bond": "running", "block": [64, 32], "grain": 0.35},
    "trim": {"profile": "moulding", "turn": False, "length": 1},
    "timber": {"form": "deck", "stagger": 4, "knots": 1, "wear": 0.4},
    "metal": {"form": "plate", "panel": 64, "patina": 0.5, "patina_kind": "rust", "rivet_pitch": 16},
    "polished": {"look": "veined", "accent": [120, 118, 116], "mottle": 1.0, "veins": 0.8, "slab": 0,
                 "layout": "", "block": [96, 48]},
    "gem": {"form": "cluster", "facets": 70, "glint": 0.5, "setting": [92, 88, 84]},
}

Y, X = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
BONE = np.array([212, 198, 168], dtype=np.float32)
PATINA = {"rust": (128, 62, 28), "verdigris": (84, 150, 122), "tarnish": (34, 28, 22)}


def _p(family, params):
    return {**DEFAULTS[family], **(params or {})}


def _wrap(d):
    return (d + SIZE / 2) % SIZE - SIZE / 2


def _ellipse(cy, cx, ry, rx, angle=0.0):
    """Squared normalised distance to an ellipse centre (< 1 inside), wrapped."""
    dy, dx = _wrap(Y - cy), _wrap(X - cx)
    if angle:
        c, s = np.cos(angle), np.sin(angle)
        dx, dy = dx * c + dy * s, -dx * s + dy * c
    return (dy / ry) ** 2 + (dx / rx) ** 2


def _dome(d2):
    """A rounded bump from an ellipse distance: 1 at the centre, 0 outside."""
    return np.sqrt(np.clip(1 - d2, 0, 1))


def _grad(h):
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    return gy, gx


def _emboss(h, strength=1.0):
    """Light a height field from the top left: faces turned up-left brighten."""
    gy, gx = _grad(h)
    return -(gy + gx) * strength


def _piece_tones(ids, rng, spread=0.04, odd=0.12, odd_shift=0.08):
    """Tone per piece in the manner of the Kenney stone (S-449): most pieces
    within a few percent of each other, about one in eight clearly lighter
    or darker, so a run of boards, plates or stones reads as one material."""
    n = int(ids.max()) + 1
    t = rng.uniform(-spread, spread, n)
    pick = rng.random(n) < odd
    t[pick] += rng.choice([-1.0, 1.0], int(pick.sum())) * odd_shift
    return t.astype(np.float32)[ids]


def _lips(u, v, w, h, lit=0.12, dark=0.12, width=3.0):
    """A lit top and left edge and a shaded bottom and right edge on a piece
    *w* by *h*, where *u*, *v* are the position inside it: light from the top
    left, the same as the stone walls."""
    top = np.clip(1 - v / width, 0, 1)
    left = np.clip(1 - u / width, 0, 1)
    bottom = np.clip(1 - (h - v) / width, 0, 1)
    right = np.clip(1 - (w - u) / width, 0, 1)
    return top * lit + left * lit * 0.5 - bottom * dark - right * dark * 0.5


def _stone(rng, grain=0.35):
    """A plain carved-stone ground in tone space (0.5 = base colour)."""
    return 0.5 + (fbm(rng, base_period=8, octaves=4) - 0.5) * 0.25 * (0.5 + grain)


def _finish(tone, rng, base_color, grit=0.07, spread=0.55):
    tone = tone + speckle(rng) * grit
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, spread))


def _box(cy, cx, hy, hx):
    """Inside an axis box of half sizes hy, hx (wrapped): signed inset in px."""
    return np.minimum(hy - np.abs(_wrap(Y - cy)), hx - np.abs(_wrap(X - cx)))


# ---------------------------------------------------------------------------
# Bones
# ---------------------------------------------------------------------------

def _cap(cy, cx, y0, x0, y1, x1, r):
    """Height of a rounded rod from (y0, x0) to (y1, x1) of radius *r*
    (wrapped), 1 on its axis and 0 at its edge."""
    dy0, dx0 = _wrap(Y - (cy + y0)), _wrap(X - (cx + x0))
    vy, vx = y1 - y0, x1 - x0
    t = np.clip((dy0 * vy + dx0 * vx) / max(vy * vy + vx * vx, 1e-6), 0, 1)
    d2 = ((dy0 - t * vy) ** 2 + (dx0 - t * vx) ** 2) / (r * r)
    return _dome(d2)


def _ball(cy, cx, r, ry=None):
    return _dome(_ellipse(cy, cx, ry or r, r))


def _lerp(v, pts):
    return np.interp(v, [q[0] for q in pts], [q[1] for q in pts])


def _skull(cy, cx, s=1.0, tilt=0.0, lean=0.5, eye=0.85, carved=False):
    """A skull face on, drawn after the skulls of real ossuary walls (Czermna,
    Milan's San Bernardino, the Paris catacombs; S-487): a tall round braincase
    two thirds of its height, squarish eye holes whose outer corners droop,
    with bone seen inside them, a pear-shaped nose hole, cheekbones that flare
    and a short narrow upper jaw with a row of teeth. No lower jaw: in a real
    ossuary it has fallen away. Every skull is whole, since a cracked or
    broken one shows as a pattern when the tile repeats. *lean* tips the skull
    back (a bigger forehead, a shorter face), *tilt* turns it (radians), and
    *carved* gives clean teeth parted by shallow cuts, for a skull cut in
    stone. About 20 *s* wide and 23 *s* tall. Returns ``(height, holes)``."""
    py, px = _wrap(Y - cy), _wrap(X - cx)
    c, sn = np.cos(tilt), np.sin(tilt)
    dx = (px * c + py * sn) / s
    dy0 = (-px * sn + py * c) / s - 1.5 * (1 - 0.2 * lean)
    dy = np.where(dy0 > 0, dy0 / (1 - 0.35 * lean), dy0 / (1 + 0.12 * lean))
    ax = np.abs(dx)
    cran = np.sqrt(np.clip(1 - ((dy + 4) / 9.5) ** 2, 0, 1)) * 10.0
    face = _lerp(dy, [(-1, 9.5), (2.6, 9.5), (4.6, 7.0), (6.5, 5.7), (10.5, 4.8)])
    w = np.where(dy < -1, cran, np.where(dy <= 10.5, face, 0.0))
    inside = (ax < w) & (dy > -13.5)
    dome = np.clip(1 - ((dy + 4) / 9.5) ** 2 - (dx / 10.0) ** 2, 0, 1) ** 0.32
    fh = 0.78 * np.clip(1 - (ax / np.maximum(w, 1e-3)) ** 3, 0, 1) ** 0.5
    for side in (-1, 1):                                    # cheekbones
        fh = fh + 0.16 * np.exp(-(((dy - 2.7) / 1.3) ** 2 + ((dx - side * 6.6) / 2.0) ** 2))
    fh = fh + 0.10 * np.exp(-((dy + 1.7) / 0.9) ** 2) * (ax < 8)                  # brow
    fh = fh - 0.14 * np.clip((ax - 7.4) / 1.5, 0, 1) * (np.abs(dy - 0.3) < 2.2)   # temples
    h = np.where(inside, np.maximum(np.where(dy < 1.5, dome, 0), fh), 0.0)
    holes = np.zeros((SIZE, SIZE), bool)
    for side in (-1, 1):                                    # a dished socket, dark at its core
        u, v = dx - side * 4.2, dy - 1.0
        a = side * 0.22
        u, v = (u * np.cos(a) + v * np.sin(a)) / eye, (-u * np.sin(a) + v * np.cos(a)) / eye
        q = (np.abs(u) / 2.9) ** 3 + (np.abs(v) / 2.4) ** 3
        h = np.where((q < 1) & inside, 0.12 + 0.3 * q, h)
        holes |= (np.abs(u + side * 0.3) / 1.7) ** 2 + (np.abs(v - 0.3) / 1.4) ** 2 < 1
    t = np.clip((dy - 3.3) / 3.9, 0, 1)                     # the nose: a pear, point up
    holes |= (dy > 3.3) & (dy < 7.2) & (ax < 0.45 + 1.5 * t ** 0.8) & ~((ax < 0.3) & (dy > 6.5))
    teeth = (dy > 8.5) & (dy <= 10.5) & (ax < 4.5)
    if carved:
        h = np.where(teeth, 0.62, h)
        h = np.where(teeth & (((dx + 4.5) % 2.25) < 0.45) & (dy > 8.8), 0.42, h)
    else:
        h = np.where(teeth, 0.72, h)
        holes |= teeth & (((dx + 4.5) % 1.8) < 0.5) & (dy > 8.9)
    return np.clip(h, 0, None).astype(np.float32), holes & (h > 0)


def _femur(cy, cx, length, s=1.0, flip=False, kind="femur"):
    """A femur or tibia lying on its side along x, as it is cemented into a
    chapel wall (S-450): a long shaft, and at the hip end a ball on an angled
    neck beside the knob of the trochanter, at the knee end two knuckles.
    A tibia has a broad flat top and a small knob at the ankle. *flip*
    turns it end for end. Returns the height."""
    d = -1 if flip else 1
    half = length / 2
    shaft = _cap(cy, cx, 0, -half * 0.8, 0, half * 0.8, 2.3 * s)
    shaft = shaft * (0.82 + 0.06 * np.cos(np.clip(_wrap(X - cx) / half, -1, 1) * np.pi))
    if kind == "femur":
        hip, knee = cx - d * half, cx + d * half
        neck = _cap(cy, hip, 0, d * 4.5 * s, -3.8 * s, d * 1.0 * s, 1.9 * s) * 0.85
        head = _ball(cy - 4.6 * s, hip, 3.6 * s) * 0.95
        troch = _ball(cy + 1.2 * s, hip + d * 3.6 * s, 3.0 * s, 3.4 * s) * 0.8
        knuckles = np.maximum(_ball(cy - 2.6 * s, knee, 3.4 * s), _ball(cy + 2.6 * s, knee, 3.4 * s)) * 0.92
        flare = _ball(cy, knee - d * 3.5 * s, 3.4 * s, 4.2 * s) * 0.8
        return np.maximum.reduce([shaft, neck, head, troch, knuckles, flare])
    top, ankle = cx - d * half, cx + d * half
    plateau = _dome(np.maximum(_ellipse(cy, top, 4.8 * s, 3.0 * s) ** 3, 0)) * 0.95
    plateau = np.maximum(plateau, _ball(cy, top + d * 3.2 * s, 2.8 * s, 3.6 * s) * 0.85)
    foot = np.maximum(_ball(cy - 1.2 * s, ankle, 2.6 * s), _ball(cy + 1.6 * s, ankle - d * 0.6 * s, 2.0 * s)) * 0.85
    return np.maximum.reduce([shaft, plateau, foot])


def _bone_end(cy, cx, kind, r):
    """One leg bone seen end on, as it faces out of a hague (S-450). A femur
    head is a ball with the small pit where its ligament held, ringed by
    the shadow of its neck; the femur's knee end is two knuckles with a
    deep notch between and a smooth groove over them; a tibia's top is a
    broad oval with two shallow cups and a raised spine between; a broken
    shaft is a ring round the dark marrow hole. Returns ``(height, holes)``."""
    holes = None
    if kind == 0:
        h = _ball(cy, cx, r * 0.9)
        h = h - np.where(_ellipse(cy - r * 0.1, cx + r * 0.22, r * 0.1, r * 0.1) < 1, 0.12, 0)
    elif kind == 1:
        a = _ball(cy, cx - r * 0.46, r * 0.56, r * 0.78)
        b = _ball(cy, cx + r * 0.46, r * 0.56, r * 0.78)
        h = np.maximum(a, b) * 0.95
        h = np.where(_ellipse(cy + r * 0.45, cx, r * 0.4, r * 0.18) < 1, 0, h)
        h = h + np.where(_ellipse(cy - r * 0.45, cx, r * 0.25, r * 0.55) < 1, 0.08, 0)
    elif kind == 2:
        d = _ellipse(cy, cx, r * 0.75, r * 1.0)
        h = np.clip(1 - d, 0, 1) ** 0.3 * (d < 1)
        for side in (-1, 1):
            h = h - np.where(_ellipse(cy, cx + side * r * 0.45, r * 0.38, r * 0.34) < 1, 0.14, 0)
        h = h + _ball(cy, cx, r * 0.12, r * 0.3) * 0.15
    else:
        h = np.where(_ellipse(cy, cx, r * 0.62, r * 0.62) < 1, 0.75, 0.0)
        holes = _ellipse(cy, cx, r * 0.32, r * 0.3) < 1
    return np.clip(h, 0, None), holes


class _Wall:
    """Height, bone id and hole masks for a wall of bones, stamped one bone
    at a time; nearer (higher) surfaces win, as in a stacked wall."""

    def __init__(self):
        self.h = np.zeros((SIZE, SIZE), np.float32)
        self.ids = np.full((SIZE, SIZE), -1, np.int64)
        self.holes = np.zeros((SIZE, SIZE), bool)
        self.kind = np.zeros((SIZE, SIZE), np.int8)        # 0 bone, 1 skull, 2 wood (a shelf)
        self.z = np.zeros((SIZE, SIZE), np.float32)        # true height in pixels, for light
        self.n = 0

    def add(self, prof, depth, holes=None, skull=False, scale=0.45, px=6.0):
        hh = np.where(prof > 0, depth + prof * scale, 0).astype(np.float32)
        take = hh > self.h + 1e-3
        self.h = np.where(take, hh, self.h)
        self.z = np.where(take, prof * px, self.z).astype(np.float32)
        self.ids[take] = self.n
        self.kind[take] = 1 if skull else 0
        if holes is not None:
            self.holes = (self.holes & ~take) | (holes & take)
        else:
            self.holes &= ~take
        self.n += 1

    def board(self, mask, height=0.95):
        """A flat piece of wood (a shelf's board or upright): one piece, in front of the bones."""
        self.h = np.where(mask, height, self.h).astype(np.float32)
        self.z = np.where(mask, 0.0, self.z).astype(np.float32)
        self.ids[mask] = self.n
        self.kind[mask] = 2
        self.holes &= ~mask
        self.n += 1


def _even(rng, pitch, jitter=0.0, start=None):
    """Centres along a row that tile: a whole number of equal steps."""
    n = max(1, round(SIZE / pitch))
    step = SIZE / n
    x0 = rng.uniform(0, step) if start is None else start
    return [x0 + k * step + rng.uniform(-jitter, jitter) for k in range(n)], step


def _bone_finish(wall, rng, base_color, ground, light=0.4):
    """Tone a bone wall: each bone its own shade of old ivory to brown, a
    few clearly darker or paler; lit from the top left, a short shadow down
    and right, dark in sockets and the marrow, and *ground* between."""
    bone = wall.ids >= 0
    pid = np.maximum(wall.ids, 0)
    h = wall.h
    tone = light + _piece_tones(pid, rng, 0.05, 0.16, 0.1)
    tone = tone + (h - 0.35) * 0.3
    gy, gx = _grad(wall.z)                                  # each bone lit as a solid
    gy, gx = np.clip(gy, -2.5, 2.5), np.clip(gx, -2.5, 2.5)
    lam = (gx + gy + 1.3) / np.sqrt(gx * gx + gy * gy + 1) / np.sqrt(3.69)
    # A skull is lit softly so its face stays pale round the dark sockets.
    tone = tone + (lam - 0.68) * np.where(wall.kind == 1, 0.35, 0.75)
    tone = tone + (fbm(rng, 16, 3) - 0.5) * 0.07              # fine wear, no large blotches
    cast = np.clip(np.roll(np.roll(h, 2, 0), 1, 1) - h - 0.05, 0, 1)
    tone = tone - cast * 0.8
    tone = tone - np.clip(0.18 - h, 0, 0.18) * 1.2
    tone = np.where(bone, tone, ground - cast * 0.5)
    tone = np.where(wall.holes & bone, 0.05, tone)
    # Classic EverQuest paints a dark line round a skull and its sockets.
    skull = (wall.kind == 1) & bone
    edge = skull & ~(np.roll(skull, 1, 0) & np.roll(skull, -1, 0) & np.roll(skull, 1, 1) & np.roll(skull, -1, 1))
    edge &= ~wall.holes
    tone = np.where(edge, tone * 0.55, tone)
    colour = BONE * 0.7 + np.array(base_color, np.float32) * 0.3
    return _finish(tone, rng, colour, grit=0.05, spread=0.7)


def _ends(wall, rng, y0, y1, r, depth=(0.15, 0.5), x0=0.0, x1=float(SIZE)):
    """Courses of leg bones end on from *y0* to *y1*, packed until they touch
    as in a real stack, each course set half a bone over, their kinds mixed
    (S-487). Between *x0* and *x1* a course holds whole bones only, so an
    upright at either side cuts none."""
    rows = max(1, round((y1 - y0) / (1.7 * r)))
    pitch = (y1 - y0) / rows
    whole = x1 - x0 >= SIZE
    for k in range(rows):
        cy = y0 + (k + 0.5) * pitch
        if whole:
            xs, _ = _even(rng, 1.86 * r, 0.8, start=(k % 2) * r)
        else:
            n = int((x1 - x0) / (1.86 * r)) - (k % 2)
            lo, step = x0 + (k % 2) * r, (x1 - x0 - 2 * (k % 2) * r) / n
            xs = [lo + (i + 0.5) * step + rng.uniform(-0.6, 0.6) for i in range(n)]
        for x in xs:
            kind = int(rng.choice(4, p=(0.34, 0.3, 0.2, 0.16)))
            prof, holes = _bone_end(cy + rng.uniform(-0.8, 0.8), x, kind, r * rng.uniform(0.8, 1.15))
            wall.add(prof, rng.uniform(*depth), holes, px=r * 0.8)


def _set_skull(wall, rng, cy, cx, s, depth=0.45, tilt=10.0):
    prof, holes = _skull(cy, cx, s, tilt=np.radians(rng.uniform(-tilt, tilt)))
    wall.add(prof, depth + rng.uniform(-0.04, 0.04), holes, skull=True, scale=0.5, px=8.0 * s)


def _skull_row(wall, rng, cy, s, start=0.0, depth=0.45, x0=0.0, x1=float(SIZE)):
    """A row of skulls cheek to cheek at row *cy*."""
    n = max(1, int(round((x1 - x0) / (20.0 * s))) if x1 - x0 >= SIZE else int((x1 - x0) / (20.5 * s)))
    step = (x1 - x0) / n
    for i in range(n):
        _set_skull(wall, rng, cy + rng.uniform(-1.2, 1.2), x0 + start + (i + 0.5) * step + rng.uniform(-1.2, 1.2), s, depth)


def _hague_wall(p, rng):
    """The Paris catacombs' hague (S-450, relaid in S-487): leg bones
    dry-stacked end on until they touch, no mortar, and a band of skulls
    across, ``bands`` of them to a tile. Rows wrap a whole number of bones
    so the tile repeats without a seam."""
    bands = max(1, int(p["bands"]))
    band, sk = SIZE / bands, SHELVES["skull"]
    wall = _Wall()
    for b_ in range(bands):
        top = b_ * band
        _ends(wall, rng, top + 25 * sk, top + band, 7.0)
        _skull_row(wall, rng, top + 12.5 * sk, sk, start=(b_ % 2) * 10 * sk)
    return wall


def _hague(p, rng, base_color):
    wall = _hague_wall(p, rng)
    ground = 0.05 + (fbm(rng, 16, 2) > 0.62) * 0.06
    return _bone_finish(wall, rng, base_color, ground)


def _upright_bone(cy, cx, length, s, flip):
    """A long bone standing on end: ``_femur`` lies along x, so draw it with
    the axes swapped."""
    return _femur(cx, cy, length, s, flip=flip).T


def _cemented_wall(p, rng):
    """Bones set in mortar, the Évora and Faro chapels' way (S-450, relaid in
    S-487): a tight field of bone ends with pale mortar between, and two
    pillars a tile. A pillar is three long bones standing on end, each set
    half a bone down from the next so their knobs lock, running the tile's
    whole height; a skull sits at its head on a bone laid across."""
    wall, sk = _Wall(), SHELVES["skull"]
    _ends(wall, rng, 0, SIZE, 7.0)
    for cx, y0 in ((SIZE * 0.25, 24.0), (SIZE * 0.75, 24.0 + SIZE / 2)):
        for j in range(3):
            for k in range(4):
                prof = _upright_bone(y0 + (j % 2) * 32.0 + k * 64.0, cx + (j - 1) * 8.0, 62.0, 1.35,
                                     flip=rng.random() < 0.5)
                wall.add(prof, 0.6 + rng.uniform(-0.04, 0.04), px=4.0)
        wall.add(_femur(y0 + 21.85, cx, 54.0, 1.5, flip=rng.random() < 0.5), 0.68, px=4.5)
        _set_skull(wall, rng, y0 + 21.85 - 11.5 * sk, cx, sk, depth=0.75, tilt=2.0)     # its teeth on the bone
    return wall


def _cemented(p, rng, base_color):
    wall = _cemented_wall(p, rng)
    mortar = 0.34 + (fbm(rng, 16, 3) - 0.5) * 0.06
    return _bone_finish(wall, rng, base_color, mortar, light=0.5)


def _skull_wall_wall(p, rng):
    """A wall of skulls, as in Czermna's chapel or Rome's Crypt of the Skulls
    (S-450, relaid in S-487): skulls of mixed sizes loosely packed face out,
    each row set half a skull over, and bone ends filling the gaps behind. A
    skull is a third of a player tall, not more: bigger ones read as giants'."""
    wall = _Wall()
    _ends(wall, rng, 0, SIZE, 6.0, depth=(0.08, 0.16))
    rows, across, least, most = (SKULL_WALL[k] for k in ("rows", "across", "least", "most"))
    loose = 2.0 * least
    for r_ in range(rows):
        for i in range(across):
            x = ((r_ % 2) * 0.5 + i + 0.5) * SIZE / across + rng.uniform(-loose, loose)
            _set_skull(wall, rng, (r_ + 0.47) * SIZE / rows + rng.uniform(-loose, loose), x, rng.uniform(least, most),
                       tilt=14.0)
    return wall


def _skull_wall(p, rng, base_color):
    wall = _skull_wall_wall(p, rng)
    ground = 0.06
    return _bone_finish(wall, rng, base_color, ground)


#: The shelved bone wall's layout (S-487): tiers a tile, a board's thickness, the upright's
#: half width, the skulls' size and the bone ends' radius, in pixels of the 256 tile. The
#: numbers are the texture sheet's (``ossuary.shelves``).
SHELVES = dict(ossuary_rules()["shelves"])

#: The wall of skulls' rows a tile, skulls across it, and its smallest and biggest (S-487), from
#: the sheet too (``ossuary.skull_wall``).
SKULL_WALL = dict(ossuary_rules()["skull_wall"])


def _shelves_wall(p, rng):
    """Hallstatt's charnel house (S-450, relaid in S-487): plain boards on one
    upright a tile. A row of skulls stands on each board; under it, in the
    board's shadow, leg bones are stacked end on. Bones and skulls are laid
    between the uprights, so none is cut by one. Returns the wall, its boards
    and upright stamped as wood, with ``under``: the boards' shadow on what
    is below them."""
    tiers, bd, post, sk, r = (SHELVES[k] for k in ("tiers", "board", "post", "skull", "end"))
    bay = SIZE / tiers
    sk_h = 22.0 * sk
    x0, x1 = post + 1.5, SIZE - post - 1.5
    wall = _Wall()
    wall.under = np.zeros((SIZE, SIZE), np.float32)
    wall.lip = np.zeros((SIZE, SIZE), bool)
    boards = []
    for t in range(tiers):
        y0 = t * bay + sk_h                                 # the board's top surface
        _ends(wall, rng, y0 + bd + 1, (t + 1) * bay, r, x0=x0, x1=x1)
        _skull_row(wall, rng, y0 - sk_h / 2 + 1, sk, depth=0.5, x0=x0, x1=x1)
        on = (_wrap(Y - y0) >= 0) & (_wrap(Y - y0) < bd)
        boards.append(on)
        wall.lip |= on & (_wrap(Y - y0) < 2)
        below = _wrap(Y - (y0 + bd))
        wall.under = np.maximum(wall.under, np.clip(1 - below / 12, 0, 1) * (below >= 0)).astype(np.float32)
    wall.posts = np.abs(_wrap(X)) < post                    # one upright, at the tile's edge
    wall.board(wall.posts & ~np.logical_or.reduce(boards), 1.0)
    for on in boards:
        wall.board(on)
    return wall


def _shelves(p, rng, base_color):
    wall = _shelves_wall(p, rng)
    wood_at = wall.kind == 2
    board = wood_at & (wall.h < 0.99)
    posts = wood_at & ~board
    bones = _Wall()
    bones.h, bones.z, bones.holes = np.where(wood_at, 0, wall.h), np.where(wood_at, 0, wall.z), wall.holes
    bones.ids, bones.kind = np.where(wood_at, -1, wall.ids), np.where(wood_at, 0, wall.kind)
    rgb = _bone_finish(bones, rng, base_color, 0.05).astype(np.float32)
    rgb = rgb * (1 - 0.55 * wall.under[..., None])          # the board's shadow on the bones
    wood = np.array((104, 72, 44), np.float32)
    grain = 0.82 + 0.18 * np.sin(Y * 1.9 + fbm(rng, 16, 3) * 9) * 0.5 + (fbm(rng, 32, 2) - 0.5) * 0.12
    face = np.where(wall.lip, 1.3, 0.85) * grain            # lit top edge, front face in half light
    post = (0.75 + 0.15 * np.sin(X * 2.3 + fbm(rng, 16, 2) * 6)) * np.where(np.abs(_wrap(X)) < 1.5, 1.2, 1.0)
    rgb = np.where(posts[..., None], wood * post[..., None], rgb)
    rgb = np.where(board[..., None], wood * face[..., None], rgb)
    edge = posts & ~(np.roll(wall.posts, 1, 1) & np.roll(wall.posts, -1, 1))
    rgb = np.where(edge[..., None], rgb * 0.5, rgb)
    return to_uint8(rgb)


def bones_wall(params, seed):
    """The wall of bones a ``bones`` picture is toned from, before any colour: the ``_Wall``
    its layout stamps, drawn as the painter draws it (the same generator, the same order). For
    the brief's structure (``textures.structure``, S-480). The shelves' boards and upright
    are pieces of ``kind`` 2, wood (S-487)."""
    p = _p("bones", params)
    make = {"stack": _hague_wall, "cemented": _cemented_wall, "skulls": _skull_wall_wall,
            "shelves": _shelves_wall}.get(p["layout"])
    return make(p, np.random.default_rng(seed)) if make else None


@register("bones")
def bones(params, base_color, seed):
    p = _p("bones", params)
    rng = np.random.default_rng(seed)
    layout = p["layout"]
    if layout == "stack":
        return _hague(p, rng, base_color)
    if layout == "cemented":
        return _cemented(p, rng, base_color)
    if layout == "skulls":
        return _skull_wall(p, rng, base_color)
    if layout == "shelves":
        return _shelves(p, rng, base_color)
    raise KeyError(f"bones layout {layout!r}")


# ---------------------------------------------------------------------------
# Relief
# ---------------------------------------------------------------------------

def _glyphs(rng):
    h = np.zeros((SIZE, SIZE), np.float32)
    for gy in range(4):
        for gx in range(4):
            cy, cx = gy * 64 + 32, gx * 64 + 32
            inset = _box(cy, cx, 27, 27)
            block = np.clip(inset / 3, 0, 1) * 0.6
            h = np.maximum(h, block)
            inside = inset > 5
            for _ in range(rng.integers(3, 6)):
                kind = rng.integers(0, 3)
                oy, ox = rng.uniform(-14, 14, 2)
                if kind == 0:
                    m = _ellipse(cy + oy, cx + ox, rng.uniform(4, 8), rng.uniform(4, 8)) < 1
                elif kind == 1:
                    m = _box(cy + oy, cx + ox, rng.uniform(1.5, 3), rng.uniform(6, 14)) > 0
                else:
                    m = _box(cy + oy, cx + ox, rng.uniform(6, 14), rng.uniform(1.5, 3)) > 0
                h = np.where(m & inside, 0.25 if rng.random() < 0.5 else 0.9, h)
    return h


def _serpent(rng):
    k = 2
    centre = 128 + 46 * np.sin(2 * np.pi * k * X / SIZE)
    slope = 46 * 2 * np.pi * k / SIZE * np.cos(2 * np.pi * k * X / SIZE)
    d = np.abs(Y - centre) / np.sqrt(1 + slope ** 2)
    body = np.clip(1 - (d / 20) ** 2, 0, 1)
    f1, f2, _ = cells(220, rng, relax=1)
    scales = np.clip((f2 - f1) / 5, 0, 1)
    h = np.sqrt(body) * (0.7 + 0.3 * scales)
    # Border bands top and bottom.
    band = np.clip(1 - np.abs(np.abs(Y - 128) - 116) / 6, 0, 1) * 0.8
    return np.maximum(h, band)


def _figures(rng):
    """A procession of robed figures with staffs, in two registers."""
    h = np.zeros((SIZE, SIZE), np.float32)
    for row in range(2):
        top = row * 128
        h = np.maximum(h, np.clip(1 - np.abs(Y - (top + 5)) / 4, 0, 1) * 0.8)
        h = np.maximum(h, np.clip(1 - np.abs(Y - (top + 123)) / 4, 0, 1) * 0.8)
        for i in range(4):
            cx = i * 64 + 32 + row * 32
            y = Y - top
            dx = np.abs(_wrap(X - cx))
            robe = (y > 36) & (y < 116) & (dx < 7 + (y - 36) * 0.16)
            shoulders = _dome(_ellipse(top + 40, cx, 6, 12))
            head = _dome(_ellipse(top + 26, cx, 8, 7))
            hat = (y > 10) & (y < 22) & (dx < 4 + (y - 10) * 0.3)
            staff = (np.abs(_wrap(X - (cx + 15))) < 1.6) & (y > 14) & (y < 116)
            knob = _dome(_ellipse(top + 14, cx + 15, 4, 4))
            fold = 0.08 * np.cos(_wrap(X - cx) * 0.9) * robe
            fig = np.maximum.reduce([robe * (0.7 + fold), shoulders * 0.8, head * 0.9,
                                     hat * 0.75, staff * 0.7, knob * 0.8])
            h = np.maximum(h, fig.astype(np.float32))
    return h


def _leaf(rng):
    stem_y = 128 + 40 * np.sin(2 * np.pi * 2 * X / SIZE)
    h = np.clip(1 - np.abs(Y - stem_y) / 5, 0, 1) * 0.8
    for i in range(8):
        x = i * 32 + 16
        y = 128 + 40 * np.sin(2 * np.pi * 2 * x / SIZE)
        side = 1 if i % 2 else -1
        leaf = _dome(_ellipse(y + side * 22, x + 6, 18, 7, 0.6 * side))
        vein = np.abs(_ellipse(y + side * 22, x + 6, 18, 1.2, 0.6 * side)) < 1
        h = np.maximum(h, np.where(vein & (leaf > 0), leaf * 0.6, leaf))
        curl = _dome(_ellipse(y - side * 20, x - 10, 7, 7))
        h = np.maximum(h, curl * 0.7 - (_ellipse(y - side * 20, x - 10, 3, 3) < 1) * 0.5)
    return np.clip(h, 0, 1)


def _niches(rng):
    """Tiers of arched burial niches cut into the rock; some are sealed."""
    h = np.full((SIZE, SIZE), 0.7, np.float32)
    sealed = np.zeros((SIZE, SIZE), bool)
    for row in range(4):
        cy = row * 64 + 30
        for i in range(4):
            cx = i * 64 + 32 + (row % 2) * 32
            rect = _box(cy + 10, cx, 14, 22) > 0
            arch = _ellipse(cy - 2, cx, 16, 22) < 1
            hole = rect | (arch & (_wrap(Y - cy) < 10))
            if rng.random() < 0.3:
                h = np.where(hole, 0.55, h)
                sealed |= hole
            else:
                # Deeper toward the top: the arch casts its shadow inside.
                inner = np.clip((_wrap(Y - (cy - 18)) / 42), 0, 1)
                h = np.where(hole, 0.0 + inner * 0.12, h)
    return h, sealed


@register("relief")
def relief(params, base_color, seed):
    p = _p("relief", params)
    rng = np.random.default_rng(seed)
    motif = p["motif"]
    sealed = None
    if motif == "glyph":
        h = _glyphs(rng)
    elif motif == "serpent":
        h = _serpent(rng)
    elif motif == "figures":
        h = _figures(rng)
    elif motif == "leaf":
        h = _leaf(rng)
    elif motif == "niches":
        h, sealed = _niches(rng)
    else:
        raise KeyError(f"relief motif {motif!r}")
    depth = float(p["depth"])
    tone = _stone(rng, p["grain"]) + _emboss(h * 8, 0.11 * depth)
    tone = tone - (1 - np.clip(h / 0.3, 0, 1)) * 0.22 * depth      # recesses fall dark
    if sealed is not None:
        tone = np.where(sealed, tone + 0.18 + (fbm(rng, 32, 2) - 0.5) * 0.1, tone)
    return _finish(tone, rng, base_color)


# ---------------------------------------------------------------------------
# Vault
# ---------------------------------------------------------------------------

def _running_bond(bw, bh):
    """Equal blocks, each course offset exactly half a block: (id, edge)."""
    row = (Y // bh).astype(int)
    xs = X + (row % 2) * bw / 2
    col = (xs // bw).astype(int) % (SIZE // bw)
    u, v = xs % bw, Y % bh
    edge = np.minimum.reduce([u, bw - u, v, bh - v])
    return row * (SIZE // bw) + col, edge


def _herringbone(cells_across=6):
    """Bricks twice as long as wide laid at 45 degrees in a herringbone, so the
    joints zigzag up the vault: (id, edge). The cell size is chosen so the
    pattern repeats exactly on the tile."""
    c = SIZE / (np.sqrt(2) * cells_across)
    a = (X - Y) / (np.sqrt(2) * c)
    b = (X + Y) / (np.sqrt(2) * c)
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    fa, fb = a - i, b - j
    k = (i - j) % 4
    horiz = k < 2                                    # long side along a
    bi = np.where(horiz, np.where(k == 0, i, i - 1), i)
    bj = np.where(horiz, j, np.where(k == 3, j, j - 1))
    along = np.where(horiz, np.where(k == 0, fa, 1 + fa), np.where(k == 3, fb, 1 + fb))
    across = np.where(horiz, fb, fa)
    edge = c * np.minimum(np.minimum(along, 2 - along), np.minimum(across, 1 - across))
    period = 2 * cells_across
    u1, u2 = (bi + bj) % period, (bi - bj) % period
    ids = (u1 * period + u2) * 2 + horiz
    return ids, edge


@register("vault")
def vault(params, base_color, seed):
    p = _p("vault", params)
    rng = np.random.default_rng(seed)
    layout = p["layout"]
    if layout == "barrel":
        bond = p["bond"]
        if bond == "herringbone":
            ids, edge = _herringbone()
        elif bond == "running":
            # ``block``: a brick's size, or a roof slab's (a tomb's long capstones).
            ids, edge = _running_bond(*(int(v) for v in p["block"]))
        else:
            ids, _, _, edge, _, _ = ashlar(72, 32, 0.25, rng, bond=True)
        bevel = np.clip(edge / 4, 0, 1)
        tone = 0.5 + per_cell(ids, rng, 0.1) + _emboss(bevel * 6, 0.08)
        tone = tone - (1 - bevel) * 0.12
        tone = np.where(edge < 1.8, 0.14, tone)
    elif layout == "corbel":
        block_id, dx, dy, edge, width, hh = ashlar(72, 32, 0.25, rng, bond=True)
        tone = 0.5 + per_cell(block_id, rng, 0.1)
        tone = np.where(edge < 2.5, 0.16, tone)
        # Each course steps out over the one below: a lit top, a shadowed lip.
        course = dy / hh
        tone = tone + (0.5 - course) * 0.22
        tone = np.where(course > 0.86, tone - 0.25, tone)
    elif layout == "rib":
        bay = SIZE // vault_panels("rib")
        u, v = (X % bay) - bay // 2, (Y % bay) - bay // 2
        diag = np.minimum(np.abs(u - v), np.abs(u + v)) / np.sqrt(2)
        trans = np.minimum(bay // 2 - np.abs(u), bay // 2 - np.abs(v))
        rib = np.minimum(diag, trans)
        h = np.clip(1 - rib / 7, 0, 1) ** 0.6
        web = 0.55 + (fbm(rng, 8, 4) - 0.5) * 0.18
        # Webbing in small courses, joints faint.
        course = (Y % 12) < 1.2
        web = np.where(course & (rib > 8), web - 0.12, web)
        tone = np.where(rib < 7, 0.5 + _emboss(h * 10, 0.08) + h * 0.12, web - np.clip(1 - rib / 14, 0, 1) * 0.1)
        boss = _dome(_ellipse(64, 64, 9, 9))
        boss = np.maximum(boss, _dome(_ellipse(192, 192, 9, 9)))
        boss = np.maximum(boss, _dome(_ellipse(64, 192, 9, 9)))
        boss = np.maximum(boss, _dome(_ellipse(192, 64, 9, 9)))
        tone = np.where(boss > 0, 0.55 + _emboss(boss * 10, 0.1), tone)
    elif layout == "coffered":
        coffer = SIZE // vault_panels("coffered")
        u, v = (X % coffer) - coffer // 2, (Y % coffer) - coffer // 2
        inset = coffer // 2 - np.maximum(np.abs(u), np.abs(v))
        h = np.select([inset < 5, inset < 9, inset < 13], [1.0, 0.66, 0.33], 0.0)
        tone = _stone(rng, p["grain"]) + _emboss(h * 6, 0.12) - (1 - h) * 0.1
        rose = _dome(_ellipse(32, 32, 7, 7)) + 0 * Y
        for oy in (0, 64, 128, 192):
            for ox in (0, 64, 128, 192):
                r = _dome(_ellipse(32 + oy, 32 + ox, 6, 6))
                tone = np.where(r > 0, 0.6 + _emboss(r * 8, 0.12), tone)
        del rose
    else:
        raise KeyError(f"vault layout {layout!r}")
    tone = tone + (fbm(rng, 16, 4) - 0.5) * 0.3 * p["grain"]
    return _finish(tone, rng, base_color)


# ---------------------------------------------------------------------------
# Trim
# ---------------------------------------------------------------------------

def _long(a, n):
    """Squash a field painted ``n`` tiles long back into one tile along X: a frame drawn
    ``length`` frame widths to the repeat is stretched that much along it in the zone, so
    its noise, joints and chips are painted that much finer along X to come out round."""
    return a if n == 1 else a.reshape(SIZE, SIZE, n).mean(axis=2)


def _long_fbm(rng, n, base_period, octaves):
    """Noise for a tile stretched ``n`` times along X (see ``_long``); rows need not wrap,
    a frame's tile runs across it once."""
    if n == 1:
        return fbm(rng, base_period, octaves)
    return _long(fbm(rng, base_period * n, octaves, size=SIZE * n)[:SIZE], n)


def _wear(tone, rng, n, dirt=0.16, chips=0.1):
    """The wear the classic walls carry, put on a frame so it sits among them: broad
    grime darker at the frame's outer edge (rubbed lighter towards the opening) and small
    chips, lifting its contrast to the classic band's median (lum_std about 0.07)."""
    grime = _long_fbm(rng, n, 3, 4)
    tone = tone - np.clip(grime - 0.45, 0, 1) * dirt * 2
    tone = tone - np.clip(1 - Y / 90, 0, 1) * dirt * 0.4
    chip = _long_fbm(rng, n, 24, 2) > 0.82
    return np.where(chip, tone - chips, tone)


#: The ledge under a bone wall (S-487): the rows its lit top edge and its face end at (under it
#: is a grout line), how many slabs cross the tile, and how many of the wall's tiles it is laid
#: across (``builder.assign_texel_densities``), from the texture sheet (``ossuary.sill``).
SILL = dict(ossuary_rules()["sill"])


def sill_course():
    """The ledge under a bone wall, as a stone alcove's is: long slabs, each two bricks of the
    wall under it, flush and straight. Its height (0 the grout line it sits on, 1 the slabs'
    top edge), which slab each pixel is of, and the slabs' first columns and lengths
    by pixel. A slab starts on a whole column, so every joint is one clean line."""
    cuts = np.round(np.arange(SILL["slabs"] + 1) * SIZE / SILL["slabs"]).astype(int)
    slab = np.searchsorted(cuts, X, side="right") - 1
    h = np.where(Y < SILL["top"], 1.0, 0.86 - 0.1 * Y / SILL["foot"])
    return np.where(Y < SILL["foot"], h, 0.0).astype(np.float32), slab, cuts[slab], np.diff(cuts)[slab]


#: A skull cornice's bands (S-487): the foot of its flat top, of its rope, of the band its skulls
#: are carved in, and of its lower band (where the shadowed wall under it starts); how many
#: skulls cross the tile, and how long a stone of the course is.
#: The numbers are the texture sheet's (``ossuary.skull_course``).
SKULL_COURSE = tuple(ossuary_rules()["skull_course"][k] for k in ("top", "rope", "band", "foot", "skulls", "stone"))


def skull_course():
    """An ossuary's cornice (S-487): a stone course with a thin twisted rope over a row of carved
    skulls, each the same, with clean teeth. Its height (0 the wall under it, 1 its flat top),
    where a skull is cut through (sockets, nose), and the joints between its stones."""
    top, rope, band, foot, n, stone = SKULL_COURSE
    h = np.select([Y < top, Y < rope, Y < band, Y < foot], [1.0, 0.5, 0.42, 0.72], 0.0)
    cy, half = (top + rope) / 2, (rope - top) / 2 - 3
    rise = np.clip(1 - ((Y - cy) / half) ** 2, 0, 1)
    t = ((X + (Y - cy)) % (SIZE / 12)) / (SIZE / 12)
    strand = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1))
    h = np.where(rise > 0, np.maximum(h, 0.5 + 0.5 * np.sqrt(rise) * (0.3 + 0.7 * strand)), h)
    holes = (rise > 0.15) & (t < 0.06)                      # the cut between two strands
    for k in range(n):
        prof, cut = _skull((rope + band) / 2, (k + 0.5) * SIZE / n, 2.5, lean=0.0, carved=True)
        h = np.where(prof > 0, 0.45 + 0.5 * prof, h)
        holes = (holes & ~(prof > 0)) | cut
    joint = (np.minimum(X % stone, stone - X % stone) < 1.5) & (Y < foot)
    return h.astype(np.float32), holes, joint


def _profile(y, steps):
    """A moulding profile: a sum of rounded bands ``(centre, half, height)``."""
    h = np.zeros_like(y)
    for c, half, height in steps:
        h = np.maximum(h, np.sqrt(np.clip(1 - ((y - c) / half) ** 2, 0, 1)) * height)
    return h


@register("trim")
def trim(params, base_color, seed):
    p = _p("trim", params)
    rng = np.random.default_rng(seed)
    prof = p["profile"]
    if prof == "moulding":
        h = _profile(Y, [(20, 20, 0.5), (60, 18, 0.9), (96, 10, 0.6), (128, 26, 1.0),
                         (168, 12, 0.6), (200, 22, 0.85), (240, 16, 0.5)])
        tone = 0.42 + _emboss(h * 40, 0.16) + h * 0.16
    elif prof == "dentil":
        h = _profile(Y, [(24, 24, 0.7), (232, 24, 0.7)])
        teeth = (Y > 64) & (Y < 192) & ((X % 32) < 22)
        h = np.where(teeth, 0.9, np.where((Y > 64) & (Y < 192), 0.2, h))
        tone = 0.5 + _emboss(h * 20, 0.12) + (h - 0.5) * 0.5
    elif prof == "rope":
        band = np.clip(1 - ((Y - 128) / 96) ** 2, 0, 1)
        s_ = ((X + Y * 0.6) % 40) / 40
        strand = np.sqrt(np.clip(1 - (2 * s_ - 1) ** 2, 0, 1))
        h = np.sqrt(band) * (0.45 + 0.55 * strand)
        fibre = np.sin(2 * np.pi * (X - Y * 1.4) / 6) * 0.03 * (band > 0)
        tone = np.where(band > 0, 0.3 + h * 0.35 + _emboss(h * 30, 0.05) + fibre, 0.12)
    elif prof == "sill":
        # The ledge the bones stand on (S-487), in place of S-453's bricks on edge, which read
        # as a fence. The tile's top and foot are the band's edges.
        h, slab, left, long_ = sill_course()
        tones = rng.uniform(-0.05, 0.05, SILL["slabs"])
        face = h > 0
        tone = 0.5 + tones[slab] + np.where(Y < SILL["top"], 0.16, 0) + _emboss(h * 30, 0.12)
        tone = np.where((X == left) | (X == left + long_ - 1), 0.12, tone)
        tone = np.where(face, tone, 0.08)
        tone = tone + (fbm(rng, 10, 3) - 0.5) * 0.12
        return _finish(tone, rng, base_color, grit=0.06)
    elif prof == "skulls":
        # An ossuary's cornice (S-487), in place of S-453's rows of bone ends, which read as cut
        # logs: dressed stone, a rope and a row of carved skulls. The tile's top is the ceiling side.
        foot = SKULL_COURSE[3]
        h, holes, joint = skull_course()
        tone = 0.44 + _emboss(h * 40, 0.16) + h * 0.14
        tone = np.where(holes, 0.14, np.where(joint, 0.26, tone))
        tone = np.where(Y >= foot, 0.06 + ((Y - foot) / (SIZE - foot)) * 0.22, tone)
        tone = tone + (fbm(rng, 12, 3) - 0.5) * 0.08
        return _finish(tone, rng, base_color, grit=0.05)
    elif prof == "surround":
        # A door surround's dressed stone (S-453): one squared block to the repeat, laid
        # ``length`` frame widths long (turned on the jambs) so its stones are as big as the
        # wall's own, as jamb and head stones are. A mortar joint at its ends and sides, a
        # tooled margin round it a little lighter and smoother, and a rougher pitched face
        # inside, the way a mason dresses the stones that frame an opening.
        n = int(p["length"])
        Xl = (np.mgrid[0:SIZE, 0:SIZE * n][1] + 0.5).astype(np.float32)
        Yl = np.repeat(Y, n, axis=1)
        joint, margin = 4, 22
        e = np.minimum(np.minimum(Xl, SIZE * n - Xl), np.minimum(Yl, SIZE - 1 - Yl))
        face = fbm(rng, 16 * n, 4, size=SIZE * n)[:SIZE]
        tone = np.where(e < joint, 0.1,
                        np.where(e < margin, 0.6 + np.where(e < joint + 3, 0.1, 0),
                                 0.5 + (face - 0.5) * 0.36 + _emboss(face * 20, 0.08)))
        tone = tone - np.where((e >= joint) & (e < margin)
                               & ((Yl > SIZE - margin) | (Xl > SIZE * n - margin)), 0.1, 0)
        tone = _wear(_long(tone, n), rng, n)
        return _finish(tone, rng, base_color, grit=0.07, spread=0.62)
    elif prof == "architrave":
        # A classical door architrave (S-453), for a temple's dressed stone and carved walls:
        # an ovolo at the outer edge, then three fasciae stepping back towards the opening,
        # each with a fillet and a shadow line under its edge, as the Greek and Roman orders
        # frame a door. The tile's top is the outer edge, its foot the opening's; on the
        # jambs it is turned (``turn``) so the bands run round the door.
        h = _profile(Y, [(26, 26, 1.0)])
        h = np.where(Y >= 46, np.select([Y < 108, Y < 172], [0.75, 0.5], 0.25), h)
        h = np.where((Y >= 46) & (Y < 54), 0.95, h)                    # fillet under the ovolo
        tone = 0.36 + _emboss(h * 40, 0.24) + h * 0.3
        for edge in (46, 108, 172):
            tone = np.where((Y >= edge) & (Y < edge + 5), tone - 0.22, tone)
        tone = np.where(SIZE - Y <= 3, tone + 0.12, tone)               # the arris at the opening
        tone = tone + (fbm(rng, 16, 4) - 0.5) * 0.08
        tone = _wear(tone, rng, int(p["length"]), dirt=0.1, chips=0.05)
        return _finish(tone, rng, base_color, grit=0.05)
    elif prof == "rustic":
        # Rusticated blocks round a fortress door (S-453): a long block and a short one to
        # the repeat, which runs ``length`` frame widths, so turned on the jambs (``turn``)
        # they read as long-and-short quoins at least as big as the wall's stones; deep
        # V-joints all round each and a rock face standing proud, as forts and gatehouses
        # dress the stones of an opening.
        n = int(p["length"])
        L = SIZE * n
        Xl = (np.mgrid[0:SIZE, 0:L][1] + 0.5).astype(np.float32)
        Yl = np.repeat(Y, n, axis=1)
        cut = round(L * 0.6)
        e = np.minimum(Yl, SIZE - 1 - Yl).astype(np.float64)
        for a, b in ((0, cut), (cut, L)):
            inb = (Xl >= a) & (Xl < b)
            e = np.where(inb, np.minimum(e, np.minimum(Xl - a, b - Xl)), e)
        rock = fbm(rng, 8 * n, 4, size=L)[:SIZE]
        h = np.clip(e / 18, 0, 1)
        tone = np.where(e < 3, 0.06, 0.3 + h * 0.2 + (rock - 0.5) * 0.46 + _emboss(rock * 30, 0.12))
        lit = (Yl < 18) | (Xl < 18) | ((Xl >= cut) & (Xl < cut + 18))   # chamfers facing the light
        tone = np.where((e >= 3) & (e < 18), 0.22 + (e / 18) * 0.2 + np.where(lit, 0.16, -0.04), tone)
        tone = np.where((Xl >= cut) & (e >= 18), tone - 0.05, tone)
        tone = _wear(_long(tone, n), rng, n)
        return _finish(tone, rng, base_color, grit=0.08, spread=0.62)
    elif prof == "gauged":
        # A gauged brick reveal (S-453) for a brick wall: bricks set on end across the head,
        # a soldier course, and turned on the jambs (``turn``) to lie in courses down them.
        # Two bricks to the tile keep the wall's brick size; the joints are as dark as the
        # wall's mortar and each brick takes its own tone and a worn, lit top edge, so the
        # reveal reads as the wall's own brick and not as a smooth band.
        n = 2
        bw = SIZE / n
        col = np.floor(X / bw).astype(np.int64) % n
        dx = X % bw
        tones = rng.uniform(-0.09, 0.09, n)
        joint = (dx < 3) | (dx > bw - 3) | (Y < 3)
        face = fbm(rng, 16, 4)
        tone = 0.52 + tones[col] + (face - 0.5) * 0.22 + _emboss(face * 14, 0.06)
        tone = tone + np.where(dx < 8, 0.07, 0) - np.where(bw - dx < 8, 0.08, 0)
        tone = np.where(SIZE - Y <= 6, tone + 0.1, tone)
        tone = _wear(np.where(joint, 0.16, tone), rng, 1, dirt=0.12)
        return _finish(tone, rng, base_color, grit=0.07, spread=0.62)
    elif prof == "stucco":
        # A plaster architrave (S-453) for a plastered wall: a flat raised band with a quirk
        # at the outer edge and a bead along the opening, turned on the jambs (``turn``), and
        # stained and cracked as the plaster round it is, so it is the same render dressed
        # up and not a clean new band.
        n = int(p["length"])
        h = np.where(Y < 10, 0.0, 0.6)
        h = np.maximum(h, _profile(Y, [(220, 18, 1.0)]))
        tone = 0.52 + _emboss(h * 40, 0.14) + h * 0.1
        tone = np.where((Y >= 10) & (Y < 14), 0.18, tone)
        tone = np.where((Y >= 196) & (Y < 200), tone - 0.14, tone)
        stain = _long_fbm(rng, n, 4, 5)
        tone = tone + (stain - 0.5) * 0.3
        crack = np.abs(_long_fbm(rng, n, 6, 3) - 0.5) < 0.012
        tone = np.where(crack & (Y > 14), tone - 0.22, tone)
        tone = _wear(tone, rng, n, dirt=0.1, chips=0.06)
        return _finish(tone, rng, base_color, grit=0.05, spread=0.62)
    elif prof == "casing":
        # A timber door casing (S-453) for a timbered wall: a planed board, grain along it, so
        # turned on the jambs (``turn``) the posts' grain runs up them; a chamfer along the
        # opening's edge and the board's shadow at its outer edge.
        g, _knot = _grain(rng, rings=9)
        tone = g - 0.06
        tone = np.where(Y < 8, 0.14, tone)
        tone = np.where(SIZE - Y < 22, tone + 0.12 - (SIZE - Y) / 22 * 0.04, tone)
        tone = np.where((SIZE - Y >= 22) & (SIZE - Y < 25), tone - 0.12, tone)
        return _finish(tone, rng, base_color, grit=0.04)
    elif prof == "strap":
        face = (Y > 24) & (Y < 232)
        h = np.where(face, 0.6, 0.0) + np.where(np.abs(Y - 128) > 96, 0.2, 0)
        for cx in range(16, SIZE, 32):
            for cy in (52, 204):
                h = np.maximum(h, 0.6 + _dome(_ellipse(cy, cx, 7, 7)) * 0.4)
        tone = 0.5 + _emboss(h * 30, 0.07) + (fbm(rng, 32, 3) - 0.5) * 0.12
        scratches = np.sin((X * 3.1 + fbm(rng, 4, 2) * 40)) > 0.995
        tone = np.where(scratches, tone + 0.15, tone)
        return _finish(tone, rng, base_color, grit=0.04, spread=0.7)
    elif prof == "riveted":
        # An iron door frame (S-453) for a riveted iron wall: a plate strap with a row of
        # domed rivets along each edge at the wall plates' own pitch, a dark seam at both
        # edges, and rust bleeding from the rivets and the foot of the plate as on the wall.
        n = int(p["length"])
        h = np.where((Y > 10) & (Y < 246), 0.55, 0.0)
        rivet = np.zeros_like(Y)
        for cx in range(14, SIZE, 28):
            for cy in (30, 226):
                rivet = np.maximum(rivet, _dome(_ellipse(cy, cx, 8, 8)))
        h = np.maximum(h, 0.55 + rivet * 0.45)
        plate = fbm(rng, 8, 4)
        tone = 0.5 + _emboss(h * 34, 0.1) + (plate - 0.5) * 0.18
        tone = np.where((Y <= 10) | (Y >= 246), 0.12, tone)
        tone = _wear(tone, rng, n, dirt=0.12, chips=0.05)
        rgb = _finish(tone, rng, base_color, grit=0.06, spread=0.68).astype(np.float32)
        bleed = np.clip((_long_fbm(rng, n, 5, 4) - 0.42) * 2.6, 0, 1)
        near = np.clip(1 - np.minimum(np.abs(Y - 30), np.abs(Y - 226)) / 40, 0, 1)
        m = np.clip(bleed * (0.35 + 0.65 * near), 0, 0.85)[..., None]
        rust = np.array(PATINA["rust"], np.float32) * (0.7 + tone[..., None] * 0.6)
        return to_uint8(rgb * (1 - m) + rust * m)
    elif prof == "gilt":
        # A gilt frame (S-453) for a gem wall: a bright gold bead at each edge with a dark
        # line inside it, a flat field of beaten gold between, and dark tarnish in the
        # recesses, as gold work is shown with strong lights and darks.
        n = int(p["length"])
        h = _profile(Y, [(18, 14, 1.0), (238, 14, 1.0)])
        h = np.maximum(h, np.where((Y > 40) & (Y < 216), 0.55, 0.0))
        beat = _long_fbm(rng, n, 16, 3)
        tone = 0.5 + _emboss(h * 44, 0.2) + h * 0.22 + (beat - 0.5) * 0.14
        for a, b in ((34, 40), (216, 222)):
            tone = np.where((Y >= a) & (Y < b), 0.1, tone)
        tone = np.where((Y < 4) | (Y > 251), 0.08, tone)
        tone = _wear(tone, rng, n, dirt=0.1, chips=0.0)
        return _finish(tone, rng, base_color, grit=0.04, spread=0.75)
    else:
        raise KeyError(f"trim profile {prof!r}")
    tone = tone + (fbm(rng, 16, 4) - 0.5) * 0.12
    return _finish(tone, rng, base_color)


# ---------------------------------------------------------------------------
# Timber
# ---------------------------------------------------------------------------

def _knots(rng, n, r_lo, r_hi, rows=None):
    """Knots as ``(ky, kx, R)``; with *rows* (centre, half width) one per board."""
    out = []
    for i in range(n):
        if rows:
            cy, half = rows[i % len(rows)]
            out.append((cy + rng.uniform(-half * 0.4, half * 0.4), rng.uniform(0, SIZE),
                        rng.uniform(r_lo, min(r_hi, half * 0.55))))
        else:
            out.append((rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(r_lo, r_hi)))
    return out


def _grain(rng, rings=14, knots=(), aspect=1.6, phase=None):
    """Wood grain running along x, as ring lines that bend round each knot.

    A knot is a branch the trunk grew around, so the grain flows past it like
    water round a post: the lines are the streamlines of flow round a circle
    (stream function ``y (1 - R^2 / r^2)``), squeezed together beside the knot
    and straight again a few radii away. The knot itself is a dark, tight set
    of rings with a darker rim. Returns ``(tone, inside_knot)``."""
    v = Y.copy()
    inside = np.zeros((SIZE, SIZE), bool)
    knot_tone = np.zeros((SIZE, SIZE), np.float32)
    for ky, kx, R in knots:
        dx = _wrap(X - kx) / aspect
        dy = _wrap(Y - ky)
        d2 = np.maximum(dx * dx + dy * dy, 1e-3)
        fade = np.exp(-d2 / (5 * R) ** 2)
        v = v - dy * np.minimum(R * R / d2, 1.0) * fade
        d = np.sqrt(d2)
        k = d < R
        inside |= k
        rings_k = 0.5 + 0.5 * np.cos(d / R * np.pi * 3)
        knot_tone = np.where(k, -0.25 - rings_k * 0.12 - np.clip((d - R * 0.8) / (R * 0.2), 0, 1) * 0.15, knot_tone)
        # Resin and weather darken the wood just round a knot.
        knot_tone = knot_tone - np.where(~k, np.exp(-((d - R) / (R * 0.8)) ** 2) * 0.08, 0)
    if phase is not None:
        v = v + phase
    warp = fbm(rng, base_period=2, octaves=3) * 14 + fbm(rng, 8, 3) * 3
    lines = np.sin(2 * np.pi * (v + warp) / SIZE * rings)
    streak = fbm(rng, base_period=4, octaves=3)
    tone = 0.5 + 0.11 * lines + (streak - 0.5) * 0.14 + knot_tone
    return tone, inside


@register("timber")
def timber(params, base_color, seed):
    p = _p("timber", params)
    rng = np.random.default_rng(seed)
    form, wear = p["form"], float(p["wear"])
    if form == "deck":
        # Boards in a stepped butt-joint pattern, as a deck is laid: each
        # row's end joint sits 1/n of a board further along than the row
        # before, every joint on a joist, so the joints climb in a repeating
        # stair of n rows ("three-row" or "four-row" butt pattern).
        n = int(p["stagger"])
        rows = 2 * n if 2 * n * 24 <= SIZE else n
        w = SIZE / rows
        plank = np.minimum((Y / w).astype(int), rows - 1)
        off = (plank % n) * SIZE / n
        along = (X - off) % SIZE                        # 0 at this row's joint
        joist = SIZE / n if SIZE / n <= 64 else SIZE / (2 * n)
        centres = [((i + 0.5) * w, w / 2) for i in range(rows)]
        knots = _knots(rng, rows, 2.5, 6.0, centres) if p["knots"] else ()
        shift = rng.uniform(0, SIZE, rows).astype(np.float32)
        tone, _ = _grain(rng, rings=26, knots=knots, phase=shift[plank])
        # One board per row per tile (the butt joint wraps), so a row is a board.
        tone = tone + _piece_tones(plank, rng, 0.035, 0.12, 0.07)
        across = Y - plank * w
        # Ends weather darker than the middle; the walked-on middle wears pale.
        end = np.minimum(along, SIZE - along)
        tone = tone - np.clip(1 - end / 18, 0, 1) * 0.1
        tone = tone + np.sin(np.pi * across / w) * wear * 0.1
        jpos = (X - off) % joist
        jx = np.minimum(jpos, joist - jpos)                 # distance to the joist line
        # One pair of nails where a board crosses a joist; at a joint each
        # board end gets its own pair, either side of the joint.
        at_joint = along < joist / 2
        side = np.where(at_joint | (along > SIZE - joist / 2), 5.0, 0.0)
        nail_pos = [0.28 * w, 0.72 * w]
        nail = np.zeros((SIZE, SIZE), bool)
        stain = np.zeros((SIZE, SIZE), np.float32)
        for ny in nail_pos:
            nail |= ((jx - side) ** 2 + (across - ny) ** 2) < 2.6
            stain += np.exp(-(((jx - side) / 3) ** 2 + ((across - ny - 3) / 5) ** 2)) * 0.12
        tone = tone + _lips(np.minimum(along, 60), across, SIZE, w, 0.08, 0.1, 2.5)
        tone = tone - stain
        tone = np.where(nail, 0.1, tone)
        tone = np.where((across < 1.6) | (across > w - 0.6), 0.05, tone)   # gaps between rows
        tone = np.where(along < 1.4, 0.05, tone)                            # butt joint
    elif form == "beam":
        knots = _knots(rng, int(p["knots"]) and 3, 5.0, 10.0)
        tone, _ = _grain(rng, rings=22, knots=knots)
        tone = tone + np.cos(2 * np.pi * X / 48) * 0.035
        checks = np.abs(np.sin(2 * np.pi * (Y + fbm(rng, 2, 3) * 30) / SIZE * 3)) < 0.02
        tone = np.where(checks & (fbm(rng, 4, 2) > 0.5), tone - 0.3, tone)
        for cx in (64, 192):
            bolt = _ellipse(128, cx, 6, 6) < 1
            tone = np.where(bolt, 0.18 + _dome(_ellipse(126, cx - 2, 5, 5)) * 0.25, tone)
        tone = tone + np.sin(np.pi * Y / SIZE) * 0.06 - 0.03
    elif form == "pole":
        knots = _knots(rng, int(p["knots"]) and 2, 4.0, 7.0)
        tone, _ = _grain(rng, rings=30, knots=knots, aspect=2.2)
        tone = tone + (np.cos(2 * np.pi * (Y - 96) / SIZE) * 0.18)   # round: lit along one side
    else:
        raise KeyError(f"timber form {form!r}")
    return _finish(tone, rng, base_color, grit=0.05)


# ---------------------------------------------------------------------------
# Metal
# ---------------------------------------------------------------------------

def _run_down(src, length=56, keep=0.955, rng=None):
    """Streaks that run down from each source, fading, wobbling a little."""
    out = src.astype(np.float32).copy()
    cur = out.copy()
    for _ in range(length):
        cur = np.roll(cur, 1, 0) * keep
        out = np.maximum(out, cur)
    if rng is not None:
        out = out * (0.55 + 0.45 * fbm(rng, base_period=16, octaves=2))
    return out


def _rivet_rows(cy, cx_list, r=3.6):
    h = np.zeros((SIZE, SIZE), np.float32)
    for cx in cx_list:
        h = np.maximum(h, _dome(_ellipse(cy, cx, r, r)))
    return h


@register("metal")
def metal(params, base_color, seed):
    """Plating in Ak'Anon's manner: big dull panels, deep seams with a lit
    lip, fat rivets along every seam, dirt pooled low in each panel, and the
    weather (rust, verdigris or tarnish) starting at the rivets and seams and
    running down. The metal is the base colour; only the weathering differs."""
    p = _p("metal", params)
    rng = np.random.default_rng(seed)
    form = p["form"]
    kind = p["patina_kind"]
    h = np.zeros((SIZE, SIZE), np.float32)
    seam = np.zeros((SIZE, SIZE), bool)
    src = np.zeros((SIZE, SIZE), np.float32)
    if form in ("plate", "band"):
        ph = int(p["panel"])
        pw = 128 if form == "plate" else SIZE
        row = (Y // ph).astype(int)
        shifted = X + (row % 2) * (pw / 2 if form == "plate" else 0)
        u = shifted % pw
        v = Y % ph
        ids = row * 4 + ((shifted // pw) % 4).astype(int)
        edge = np.minimum.reduce([u, pw - u, v, ph - v]) if form == "plate" else np.minimum(v, ph - v)
        h = np.clip(edge / 5, 0, 1) * 0.5
        piece = _piece_tones(ids.astype(int), rng, 0.03, 0.12, 0.07)
        seam = edge < 1.5
        rv = np.zeros_like(h)
        pitch = float(p["rivet_pitch"])
        if form == "plate":
            # One even rivet grid per panel: the same inset from every edge
            # and the same pitch along every edge, corners shared, so no
            # rivet crowds another (Hodge, S-450: "spaced evenly").
            inset = pitch / 2
            nx = max(1, round((pw - 2 * inset) / pitch))
            ny = max(1, round((ph - 2 * inset) / pitch))
            xs = inset + np.arange(nx + 1) * (pw - 2 * inset) / nx
            ys = inset + np.arange(ny + 1) * (ph - 2 * inset) / ny
            ring = [(x_, y_) for y_ in ys for x_ in xs
                    if y_ in (ys[0], ys[-1]) or x_ in (xs[0], xs[-1])]
            for r_ in range(SIZE // ph):
                start = (r_ % 2) * (pw / 2)
                for k in range(SIZE // pw + 1):
                    for x_, y_ in ring:
                        cx = (k * pw - start + x_) % SIZE
                        rv = np.maximum(rv, _dome(_ellipse(r_ * ph + y_, cx, 3.6, 3.6)))
        lips = _lips(u, v, pw, ph, 0.07, 0.09, 3.0)
        if form == "band":
            # Wide sheets with a raised strap laid over each seam, the way a
            # door or chest is banded: the strap hides the seam, its rounded
            # edges catch the light on top and drop a shadow on the sheet
            # below, and a row of rivets runs down its middle at one even
            # pitch (twice the plate pitch, so the strap is not all rivet).
            sw = 7.0
            d = np.abs(_wrap(Y - np.round(Y / ph) * ph))         # distance to the nearest seam
            on = d < sw
            h = np.zeros_like(h)                                   # flat sheets; edges lit below
            seam = np.zeros_like(seam)
            t = _wrap(Y - np.round(Y / ph) * ph) + sw              # 0 at a strap's top edge
            below = (Y % ph) - sw                                  # just under a strap
            lips = np.where(on,
                            0.16 + np.clip(1 - t / 2.5, 0, 1) * 0.18
                            - np.clip(1 - (2 * sw - t) / 2.5, 0, 1) * 0.22,
                            -np.clip(1 - below / 4, 0, 1) * 0.22)
            n = max(1, round(SIZE / (pitch * 2)))
            for r_ in range(SIZE // ph):
                rv = np.maximum(rv, _rivet_rows(r_ * ph, (np.arange(n) + 0.5) * SIZE / n, 3.2))
            v = np.clip((Y % ph) - sw, 0, ph)                      # dirt pools from under the strap
        seam = seam & (rv < 0.05)
        h = h + rv * (0.5 if form == "band" else 0.7)
        tone = 0.5 + _emboss(h * 14, 0.1) + rv * 0.12 + piece
        tone = tone + lips
        if form == "band":
            # Tarnish reads height: the strap stands proud and stays rubbed.
            h = np.where(on, 0.8, 0.5) + rv * 0.5
        mottle = fbm(rng, 2, 4)
        if form == "band":
            # Big blotches show as the same stain on every repeat of the
            # tile on a wall, so the gold keeps only a fine wear (S-451).
            tone = tone + (fbm(rng, 16, 3) - 0.5) * 0.07
        else:
            tone = tone + (mottle - 0.5) * 0.22                       # big dull mottling
        tone = tone - (v / ph) * 0.14                                 # dirt pools low
        tone = np.where(seam, 0.04, tone)
        src = np.clip(rv * 1.4, 0, 1) + seam * 0.8
    elif form == "grate":
        # A floor grating: square holes between bevelled bars.
        cell, bar = 32, 9
        u, v = X % cell, Y % cell
        hole = (u > bar) & (v > bar)
        bars = ~hole
        hu = np.clip(np.minimum(u, bar - u) / 3, 0, 1) * (u <= bar)
        hv = np.clip(np.minimum(v, bar - v) / 3, 0, 1) * (v <= bar)
        h = np.maximum(hu, hv) * bars
        tone = 0.5 + _emboss(h * 10, 0.12) + (fbm(rng, 4, 3) - 0.5) * 0.18
        tone = np.where(hole, 0.03, tone)
        src = (bars & ((u < 3) | (v < 3))).astype(np.float32) * 0.6
        seam = hole
    else:
        raise KeyError(f"metal form {form!r}")
    tone = tone + speckle(rng) * 0.05
    rgb = shade(np.clip(tone, 0, 1), base_color, 0.7)
    amount = float(p["patina"])
    if amount > 0:
        colour = np.array(PATINA[kind], np.float32)
        blotch = fbm(rng, 8, 4)
        if form == "band":
            blotch = 0.5 + (blotch - 0.5) * 0.35
        if kind == "tarnish":
            # Tarnish darkens what is not rubbed: seams, recesses, round rivets.
            w_ = np.clip((0.55 - h) * 1.6, 0, 1) * amount + (blotch - 0.5) * 0.2 * amount
        else:
            streak = _run_down(src * (0.5 + blotch), keep=0.95 if kind == "rust" else 0.93, rng=rng)
            pits = np.clip((fbm(rng, 16, 3) - (1.05 - amount * 0.5)) * 6, 0, 1)
            pool = np.clip((Y % max(int(p["panel"]), 1)) / max(int(p["panel"]), 1) - 0.6, 0, 1) * 1.5
            w_ = np.clip(streak * 0.9 + pits + pool * blotch * 0.6, 0, 1) * min(1.0, amount * 1.6)
            if kind == "verdigris":
                w_ = w_ * 0.85
        w_ = np.clip(w_, 0, 0.9)[..., None]
        shade_c = colour * (0.65 + 0.5 * blotch[..., None]) * (0.6 + 0.6 * np.clip(tone, 0, 1)[..., None])
        rgb = rgb * (1 - w_) + shade_c * w_
    rgb = np.where(seam[..., None] & (form == "grate"), np.minimum(rgb, 10), rgb)
    return to_uint8(rgb)


# ---------------------------------------------------------------------------
# Polished stone
# ---------------------------------------------------------------------------

def _ridge(rng, period=3, width=0.025, octaves=5):
    """Thin wandering lines (marble veins): where fbm crosses its middle."""
    r = np.abs(fbm(rng, period, octaves) - 0.5)
    return np.clip(1 - r / width, 0, 1)


def _soften(f, passes=1):
    """A wrapping 3x3 blur, so veins read as painted strokes, not wire."""
    for _ in range(passes):
        f = sum(np.roll(np.roll(f, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
    return f


def _mix(base, accent, w):
    w = np.clip(w, 0, 1)[..., None]
    return base * (1 - w) + accent * w


@register("polished")
def polished(params, base_color, seed):
    """Dressed and polished stone for temples, tombs and palaces. ``look``
    picks the stone's pattern; the stone's colours are the base colour and
    ``accent`` (veins, bands, grains or flecks). Pale stones stay pale: the
    family keeps its own brightness when graded (see conformance.EXEMPT).
    ``slab`` (a divisor of the tile, 0 for none) cuts it into square floor
    slabs with thin joints, each slab a shade lighter or darker; ``layout``
    (a ``BONDS`` pattern) and ``block`` lay the slabs in that pattern instead."""
    p = _p("polished", params)
    rng = np.random.default_rng(seed)
    look = p["look"]
    base = np.array(base_color, np.float32)
    acc = np.array(p["accent"], np.float32)
    cloud = fbm(rng, 4, 5)
    body = shade(0.5 + (cloud - 0.5) * 0.35 * p["mottle"], base, 0.5)
    if look == "veined":                    # marble
        v1 = _soften(_ridge(rng, 3, 0.035), 2)
        v2 = _soften(_ridge(rng, 6, 0.02), 1) * 0.45
        rgb = _mix(body, acc, np.maximum(v1, v2) * p["veins"])
        rgb = _mix(rgb, acc, (fbm(rng, 3, 4) - 0.6).clip(0) * 1.2 * p["veins"])
    elif look == "concentric":              # malachite
        f1, f2, _ = cells(16, rng, relax=1)
        warp = fbm(rng, 4, 4) * 16
        rings = 0.5 + 0.5 * np.sin((f1 + warp) * 2 * np.pi / 6)
        rgb = _mix(body, acc, rings ** 2.5 * 0.9)
        rgb = _mix(rgb, base * 0.5, np.clip(1 - (f2 - f1 + fbm(rng, 8, 3) * 3) / 2.5, 0, 1))
    elif look == "bedded":                  # sandstone
        warp = fbm(rng, 2, 3) * 30 + np.where((Y // 64) % 2 == 0, X * 0.12, -X * 0.12)
        beds = 0.5 + 0.5 * np.sin(2 * np.pi * (Y + warp) / 16)
        rgb = _mix(body, acc, beds * 0.45)
        rgb = rgb * (0.9 + 0.1 * speckle(rng)[..., None])
    elif look == "netted":                  # serpentine, verde antique
        net = _soften(np.maximum.reduce([_ridge(rng, 4, 0.04), _ridge(rng, 6, 0.028) * 0.7,
                                         _ridge(rng, 10, 0.02) * 0.4]), 2)
        rgb = _mix(body, acc, net * 0.75 + (fbm(rng, 4, 4) - 0.6).clip(0) * 1.5)
    else:
        raise KeyError(f"polished look {look!r}")
    slab = int(p["slab"])
    if p["layout"]:                         # slabs laid in a known pattern
        ids, dx, dy, edge, _, _ = bond_layout(p["layout"], *p["block"])
    elif slab:                              # cut into square floor slabs
        if SIZE % slab:
            raise ValueError(f"polished slab {slab} must divide {SIZE}")
        n = SIZE // slab
        ids = ((Y // slab) * n + (X // slab)).astype(int)
        dx, dy = (X % slab).astype(np.float32), (Y % slab).astype(np.float32)
        edge = np.minimum(np.minimum(dx, slab - 1 - dx), np.minimum(dy, slab - 1 - dy))
    else:
        ids = None
    if ids is not None:
        tone = 1 + (rng.random(int(ids.max()) + 1) - 0.5) * 0.12
        rgb = rgb * tone[ids][..., None]
        rgb = np.where((edge < 1)[..., None], rgb * 0.45, rgb)                 # the joint
        rim = (edge >= 1) & (edge < 2)
        lit = rim & ((dx < 2) | (dy < 2))
        rgb = np.where(lit[..., None], rgb * 1.12, np.where(rim[..., None], rgb * 0.8, rgb))
    # The same painted grit as every other classic texture, so a polished
    # floor sits beside rough stone without looking airbrushed.
    rgb = rgb * (1 + speckle(rng)[..., None] * 0.05)
    return to_uint8(rgb)


# ---------------------------------------------------------------------------
# Gems
# ---------------------------------------------------------------------------

@register("gem")
def gem(params, base_color, seed):
    p = _p("gem", params)
    rng = np.random.default_rng(seed)
    form, glint = p["form"], float(p["glint"])
    base = np.array(base_color, np.float32)
    if form == "cluster":
        f1, f2, owner = cells(int(p["facets"]), rng, relax=1)
        # Each facet a flat plane at its own angle; long prisms lean together.
        ang = rng.uniform(0, 2 * np.pi, owner.max() + 1)
        slope = rng.uniform(0.2, 1.0, owner.max() + 1)
        face = 0.5 + np.cos(ang[owner] - 3 * np.pi / 4) * slope[owner] * 0.35
        face = face + (f1 / 18) * np.cos(ang[owner]) * 0.12
        edge = np.clip(1 - (f2 - f1) / 3, 0, 1)
        tone = np.clip(face + edge * 0.45 - np.clip(1 - (f2 - f1) / 1.2, 0, 1) * 0.6, 0, 1)
        rgb = shade(tone, base, 0.8)
    elif form == "inlay":
        stones = np.zeros((SIZE, SIZE), bool)
        setting = np.array(p["setting"], np.float32)
        rgb = shade(np.clip(_stone(rng, 0.5), 0, 1), setting, 0.5)
        for row in range(4):
            for i in range(4):
                cy, cx = row * 64 + 32, i * 64 + 32 + (row % 2) * 32
                d2 = _ellipse(cy, cx, 14, 14)
                bezel = (d2 < 1.35) & (d2 >= 1.0)
                stone = d2 < 1.0
                a = np.arctan2(_wrap(Y - cy), _wrap(X - cx))
                facet = 0.5 + 0.22 * np.cos(np.round(a / (np.pi / 4)) * (np.pi / 4) + np.pi / 4) \
                    + (1 - d2) * 0.25
                rgb = np.where(bezel[..., None], shade(0.5 + _emboss(_dome(d2 / 1.35) * 6, 0.1),
                                                       (196, 160, 72), 0.6), rgb)
                rgb = np.where(stone[..., None], shade(np.clip(facet, 0, 1), base, 0.85), rgb)
                stones |= stone
    else:
        raise KeyError(f"gem form {form!r}")
    if glint > 0:
        spark = (rng.random((SIZE, SIZE)) > 1 - 0.0015 * glint)
        if form == "inlay":
            spark &= stones
        spark = spark | np.roll(spark, 1, 0) | np.roll(spark, 1, 1)
        rgb = np.where(spark[..., None], np.minimum(255, rgb * 0.3 + 230), rgb)
    return to_uint8(rgb)
