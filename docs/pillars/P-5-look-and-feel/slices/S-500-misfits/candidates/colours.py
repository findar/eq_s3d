"""
Four sheets of five colours to pick from (S-500 task 4). No generator code uses this.

    python colours.py --base <built zones> --out <folder> [--pack <pack>] [--forge-floor <png>]

``<built zones>`` holds ``<theme>/*/v1/ev_<theme>.eqg`` with its spec beside it. Nothing is
built: the zones are loaded and their pictures swapped in memory. In every row, today's too,
each material the pack paints takes that pack's picture (``--pack``, the repository's
``packs/painted_all`` unless said). ``--forge-floor`` is a picture (png, or an array saved
as npy) that takes the place of ``lava_floor`` on the frames sheet.

It writes ``colours_temple.png``, ``colours_ruin.png``, ``colours_ice.png`` and
``colours_frames.png``: rows a to e and today's, each seen from the same places. It prints the
candidates' mean colours and their gaps in hue and lightness from the walls and roof.

Every candidate's joints are a darker shade of its own stone, as task 7 will paint them.
"""

from __future__ import annotations

import argparse
import glob
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPOSITORY = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPOSITORY))

from analyzer import still                                                    # noqa: E402
from generators.textures import packed                                        # noqa: E402
from generators.textures.conformance import grade                             # noqa: E402
from generators.textures.painters import natural                              # noqa: E402,F401
from generators.textures.painters import (bond_layout, cells, fbm, paint,     # noqa: E402
                                          seed_for)
from generators.textures.recipes import load_recipes, resolve                 # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])
SIZE = 256
#: One picture of a still on a sheet, and how wide the eye sees, in degrees.
TILE = (640, 400)
SEES = 80.0


# Colour
# ---------------------------------------------------------------------------

def lab(rgb) -> np.ndarray:
    """An sRGB colour (0 to 255) as CIELAB, D65."""
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    matrix = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                       [0.0193339, 0.1191920, 0.9503041]])
    x = c @ matrix.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > 216 / 24389, np.cbrt(x), (24389 / 27 * x + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], -1)


def lightness_chroma_hue(rgb) -> Tuple[float, float, float]:
    """A colour's lightness, strength and hue (degrees), from its Lab."""
    light, a, b = lab(rgb)
    return float(light), float(np.hypot(a, b)), float(np.degrees(np.arctan2(b, a)) % 360)


def from_lab(light: float, strength: float, hue: float) -> Tuple[float, float, float]:
    """The sRGB colour (0 to 255) with this lightness, strength and hue."""
    a, b = strength * np.cos(np.radians(hue)), strength * np.sin(np.radians(hue))
    fy = (light + 16) / 116
    f = np.array([fy + a / 500, fy, fy - b / 200])
    x = np.where(f ** 3 > 216 / 24389, f ** 3, (116 * f - 16) * 27 / 24389)
    x = x * np.array([0.95047, 1.0, 1.08883])
    matrix = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560],
                       [0.0556434, -0.2040259, 1.0572252]])
    c = np.clip(matrix @ x, 0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return tuple(float(v) for v in c * 255)


def load_picture(path: Path) -> np.ndarray:
    """The picture in a png or npy file, (H, W, 3) from 0 to 255."""
    if path.suffix == ".npy":
        return np.load(path)
    return np.asarray(Image.open(path).convert("RGB"), float)


def calmed(picture: np.ndarray, contrast: float) -> np.ndarray:
    """``picture`` drawn toward its mean colour, keeping ``contrast`` of its differences."""
    middle = mean_of(picture)
    return middle + (picture - middle) * contrast


def mean_of(picture: np.ndarray) -> np.ndarray:
    """A picture's mean colour, 0 to 255."""
    return picture.reshape(-1, 3).mean(axis=0)


def with_mean(picture: np.ndarray, colour) -> np.ndarray:
    """``picture`` with each channel scaled so its mean is ``colour``."""
    out = picture.astype(float)
    for _ in range(4):
        out = np.clip(out * (np.asarray(colour, float) / np.maximum(mean_of(out), 1e-3)), 0, 255)
    return out


def recoloured(picture: np.ndarray, colour) -> np.ndarray:
    """``picture``'s lightness alone, in ``colour``: every pixel one hue, the mean ``colour``."""
    light = picture.astype(float) @ LUMA
    return np.clip(np.asarray(colour, float) * (light / light.mean())[..., None], 0, 255)


def shade_joints(picture: np.ndarray) -> np.ndarray:
    """Pixels much darker than the stone take the stone's own colour at their lightness, so a
    joint is a darker shade of the stone."""
    picture = picture.astype(float)
    light = picture @ LUMA
    face = picture[light > np.percentile(light, 35)].mean(axis=0)
    face_light = face @ LUMA
    share = np.clip((0.75 * face_light - light) / (0.30 * face_light), 0, 1)[..., None]
    shade = face * (light / face_light)[..., None]
    return np.clip(picture * (1 - share) + shade * share, 0, 255)


# Pictures
# ---------------------------------------------------------------------------

def recipe(name: str, family: str, params: dict, colour) -> np.ndarray:
    """``family`` painted for material ``name`` as a build draws it, graded."""
    picture = paint(family, {**params, "color": [int(round(v)) for v in colour]},
                    tuple(int(round(v)) for v in colour), seed_for(name))
    return grade(picture, "dungeon", family).astype(float)


def family_params(family: str, **changes) -> dict:
    """A family's parameters from ``styles/texture_recipes.json``, with ``changes``."""
    return {**load_recipes().families[family], **changes}


def noise(name: str, period: int, octaves: int = 4) -> np.ndarray:
    """Tileable noise from 0 to 1, the same for the same ``name``."""
    return fbm(np.random.default_rng(seed_for(name)), base_period=period, octaves=octaves)


def paved(picture: np.ndarray, width: int, height: int, depth: float = 0.5) -> np.ndarray:
    """``picture`` cut into slabs in a running bond, each joint a darker shade of what it cuts."""
    _, dx, dy, edge, _, _ = bond_layout("running", width, height)
    out = picture.astype(float).copy()
    out[edge < 1.8] *= depth
    out[(edge >= 1.8) & (edge < 3.5) & ((dx < 3.5) | (dy < 3.5))] *= 1.15
    return np.clip(out, 0, 255)


@dataclass(frozen=True)
class Candidate:
    """A row of a sheet: its letter, a short name and, for each material it repaints, a picture."""

    letter: str
    name: str
    pictures: Callable[[str], Dict[str, np.ndarray]]


class Pack:
    """The pictures of a painted pack, by the material a build would draw with each."""

    def __init__(self, folder: Path):
        self.sheets = [packed.read(folder)]

    def picture(self, material: str) -> Optional[np.ndarray]:
        """The pack's picture for ``material``, (256, 256, 3) from 0 to 255, or None."""
        found = packed.find(self.sheets, material)
        if found is None:
            return None
        return np.asarray(found.picture.pixels, float)[..., :3]


# The temple's floor: the candidates drawn on 2026-12-25
# ---------------------------------------------------------------------------

def temple_candidates(pack: Pack):
    """Five floors for the temple."""
    polished = resolve("temple_floor")

    def stone(look_params, colour):
        return recipe("temple_floor", polished.family, {**polished.params, **look_params}, colour)

    def floor(picture, colour):
        return lambda _theme: {"temple_floor": shade_joints(with_mean(picture, colour))}

    return (
        Candidate("a", "ochre sandstone slabs", floor(stone(
            dict(look="bedded", accent=[146, 108, 74], layout="running", block=[72, 48]),
            (112, 94, 68)), (112, 94, 68))),
        Candidate("b", "today's marble, dimmed",
                  floor(pack.picture("temple_floor"), (116, 110, 100))),
        Candidate("c", "dark red basketweave", floor(stone(
            dict(look="veined", veins=0.25, accent=[130, 100, 84], layout="basketweave",
                 block=[48, 24]), (90, 60, 48)), (90, 60, 48))),
        Candidate("d", "grey-green squares", floor(stone(
            dict(look="netted", accent=[112, 120, 96], layout="stack", block=[32, 32]),
            (76, 84, 68)), (76, 84, 68))),
        Candidate("e", "worn flagstones",
                  floor(shade_joints(pack.picture("fortress_floor")), (102, 90, 72))),
    )


# The sunken ruin's floor
# ---------------------------------------------------------------------------

def wet_slate() -> np.ndarray:
    """Big dark slabs with darker damp patches."""
    colour = from_lab(21, 6, 172)
    picture = recipe("ruin_slate", "flagstone", family_params(
        "flagstone", slab=[128, 64], grain=0.2, jitter=0.1, relief=0.1, joint=4), colour)
    damp = np.clip((noise("damp", 3) - 0.5) * 4, 0, 1)[..., None]
    return with_mean(picture * (1 - 0.35 * damp), colour)


def green_flags() -> np.ndarray:
    """Irregular flags the colour of the walls, a step lighter."""
    colour = from_lab(41, 10, 168)
    return with_mean(recipe("ruin_flags", "flagstone", family_params(
        "flagstone", layout="natural", cells=12, joint=6, grain=0.45, jitter=0.25), colour), colour)


def silted_stone() -> np.ndarray:
    """Small round black cobbles half drowned in smooth silt."""
    colour = from_lab(14, 5, 168)
    stones = recipe("ruin_setts", "cobble", family_params(
        "cobble", layout="natural", cells=110, joint=4, bulge=1.0, jitter=0.2), colour)
    silt = np.clip((noise("silt", 3, 5) - 0.48) * 4, 0, 1)[..., None]
    mud = np.asarray(from_lab(17, 5, 168)) * (0.85 + 0.3 * noise("mud", 16, 3))[..., None]
    return with_mean(stones * (1 - silt) + mud * silt, colour)


def pale_limestone() -> np.ndarray:
    """Large square slabs of pitted, pale stone."""
    colour = from_lab(49, 6, 164)
    picture = recipe("ruin_limestone", "flagstone", family_params(
        "flagstone", layout="stack", slab=[128, 128], grain=0.7, relief=0.3, joint=4), colour)
    pits = np.clip((noise("pits", 48, 2) - 0.72) * 6, 0, 1)[..., None]
    return with_mean(picture * (1 - 0.18 * pits), colour)


def ruin_candidates(pack: Pack):
    """Five floors for the sunken ruin, all matt."""
    rock = pack.picture("water_rock_wall")
    floors = (
        ("a", "dark wet slate", wet_slate()),
        ("b", "grey-green flags", green_flags()),
        ("c", "black silted cobbles", silted_stone()),
        ("d", "pale worn limestone", pale_limestone()),
        ("e", "the wall's rock, laid", with_mean(paved(rock, 64, 48), mean_of(rock))),
    )
    return tuple(Candidate(letter, name, lambda _t, p=picture: {"water_floor": shade_joints(p)})
                 for letter, name, picture in floors)


# The ice keep's rock floor
# ---------------------------------------------------------------------------

def packed_snow(rock: np.ndarray) -> np.ndarray:
    """Trodden snow with the rock showing through in patches."""
    colour = from_lab(69, 6, 262)
    snow = 205 + 40 * (noise("drift", 4, 5) - 0.5) + 14 * (noise("tread", 24, 3) - 0.5)
    bare = np.clip((0.40 - noise("bare", 5, 5)) * 3.5, 0, 1)[..., None] * 0.7
    snow = np.repeat(snow[..., None], 3, axis=2) * np.array([0.96, 0.99, 1.04])
    return with_mean(snow * (1 - bare) + rock * bare, colour)


def cracked_ice() -> np.ndarray:
    """Smooth cloudy grey ice broken by thin dark cracks."""
    colour = from_lab(59, 9, 262)
    picture = recipe("ice_cracked", "ice", family_params("ice", fractures=0.0, sheen=0.0), colour)
    edges = _crack_distance(10)
    cloud = 0.82 + 0.36 * noise("cloud", 3, 5)
    picture = picture * cloud[..., None]
    broken = np.clip((noise("broken", 5, 3) - 0.35) * 4, 0, 1)    # cracks die out here and there
    dark = (np.clip(1.6 - edges, 0, 1) * broken)[..., None]
    lit = (np.clip(1 - np.abs(edges - 2.2), 0, 1) * broken)[..., None]
    return with_mean(picture * (1 - 0.34 * dark) * (1 + 0.16 * lit), colour)


def _crack_distance(count: int) -> np.ndarray:
    """Each pixel's distance to a network of cracks between ``count`` cells, bent by noise so
    no crack is ruler straight."""
    near, next_near, _ = cells(count, np.random.default_rng(seed_for("cracks")), relax=1)
    return np.abs((next_near - near) / 2 + 9 * (noise("bend", 8, 5) - 0.5))


def frozen_gravel() -> np.ndarray:
    """Small pale stones, each frosted."""
    colour = from_lab(55, 7, 265)
    picture = recipe("ice_gravel", "cobble", family_params(
        "cobble", layout="natural", cells=420, joint=2, jitter=0.25, bulge=0.9), colour)
    picture = calmed(shade_joints(picture), 0.45)
    frost = np.clip((noise("gravel_frost", 6, 5) - 0.5) * 2.5, 0, 1)[..., None] * 0.5
    return with_mean(picture * (1 - frost) + np.array([190.0, 200.0, 214.0]) * frost, colour)


def dim_ice(wall: np.ndarray) -> np.ndarray:
    """The wall's own ice, dimmer."""
    return with_mean(calmed(wall.astype(float), 0.6), from_lab(61, 11, 265))


def frosted_rock(rock: np.ndarray) -> np.ndarray:
    """Today's rock, lifted, with frost lying on its high points."""
    colour = from_lab(52.5, 10, 262)
    light = rock @ LUMA
    high = np.clip((light - np.percentile(light, 55)) / 18, 0, 1)
    patch = np.clip((noise("frost", 4, 5) - 0.42) * 3, 0, 1)
    frost = (high * patch)[..., None] * 0.6
    return with_mean(rock * (1 - frost) + np.array([195.0, 208.0, 226.0]) * frost, colour)


def ice_candidates(pack: Pack):
    """Five rock floors for the ice keep."""
    rock, wall = pack.picture("ice_rock_floor"), pack.picture("ice_wall")
    floors = (
        ("a", "packed snow over rock", packed_snow(rock)),
        ("b", "grey cracked ice", cracked_ice()),
        ("c", "pale frozen gravel", frozen_gravel()),
        ("d", "the wall's ice, dimmer", dim_ice(wall)),
        ("e", "today's rock, frosted", frosted_rock(rock)),
    )
    return tuple(Candidate(letter, name, lambda _t, p=picture: {"ice_rock_floor": p})
                 for letter, name, picture in floors)


# The frame of a door in rock
# ---------------------------------------------------------------------------

#: The material each theme's frames are drawn with, and the material of the wall they stand in.
FRAMES = {"lava_forge": ("doorway_floor_stone_trimsheet_wall", "lava_wall"),
          "sunken_ruin": ("doorway_floor_stone_sand_trimsheet_wall", "water_rock_wall")}
#: The metal of a frame in the wall's own hue: rusted iron on the forge, green bronze in the ruin.
METAL = {"lava_forge": ("rust", from_lab(27, 15, 50)),
         "sunken_ruin": ("verdigris", from_lab(32, 14, 170))}


def frame_candidates(pack: Pack):
    """Five frames, each one picture for both themes unless it takes the wall's colour."""
    blocks = pack.picture("doorway_floor_stone_trimsheet_wall")
    sand = pack.picture("doorway_floor_stone_sand_trimsheet_wall")
    timber = pack.picture("doorway_wall_wood_trimsheet_wall")

    def both(picture):
        return lambda theme: {FRAMES[theme][0]: picture}

    def wall_blocks(theme):
        wall = pack.picture(FRAMES[theme][1])
        return {FRAMES[theme][0]: shade_joints(recoloured(blocks, mean_of(wall)))}

    def metal(theme):
        kind, colour = METAL[theme]
        plate = recipe(f"frame_{kind}", "metal", family_params(
            "metal", form="plate", patina_kind=kind, patina=0.35, panel=64, rivet_pitch=32),
            colour)
        stain = 0.65 + 0.7 * noise(f"stain_{kind}", 6, 5)
        return {FRAMES[theme][0]: shade_joints(recoloured(plate * stain[..., None], colour))}

    return (
        Candidate("a", "timber", both(shade_joints(timber))),
        Candidate("b", "sandstone", both(shade_joints(with_mean(sand, (116, 98, 72))))),
        Candidate("c", "the wall's colour, dressed", wall_blocks),
        Candidate("d", "neutral dark grey", both(shade_joints(recoloured(blocks, (62, 62, 62))))),
        Candidate("e", "riveted iron or bronze", metal),
    )


# The sheets
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class View:
    """A column of a sheet: its heading, the theme, the player's eye and what they look at."""

    heading: str
    theme: str
    eye: Tuple[float, float, float]
    toward: Tuple[float, float, float]


TEMPLE = (
    View("a room's door", "temple", (-17.0, 109.0, -90.0), (-16.0, 75.0, -92.0)),
    View("a hall", "temple", (-162.0, 305.0, -85.0), (-115.0, 233.0, -87.0)),
    View("a passage", "temple", (33.0, 243.0, 5.5), (33.0, 387.0, 4.0)),
)
RUIN = (
    View("a room", "sunken_ruin", (103.0, 162.0, 15.0), (107.0, 124.0, 13.5)),
    View("a big room", "sunken_ruin", (260.0, 490.0, 4.5), (314.0, 512.0, 3.0)),
    View("a passage", "sunken_ruin", (200.0, 146.0, 3.0), (145.0, 143.0, 1.5)),
)
ICE = (
    View("a room", "ice_keep", (368.5, 35.9, -92.5), (400.3, 4.1, -94.5)),
    View("the same room", "ice_keep", (368.5, -27.8, -93.5), (400.3, 4.1, -95.5)),
    View("the passage in", "ice_keep", (300.0, 4.0, -100.5), (400.0, 4.0, -102.0)),
)
FRAME_VIEWS = (
    View("lava forge: from the room", "lava_forge", (482.0, 20.0, 5.5), (459.0, 33.0, 5.5)),
    View("lava forge: close", "lava_forge", (435.0, 33.0, 5.5), (460.0, 33.0, 5.5)),
    View("sunken ruin: close", "sunken_ruin", (334.0, 501.0, 4.5), (358.0, 501.0, 4.5)),
)


def zone_of(base: str, theme: str) -> still.Zone:
    """The built zone of ``theme`` under ``base``."""
    return still.load(glob.glob(f"{base}/{theme}/*/v1/ev_{theme}.eqg")[0])


def dressed_in(zone: still.Zone, pictures: Dict[str, np.ndarray]) -> still.Zone:
    """``zone`` with the pictures (0 to 255) swapped in for the materials it has."""
    out = list(zone.pictures)
    for material, picture in pictures.items():
        if material in zone.names:
            out[zone.names.index(material)] = (picture / 255).astype(np.float32)
    return replace(zone, pictures=tuple(out))


def with_the_pack(zone: still.Zone, pack: Pack) -> still.Zone:
    """``zone`` with every material the pack paints drawn with the pack's picture."""
    pictures = {name: pack.picture(name) for name in zone.names}
    return dressed_in(zone, {name: p for name, p in pictures.items() if p is not None})


def draw_rows(views, zones: Dict[str, still.Zone], candidates):
    """Each candidate's row, then today's: (letter, name, one still a view)."""
    rows = []
    for candidate in tuple(candidates) + (Candidate("today", "", lambda _theme: {}),):
        images = []
        for view in views:
            zone = dressed_in(zones[view.theme], candidate.pictures(view.theme))
            images.append(still.draw(zone, view.eye, view.toward, TILE, SEES).image)
        rows.append((candidate.letter, candidate.name, images))
    return rows


def write_sheet(rows, views, path: Path) -> None:
    """Rows of stills under column headings, each row marked with a large letter and its name."""
    margin, gap, head, between = 230, 6, 52, 22
    width, height = TILE
    out = Image.new("RGB", (margin + len(views) * (width + gap),
                            head + len(rows) * (height + between)), (255, 255, 255))
    pen = ImageDraw.Draw(out)
    large, big, small = (ImageFont.truetype("arialbd.ttf", size) for size in (130, 64, 24))
    for column, view in enumerate(views):
        pen.text((margin + column * (width + gap) + width / 2, head / 2), view.heading,
                 fill=(0, 0, 0), anchor="mm", font=small)
    for number, (letter, name, images) in enumerate(rows):
        top = head + number * (height + between)
        middle = top + height / 2
        pen.text((margin / 2, middle - 30), letter, fill=(0, 0, 0), anchor="mm",
                 font=large if len(letter) == 1 else big)
        for line, words in enumerate(_wrapped(name, 17)):
            pen.text((margin / 2, middle + 70 + 28 * line), words, fill=(0, 0, 0), anchor="mm",
                     font=small)
        for column, image in enumerate(images):
            out.paste(Image.fromarray(image), (margin + column * (width + gap), top))
    out.save(path)


def _wrapped(text: str, width: int):
    """``text`` in lines of at most ``width`` letters, broken between words."""
    lines = []
    for word in text.split():
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


# The numbers
# ---------------------------------------------------------------------------

def hue_gap(one, other) -> str:
    """The degrees between two colours' hues; a dash where either is too grey to have one."""
    (_, strength, hue), (_, other_strength, other_hue) = (lightness_chroma_hue(one),
                                                          lightness_chroma_hue(other))
    if min(strength, other_strength) < 5:
        return "grey"
    return f"{abs((hue - other_hue + 180) % 360 - 180):.0f}"


def told(colour) -> str:
    """A colour as its sRGB mean with lightness, strength and hue."""
    light, strength, hue = lightness_chroma_hue(colour)
    rgb = ",".join(str(int(round(float(v)))) for v in colour)
    return f"({rgb}) L{light:.0f} C{strength:.0f} h{hue:.0f}"


def drawn(zone: still.Zone, material: str) -> np.ndarray:
    """The picture ``zone`` draws ``material`` with, 0 to 255."""
    return zone.pictures[zone.names.index(material)] * 255


def floor_table(theme: str, material: str, wall: str, roof: str, candidates,
                zone: still.Zone) -> None:
    """Print each floor's colour and its gaps from the wall and the roof."""
    walls, roofs = mean_of(drawn(zone, wall)), mean_of(drawn(zone, roof))
    print(f"\n{theme}: wall {told(walls)}; roof {told(roofs)}")
    print("| row | floor | hue from wall | lightness from wall | hue from roof | "
          "lightness from roof |\n|---|---|---|---|---|---|")
    rows = [(c.letter, c.pictures(theme)[material]) for c in candidates] + [("today", drawn(zone, material))]
    for letter, picture in rows:
        floor = mean_of(picture)
        light = lab(floor)[0]
        print(f"| {letter} | {told(floor)} | {hue_gap(floor, walls)} | "
              f"{light - lab(walls)[0]:+.0f} | {hue_gap(floor, roofs)} | "
              f"{light - lab(roofs)[0]:+.0f} |")


def frame_table(candidates, pack: Pack, zones: Dict[str, still.Zone]) -> None:
    """Print each frame's colour and its gaps from the wall it stands in."""
    print("\n| row | theme | frame | wall | hue apart | lightness from wall |"
          "\n|---|---|---|---|---|---|")
    for theme, (material, wall) in FRAMES.items():
        walls = mean_of(pack.picture(wall))
        today = mean_of(drawn(zones[theme], material))
        rows = [(c.letter, mean_of(c.pictures(theme)[material])) for c in candidates]
        for letter, frame in rows + [("today", today)]:
            print(f"| {letter} | {theme} | {told(frame)} | {told(walls)} | "
                  f"{hue_gap(frame, walls)} | {lab(frame)[0] - lab(walls)[0]:+.0f} |")


# Running it
# ---------------------------------------------------------------------------

#: theme -> (sheet, floor material, wall material, roof material, views, the five)
FLOORS = {
    "temple": ("colours_temple.png", "temple_floor", "temple_wall", "temple_ceiling", TEMPLE,
               temple_candidates),
    "sunken_ruin": ("colours_ruin.png", "water_floor", "water_rock_wall", "water_rock_ceiling",
                    RUIN, ruin_candidates),
    "ice_keep": ("colours_ice.png", "ice_rock_floor", "ice_wall", "ice_ceiling", ICE,
                 ice_candidates),
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", required=True, help="the folder of built zones")
    parser.add_argument("--out", required=True, help="the folder the sheets are written to")
    parser.add_argument("--pack", default=str(REPOSITORY / "packs" / "painted_all"),
                        help="the painted pack every row is drawn with")
    parser.add_argument("--forge-floor", help="a png or npy picture for lava_floor on the frames sheet")
    args = parser.parse_args()
    pack, out = Pack(Path(args.pack)), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for theme, (name, material, wall, roof, views, five) in FLOORS.items():
        zones = {theme: with_the_pack(zone_of(args.base, theme), pack)}
        candidates = five(pack)
        write_sheet(draw_rows(views, zones, candidates), views, out / name)
        floor_table(theme, material, wall, roof, candidates, zones[theme])

    zones = {theme: with_the_pack(zone_of(args.base, theme), pack) for theme in FRAMES}
    if args.forge_floor:
        floor = load_picture(Path(args.forge_floor))
        zones["lava_forge"] = dressed_in(zones["lava_forge"], {"lava_floor": floor})
    candidates = frame_candidates(pack)
    write_sheet(draw_rows(FRAME_VIEWS, zones, candidates), FRAME_VIEWS, out / "colours_frames.png")
    frame_table(candidates, pack, zones)


if __name__ == "__main__":
    main()
