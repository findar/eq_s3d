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
    fall_lift: float = 0.0     # lifts a fall's tone toward the light end: falls read lighter than pools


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
    [(20, 34, 22), (40, 58, 34), (64, 84, 48), (104, 122, 74), (168, 178, 122)],
    ("pack_green", 1), pool_ms=240, fall_ms=100, fall_tiles=2, fall_style="sheet",
    churn=2, mix=0.6, gamma=1.1,
    # Round 5 (the user, 2026-12-15): falls like lake or sea water, and the pool is mostly
    # clear with a few light chunks of scum, not murky.
    effects=_fx(("scum", {"share": 0.09, "color": (150, 168, 92), "orbit": 2, "forms": ("pool",)}),
                ("scatter_bubbles", {"n": 0.75, "r": (1.0, 2.0), "life": (0.3, 0.5), "rim": (170, 180, 120)})),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "thin, a little green", "flow": "almost still",
           "light": "dull, little glare", "surface": "mostly clear green water, a few pale scum chunks drift",
           "fall": "fast sheet, like lake water", "special": "a marsh-gas bubble now and then"}))

_add(Liquid(
    "icy_water", "Icy water", "outdoors", True,
    [(40, 80, 104), (76, 130, 156), (122, 178, 198), (176, 220, 232), (236, 250, 255)],
    ("pack", 5), pool_ms=320, fall_ms=180, fall_tiles=2, fall_style="sheet",
    churn=1, mix=0.6,
    # Round 5 (the user, 2026-12-15): slower, fewer floes (still some), and on the fall,
    # ice chunks that come and go like the lava's crust.
    effects=_fx(("floes", {"n": 18, "gap": 1.5, "keep": 0.12, "color": (226, 244, 250), "orbit": 1,
                           "forms": ("pool",)}),
                ("blooms", {"n": 1.25, "r": (4, 8), "life": (0.5, 0.85), "forms": ("fall",),
                            "colors": [(220, 240, 248), (190, 224, 238)]}),
                ("glints", {"n": 6, "color": (255, 255, 255)})),
    clarity=0.3, fall_clarity=0.5,
    props={"thickness": "cold and sluggish", "flow": "slow churn",
           "light": "frost sparkle", "surface": "pale cyan with a few ice floes bobbing",
           "fall": "sheet with ice chunks that form and melt as they fall",
           "special": "near freezing: floes, a frosty pale ramp"}))

_add(Liquid(
    "bog_mud", "Bog mud", "outdoors", False,
    [(30, 20, 12), (54, 38, 22), (80, 58, 34), (108, 80, 50), (138, 108, 72)],
    ("smooth", 4), pool_ms=320, fall_ms=350, fall_tiles=1, fall_style="ooze",
    churn=1, mix=0.4, gamma=1.2, emboss=0.6, fall_lift=0.25,
    # Round 5 (the user, 2026-12-15): falls like the lava, chunks coming in and out.
    effects=_fx(("scatter_bubbles", {"n": 1.75, "r": (1.2, 2.6), "life": (0.4, 0.7), "rim": (128, 98, 66)}),
                # Round 6: soft-edged clumps that blend in, on the fall's own texture.
                ("blooms", {"n": 2.0, "r": (5, 10), "life": (0.55, 0.9), "forms": ("fall",),
                            "soft": 3, "lobes": 0.5, "alpha": 0.8,
                            "colors": [(60, 42, 24), (44, 30, 18), (120, 92, 60)]}),
                ("grit", {"amount": 0.12})),
    props={"thickness": "thick, sucking", "flow": "barely moves",
           "light": "matte, no shine at all", "surface": "small slow bubbles rise at random places and times",
           "fall": "the mud slides down whole, clumps forming and sinking as it goes",
           "special": "the only matte liquid: grit, no highlights"}))

_add(Liquid(
    "tar", "Tar pit", "outdoors", False,
    [(2, 2, 2), (6, 5, 4), (12, 10, 8), (24, 20, 15), (62, 50, 34)],
    ("smooth", 3), pool_ms=420, fall_ms=450, fall_tiles=1, fall_style="ooze",
    churn=1, mix=0.3, gamma=3.2, emboss=0.2, fall_lift=0.45,
    # Round 5 (the user, 2026-12-15): fewer highlights; bubbles at random places that pop
    # at random times; falls like the mud, mostly black.
    effects=_fx(("gloss", {"n": 0, "color": (150, 118, 72), "above": 0.993, "forms": ("pool",)}),
                # Round 6: bubbles only now and then.
                ("scatter_bubbles", {"n": 0.5, "r": (1.2, 2.6), "life": (0.3, 0.6), "rim": (80, 70, 54),
                                     "pop": True}),
                ("blooms", {"n": 2.0, "r": (5, 10), "life": (0.55, 0.9), "forms": ("fall",),
                            "soft": 3, "lobes": 0.5, "alpha": 0.8,
                            "colors": [(4, 3, 3), (10, 8, 6), (34, 27, 18)]})),
    props={"thickness": "thickest of all", "flow": "slowest loop of all",
           "light": "a few dull amber highlights", "surface": "black; bubbles swell and pop at random places and times",
           "fall": "black slide, clumps forming and sinking", "special": "the slowest liquid; bubbles pop with a ring"}))

_add(Liquid(
    "hot_spring", "Hot spring", "outdoors", False,
    [(42, 96, 98), (76, 140, 138), (118, 182, 176), (170, 214, 206), (232, 246, 240)],
    ("pack", 6), pool_ms=170, fall_ms=110, fall_tiles=2, fall_style="sheet",
    churn=2, mix=0.5, gamma=0.9,
    # Round 5 (the user, 2026-12-15): no steam blobs; the water itself bubbles.
    effects=_fx(("scatter_bubbles", {"n": 5, "r": (0.8, 1.5), "life": (0.15, 0.35), "rim": (236, 250, 246)}),
                ("fizz", {"n": 10, "color": (230, 248, 242)})),
    clarity=0.25, fall_clarity=0.45,
    props={"thickness": "thin", "flow": "lively churn from the vent",
           "light": "milky, soft", "surface": "milky teal, bubbling all over",
           "fall": "clear warm sheet", "special": "constant small bubbling, no steam clouds"}))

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
    # Round 5 (the user, 2026-12-15): the fall stays; the pool gets small dark bits of
    # waste fading in and out, like the lava's crust.
    effects=_fx(("sludge", {"n": 6, "color": (78, 58, 30)}),
                ("blooms", {"n": 2.5, "r": (2.5, 5), "life": (0.4, 0.8), "mode": "fade", "forms": ("pool",),
                            "colors": [(24, 20, 12), (16, 14, 9), (40, 30, 16)]}),
                ("scatter_bubbles", {"n": 1.25, "r": (1.0, 2.0), "life": (0.25, 0.45), "rim": (130, 132, 96)})),
    props={"thickness": "thin but dirty", "flow": "flows one way along the channel",
           "light": "dull", "surface": "grey-green, brown sludge streaks and dark waste bits come and go",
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
    ("smooth", 2), pool_ms=160, fall_ms=130, fall_tiles=2, fall_style="sheet",
    churn=3, mix=0.6,
    effects=_fx(("swirl", {"second": (34, 44, 120), "share": 0.42}),),
    props={"thickness": "a little thick", "flow": "stirred: two colours swirl and never mix",
           "light": "flat, saturated", "surface": "crimson swirled with indigo (also saffron)",
           "fall": "the two dyes run down in streaks", "special": "three colourways: crimson, indigo, saffron"}))

# ---- Dungeons ---------------------------------------------------------------
_add(Liquid(
    "lava", "Lava", "dungeon", True,
    [(20, 12, 10), (40, 24, 18), (64, 36, 26), (92, 40, 24), (120, 46, 22)],   # crust
    ("pack", 1), pool_ms=220, fall_ms=150, fall_tiles=2, fall_style="lava",
    painter="lava", frames=16,
    props={"thickness": "very thick", "flow": "the accepted heavy fire; crust forms and sinks in place",
           "light": "bright melt; each crust spot ringed by a hot rim",
           "surface": "spots of crust harden and darken, grow, then sink back and are replaced",
           "fall": "the same spots stretched down and riding the fall",
           "special": "a reverse bloom at random places and times, on the loop's steady beat"}))

_add(Liquid(
    "slime", "Green slime", "dungeon", True,
    [(10, 40, 6), (30, 90, 12), (70, 150, 20), (140, 210, 50), (220, 255, 140)],
    ("pack_green", 2), pool_ms=240, fall_ms=220, fall_tiles=1, fall_style="ooze",
    churn=2, mix=0.6, gamma=1.1, fall_lift=0.15,
    # Round 5 (the user, 2026-12-15): falls like the new mud, with dark and light green
    # spots fading in and out.
    effects=_fx(("gloss", {"n": 8, "color": (230, 255, 170), "forms": ("pool",)}),
                ("scatter_bubbles", {"n": 1.75, "r": (1.2, 2.6), "life": (0.4, 0.7), "rim": (190, 240, 110)}),
                # Round 6: rounder spots that blend in smoothly.
                ("blooms", {"n": 2.5, "r": (4, 8), "life": (0.55, 0.9), "mode": "fade", "forms": ("fall",),
                            "soft": 3, "lobes": 0.0, "smooth": True, "stretch": 0.8, "alpha": 0.75,
                            "colors": [(16, 56, 8), (24, 80, 10), (170, 232, 80), (206, 250, 120)]})),
    props={"thickness": "thick, gloopy", "flow": "slow churn",
           "light": "faint toxic glow, wet highlights", "surface": "glossy blobs that catch the light",
           "fall": "the slime slides down whole, dark and light green spots fading in and out",
           "special": "bubbles hold their shape a long time before popping"}))

_add(Liquid(
    "blood", "Blood pool", "dungeon", True,
    [(24, 2, 4), (64, 6, 10), (110, 12, 16), (150, 26, 28), (200, 70, 66)],
    ("pack", 6), pool_ms=280, fall_ms=260, fall_tiles=1, fall_style="sheet",
    churn=1, mix=0.5, gamma=1.2,
    # Round 6 (the user, 2026-12-15): falls like the sewer water's sheet, deep red and
    # solid, with dark bits carried down it.
    effects=_fx(("pulse", {"amp": 0.18}), ("clots", {"n": 6, "color": (34, 2, 4), "forms": ("pool",)}),
                ("sludge", {"n": 7, "color": (30, 2, 4), "forms": ("fall",)})),
    props={"thickness": "thicker than water", "flow": "slow; the fall's runnels each slide at their own pace",
           "light": "dark, wet sheen; light catches the runnels", "surface": "deep red with dark clots",
           "fall": "a deep red sheet like the sewer fall, dark clots carried down it",
           "special": "a heartbeat: two quick pulses of brightness per loop"}))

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
    ("pack", 5), pool_ms=150, fall_ms=125, fall_tiles=2, fall_style="glow",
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
    ("pack_green", 3), pool_ms=250, fall_ms=240, fall_tiles=1, fall_style="sheet",
    churn=1, mix=0.5, gamma=1.3,
    effects=_fx(("sheen", {"alpha": 0.22, "hues": (0.24, 0.36), "sat": 0.95, "forms": ("pool",)}),
                # Scattered over the whole texture, not each 64 px tile, so the bubbles
                # don't line up in a grid where the tile repeats (the user, 2026-12-12).
                ("scatter_bubbles", {"n": 1.75, "r": (1.2, 3.0), "life": (0.35, 0.65),
                                     "rim": (150, 220, 120)}),
                # Round 5 (the user, 2026-12-15): the fall drops the sheen pattern for the
                # sheen's green as highlights coming and going at random.
                # Round 6: half as large, darker, fading in and out slowly.
                ("blooms", {"n": 2.0, "r": (1.25, 3), "life": (0.65, 0.95), "mode": "fade", "alpha": 0.6,
                            "soft": 1.5, "lobes": 0.5, "smooth": True, "forms": ("fall",),
                            "colors": [(64, 120, 30), (80, 140, 40), (50, 100, 26)]})),
    props={"thickness": "thick, oily", "flow": "slow",
           "light": "green oily sheen", "surface": "purple-black",
           "fall": "slow sheet; green glints of the sheen come and go",
           "special": "sickly green bubbles of mixed sizes rise at random places and times"}))

_add(Liquid(
    "mithril", "Liquid mithril", "dungeon", False,
    [(28, 34, 48), (70, 82, 104), (130, 146, 170), (196, 208, 226), (248, 252, 255)],
    ("pack", 1), pool_ms=280, fall_ms=170, fall_tiles=2, fall_style="sheet",
    churn=1, mix=0.5, gamma=1.2, emboss=0.15,
    # Round 5 (the user, 2026-12-15: "looks bad"): the flat stepped slab and its one sweep
    # are gone. Now molten silver: a bright rippling caustic web like polished water, with
    # soft white highlights that come and go and a few star glints.
    effects=_fx(("blooms", {"n": 1.25, "r": (3, 6), "life": (0.35, 0.65), "mode": "fade", "alpha": 0.6,
                            "colors": [(244, 250, 255), (210, 226, 246)], "forms": ("pool",)}),
                ("glints", {"n": 5, "color": (255, 255, 255), "cross": True, "forms": ("pool",)}),
                # Round 6: falls like the sewer water, in greys and whites.
                ("sludge", {"n": 6, "color": (196, 206, 220), "forms": ("fall",)})),
    props={"thickness": "heavy, moves as one", "flow": "slow rippling churn",
           "light": "bright silver ripples, soft highlights come and go",
           "surface": "polished blue-silver with a bright caustic web",
           "fall": "a silver sheet like the sewer fall, pale streaks carried down it", "special": "the metal liquid: ripples like water, shine like silver"}))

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
    if form == "fall":
        # Falling, the dyes run in streaks, not the marbling (the user, 2026-12-15).
        # Round 6 (the user, 2026-12-15): the second dye falls as smooth vertical waves.
        yy, xx = np.mgrid[0:P, 0:P].astype(np.float32)
        y = (yy - frame / frames * P * liq.fall_tiles) / P
        sway = 0.06 * np.sin(2 * np.pi * (2 * y + xx / P)) + 0.03 * np.sin(2 * np.pi * (3 * y + 0.4))
        wave = np.sin(2 * np.pi * (3 * (xx / P + sway)))
        level = np.cos(np.pi * p["share"])
        mask = np.clip((wave - level) / 0.5, 0, 1)
        mask = mask * mask * (3 - 2 * mask)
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
    elif liq.fall_style == "ooze":
        # A thick liquid's own fall, not its pool run down: broad soft columns that
        # slide slowly, with a gentle wet sheen down them.
        cols = _streaks(rng, 6, 1)
        body = _roll(_streaks(rng, 8, 2), run * k, 0)
        sheen = _roll(_streaks(rng, 16, 3), run * k, 0)
        # Lumpy mottling sliding with it keeps the columns from reading as wood grain.
        lumps = _roll(fbm(rng, base_period=4, octaves=3, size=P), run * k, 0)
        tone = 0.2 * cols + 0.3 * body + 0.45 * lumps + 0.2 * np.clip((sheen - 0.6) / 0.35, 0, 1)
    elif liq.fall_style == "flow":
        # The pool itself run straight down, like the lava's fall: spots ride it.
        tone = _roll(_pool_tone(liq, frame, frames), run * k, 0)
    elif liq.fall_style == "runnels":
        # Separate runnels side by side, each sliding down at its own pace (1 to 3 tiles
        # a loop), with a bright crest catching the light down each one's middle.
        cols = _streaks(rng, 5, 1)
        lane = np.minimum((cols * 3).astype(int), 2)
        body = np.zeros((P, P), np.float32)
        shine = np.zeros((P, P), np.float32)
        for pace in range(3):
            layer = _roll(_streaks(rng, 12, 3), run * (pace + 1), 0)
            glint = _roll(_streaks(rng, 24, 6), run * (pace + 1), 0)
            body = np.where(lane == pace, layer, body)
            shine = np.where(lane == pace, np.clip((glint - 0.62) / 0.25, 0, 1), shine)
        edge = np.abs(cols * 3 - np.round(cols * 3))     # 0 at a lane's join
        crest = np.clip(1 - np.abs(((cols * 3) % 1) - 0.5) / 0.18, 0, 1)
        tone = 0.6 * body + 0.2 * np.clip(edge * 4, 0, 1) + 0.9 * crest * shine
    else:  # slab
        slab = _streaks(rng, 4, 2)
        tone = 0.6 * _roll(slab, run * k, 0) + 0.45 * _roll(tall, run * k, 0)
    tone = (tone - tone.min()) / max(float(np.ptp(tone)), 1e-6)
    return tone ** liq.gamma


# ---------------------------------------------------------------------------
# Lava: the accepted heavy fire (S-419's ``lava`` painter) with dark crust patches
# that fade in and out, folded through it like the dye vats' second colour
# ---------------------------------------------------------------------------

#: The accepted heavy fire's colour and settings (S-419's ``liquid_lava`` recipe, now the base
#: of the painted liquid ``lava``).
_LAVA_COLOR = (226, 92, 24)
_LAVA_PARAMS = {"gamma": 0.7, "crust": 0.1, "dim": 0.6, "mix": 0.7, "churn": 2}


def _heavy_fire(frame: int, frames: int) -> np.ndarray:
    """Frame *frame* of the accepted lava's loop, its 64 px tile."""
    from . import paint, seed_for
    from . import natural  # noqa: F401  (the lava family)

    rgb = paint("lava", {**_LAVA_PARAMS, "frame": frame, "frames": frames}, _LAVA_COLOR,
                seed_for("liquid_lava"))
    return rgb[:P, :P].astype(np.float32)


#: How many crust spots float on each 64 px tile's worth of lava, and their largest radius
#: (px). The largest is about the size of the round-3 crust plates (the user, 2026-12-12:
#: "keep it maximum about the same size as what you have").
_CRUST_SPOTS = 2.5
_CRUST_R = (8.0, 14.0)
#: The crust's colours, from fresh dark red to cold black, and the hot rim round a spot.
_CRUST_FRESH = (96, 26, 10)
_CRUST_COLD = (16, 9, 7)
_CRUST_RIM = (255, 150, 40)


def _lava_fire(liq: Liquid, frame: int, frames: int, form: str) -> np.ndarray:
    """The accepted heavy fire's 64 px tile: as is on a pool; on a fall run down
    ``fall_tiles`` tiles a loop."""
    fire = _heavy_fire(frame, frames)
    if form == "fall":
        fire = _roll(fire, frame / frames * P * liq.fall_tiles, 0)
    return fire


def _lava_crust(rgb: np.ndarray, liq: Liquid, frame: int, frames: int, form: str) -> np.ndarray:
    """Crust over the whole tiled texture, a "reverse bloom" (the user, 2026-12-12): at random
    places and times a spot of the melt hardens and darkens, growing from a speck to its
    full size, then sinks back down and shrinks away as fresh melt takes its place. A hot rim
    rings each spot. Each spot keeps the loop's beat but its own place, size and start, so
    the pattern repeats without lining up. On a fall the spots are stretched down and ride
    the fall's run."""
    size = rgb.shape[0]
    rng = np.random.default_rng(_seed(liq.key) + 41)
    n = max(1, int(round(_CRUST_SPOTS * (size / P) ** 2)))
    pts = rng.random((n, 2)) * size
    rmax = rng.uniform(*_CRUST_R, n)
    life = rng.uniform(0.55, 0.85, n)
    born = rng.random(n)
    lobes = rng.uniform(0, 2 * np.pi, (n, 2))
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    grain = np.tile(fbm(rng, base_period=8, octaves=2, size=P), (-(-size // P),) * 2)[:size, :size]
    fresh = np.asarray(_CRUST_FRESH, np.float32)
    cold = np.asarray(_CRUST_COLD, np.float32)
    sy, run = (0.5, P * liq.fall_tiles) if form == "fall" else (1.0, 0)
    out = rgb.copy()
    melt = rgb * 0.3 + np.asarray(_CRUST_RIM, np.float32) * 0.7
    for i in range(n):
        age = (frame / frames - born[i]) % 1.0
        if age >= life[i]:
            continue
        s = age / life[i]
        g = np.sin(np.pi * s) ** 0.8            # grows, then sinks away
        r = rmax[i] * g
        if r < 0.8:
            continue
        cy = pts[i, 0] + age * run
        dy = ((yy - cy + size / 2) % size - size / 2) * sy
        dx = (xx - pts[i, 1] + size / 2) % size - size / 2
        d = np.sqrt(dy ** 2 + dx ** 2)
        th = np.arctan2(dy, dx)
        reach = r * (1 + 0.16 * np.sin(3 * th + lobes[i, 0]) + 0.1 * np.sin(5 * th + lobes[i, 1]))
        inside = d < reach
        # Darker the longer it has hardened; flat steps over a little grain.
        k = np.round(np.clip(g * 1.1 - 0.25 * grain, 0, 1) * 3) / 3
        crust = fresh + (cold - fresh) * k[..., None]
        # The hot rim: thin while it grows, wider as it sinks and the melt takes it back.
        width = 1.0 + (1.0 if s > 0.5 else 0.0)
        ring = inside & (d > reach - width)
        out = np.where(ring[..., None], melt, np.where(inside[..., None], crust, out))
    return out


def _lava_texture(liq: Liquid, form: str, frame: int, frames: int, size: int) -> np.ndarray:
    fire = _lava_fire(liq, frame, frames, form)
    reps = -(-size // P)
    rgb = np.tile(fire, (reps, reps, 1))[:size, :size]
    return _lava_crust(rgb, liq, frame, frames, form)


def fx_blooms(rgb, liq, p, frame, frames, rng, form):
    """Spots that come and go at random places and times over the whole texture, like the
    lava's crust (the user, 2026-12-15: "chunks coming in and out"). Each spot has its own
    place, size, colour (one of ``colors``) and start, and lives ``life`` of the loop. With
    ``mode`` "grow" it grows from a speck to full size and shrinks away; with "fade" it
    keeps its size and fades in and out in flat steps. On a fall the spots are stretched
    down and ride the fall's run, so they move with the liquid."""
    size = rgb.shape[0]
    n = max(1, int(round(p["n"] * (size / P) ** 2)))
    pts = rng.random((n, 2)) * size
    rmax = rng.uniform(*p["r"], n)
    life = rng.uniform(*p["life"], n)
    born = rng.random(n)
    lobes = rng.uniform(0, 2 * np.pi, (n, 2))
    colors = np.asarray(p["colors"], np.float32)
    pick = rng.integers(0, len(colors), n)
    grain = np.tile(fbm(rng, base_period=8, octaves=2, size=P), (-(-size // P),) * 2)[:size, :size]
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    sy, run = (p.get("stretch", 0.5), P * liq.fall_tiles) if form == "fall" else (1.0, 0)
    alpha = p.get("alpha", 1.0)
    feather = p.get("soft", 0.0)        # px of soft edge, so a spot blends into the liquid
    wobble = p.get("lobes", 1.0)        # 0 for round spots, 1 for the lava's lumpy ones
    out = rgb
    for i in range(n):
        age = (frame / frames - born[i]) % 1.0
        if age >= life[i]:
            continue
        g = np.sin(np.pi * age / life[i]) ** 0.8
        if p.get("mode", "grow") == "grow":
            r, a = rmax[i] * g, alpha
        else:
            r = rmax[i]
            a = alpha * (g if p.get("smooth") else np.round(g * 3) / 3)
        if r < 0.8 or a <= 0:
            continue
        cy = pts[i, 0] + age * run
        dy = ((yy - cy + size / 2) % size - size / 2) * sy
        dx = (xx - pts[i, 1] + size / 2) % size - size / 2
        d = np.sqrt(dy ** 2 + dx ** 2)
        th = np.arctan2(dy, dx)
        reach = r * (1 + wobble * (0.16 * np.sin(3 * th + lobes[i, 0]) + 0.1 * np.sin(5 * th + lobes[i, 1])))
        if feather:
            inside = np.clip((reach - d) / feather, 0, 1)
            inside = inside * inside * (3 - 2 * inside)
        else:
            inside = (d < reach).astype(np.float32)
        col = colors[pick[i]] * (0.85 + 0.3 * np.round(grain * 2)[..., None] / 2)
        out = out * (1 - (inside * a)[..., None]) + col * (inside * a)[..., None]
    return out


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
        if p.get("pop") and s > 0.85:   # popped: a wider broken ring, then gone
            arc = np.sin(4 * np.arctan2(dy, dx) + i) > -0.3
            ring = np.clip(1 - np.abs(d - r * 1.5) / 0.7, 0, 1) * arc
            rgb = _over(rgb, rim, ring * 0.7)
            continue
        rgb = _over(rgb, rim * 0.45, np.clip(r - d + 0.5, 0, 1) * 0.6)
        rgb = _over(rgb, rim, np.clip(1 - np.abs(d - r) / 0.8, 0, 1) * 0.9)
        hy, hx = int(pts[i, 0] - r * 0.4) % size, int(pts[i, 1] - r * 0.4) % size
        rgb[hy, hx] = np.minimum(rim * 1.4, 255)
    return rgb


#: Effects drawn over the whole tiled texture instead of each 64 px tile.
WHOLE = {"scatter_bubbles": fx_scatter_bubbles, "blooms": fx_blooms}
#: The forms an effect draws on unless its params name ``forms``.
_DEFAULT_FORMS = {"scatter_bubbles": ("pool",)}


def applies(name: str, params: dict, form: str) -> bool:
    """Whether effect *name* with *params* draws on *form* (``pool`` or ``fall``)."""
    return form in params.get("forms", _DEFAULT_FORMS.get(name, ("pool", "fall")))


def paint_liquid(key: str, form: str = "pool", frame: int = 0, size: int = SIZE) -> np.ndarray:
    """Frame *frame* of liquid *key*'s *form* loop (``pool`` or ``fall``), a (size, size)
    uint8 RGB image of its 64 px tile repeated."""
    liq = spec(key)
    frames = liq.frames
    frame %= frames
    if liq.painter == "lava":
        return np.clip(_lava_texture(liq, form, frame, frames, size), 0, 255).astype(np.uint8)
    tone = _pool_tone(liq, frame, frames) if form == "pool" else _fall_tone(liq, frame, frames)
    if form == "fall" and liq.fall_lift:
        tone = liq.fall_lift + (1 - liq.fall_lift) * tone
    if liq.steps:
        tone = np.round(tone * liq.steps) / liq.steps
    rgb = _ramp(tone, liq.ramp)
    late = []
    for i, (name, params) in enumerate(liq.effects):
        rng = np.random.default_rng(_seed(liq.key) * 31 + i)
        if not applies(name, params, form):
            continue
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
