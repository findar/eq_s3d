"""
generators/textures/painters/liquids.py
---------------------------------------
Animated liquids in the accepted lava's style (S-419 follow-on): every liquid is
drawn at the texture pack's 64 px pixel scale from a web (the pack's own water
picture under one of its eight turns and mirrors, or a cell web), coloured by a
ramp, then given the motions and details its *properties* call for: how thick it
is (how fast its surface churns and its falling sheet runs), how it lights (a
glow that breathes, spots that flash and fade), what floats on it or bubbles up
through it, and what rises off it (steam, motes, wisps).

Each liquid has two forms: ``pool``, the flat surface, and ``fall``, the same
liquid running down a wall. Both are seamless loops of ``frames`` pictures shown
``ms`` ms each; a frame-flip is all the client needs, so the fall's downward run
is baked into its frames (the pattern moves a whole number of 64 px tiles per
loop) instead of relying on the unchecked ``e_fSlide1Y`` scroll (P-5-182).

``LIQUIDS`` holds the specs; ``paint_liquid(key, form, frame)`` draws one frame as
a 256x256 RGB image (the 64 px tile repeated). The ones the user has approved are
painted in zones (``recipes.LIQUID_LOOKS``, picked per zone by
``generators.liquid_looks``); the rest are here for a look until they are.
"""

from __future__ import annotations

import colorsys
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import SIZE, cells, fbm, register

P = 64  # the pack's liquid period: every liquid repeats on a 64 px tile, like its water

RGB = Tuple[int, int, int]


# ---------------------------------------------------------------------------
# Specs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Liquid:
    key: str
    name: str
    setting: str             # outdoors | city | dungeon
    classic: bool            # EverQuest had it (from memory of the game)
    ramp: Sequence[RGB]      # dark -> bright
    web: Tuple[str, int]     # ("pack"|"pack_green", turn 0..7), ("ridge"|"smooth", period)
    pool_ms: int             # frame time of the surface loop
    fall_ms: int             # frame time of the falling loop
    fall_tiles: int          # 64 px tiles the fall runs per loop (its speed)
    fall_style: str          # sheet | rope | slab | glow | lava
    churn: int = 2           # px the surface webs circle per loop (lava: 2)
    drift: Tuple[int, int] = (0, 0)   # whole tiles the surface flows per loop (y, x)
    mix: float = 0.7         # weight of the second web
    gamma: float = 1.0
    frames: int = 8
    effects: Tuple[Tuple[str, dict], ...] = ()
    props: Dict[str, str] = field(default_factory=dict)
    painter: str = ""        # a liquid drawn by its own painter (lava)
    emboss: float = 0.0      # lit from the top left: lumps for mud, gloss for tar
    steps: int = 0           # tone posterized to this many steps (a smooth web kept pixel art)
    clarity: float = 0.0     # see-through share of the pool's troughs (0 opaque; step 421 alpha)
    fall_clarity: float = 0.0  # the same for its falling form (a fall is thinner, so clearer)


def _fx(*pairs):
    return tuple(pairs)


LIQUIDS: Dict[str, Liquid] = {}


def _add(liq: Liquid):
    LIQUIDS[liq.key] = liq


# ---- Outdoors ---------------------------------------------------------------
_add(Liquid(
    "lake_water", "Lake and river water", "outdoors", True,
    [(18, 44, 72), (38, 78, 110), (66, 112, 140), (120, 164, 182), (196, 226, 232)],
    ("pack", 0), pool_ms=180, fall_ms=90, fall_tiles=2, fall_style="sheet",
    churn=3, mix=0.6,
    effects=_fx(("glints", {"n": 6, "color": (235, 248, 255)})),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "thin, runs freely", "flow": "gentle churn; fast fall",
           "light": "sun glints wink on the ripples", "surface": "clear ripple web",
           "fall": "fast white-streaked sheet", "special": "the pack's own water, kept closest to stock"}))

_add(Liquid(
    "sea_water", "Sea water", "outdoors", True,
    [(8, 30, 66), (18, 54, 104), (34, 86, 140), (80, 138, 180), (210, 232, 240)],
    ("pack", 2), pool_ms=200, fall_ms=90, fall_tiles=2, fall_style="sheet",
    churn=2, mix=0.8,
    effects=_fx(("swell", {"amp": 0.22}), ("foam", {"n": 22, "color": (214, 230, 238)})),
    clarity=0.25, fall_clarity=0.45,
    props={"thickness": "thin", "flow": "rolling swell bands pass across it",
           "light": "deep, little glare", "surface": "darker blue, foam flecks ride the swell",
           "fall": "fast sheet with foam", "special": "salt foam; the swell is a slow wave of light and dark"}))

_add(Liquid(
    "swamp_water", "Swamp water", "outdoors", True,
    [(22, 24, 10), (44, 46, 20), (70, 70, 32), (104, 100, 52), (150, 142, 86)],
    ("pack_green", 1), pool_ms=260, fall_ms=200, fall_tiles=1, fall_style="rope",
    churn=1, mix=0.5, gamma=1.3,
    effects=_fx(("scum", {"share": 0.28, "color": (88, 104, 34), "orbit": 2}),
                ("bubbles", {"n": 2, "r": (1.5, 2.5), "life": 0.4, "rim": (150, 150, 96)})),
    props={"thickness": "murky, a little thick", "flow": "almost still",
           "light": "dull, no glare", "surface": "duckweed scum drifts; a marsh-gas bubble now and then",
           "fall": "slow brown trickle in strands", "special": "opaque: you can't see the bottom"}))

_add(Liquid(
    "icy_water", "Icy water", "outdoors", True,
    [(40, 80, 104), (76, 130, 156), (122, 178, 198), (176, 220, 232), (236, 250, 255)],
    ("pack", 5), pool_ms=240, fall_ms=130, fall_tiles=2, fall_style="sheet",
    churn=1, mix=0.6,
    effects=_fx(("floes", {"n": 18, "gap": 1.5, "keep": 0.22, "color": (226, 244, 250), "orbit": 1}),
                ("glints", {"n": 8, "color": (255, 255, 255)})),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "cold and sluggish", "flow": "slow churn",
           "light": "frost sparkle", "surface": "pale cyan with ice floes bobbing",
           "fall": "sheet carrying slush chips", "special": "near freezing: floes, a frosty pale ramp"}))

_add(Liquid(
    "bog_mud", "Bog mud", "outdoors", False,
    [(30, 20, 12), (54, 38, 22), (80, 58, 34), (108, 80, 50), (138, 108, 72)],
    ("smooth", 4), pool_ms=320, fall_ms=350, fall_tiles=1, fall_style="slab",
    churn=1, mix=0.4, gamma=1.2, emboss=0.6,
    effects=_fx(("bubbles", {"n": 4, "r": (2.0, 3.5), "life": 0.5, "rim": (128, 98, 66), "pop": True}),
                ("grit", {"amount": 0.12})),
    props={"thickness": "thick, sucking", "flow": "barely moves",
           "light": "matte, no shine at all", "surface": "slow fat bubbles swell and pop, leaving a ring",
           "fall": "slow sliding slab", "special": "the only matte liquid: grit, no highlights"}))

_add(Liquid(
    "tar", "Tar pit", "outdoors", False,
    [(5, 4, 3), (14, 11, 8), (26, 20, 14), (44, 34, 22), (110, 82, 46)],
    ("smooth", 3), pool_ms=420, fall_ms=450, fall_tiles=1, fall_style="slab",
    churn=1, mix=0.3, gamma=2.6, emboss=0.85,
    effects=_fx(("gloss", {"n": 0, "color": (236, 190, 110), "above": 0.96}),
                ("blisters", {"n": 3, "r": (2.5, 4.5), "life": 0.75, "color": (200, 150, 70)})),
    props={"thickness": "thickest of all", "flow": "slowest loop of all",
           "light": "glossy amber highlights", "surface": "black with blisters that swell for most of the loop, then pop",
           "fall": "slow ropes that sag", "special": "gloss without colour: the shine is the detail"}))

_add(Liquid(
    "hot_spring", "Hot spring", "outdoors", False,
    [(42, 96, 98), (76, 140, 138), (118, 182, 176), (170, 214, 206), (232, 246, 240)],
    ("pack", 6), pool_ms=170, fall_ms=110, fall_tiles=2, fall_style="sheet",
    churn=2, mix=0.5, gamma=0.9,
    effects=_fx(("steam", {"alpha": 0.42, "color": (244, 250, 248)}),
                ("bubbles", {"n": 5, "r": (1.0, 1.8), "life": 0.3, "rim": (236, 250, 246)})),
    clarity=0.25, fall_clarity=0.45,
    props={"thickness": "thin", "flow": "lively churn from the vent",
           "light": "milky, soft", "surface": "milky teal, strings of small bubbles",
           "fall": "sheet with steam rising against it", "special": "steam wisps drift up off it in every frame"}))

_add(Liquid(
    "moonwell", "Moonwell", "outdoors", False,
    [(14, 16, 30), (34, 38, 62), (70, 78, 108), (140, 150, 176), (226, 232, 246)],
    ("pack", 3), pool_ms=220, fall_ms=150, fall_tiles=2, fall_style="glow",
    churn=2, mix=0.5, gamma=1.4,
    effects=_fx(("stars", {"n": 10, "color": (240, 244, 255), "orbit": 3}),
                ("breathe", {"amp": 0.10})),
    clarity=0.2, fall_clarity=0.4,
    props={"thickness": "thin, still", "flow": "slow churn",
           "light": "faint silver glow that breathes", "surface": "dark silver with star specks that twinkle and drift",
           "fall": "glowing sheet, stars falling with it", "special": "reflects a night sky that isn't there"}))

# ---- Cities -----------------------------------------------------------------
_add(Liquid(
    "sewer_water", "Sewer and aqueduct water", "city", True,
    [(22, 26, 18), (44, 50, 34), (70, 76, 54), (100, 104, 76), (140, 140, 106)],
    ("pack_green", 7), pool_ms=200, fall_ms=130, fall_tiles=2, fall_style="sheet",
    churn=1, drift=(1, 0), mix=0.5,
    effects=_fx(("sludge", {"n": 6, "color": (78, 58, 30)}),
                ("bubbles", {"n": 2, "r": (1.0, 2.0), "life": 0.3, "rim": (130, 132, 96)})),
    props={"thickness": "thin but dirty", "flow": "flows one way along the channel",
           "light": "dull", "surface": "grey-green with brown sludge streaks carried along",
           "fall": "spout sheet, sludge in it", "special": "the only pool that flows in one direction"}))

_add(Liquid(
    "fountain_water", "Fountain water", "city", True,
    [(20, 70, 130), (40, 110, 180), (80, 156, 214), (150, 204, 236), (236, 248, 255)],
    ("pack", 1), pool_ms=180, fall_ms=110, fall_tiles=2, fall_style="sheet",
    churn=4, mix=0.7,
    effects=_fx(("glints", {"n": 14, "color": (255, 255, 255)}),),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "thin", "flow": "busy, stirred by the jets",
           "light": "lots of sparkle", "surface": "bright clear blue",
           "fall": "fastest sheet", "special": "fastest churn of the waters, the most glints"}))

_add(Liquid(
    "holy_water", "Holy water font", "city", False,
    [(120, 104, 60), (170, 150, 92), (212, 196, 138), (240, 228, 182), (255, 252, 236)],
    ("pack", 4), pool_ms=200, fall_ms=120, fall_tiles=2, fall_style="glow",
    churn=2, mix=0.5, gamma=0.8,
    effects=_fx(("motes", {"n": 10, "color": (255, 246, 200)}),
                ("breathe", {"amp": 0.08})),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "thin, calm", "flow": "slow churn",
           "light": "soft gold glow", "surface": "pale gold-white",
           "fall": "glowing sheet", "special": "light motes rise off it, against the flow"}))

_add(Liquid(
    "dye_vat", "Dye vats", "city", False,
    [(70, 10, 18), (130, 20, 30), (180, 40, 46), (212, 90, 80), (236, 160, 140)],
    ("smooth", 2), pool_ms=160, fall_ms=130, fall_tiles=2, fall_style="rope",
    churn=3, mix=0.6,
    effects=_fx(("swirl", {"second": (34, 44, 120), "share": 0.42}),),
    props={"thickness": "a little thick", "flow": "stirred: two colours swirl and never mix",
           "light": "flat, saturated", "surface": "crimson swirled with indigo (also saffron)",
           "fall": "coloured strands", "special": "three colourways: crimson, indigo, saffron"}))

_add(Liquid(
    "ale", "Brewery vats", "city", False,
    [(46, 20, 4), (86, 42, 8), (132, 72, 14), (176, 108, 28), (214, 156, 64)],
    ("pack", 7), pool_ms=600, fall_ms=220, fall_tiles=1, fall_style="sheet",
    churn=1, mix=0.4, gamma=1.2,
    effects=_fx(("beer_head", {"share": 0.88, "color": (246, 236, 212), "shadow": (170, 130, 80),
                               "orbit": 1, "pops": 0.06}),
                ("fizz", {"n": 6, "color": (255, 226, 150)})),
    props={"thickness": "thin", "flow": "all but still: the head shifts a pixel and settles",
           "light": "warm amber in the gaps", "surface": "a thick creamy head of small bubbles over most of the vat",
           "fall": "amber sheet carrying streaks of head", "special": "now and then a bubble in the head pops and fills in"}))

# ---- Dungeons ---------------------------------------------------------------
_add(Liquid(
    "lava", "Lava", "dungeon", True,
    [(20, 12, 10), (40, 24, 18), (64, 36, 26), (92, 40, 24), (120, 46, 22)],   # crust
    ("pack", 1), pool_ms=220, fall_ms=150, fall_tiles=2, fall_style="lava",
    painter="lava", frames=16,
    props={"thickness": "very thick", "flow": "a slow conveyor: crust plates ride one way, a tile a loop",
           "light": "bright in the cracks and open melt; the crust glows only as a surge passes",
           "surface": "the accepted heavy fire, half covered by drifting plates of ropy black crust",
           "fall": "the same plates stretched into tears, running down twice as fast",
           "special": "a surge sweeps across in a steady beat: cracks widen and flare, then close and cool"}))

_add(Liquid(
    "slime", "Green slime", "dungeon", True,
    [(10, 40, 6), (30, 90, 12), (70, 150, 20), (140, 210, 50), (220, 255, 140)],
    ("pack_green", 2), pool_ms=240, fall_ms=220, fall_tiles=1, fall_style="rope",
    churn=2, mix=0.6, gamma=1.1,
    effects=_fx(("gloss", {"n": 8, "color": (230, 255, 170)}),
                ("bubbles", {"n": 3, "r": (2.0, 3.0), "life": 0.5, "rim": (190, 240, 110)})),
    props={"thickness": "thick, gloopy", "flow": "slow churn",
           "light": "faint toxic glow, wet highlights", "surface": "glossy blobs that catch the light",
           "fall": "slow ropes with beads", "special": "bubbles hold their shape a long time before popping"}))

_add(Liquid(
    "blood", "Blood pool", "dungeon", True,
    [(24, 2, 4), (64, 6, 10), (110, 12, 16), (150, 26, 28), (200, 70, 66)],
    ("pack", 6), pool_ms=280, fall_ms=260, fall_tiles=1, fall_style="rope",
    churn=1, mix=0.5, gamma=1.2,
    effects=_fx(("pulse", {"amp": 0.18}), ("clots", {"n": 6, "color": (34, 2, 4)})),
    props={"thickness": "thicker than water", "flow": "slow; fall runs a third as fast as water",
           "light": "dark, wet sheen", "surface": "deep red with dark clots",
           "fall": "slow heavy runnels", "special": "a heartbeat: two quick pulses of brightness per loop"}))

_add(Liquid(
    "dark_water", "Dark underground water", "dungeon", True,
    [(2, 6, 12), (6, 14, 24), (12, 24, 38), (24, 44, 62), (60, 96, 120)],
    ("pack", 3), pool_ms=260, fall_ms=120, fall_tiles=2, fall_style="sheet",
    churn=1, mix=0.4, gamma=1.6,
    effects=_fx(("drip_ring", {"color": (90, 140, 170)}),),
    props={"thickness": "thin, dead still", "flow": "hardly moves",
           "light": "faint caustic web only", "surface": "near-black blue",
           "fall": "dim sheet", "special": "a drip from the ceiling sends one ring out each loop"}))

_add(Liquid(
    "acid", "Acid", "dungeon", False,
    [(40, 50, 4), (100, 120, 10), (160, 190, 20), (210, 236, 60), (250, 255, 170)],
    ("ridge", 3), pool_ms=130, fall_ms=110, fall_tiles=2, fall_style="sheet",
    churn=2, mix=0.5,
    effects=_fx(("fizz", {"n": 30, "color": (250, 255, 200)}), ("pits", {"n": 9})),
    props={"thickness": "thin", "flow": "restless",
           "light": "sickly bright", "surface": "yellow-green with etched dark pits",
           "fall": "sheet that fizzes as it runs", "special": "constant fizz: many dots, each lit one frame"}))

_add(Liquid(
    "ectoplasm", "Ectoplasm", "dungeon", False,
    [(30, 60, 64), (60, 110, 116), (110, 170, 172), (170, 222, 220), (236, 255, 252)],
    ("ridge", 2), pool_ms=210, fall_ms=200, fall_tiles=1, fall_style="glow",
    churn=3, mix=0.6, gamma=0.9,
    effects=_fx(("breathe", {"amp": 0.16}), ("wisps", {"alpha": 0.4, "color": (220, 255, 250)})),
    clarity=0.35, fall_clarity=0.55,
    props={"thickness": "thick, drifting", "flow": "slow, a fall that seems to float down",
           "light": "ghostly glow that breathes in and out", "surface": "pale cyan swirls",
           "fall": "slow glowing sheet", "special": "wisps rise and curl off it"}))

_add(Liquid(
    "mana", "Mana pool", "dungeon", False,
    [(26, 8, 52), (60, 20, 110), (100, 44, 170), (156, 100, 226), (240, 210, 255)],
    ("pack", 5), pool_ms=120, fall_ms=100, fall_tiles=2, fall_style="glow",
    churn=2, mix=0.6, gamma=1.2,
    effects=_fx(("flashes", {"n": 5, "color": (255, 240, 255), "ring": (200, 150, 255)}),
                ("breathe", {"amp": 0.06})),
    clarity=0.2, fall_clarity=0.35,
    props={"thickness": "thin", "flow": "quick churn",
           "light": "spots shine bright then fade fast", "surface": "violet glow",
           "fall": "sheet with sparks falling faster than it", "special": "each flash throws a rune-like ring"}))

_add(Liquid(
    "venom", "Venom", "dungeon", False,
    [(14, 6, 20), (40, 14, 50), (70, 26, 84), (110, 50, 120), (170, 110, 170)],
    ("pack_green", 3), pool_ms=250, fall_ms=240, fall_tiles=1, fall_style="rope",
    churn=1, mix=0.5, gamma=1.3,
    effects=_fx(("sheen", {"alpha": 0.22, "hues": (0.24, 0.36), "sat": 0.95}),
                # Scattered over the whole texture, not each 64 px tile, so the bubbles
                # don't line up in a grid where the tile repeats (the user, 2026-12-12).
                ("scatter_bubbles", {"n": 1.75, "r": (1.2, 3.0), "life": (0.35, 0.65),
                                     "rim": (150, 220, 120)})),
    props={"thickness": "thick, oily", "flow": "slow",
           "light": "green oily sheen", "surface": "purple-black",
           "fall": "slow strands", "special": "sickly green bubbles of mixed sizes rise at random places and times"}))

_add(Liquid(
    "mithril", "Liquid mithril", "dungeon", False,
    [(34, 40, 56), (76, 88, 110), (126, 142, 166), (182, 196, 216), (236, 244, 252)],
    ("smooth", 2), pool_ms=300, fall_ms=220, fall_tiles=1, fall_style="slab",
    churn=2, mix=0.5, gamma=1.1, steps=7,
    effects=_fx(("swell", {"amp": 0.06}),
                ("sweep", {"color": (250, 252, 255), "width": 6, "alpha": 0.5})),
    props={"thickness": "heavy, moves as one sheet", "flow": "slow broad swells, nothing small moves",
           "light": "one soft highlight sweeps across once per loop", "surface": "pale blue-silver, smooth",
           "fall": "slow broad silver slab", "special": "the calm metal: no beads, no ripples, no mirror bands"}))

_add(Liquid(
    "void", "Void water", "dungeon", False,
    [(0, 0, 0), (6, 2, 12), (16, 6, 30), (40, 16, 70), (120, 70, 200)],
    ("pack", 2), pool_ms=180, fall_ms=160, fall_tiles=1, fall_style="glow",
    churn=2, mix=0.5, gamma=1.6,
    effects=_fx(("glints", {"n": 6, "color": (220, 200, 255), "cross": True}),
                ("dark_rings", {"n": 2})),
    props={"thickness": "wrong: neither thick nor thin", "flow": "slow",
           "light": "swallows light; only violet glints", "surface": "black with a faint violet web",
           "fall": "black sheet, glints falling", "special": "ripples are darker than the surface, not lighter"}))


#: Colourways that reuse another liquid's motion with a new ramp.
COLOURWAYS: Dict[str, Tuple[str, Sequence[RGB], dict]] = {
    "dye_vat_indigo": ("dye_vat", [(10, 14, 50), (24, 34, 100), (44, 60, 150), (90, 110, 196), (170, 186, 236)],
                       {"swirl": {"second": (200, 160, 40), "share": 0.38}}),
    "dye_vat_saffron": ("dye_vat", [(110, 60, 4), (170, 104, 10), (220, 150, 20), (244, 196, 60), (255, 236, 150)],
                        {"swirl": {"second": (150, 30, 30), "share": 0.36}}),
}


def spec(key: str) -> Liquid:
    """The spec for *key*, colourways included."""
    if key in LIQUIDS:
        return LIQUIDS[key]
    base, ramp, over = COLOURWAYS[key]
    src = LIQUIDS[base]
    fx = tuple((n, {**p, **over.get(n, {})}) for n, p in src.effects)
    return replace(src, key=key, ramp=ramp, effects=fx)


# ---------------------------------------------------------------------------
# Fields
# ---------------------------------------------------------------------------

_W = np.array([0.299, 0.587, 0.114], dtype=np.float32)


def _turn(img: np.ndarray, t: int) -> np.ndarray:
    out = np.rot90(img, t % 4)
    return out[:, ::-1] if t >= 4 else out


@lru_cache(maxsize=None)
def _web(kind: str, n: int, seed: int) -> np.ndarray:
    """A 64 px tileable web in [0, 1] (bright lines on a dark body)."""
    if kind in ("pack", "pack_green"):
        from ..library import load_png

        img = load_png("floor_ground_water" if kind == "pack" else "floor_ground_water_green")
        lum = _turn(img.astype(np.float32), n) @ _W
    elif kind == "ridge":
        # Ridged noise: thin bright lines where the noise crosses its middle, warped by
        # a second noise so they curl like a liquid's caustic web, not cracked paving.
        rng = np.random.default_rng(seed)
        a = fbm(rng, base_period=n, octaves=3, size=P)
        b = fbm(rng, base_period=n * 2, octaves=2, size=P)
        lum = np.clip(1 - np.abs(a - b) * 7, 0, 1) ** 2 + fbm(rng, base_period=8, octaves=2, size=P) * 0.3
    else:  # smooth: broad soft swells with grain (mud)
        rng = np.random.default_rng(seed)
        lum = fbm(rng, base_period=n, octaves=4, size=P, gain=0.6)
    lo, hi = np.quantile(lum, 0.02), np.quantile(lum, 0.98)
    out = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1).astype(np.float32)
    out.flags.writeable = False
    return out


def _second(liq: Liquid) -> np.ndarray:
    kind, n = liq.web
    if kind in ("ridge", "smooth"):
        return _web(kind, n, _seed(liq.key) + 1)
    return _web(kind, (n + 3) % 8, 0)


def _seed(key: str) -> int:
    from . import seed_for

    return seed_for("liquid_" + key)


def _ramp(tone: np.ndarray, ramp: Sequence[RGB]) -> np.ndarray:
    stops = np.asarray(ramp, dtype=np.float32)
    t = np.clip(tone, 0, 1) * (len(stops) - 1)
    k = np.minimum(t.astype(int), len(stops) - 2)
    f = (t - k)[..., None]
    return stops[k] * (1 - f) + stops[k + 1] * f


def _roll(a: np.ndarray, dy: float, dx: float) -> np.ndarray:
    return np.roll(a, (int(round(dy)), int(round(dx))), axis=(0, 1))


def _tdist(yy, xx, cy, cx, sy=1.0):
    dy = (yy - cy + P / 2) % P - P / 2
    dx = (xx - cx + P / 2) % P - P / 2
    return np.sqrt((dy * sy) ** 2 + dx ** 2)


_YY, _XX = np.mgrid[0:P, 0:P].astype(np.float32)


def _over(rgb: np.ndarray, color, alpha: np.ndarray) -> np.ndarray:
    a = np.clip(alpha, 0, 1)[..., None]
    return rgb * (1 - a) + np.asarray(color, dtype=np.float32) * a


def _carry(a: np.ndarray, liq: "Liquid", frame: int, frames: int, form: str) -> np.ndarray:
    """What floats on a pool rides a fall down: stretched to twice its height and moved
    the fall's run (whole tiles per loop, so the loop closes)."""
    if form != "fall":
        return a
    tall = np.repeat(a[::2], 2, axis=0)
    return _roll(tall, frame / frames * P * liq.fall_tiles, 0)


# ---------------------------------------------------------------------------
# Effects. Each takes (rgb, tone, liq, params, frame, frames, rng, form) and returns rgb.
# Positions are fixed by the liquid's seed, so every frame agrees; anything that moves
# comes back to where it started at the end of the loop.
# ---------------------------------------------------------------------------

def _life(rng, n, frame, frames, life):
    """Per item: (alive, s in [0,1)) for items born at random phases living *life* of the loop."""
    born = rng.random(n)
    t = (frame / frames - born) % 1.0
    return t < life, t / max(life, 1e-6)


def fx_glints(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    # Each glint shows for one frame of the loop, on a bright part of the web.
    born = rng.integers(0, frames, n)
    for i in range(n):
        if born[i] != frame:
            continue
        cy, cx = int(pts[i, 0]), int(pts[i, 1])
        rgb[cy % P, cx % P] = p["color"]
        if p.get("cross"):
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rgb[(cy + dy) % P, (cx + dx) % P] = rgb[(cy + dy) % P, (cx + dx) % P] * 0.4 + \
                    np.asarray(p["color"], np.float32) * 0.6
    return rgb


def fx_swell(rgb, tone, liq, p, frame, frames, rng, form):
    # A light band crossing the tile diagonally once per loop.
    ph = 2 * np.pi * (( _YY + _XX * 0.5) / P - frame / frames)
    return rgb * (1 + p["amp"] * np.sin(ph)[..., None])


def _orbit(frame, frames, r, k=1.0):
    a = 2 * np.pi * frame / frames * k
    return r * np.sin(a), r * np.cos(a)


def _blobs(rng, share, period=4):
    noise = fbm(rng, base_period=period, octaves=3, size=P)
    level = float(np.quantile(noise, 1 - share))
    return np.round(np.clip((noise - level) / 0.05, 0, 1) * 2) / 2


def fx_foam(rgb, tone, liq, p, frame, frames, rng, form):
    pts = rng.random((p["n"], 2)) * P
    sizes = rng.integers(0, 2, p["n"])
    # Foam rides the swell: one tile of travel along the band per loop.
    off = frame / frames * P
    for (y, x), s in zip(pts, sizes):
        if form == "fall":
            cy, cx = int(y + off * (liq.fall_tiles + 1)) % P, int(x) % P
        else:
            cy, cx = int(y + off * 0.25) % P, int(x - off * 0.5) % P
        rgb[cy, cx] = p["color"]
        if s:
            rgb[(cy + 1) % P, (cx + 1) % P] = rgb[(cy + 1) % P, (cx + 1) % P] * 0.4 + \
                np.asarray(p["color"], np.float32) * 0.6
    return rgb


def fx_scum(rgb, tone, liq, p, frame, frames, rng, form):
    blob = _blobs(rng, p["share"], period=4)
    dy, dx = _orbit(frame, frames, p.get("orbit", 2))
    blob = _carry(_roll(blob, dy, dx), liq, frame, frames, form)
    weed = _carry(_roll(rng.random((P, P)).astype(np.float32), dy, dx), liq, frame, frames, form)
    rgb = _over(rgb, np.asarray(p["color"], np.float32) * (0.7 + 0.6 * weed[..., None]), blob * 0.9)
    edge = np.clip(blob - _roll(blob, 1, 1), 0, 1)
    return _over(rgb, np.asarray(p["color"]) * 1.4, edge * 0.6)


def fx_floes(rgb, tone, liq, p, frame, frames, rng, form):
    f1, f2, owner = cells(p["n"] * 3, rng, size=P, relax=1)
    keep = (rng.random(p["n"] * 3) < p.get("keep", 0.34))[owner]
    plate = ((f2 - f1) > p.get("gap", 2.5)) & keep
    dy, dx = _orbit(frame, frames, p.get("orbit", 2))
    plate = _carry(_roll(plate.astype(np.float32), dy, dx), liq, frame, frames, form)
    shade_ = _carry(_roll(np.clip((f2 - f1) / 10, 0, 1), dy, dx), liq, frame, frames, form)
    rgb = _over(rgb, p["color"], plate * (0.75 + 0.25 * shade_))
    return _over(rgb, (60, 100, 120), np.clip(_roll(plate, -1, -1) - plate, 0, 1) * 0.5)


def _ring(rgb, cy, cx, r, color, alpha, width=0.8):
    d = _tdist(_YY, _XX, cy, cx)
    return _over(rgb, color, np.clip(1 - np.abs(d - r) / width, 0, 1) * alpha)


def fx_bubbles(rgb, tone, liq, p, frame, frames, rng, form):
    if form == "fall":
        return rgb
    n = p["n"]
    pts = rng.random((n, 2)) * P
    rad = rng.uniform(*p["r"], n)
    alive, s = _life(rng, n, frame, frames, p["life"])
    for i in range(n):
        if not alive[i]:
            continue
        r = rad[i] * (0.4 + 0.6 * min(s[i] / 0.7, 1))
        d = _tdist(_YY, _XX, pts[i, 0], pts[i, 1])
        if s[i] < 0.75 or not p.get("pop"):
            body = np.clip(r - d + 0.5, 0, 1)
            rgb = _over(rgb, np.asarray(p["rim"]) * 0.45, body * 0.6)
            rgb = _ring(rgb, pts[i, 0], pts[i, 1], r, p["rim"], 0.9)
            hy, hx = pts[i, 0] - r * 0.4, pts[i, 1] - r * 0.4
            rgb[int(hy) % P, int(hx) % P] = np.minimum(np.asarray(p["rim"]) * 1.4, 255)
        else:  # popped: a wider broken ring
            rgb = _ring(rgb, pts[i, 0], pts[i, 1], r * 1.6, p["rim"], 0.55, 0.7)
    return rgb


def fx_blisters(rgb, tone, liq, p, frame, frames, rng, form):
    if form == "fall":
        return rgb
    n = p["n"]
    pts = rng.random((n, 2)) * P
    rad = rng.uniform(*p["r"], n)
    alive, s = _life(rng, n, frame, frames, p["life"])
    for i in range(n):
        if not alive[i]:
            continue
        d = _tdist(_YY, _XX, pts[i, 0], pts[i, 1])
        if s[i] < 0.83:
            r = rad[i] * (0.3 + 0.7 * s[i] / 0.83)
            dome = np.clip(1 - d / max(r, 0.5), 0, 1)
            rgb = _over(rgb, (2, 2, 2), np.clip(r - d + 0.5, 0, 1))
            # A glossy highlight crescent that grows with the dome.
            hl = _tdist(_YY, _XX, pts[i, 0] - r * 0.45, pts[i, 1] - r * 0.35)
            rgb = _over(rgb, p["color"], np.clip(1 - hl / max(r * 0.45, 0.6), 0, 1) * dome * 1.5)
        else:
            rgb = _ring(rgb, pts[i, 0], pts[i, 1], rad[i] * 1.2, np.asarray(p["color"]) * 0.6, 0.6)
    return rgb


def fx_grit(rgb, tone, liq, p, frame, frames, rng, form):
    g = rng.random((P, P)).astype(np.float32) * 2 - 1
    return rgb * (1 + g[..., None] * p["amount"])


def fx_steam(rgb, tone, liq, p, frame, frames, rng, form):
    w = fbm(rng, base_period=2, octaves=3, size=P)
    w = np.clip((w - 0.55) / 0.3, 0, 1)
    # Rises one tile per loop (up, against a fall's run).
    w = _roll(w, -frame / frames * P, _orbit(frame, frames, 2)[1])
    return _over(rgb, p["color"], np.round(w * p["alpha"] * 3) / 3)


def fx_wisps(rgb, tone, liq, p, frame, frames, rng, form):
    w = fbm(rng, base_period=3, octaves=2, size=P)
    band = np.clip(1 - np.abs(w - 0.5) / 0.05, 0, 1)
    band = _roll(band, -frame / frames * P, _orbit(frame, frames, 3)[1])
    return _over(rgb, p["color"], band * p["alpha"])


def fx_stars(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    ph = rng.random(n)
    dy, dx = _orbit(frame, frames, p.get("orbit", 3))
    fall = frame / frames * P * liq.fall_tiles if form == "fall" else 0
    for i in range(n):
        tw = 0.5 + 0.5 * np.cos(2 * np.pi * (frame / frames - ph[i]))
        if tw < 0.25:
            continue
        y, x = int(pts[i, 0] + dy + fall) % P, int(pts[i, 1] + dx) % P
        rgb[y, x] = rgb[y, x] * (1 - tw) + np.asarray(p["color"], np.float32) * tw
        if tw > 0.85:
            for oy, ox in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rgb[(y + oy) % P, (x + ox) % P] = rgb[(y + oy) % P, (x + ox) % P] * 0.6 + \
                    np.asarray(p["color"], np.float32) * 0.4
    return rgb


def fx_breathe(rgb, tone, liq, p, frame, frames, rng, form):
    return rgb * (1 + p["amp"] * np.sin(2 * np.pi * frame / frames))


def fx_sheen(rgb, tone, liq, p, frame, frames, rng, form):
    w = fbm(rng, base_period=2, octaves=3, size=P)
    lo, hi = p.get("hues", (0.0, 1.0))
    film = np.clip(1 - np.abs(w - 0.5) / 0.08, 0, 1)
    hue = (lo + (hi - lo) * ((w * 2 + frame / frames) % 1.0))
    film = _roll(film, *_orbit(frame, frames, 2))
    hue = _roll(hue, *_orbit(frame, frames, 2))
    sat = p.get("sat", 0.6)
    col = np.stack(np.vectorize(lambda h: colorsys.hsv_to_rgb(h, sat, 0.85))(hue), -1) * 255
    a = (film * p["alpha"])[..., None]
    return rgb * (1 - a) + col * a


def fx_sludge(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    lens = rng.integers(4, 10, n)
    # Carried with the flow: one tile per loop downstream.
    off = frame / frames * P * ((liq.drift[0] or 1) if form == "pool" else liq.fall_tiles)
    for (y, x), L in zip(pts, lens):
        for k in range(L):
            yy = int(y + off + k) % P
            xx = int(x + np.sin(k * 0.7) * 1.2) % P
            rgb[yy, xx] = rgb[yy, xx] * 0.3 + np.asarray(p["color"], np.float32) * 0.7
    return rgb


def fx_motes(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    speed = rng.integers(1, 3, n)
    for i in range(n):
        y = int(pts[i, 0] - frame / frames * P * speed[i]) % P
        x = int(pts[i, 1] + np.sin(2 * np.pi * (frame / frames + i * 0.3)) * 1.5) % P
        rgb[y, x] = p["color"]
        rgb[(y + 1) % P, x] = rgb[(y + 1) % P, x] * 0.5 + np.asarray(p["color"], np.float32) * 0.5
    return rgb


def fx_swirl(rgb, tone, liq, p, frame, frames, rng, form):
    a = fbm(rng, base_period=2, octaves=3, size=P)
    b = fbm(rng, base_period=3, octaves=2, size=P)
    ang = 2 * np.pi * frame / frames
    r = 4
    wa = _roll(a, r * np.sin(ang), r * np.cos(ang))
    wb = _roll(b, -r * np.cos(ang), r * np.sin(ang))
    field = wa * 0.6 + wb * 0.4
    # Marbling: bands of the second dye folded through the first, the folds sliding
    # one whole band per loop.
    bands = np.sin(2 * np.pi * (field * 2.5 + wb * 0.8 - frame / frames))
    level = np.cos(np.pi * p["share"])
    mask = np.round(np.clip((bands - level) / 0.25, 0, 1) * 2) / 2
    mask = _carry(mask, liq, frame, frames, form)
    second = np.asarray(p["second"], np.float32)
    lit = second[None, None, :] * (0.7 + 0.6 * tone[..., None])
    return rgb * (1 - mask[..., None]) + lit * mask[..., None]


def fx_foam_head(rgb, tone, liq, p, frame, frames, rng, form):
    blob = _blobs(rng, p["share"], period=3)
    blob = _carry(_roll(blob, *_orbit(frame, frames, p.get("orbit", 2))), liq, frame, frames, form)
    pores = (rng.random((P, P)) < 0.12).astype(np.float32)
    edge = np.clip(blob - _roll(blob, -1, 0), 0, 1)
    rgb = _over(rgb, p["color"], blob * (0.85 - pores * 0.35))
    rgb = _over(rgb, (150, 104, 40), edge * 0.6)
    return rgb


@lru_cache(maxsize=None)
def _foam_bubbles(seed: int):
    """A beer head's bubbles over a 64 px tile, packed round bubbles of mixed sizes:
    (rim, body, owner). *body* is 1 inside a bubble, *rim* 1 on its one-pixel edge,
    *owner* which bubble a pixel belongs to (-1 between bubbles)."""
    rng = np.random.default_rng(seed)
    body = np.zeros((P, P), np.float32)
    rim = np.zeros((P, P), np.float32)
    owner = np.full((P, P), -1, np.int32)
    # Biggest first, so small bubbles fill the gaps between them.
    radii = np.sort(rng.uniform(1.2, 3.6, 260))[::-1]
    n = 0
    for r in radii:
        for _ in range(12):
            cy, cx = rng.random(2) * P
            d = _tdist(_YY, _XX, cy, cx)
            inside = d < r
            if (owner[inside] >= 0).mean() > 0.15:
                continue
            ring = inside & (d > r - 1.0)
            owner[inside & (owner < 0)] = n
            body[inside] = 1
            rim[ring] = 1
            n += 1
            break
    for a in (body, rim, owner):
        a.flags.writeable = False
    return rim, body, owner


def fx_beer_head(rgb, tone, liq, p, frame, frames, rng, form):
    """A thick creamy head of small round bubbles over most of the vat, the beer showing
    through a few small gaps. It barely moves: the head shifts a pixel round a small
    circle per loop, and now and then one bubble pops (goes dark) and fills in again."""
    rim, body, owner = _foam_bubbles(_seed(liq.key) + 11)
    cover = fbm(rng, base_period=6, octaves=1, size=P)
    level = float(np.quantile(cover, 1 - p["share"]))
    nb = int(owner.max()) + 2
    pops_at = rng.random(nb)
    popping = rng.random(nb) < p.get("pops", 0.08)
    dy, dx = _orbit(frame, frames, p.get("orbit", 1))
    rim, body, owner, cover = (_roll(a, dy, dx) for a in (rim, body, owner, cover))
    head = (cover > level).astype(np.float32)
    if form == "fall":
        head = _carry(head, liq, frame, frames, form)
        rim = _carry(rim, liq, frame, frames, form)
        body = _carry(body, liq, frame, frames, form)
        owner = _carry(owner, liq, frame, frames, form)
    t = (frame / frames - pops_at[owner + 1]) % 1.0
    hole = popping[owner + 1] & (owner >= 0) & (t < 0.3) & (rim == 0)
    cream = np.asarray(p["color"], np.float32)
    tan = np.asarray(p["shadow"], np.float32)
    # Between bubbles a slightly darker cream; each bubble's rim a warm tan.
    foam = np.where(body[..., None] > 0, cream, cream * 0.92)
    foam = np.where(rim[..., None] > 0, tan + (cream - tan) * 0.45, foam)
    foam = np.where(hole[..., None], tan * 0.85, foam)
    # A tan line where the head meets the beer.
    edge = (head > 0) & ((_roll(head, 1, 0) == 0) | (_roll(head, 0, 1) == 0)
                         | (_roll(head, -1, 0) == 0) | (_roll(head, 0, -1) == 0))
    foam = np.where(edge[..., None], tan * 0.9, foam)
    return rgb * (1 - head[..., None]) + foam * head[..., None]


def fx_fizz(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    born = rng.integers(0, frames, n)
    for i in range(n):
        if born[i] != frame:
            continue
        y, x = int(pts[i, 0]) % P, int(pts[i, 1]) % P
        rgb[y, x] = p["color"]
    return rgb


def fx_crust(rgb, tone, liq, p, frame, frames, rng, form):
    cool = fbm(rng, base_period=4, octaves=3, size=P)
    level = float(np.quantile(cool, p["share"]))
    skin = np.round(np.clip((level - cool) / 0.06 + 0.5, 0, 1) * 2) / 2
    if form == "fall":
        skin = _roll(skin, frame / frames * P * liq.fall_tiles, 0)
    return rgb * (1 - skin[..., None] * p["dim"])


def fx_gloss(rgb, tone, liq, p, frame, frames, rng, form):
    # Wet highlights on the web's brightest knots; they slide with the churn.
    hl = np.clip((tone - p.get("above", 0.86)) / (1 - p.get("above", 0.86)), 0, 1)
    return _over(rgb, p["color"], np.round(hl * 2) / 2 * 0.8)


def fx_pulse(rgb, tone, liq, p, frame, frames, rng, form):
    t = frame / frames
    # Lub-dub: two quick beats, then rest.
    beat = np.exp(-((t - 0.0) / 0.07) ** 2) + 0.6 * np.exp(-((t - 0.18) / 0.07) ** 2) + \
        np.exp(-((t - 1.0) / 0.07) ** 2)
    return rgb * (1 + p["amp"] * (beat - 0.3))


def fx_clots(rgb, tone, liq, p, frame, frames, rng, form):
    f1, f2, owner = cells(p["n"] * 2, rng, size=P, relax=0)
    keep = (rng.random(p["n"] * 2) < 0.5)[owner]
    clot = (f1 < rng.uniform(2, 4.5, p["n"] * 2)[owner]) & keep
    clot = _carry(_roll(clot.astype(np.float32), *_orbit(frame, frames, 1)), liq, frame, frames, form)
    return _over(rgb, p["color"], clot * 0.8)


def fx_drip_ring(rgb, tone, liq, p, frame, frames, rng, form):
    if form == "fall":
        return rgb
    cy, cx = rng.random(2) * P
    s = frame / frames
    if s < 0.6:
        r = 1 + s / 0.6 * 14
        rgb = _ring(rgb, cy, cx, r, p["color"], 0.85 * (1 - s / 0.6) + 0.15)
        if s > 0.15:
            rgb = _ring(rgb, cy, cx, r * 0.55, p["color"], 0.4 * (1 - s / 0.6))
    return rgb


def fx_pits(rgb, tone, liq, p, frame, frames, rng, form):
    f1, _, owner = cells(p["n"], rng, size=P, relax=0)
    pit = _carry(np.clip(1.6 - f1, 0, 1), liq, frame, frames, form)
    rim = _carry(np.clip(1 - np.abs(f1 - 2.2), 0, 1), liq, frame, frames, form)
    rgb = _over(rgb, (30, 34, 4), pit * 0.85)
    return _over(rgb, (240, 255, 140), rim * 0.35)


def fx_flashes(rgb, tone, liq, p, frame, frames, rng, form):
    n = p["n"]
    pts = rng.random((n, 2)) * P
    born = rng.integers(0, frames, n)
    for i in range(n):
        age = (frame - born[i]) % frames
        if age > 2:
            continue
        cy, cx = pts[i]
        if form == "fall":
            cy = cy + frame / frames * P * (liq.fall_tiles + 1)
        # Shine at full, then a third, then a trace: up fast, down fast.
        a = (1.0, 0.35, 0.1)[age]
        d = _tdist(_YY, _XX, cy, cx)
        rgb = _over(rgb, p["color"], np.clip(1.6 - d, 0, 1) * a)
        rgb = _over(rgb, p["color"], np.clip(1 - d / 4, 0, 1) * a * 0.45)
        if age >= 1 and form == "pool":
            rgb = _ring(rgb, cy, cx, 2.5 + age * 3, p["ring"], 0.7 / age)
    return rgb


def fx_dark_rings(rgb, tone, liq, p, frame, frames, rng, form):
    if form == "fall":
        return rgb
    for i in range(p["n"]):
        cy, cx = rng.random(2) * P
        s = (frame / frames + i / p["n"]) % 1
        r = 1 + s * 16
        rgb = _ring(rgb, cy, cx, r, (0, 0, 0), 0.9 * (1 - s), 1.2)
        rgb = _ring(rgb, cy, cx, r + 1.2, (90, 50, 150), 0.5 * (1 - s), 0.6)
    return rgb


def fx_sweep(rgb, tone, liq, p, frame, frames, rng, form):
    # One soft highlight band crossing the tile on the diagonal once per loop, in three
    # steps of brightness, brightest on the swells' tops: a calm metal's only sparkle.
    d = ((_YY + _XX) / P - frame / frames) % 1.0
    d = np.minimum(d, 1 - d) * P
    band = np.round(np.clip(1 - d / p["width"], 0, 1) * 3) / 3
    return _over(rgb, p["color"], band * p["alpha"] * (0.4 + 0.6 * tone))


EFFECTS = {k[3:]: v for k, v in globals().items() if k.startswith("fx_")}


# ---------------------------------------------------------------------------
# Painting
# ---------------------------------------------------------------------------

def _pool_tone(liq: Liquid, frame: int, frames: int) -> np.ndarray:
    kind, n = liq.web
    a0 = _web(kind, n, _seed(liq.key))
    b0 = _second(liq)
    ang = 2 * np.pi * frame / frames
    r = liq.churn
    dy, dx = liq.drift
    flow_y, flow_x = frame / frames * P * dy, frame / frames * P * dx
    a = _roll(a0, r * np.sin(ang) + flow_y, r * np.cos(ang) + flow_x)
    b = _roll(b0, r * np.cos(ang) + flow_y * 0.5, -r * np.sin(ang) + flow_x * 0.5)
    tone = np.maximum(a, liq.mix * b)
    tone = (tone - tone.min()) / max(float(np.ptp(tone)), 1e-6)
    return _emboss(tone, liq.emboss) ** liq.gamma


def _emboss(tone: np.ndarray, k: float) -> np.ndarray:
    """Light the field from the top left by *k*: its slopes facing the light brighten,
    the far ones darken, so a smooth field reads as lumps or glossy swells."""
    if not k:
        return tone
    d = tone - _roll(tone, 1, 1)
    slope = d / (4 * float(d.std()) + 1e-6)
    lit = np.clip(tone * (1 - k) + (0.5 + slope) * k, 0, 1)
    return np.round(lit * 10) / 10


def _streaks(rng: np.random.Generator, px: int, py: int) -> np.ndarray:
    """Tileable stretched noise: ``px`` lattice cells across, ``py`` down."""
    lat = rng.random((py, px)).astype(np.float32)

    def axis(period):
        c = np.arange(P, dtype=np.float32) * period / P
        i0 = np.floor(c).astype(int)
        f = c - i0
        s = f * f * (3 - 2 * f)
        return i0 % period, (i0 + 1) % period, s

    y0, y1, sy = axis(py)
    x0, x1, sx = axis(px)
    top = lat[y0][:, x0] * (1 - sx) + lat[y0][:, x1] * sx
    bot = lat[y1][:, x0] * (1 - sx) + lat[y1][:, x1] * sx
    return top * (1 - sy)[:, None] + bot * sy[:, None]


def _fall_tone(liq: Liquid, frame: int, frames: int) -> np.ndarray:
    """The falling form: streaks running down, a whole number of tiles per loop. Thin
    liquids fall as fine fast sheets with a faster highlight layer; thick ones as broad
    slow ropes or sliding slabs."""
    rng = np.random.default_rng(_seed(liq.key) + 7)
    run = frame / frames * P
    k = liq.fall_tiles
    kind, n = liq.web
    web = _web(kind, n, _seed(liq.key))
    # The web squashed sideways and stretched down: every fourth column, each row twice.
    tall = np.repeat(web[::2, :], 2, axis=0)
    if liq.fall_style in ("sheet", "glow"):
        base = _streaks(rng, 16, 2)
        fine = _streaks(rng, 32, 4)
        tone = 0.55 * _roll(base, run * k, 0) + 0.3 * _roll(tall, run * k, 0) + \
            0.35 * np.clip((_roll(fine, run * (k + 1), 0) - 0.6) / 0.4, 0, 1)
    elif liq.fall_style == "rope":
        cols = _streaks(rng, 6, 1)
        ropes = np.clip((cols - 0.35) / 0.4, 0, 1)
        beads = _streaks(rng, 6, 4)
        tone = 0.5 * ropes + 0.3 * _roll(tall, run * k, 0) + \
            0.4 * np.clip((_roll(beads, run * k, 0) - 0.62) / 0.3, 0, 1) * ropes
    else:  # slab
        slab = _streaks(rng, 4, 2)
        tone = 0.6 * _roll(slab, run * k, 0) + 0.45 * _roll(tall, run * k, 0)
    tone = (tone - tone.min()) / max(float(np.ptp(tone)), 1e-6)
    return tone ** liq.gamma


# ---------------------------------------------------------------------------
# Lava: the accepted heavy fire (S-419's ``lava`` painter) with dark crust patches
# that fade in and out, folded through it like the dye vats' second colour
# ---------------------------------------------------------------------------

#: The accepted lava's colour and settings (``recipes.PAINTED["liquid_lava"]``).
_LAVA_COLOR = (226, 92, 24)
_LAVA_PARAMS = {"gamma": 0.7, "crust": 0.1, "dim": 0.6, "mix": 0.7, "churn": 2}


def _heavy_fire(frame: int, frames: int) -> np.ndarray:
    """Frame *frame* of the accepted lava's loop, its 64 px tile."""
    from . import paint, seed_for
    from . import natural  # noqa: F401  (the lava family)

    rgb = paint("lava", {**_LAVA_PARAMS, "frame": frame, "frames": frames}, _LAVA_COLOR,
                seed_for("liquid_lava"))
    return rgb[:P, :P].astype(np.float32)


#: Crust plates across a 64 px tile, and the share of them that are crust (the rest open melt).
_PLATES = 7
_CRUST_SHARE = 0.72


@lru_cache(maxsize=None)
def _plate_field(sy: float = 1.0):
    """(edge, owner, warp): each pixel's distance to its plate's crack (px), its plate, and
    a soft noise that bends the ropy folds. *sy* < 1 stretches the plates down (a fall)."""
    rng = np.random.default_rng(_seed("lava") + 3)
    pts = rng.random((_PLATES, 2)) * P
    d = np.stack([_tdist(_YY, _XX, y, x, sy) for y, x in pts])
    order = np.sort(d, axis=0)
    edge = ((order[1] - order[0]) / 2).astype(np.float32)
    owner = np.argmin(d, axis=0)
    warp = fbm(rng, base_period=2, octaves=2, size=P).astype(np.float32)
    for a in (edge, owner, warp):
        a.flags.writeable = False
    return edge, owner, warp


def _lava_frame(liq: Liquid, frame: int, frames: int, stretch: int, tiles: int) -> np.ndarray:
    """One frame of the lava (pool: *stretch* 1, *tiles* 1; fall: plates stretched down
    and running faster). The accepted heavy fire flows one way, *tiles* tiles a loop, under
    plates of black ropy crust that ride with it. A surge sweeps the same way a little
    faster than the plates, so each plate swells once a loop and the beat passes from
    plate to plate: its cracks widen and flare, its rim glows, then it closes and cools."""
    rng = np.random.default_rng(_seed(liq.key))
    edge, owner, warp = _plate_field(1.0 / stretch)
    is_crust = rng.random(_PLATES) < _CRUST_SHARE
    rope_phase = rng.random(_PLATES)
    fire = _heavy_fire(0, 8)
    run = frame / frames * P * tiles
    edge, owner, warp, fire = (_roll(a, run, 0) for a in (edge, owner, warp, fire))
    # The surge is fixed to the screen and outruns the plates; whole beats per loop.
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * (3 * tiles * frame / frames
                                            - 2 * _YY / P))
    crust = is_crust[owner]
    # Ropy folds across the flow, riding with the plate (pahoehoe's wrinkled skin).
    yy = (_YY - run) % P
    rope = 0.5 + 0.5 * np.sin(2 * np.pi * (yy / (5.0 * stretch) + 1.6 * warp + rope_phase[owner]))
    shade = np.round((0.12 + 0.3 * rope + 0.25 * warp) * 4) / 4
    crust_rgb = _ramp(shade, liq.ramp)
    width = 1.2 + 2.6 * pulse                       # the cracks open as the surge passes
    open_ = (edge < width) | ~crust
    rim = crust & (edge >= width) & (edge < width + 1.5)
    glow = np.round(pulse * 2) / 2                  # the crust's own dull glow, in steps
    crust_rgb = _over(crust_rgb, (110, 26, 8), glow * 0.35 * crust)
    crust_rgb = _over(crust_rgb, (170, 46, 12), rim * (0.4 + 0.5 * pulse))
    hot = fire * (0.82 + 0.3 * pulse)[..., None]
    return np.where(open_[..., None], hot, crust_rgb)


def _lava_pool(liq: Liquid, frame: int, frames: int) -> np.ndarray:
    return _lava_frame(liq, frame, frames, 1, 1)


def _lava_fall(liq: Liquid, frame: int, frames: int) -> np.ndarray:
    """The same plates stretched into tears and running down ``fall_tiles`` tiles a loop."""
    return _lava_frame(liq, frame, frames, 2, liq.fall_tiles)


def fx_scatter_bubbles(rgb, liq, p, frame, frames, rng, form):
    """Bubbles placed at random over the whole texture (about ``n`` to each 64 px tile),
    each its own size and lifetime, so no grid shows where the tile repeats. Drawn on the
    tiled picture, so they repeat only with the whole texture."""
    if form == "fall":
        return rgb
    size = rgb.shape[0]
    n = max(1, int(round(p["n"] * (size / P) ** 2)))
    pts = rng.random((n, 2)) * size
    rad = rng.uniform(*p["r"], n)
    life = rng.uniform(*p["life"], n)
    born = rng.random(n)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    rim = np.asarray(p["rim"], np.float32)
    for i in range(n):
        t = (frame / frames - born[i]) % 1.0
        if t >= life[i]:
            continue
        s = t / life[i]
        r = rad[i] * (0.4 + 0.6 * min(s / 0.7, 1))
        dy = (yy - pts[i, 0] + size / 2) % size - size / 2
        dx = (xx - pts[i, 1] + size / 2) % size - size / 2
        d = np.sqrt(dy ** 2 + dx ** 2)
        rgb = _over(rgb, rim * 0.45, np.clip(r - d + 0.5, 0, 1) * 0.6)
        rgb = _over(rgb, rim, np.clip(1 - np.abs(d - r) / 0.8, 0, 1) * 0.9)
        hy, hx = int(pts[i, 0] - r * 0.4) % size, int(pts[i, 1] - r * 0.4) % size
        rgb[hy, hx] = np.minimum(rim * 1.4, 255)
    return rgb


#: Effects drawn over the whole tiled texture instead of each 64 px tile.
WHOLE = {"scatter_bubbles": fx_scatter_bubbles}


def paint_liquid(key: str, form: str = "pool", frame: int = 0, size: int = SIZE) -> np.ndarray:
    """Frame *frame* of liquid *key*'s *form* loop (``pool`` or ``fall``), a (size, size)
    uint8 RGB image of its 64 px tile repeated."""
    liq = spec(key)
    frames = liq.frames
    frame %= frames
    if liq.painter == "lava":
        rgb = _lava_pool(liq, frame, frames) if form == "pool" else _lava_fall(liq, frame, frames)
        out = np.clip(rgb, 0, 255).astype(np.uint8)
        reps = -(-size // P)
        return np.tile(out, (reps, reps, 1))[:size, :size]
    tone = _pool_tone(liq, frame, frames) if form == "pool" else _fall_tone(liq, frame, frames)
    if liq.steps:
        tone = np.round(tone * liq.steps) / liq.steps
    rgb = _ramp(tone, liq.ramp)
    late = []
    for i, (name, params) in enumerate(liq.effects):
        rng = np.random.default_rng(_seed(liq.key) * 31 + i)
        if name in WHOLE:
            late.append((name, params, rng))
            continue
        rgb = EFFECTS[name](rgb, tone, liq, params, frame, frames, rng, form)
    reps = -(-size // P)
    rgb = np.tile(rgb, (reps, reps, 1))[:size, :size]
    for name, params, rng in late:     # drawn over the whole texture, not one tile
        rgb = WHOLE[name](rgb, liq, params, frame, frames, rng, form)
    return np.clip(rgb, 0, 255).astype(np.uint8)


ALPHA_STEPS = 4


def liquid_alpha(key: str, rgb: np.ndarray, form: str = "pool") -> "np.ndarray | None":
    """The alpha of a frame *rgb* of liquid *key*'s *form* (step 421), or ``None`` for an
    opaque liquid (``clarity`` 0). Clear in the dark troughs, solid on the bright crests,
    foam, floes and glints: alpha runs from ``255 * (1 - clarity)`` at the ramp's darkest
    tone to 255 at its brightest, in ``ALPHA_STEPS`` flat steps so it stays pixel art. A
    fall uses ``fall_clarity``: a thin falling sheet is clearer than a pool (the user,
    2026-12-12: "50% might be ok for waterfalls but let's consider actual water is slightly
    more opaque"). The client's ``Alpha_MaxCB1.fx`` blends by it; the preview does too."""
    liq = spec(key)
    clarity = liq.fall_clarity if form == "fall" else liq.clarity
    if clarity <= 0:
        return None
    w = np.array([0.299, 0.587, 0.114], np.float32)
    lum = np.asarray(rgb, np.float32)[..., :3] @ w
    ramp = np.asarray(liq.ramp, np.float32) @ w
    t = np.clip((lum - ramp.min()) / max(1.0, ramp.max() - ramp.min()), 0, 1)
    t = np.floor(t ** 1.4 * ALPHA_STEPS).clip(0, ALPHA_STEPS - 1) / (ALPHA_STEPS - 1)
    lo = 255 * (1 - clarity)
    return np.round(lo + (255 - lo) * t).astype(np.uint8)


def loop(key: str, form: str = "pool") -> Tuple[List[np.ndarray], int]:
    """Every frame of *key*'s *form* loop and its frame time in ms."""
    liq = spec(key)
    ms = liq.pool_ms if form == "pool" else liq.fall_ms
    return [paint_liquid(key, form, f) for f in range(liq.frames)], ms


@register("liquid")
def liquid(params, base_color, seed):
    """Painter-family entry: ``params`` names the liquid (``kind``), its ``form`` and
    ``frame``; *base_color* and *seed* are unused (each liquid carries its own ramp)."""
    return paint_liquid(params["kind"], params.get("form", "pool"), params.get("frame", 0))
