"""
generators/textures/painters/stone.py
-------------------------------------
The stone families (interesting textures spec Requirement 4):
``dressed_stone``, ``brick``, ``flagstone``, ``cobble`` and ``cave_rock``.

Each builds a tone field in [0, 1] (0.5 = the base colour): structure (blocks,
slabs, stones, rock faces), joints and bevels, a per-piece tone, then
mid-frequency grain and per-pixel grit for the fine detail classic textures
carry, and shades it around the material's base colour.
"""

from __future__ import annotations

import numpy as np

from . import ashlar, bond_layout, cells, fbm, per_cell, register, shade, speckle, to_uint8


def _finish(tone, rng, grain, base_color, grit=0.09, spread=0.55):
    """Add grain in clumps a few pixels across, then a little grit, then shade.
    Kenney's retro stone (and the classic textures it follows) mottles in
    clumps; per-pixel grit alone reads as noise, so it is kept faint."""
    tone = tone + (fbm(rng, base_period=16, octaves=4) - 0.5) * 0.35 * grain
    tone = tone + (fbm(rng, base_period=48, octaves=2) - 0.5) * 0.12
    tone = tone + speckle(rng) * grit * 0.5
    return to_uint8(shade(np.clip(tone, 0, 1), base_color, spread))


def _stone_tones(ids, rng, jitter):
    """A tone per stone: most within a few percent of each other, as Kenney's
    are, and about one in eight noticeably lighter or darker."""
    n = int(ids.max()) + 1
    t = rng.uniform(-1, 1, n) * (0.04 + jitter * 0.3)
    odd = rng.random(n) < 0.12
    t = np.where(odd, t + rng.choice([-1.0, 1.0], n) * (0.07 + jitter * 0.3), t)
    return t.astype(np.float32)[ids]


def _relief(ids, dx, dy, width, height, rng, amount, bevel):
    """Depth by shading, lit from the upper left as Kenney's ``_depth``
    textures are: every stone has a lit top and left lip and a shaded bottom
    and right one; a share of stones (``amount``) stand proud, with a wider
    lip and a shadow cast below and to the right, or sit back, shaded along
    their top and left where the wall above hangs over them."""
    n = int(ids.max()) + 1
    roll = rng.random(n)
    proud = (roll < amount / 2)[ids]
    sunk = ((roll >= amount / 2) & (roll < amount))[ids]
    lip = np.where(proud, bevel * 2.0, bevel)
    t = np.zeros(ids.shape, np.float32)
    t += np.where(dy < lip, 0.2, 0) + np.where(dx < lip, 0.08, 0)
    t -= np.where(height - dy < lip, 0.18, 0) + np.where(width - dx < lip, 0.08, 0)
    t += np.where(proud, 0.04, 0)
    hang = bevel * 3
    t -= np.where(sunk & ((dy < hang) | (dx < hang * 0.6)), 0.16, 0)
    # A proud stone throws a shadow down and to the right onto its neighbours.
    sh = int(round(bevel * 2.5)) or 2
    cast = np.roll(np.roll(proud, sh, axis=0), max(1, sh // 2), axis=1) & ~proud
    t -= np.where(cast, 0.2, 0)
    return t


def _blocks(params, base_color, seed, bond):
    rng = np.random.default_rng(seed)
    bw, bh = params["block"]
    joint, bevel = float(params["joint"]), float(params["bevel"])
    block_id, dx, dy, edge, width, h = ashlar(bw, bh, params["jitter"], rng,
                                              bond=params.get("bond") or bond)
    tone = 0.5 + _stone_tones(block_id, rng, params["jitter"])
    # Measure from inside the joint so the lips sit on the stone's face.
    fx, fy = dx - joint / 2, dy - joint / 2
    fw, fh = width - joint, h - joint
    tone = tone + _relief(block_id, fx, fy, fw, fh, rng, float(params.get("relief", 0.2)),
                          max(bevel + 1, 2.0))
    # Chipped block faces: a little low-frequency relief inside each block.
    tone = tone + (fbm(rng, base_period=8, octaves=3) - 0.5) * 0.14
    draft = float(params.get("draft") or 0)
    if draft:
        # A doorway's dressed stones (S-453): a drafted margin, the smooth chiselled band
        # round each face that a door surround's quoins and lintel carry, a fine arris
        # line where it meets the face, and a face pitched rougher than the wall's.
        inner = np.minimum(np.minimum(fx, fy), np.minimum(fw - fx, fh - fy))
        band = (inner >= 0) & (inner < draft)
        tone = np.where(band, 0.5 + (tone - 0.5) * 0.55 + 0.07, tone)
        tone = tone - np.where((inner >= draft) & (inner < draft + 1.2), 0.13, 0)
        face = inner >= draft + 1.2
        tone = tone + np.where(face, (fbm(rng, base_period=4, octaves=3) - 0.5) * 0.22, 0)
    # Mortar joints: darker than the stone but not black, as in Kenney's.
    mortar = 0.27 + (fbm(rng, base_period=32, octaves=2) - 0.5) * 0.08
    tone = np.where(edge < joint / 2 + 0.5, mortar, tone)
    return tone, rng


def _as_frame(painter):
    """A doorway frame painted from its wall's own recipe (S-453, ``recipes.frame_params``):
    each strip of the tile is the first course of a field the wall's painter lays in a stack
    bond of that strip's stones, at the wall's own pixel size, with the wall's colour,
    mortar, lips, relief, grain and grit: the jambs' course-high stones, the short quoins,
    and the head (a flat arch of upright stones, or a soldier course of bricks). The rest of the tile
    is more jamb stone."""
    def paint_(params, base_color, seed):
        fr = params.get("frame")
        if not fr:
            return painter(params, base_color, seed)
        base = {**params, "frame": None, "bond": "stack", "draft": fr.get("draft", 0)}
        along, band = fr["along"], fr["band"]
        out = np.array(painter({**base, "block": [along, band]}, base_color, seed))
        for k, (name, (y0, y1)) in enumerate(sorted(fr["strips"].items())):
            if name == "quoin":
                block = [along, float(y1 - y0)]
            else:
                block = [along, band]
            field = painter({**base, "block": block}, base_color, seed + 101 * (k + 1))
            out[y0:y1] = field[0:y1 - y0]
        return out
    return paint_


def _dressed_stone(params, base_color, seed):
    tone, rng = _blocks(params, base_color, seed, bond=True)
    return _finish(tone, rng, params["grain"], base_color)


def _brick(params, base_color, seed):
    tone, rng = _blocks(params, base_color, seed, bond=True)
    # Brick faces are smoother than stone, with a fired-clay mottle.
    tone = tone + (fbm(rng, base_period=32, octaves=3) - 0.5) * 0.1
    return _finish(tone, rng, params["grain"], base_color, grit=0.07)


dressed_stone = register("dressed_stone")(_as_frame(_dressed_stone))
brick = register("brick")(_as_frame(_brick))


def _slabs(params, rng):
    """``(owner, gap, crown)`` for paving laid in ``params["layout"]``: a
    pattern from ``BONDS`` at ``params["slab"]``, or ``natural`` for
    irregular stones (Worley cells, ``params["cells"]`` of them). ``gap`` is
    the distance to the nearest joint; ``crown`` is 0 at a joint and 1 at the
    middle of the stone."""
    layout = params.get("layout", "natural")
    if layout == "natural":
        f1, f2, owner = cells(int(params["cells"]), rng, relax=2)
        gap = (f2 - f1) / 2
        return owner, gap, np.clip(gap / max(float(gap.max()), 1e-6), 0, 1)
    sw, sh = params["slab"]
    owner, _, _, edge, width, height = bond_layout(layout, sw, sh)
    return owner, edge, np.clip(edge / (np.minimum(width, height) / 2), 0, 1)


@register("flagstone")
def flagstone(params, base_color, seed):
    rng = np.random.default_rng(seed)
    owner, gap, _ = _slabs(params, rng)
    tone = 0.5 + _stone_tones(owner, rng, params["jitter"])
    if params.get("layout", "natural") != "natural":
        sw, sh = params["slab"]
        _, dx, dy, _, width, height = bond_layout(params["layout"], sw, sh)
        j = float(params["joint"]) / 2
        tone = tone + _relief(owner, dx - j, dy - j, width - 2 * j, height - 2 * j, rng,
                              float(params.get("relief", 0.15)), 2.0) * 0.8
    # Slab faces dip slightly toward their joints (worn edges).
    tone = tone - np.clip(1 - gap / 7.0, 0, 1) * 0.08
    tone = tone + (fbm(rng, base_period=8, octaves=3) - 0.5) * 0.2
    tone = np.where(gap < float(params["joint"]) / 2, 0.24, tone)
    rgb = _finish(tone, rng, params["grain"], base_color, grit=0.12)
    damp = float(params.get("damp", 0))
    return _damp_patches(rgb, damp, seed) if damp else rgb


def _damp_patches(rgb, damp, seed):
    """Paving *rgb* with broad wet patches, up to *damp* darker (S-500). Their noise has a
    generator of its own, so the stones are the same with them and without."""
    wet = np.clip((fbm(np.random.default_rng(seed + 1), base_period=3, octaves=4) - 0.5) * 4,
                  0, 1)[..., None]
    return np.rint(rgb * (1 - damp * wet)).astype(np.uint8)


@register("cobble")
def cobble(params, base_color, seed):
    rng = np.random.default_rng(seed)
    owner, gap, crown = _slabs({**params, "slab": params.get("sett", [32, 20])}, rng)
    tone = 0.5 + per_cell(owner, rng, 0.1 + params["jitter"])
    # Rounded stones (setts or cobbles): lighter at the crown, darker toward the gaps.
    tone = tone + (crown ** 0.6 - 0.5) * 0.4 * params["bulge"]
    tone = np.where(gap < float(params["joint"]) * 0.75, 0.1, tone)
    return _finish(tone, rng, 0.4, base_color, grit=0.08)


@register("cave_rock")
def cave_rock(params, base_color, seed):
    rng = np.random.default_rng(seed)
    n = int(params["scale"]) ** 2 * 2
    f1, f2, owner = cells(n, rng, relax=0)
    # Faceted rock: each facet a tone, facets ridged at their borders.
    tone = 0.5 + per_cell(owner, rng, 0.22)
    # Facets fall away from a lit ridge: brighter near the border on one side.
    ridge = np.clip(1 - (f2 - f1) / 10.0, 0, 1)
    tone = tone + ridge * 0.25 - np.clip(f1 / max(float(f1.max()), 1e-6), 0, 1) * 0.15
    # Strata: soft horizontal banding warped by noise.
    y = np.arange(256, dtype=np.float32)[:, None]
    warp = fbm(rng, base_period=4, octaves=3) * 24
    tone = tone + np.sin((y + warp) / 256 * 2 * np.pi * 6) * 0.12 * params["strata"]
    # Cracks: thin dark seams along a finer cell network.
    c1, c2, _ = cells(n * 4, rng, relax=0)
    tone = np.where((c2 - c1) < 1.5, tone - 0.3 * params["crack"], tone)
    tone = tone + (fbm(rng, base_period=8, octaves=4) - 0.5) * 0.25
    return _finish(tone, rng, params["grain"], base_color, grit=0.1)
