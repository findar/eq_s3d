"""
scripts/texture_gallery.py
--------------------------
Every texture the generator paints, as image files anyone can open (the user, 2026-12-15:
"i want others to be able to visibly see what textures would look like in game so when they
make rules they have a clear reference").

    python scripts/texture_gallery.py            # write assets/textures/generated/
    python scripts/texture_gallery.py --check    # exit 1 when the committed images are stale

Each picture is drawn by the same call a build makes (``textures.factory.texture_with_mode``,
``procedural.painted_frames``, ``sites.site_rgb``, ``ladder.wood_rgb``,
``vegetation.textures``), at the game's size (256 x 256), so it is the texture a zone packs.
The lists come from the tables, never a hand list: the material test zone's catalogue
(``generators/material_zone.py``: every texture set, its District variants and every doorway
frame), ``recipes.PAINTED`` (lava and every painted liquid, pool and fall),
``styles/biomes.json`` (wilderness ground), ``sites.MATERIALS`` (structures),
``ladder.LADDER_WOOD`` (door and ladder wood) and ``styles/vegetation.json`` (trees). A
texture added to any of them shows up here at the next run.

It writes, under ``assets/textures/generated/``:

Every file is a lossless WebP (any browser, GitHub, Windows Photos and macOS Preview open
one): the pixels the game gets, at about half a PNG's size, and a GIF can't hold a liquid's
see-through alpha.

- ``rooms/<material>.webp``: a room surface in Texture_Mode ``library`` (the page's Textures
  field): the stock Kenney picture its set picks, tinted its colour, which a city and a
  wilderness draw by default; ``rooms-painted/<material>.webp``: the same surface in
  Texture_Mode ``procedural``, painted by its recipe, which a default dungeon draws wherever
  the accepted art pack has no picture (the pack's own are on the Art packs page);
- ``doorways/`` (each frame's stock picture, asked for the same way), ``wilderness/``, ``structures/``, ``wood/``, ``trees/``: one picture each;
- ``liquids/<material>.webp``: each painted liquid's whole frame-flip loop, animated, at its
  own pace, with its see-through alpha;
- ``manifest.json`` (what the gallery page on the GitHub Pages site reads) and ``README.md``
  (the same as tables, which GitHub shows with the pictures).

A file whose pixels haven't changed is left alone, so a run on another machine doesn't churn
the repository. ``--check`` draws everything again and compares pixels: a change of a level
or two in a few pixels (another CPU's float rounding) passes, a changed texture doesn't.
Structure, wood and tree textures are repainted with each zone's seed, so their grain differs
zone to zone; the gallery shows seed 1.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

OUT = ROOT / "assets" / "textures" / "generated"
SIZE = 256
#: The seed structure, wood and tree textures are shown at (a zone repaints them with its own).
SAMPLE_SEED = 1
#: ``--check`` tolerance: the mean absolute difference per channel, and the share of pixels
#: allowed to differ by more than ``FAR`` levels (float rounding across machines).
MEAN_TOL = 0.5
FAR = 8
FAR_SHARE = 0.005
REFRESH = "python scripts/texture_gallery.py"

#: The groups, in the order the page and README show them: (folder, title, what it is).
GROUPS: Tuple[Tuple[str, str, str], ...] = (
    ("rooms", "Room surfaces, stock pictures",
     "Every texture set's floor, wall and ceiling in the Textures mode 'library': the Kenney "
     "picture the set picks (generators/textures/library.py THEMES), tinted the set's colour "
     "(generators/semantics.py palettes). A set that names no picture for a surface uses the "
     "shared dungeon_<surface>. A city and a wilderness draw these by default, a dungeon only "
     "when asked for Library."),
    ("rooms-painted", "Room surfaces, our own generated pictures",
     "The same surfaces in the Textures mode 'procedural': painted by their recipe "
     "(styles/texture_recipes.json). A default dungeon draws these wherever the accepted art "
     "pack has no picture; the pack's own pictures are on the Art packs page."),
    ("doorways", "Doorway frames",
     "The pictures a doorway's frame stands in (rules/doors/themes.toml [doorways]): a stock "
     "picture, of which a default dungeon draws the accepted art pack's where it has one, or "
     "for a cut frame blocks in the colour of the wall it stands in."),
    ("liquids", "Liquids",
     "Lava and every painted liquid, pool and fall, as their animated loop "
     "(generators/textures/painters/liquids.py; which zone uses which: "
     "generators/liquid_looks.py). The checkerboard shows where a liquid is see-through."),
    ("wilderness", "Wilderness ground",
     "Each biome's ground and region materials (styles/biomes.json)."),
    ("structures", "Structures",
     "The materials outdoor Sites are built of (generators/textures/sites.py)."),
    ("wood", "Door and ladder wood",
     "Each dungeon theme's wood for doors and ladders (generators/ladder.py LADDER_WOOD)."),
    ("trees", "Trees",
     "Each vegetation kit's bark and leaf card (styles/vegetation.json), painted in the "
     "EverQuest manner by generators/textures/painters/foliage.py."),
)


@dataclass
class Item:
    """One texture: where it goes, what it is, and its pictures (one, or a loop)."""
    folder: str
    name: str
    uses: str
    detail: str
    frames: List[np.ndarray] = field(repr=False)
    ms: int = 0                       # each frame's time, for a loop

    @property
    def animated(self) -> bool:
        return len(self.frames) > 1

    @property
    def file(self) -> str:
        return f"{self.folder}/{self.name}.webp"

    @property
    def alpha(self) -> bool:
        return self.frames[0].shape[2] == 4


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------

def _rgba_from_dds(dds: bytes) -> np.ndarray:
    """The (H, W, 3|4) RGB(A) of an uncompressed A8R8G8B8 DDS (``textures.dds``); the alpha
    is dropped when every pixel is opaque."""
    import struct
    h, w = struct.unpack_from("<II", dds, 12)
    bgra = np.frombuffer(dds, dtype=np.uint8, offset=128, count=h * w * 4).reshape(h, w, 4)
    rgba = np.ascontiguousarray(bgra[..., [2, 1, 0, 3]])
    return rgba if (rgba[..., 3] < 255).any() else np.ascontiguousarray(rgba[..., :3])


def _texture(name: str, mat, mode: str) -> Tuple[np.ndarray, str]:
    """Material *name* drawn as a build draws it in Texture_Mode *mode* ("" the default
    rules), and how it was drawn, in a few words."""
    from generators.builder import paint_name, surface_of
    from generators.textures.factory import texture_mode, texture_with_mode
    from generators.textures.library import pick
    from generators.textures.recipes import resolve

    surface_class = surface_of(name)[2] or ""
    with texture_mode(mode):
        dds, drawn = texture_with_mode(mat.description, mat.color, size=SIZE,
                                       name=paint_name(name, mat.texture), seed=SAMPLE_SEED,
                                       surface_class=surface_class)
    rgb = "rgb(%d, %d, %d)" % tuple(mat.color)
    if drawn == "library":
        how = f"Kenney picture {pick(name, surface_class)}, tinted {rgb}"
    elif drawn == "procedural":
        recipe = resolve(name)
        how = (f"recipe {recipe.family} (by {recipe.source}), in {rgb}" if recipe
               else f"layered noise in {rgb}")
    else:
        how = f"{drawn} in {rgb}"
    return _rgba_from_dds(dds), how


def _set_group(tex_set: str) -> str:
    """What a texture set is to a rule writer: a dungeon theme, a District purpose, an
    elemental tint, or one of the bare sets."""
    from ai.schema import VALID_DUNGEON_THEMES
    from generators import semantics
    if tex_set in VALID_DUNGEON_THEMES:
        return "dungeon theme"
    if tex_set in semantics._DISTRICT_PALETTES:
        return "District purpose"
    if tex_set in semantics._TINT_PALETTES:
        return "elemental tint"
    return "set"


def _room_items() -> List[Item]:
    from generators import material_zone as mz
    from generators.textures.factory import cut_frame_wall
    from generators.textures.library import pick

    entries = mz.catalogue()
    spec = mz.build_spec(entries)
    shown: Dict[str, List[str]] = {}
    for e in entries:
        for m in e.materials:
            if e.kind == "doorway" and not m.startswith("doorway_"):
                continue                   # the shared room a frame stands in
            label = f"{e.key} ({_set_group(e.key) if e.kind == 'surface' else 'doorway'})"
            if e.note and e.note.startswith(("abandoned", "ruined")):
                label = f"{e.key} ({e.note})"
            shown.setdefault(m, []).append(label)

    out: List[Item] = []
    for name in sorted(shown):
        mat = spec.materials[name]
        uses = ", ".join(shown[name])
        if cut_frame_wall(name) is not None:
            img, _ = _texture(name, mat, "procedural")
            out.append(Item("doorways", name, uses, f"blocks in the colour of {cut_frame_wall(name)}",
                            [img]))
            continue
        if name.startswith("doorway_"):
            img, _ = _texture(name, mat, "library")
            out.append(Item("doorways", name, uses, f"Kenney picture {pick(name)}, its own colour",
                            [img]))
            continue
        if name.startswith(mz.SHARED_SET + "_"):
            uses = f"{mz.SHARED_SET}; any set with no {name.rsplit('_', 1)[1]} of its own"
        for folder, mode in (("rooms", "library"), ("rooms-painted", "procedural")):
            img, how = _texture(name, mat, mode)
            out.append(Item(folder, name, uses, how, [img]))
    return out


def _liquid_uses(name: str) -> str:
    from generators.liquid_looks import SLIME_BY_THEME, WATER_BY_THEME
    key = name[len("liquid_"):]
    fall = key.endswith("_fall")
    key = key[: -len("_fall")] if fall else key
    if name == "liquid_lava":
        return "every lava pool, fissure and flow (rule key: lava)"
    if name == "wild_lava":
        return "a wilderness's lava ground (styles/biomes.json)"
    uses = [f"{t} water" for t, k in WATER_BY_THEME.items() if k == key]
    uses += [f"{t} slime" for t, k in SLIME_BY_THEME.items() if k == key]
    uses += {"sewer_water": ["every city's water"],
             "lake_water": ["wilderness and outdoor dungeon water"],
             "dark_water": ["water in any other dungeon"],
             "slime": ["slime in any other dungeon"]}.get(key, [])
    text = ", ".join(uses) if uses else "painted, no zone picks it yet (generators/liquid_looks.py)"
    return f"falls (water columns) of: {text}" if fall else text


def _liquid_items() -> List[Item]:
    from generators import semantics
    from generators.textures.procedural import painted_alpha, painted_frames
    from generators.textures.recipes import PAINTED, frame_ms

    colours = {"liquid_lava": semantics.LAVA_COLOR, "wild_lava": (196, 72, 28)}
    out = []
    for name in sorted(PAINTED):
        frames = painted_frames(name, colours.get(name, semantics.FLOOD_COLOR))
        alphas = [painted_alpha(name, f) for f in frames]
        if all(a is not None and (a == 255).all() for a in alphas):
            alphas = [None] * len(frames)           # opaque: no alpha to keep
        if alphas[0] is not None:
            frames = [np.dstack([f, a]) for f, a in zip(frames, alphas)]
        recipe = PAINTED[name]
        form = recipe.params.get("form", "pool")
        ms = frame_ms(name)
        detail = (f"{recipe.family} painter, {form}, {len(frames)} frames at {ms} ms"
                  + (", see-through" if alphas[0] is not None else ""))
        out.append(Item("liquids", name, _liquid_uses(name), detail, frames, ms))
    return out


def _wilderness_items() -> List[Item]:
    from generators.textures.recipes import painted
    from generators.wilderness.biome import biome_names, load_biome_kit
    from generators.zone_spec import MaterialSpec

    seen: Dict[str, Tuple[dict, List[str]]] = {}
    doc = json.loads((ROOT / "styles" / "biomes.json").read_text(encoding="utf-8"))
    for biome in biome_names():
        load_biome_kit(biome)                       # the file is valid
        entry = doc[biome]
        for part in ("ground", "regions"):
            for role, d in entry[part].items():
                name = d["material"]
                if not name.startswith("wild_") or painted(name) is not None:
                    continue                        # liquids and lava are with the liquids
                seen.setdefault(name, (d, []))[1].append(f"{biome} {role}")
    out = []
    for name, (d, roles) in sorted(seen.items()):
        mat = MaterialSpec(name=name, texture=f"{name}.dds", color=tuple(d["color"]),
                           description=d["description"])
        img, how = _texture(name, mat, "")
        out.append(Item("wilderness", name, ", ".join(roles), how, [img]))
    return out


def _structure_items() -> List[Item]:
    from generators.textures import sites
    out = []
    for material in sites.MATERIALS:
        uses = [f"{s} {slot}" for s, slots in sites.MATERIAL_SETS.items()
                for slot, m in slots.items() if m == material]
        out.append(Item("structures", f"site_{material}", ", ".join(uses),
                        f"painted, {sites.features_per_tile(material)} per tile",
                        [sites.site_rgb(material, SAMPLE_SEED)]))
    return out


def _wood_items() -> List[Item]:
    from generators import ladder
    out = []
    for theme in [""] + sorted(ladder.LADDER_WOOD):
        painter, colour = ladder.LADDER_WOOD.get(theme, ("timber", None))
        name = f"wood_{theme}" if theme else "wood_default"
        uses = f"{theme} doors and ladders" if theme else "doors and ladders with no theme (a city)"
        how = f"{painter} in rgb{colour}" if colour else f"the Site {painter}"
        out.append(Item("wood", name, uses, how,
                        [np.ascontiguousarray(ladder.wood_rgb(theme, SAMPLE_SEED))]))
    return out


def _tree_items() -> List[Item]:
    from generators.textures import factory
    from generators.textures.procedural import ProceduralProvider
    from generators.vegetation.kit import kit_ids, load_vegetation_kit
    from generators.vegetation import textures as vt

    out = []
    factory.set_provider(ProceduralProvider())      # no API key: what a build draws
    try:
        for kit_id in kit_ids():
            kit = load_vegetation_kit(kit_id)
            for sp in kit.species.values():
                for part, fn, colour, look in (
                        ("bark", vt.bark_texture, sp.bark, sp.bark_style),
                        ("leaf", vt.leaf_texture, sp.leaf, sp.leaf_style)):
                    out.append(Item("trees", f"veg_{sp.name}_{part}", f"{kit_id} {sp.form}",
                                    f"painted {look} {part} in rgb{tuple(colour)}"
                                    + (", cut out by its alpha" if part == "leaf" else ""),
                                    [_rgba_from_dds(fn(sp, SAMPLE_SEED))]))
    finally:
        factory.set_provider(None)
    return out


def collect() -> List[Item]:
    """Every texture, drawn, in group order."""
    os.environ["EQ_S3D_TEXTURE_PROVIDER"] = ""      # the default rules, whatever .env says
    items = (_room_items() + _liquid_items() + _wilderness_items() + _structure_items()
             + _wood_items() + _tree_items())
    order = {g[0]: i for i, g in enumerate(GROUPS)}
    return sorted(items, key=lambda it: (order[it.folder], it.name))


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------

def encode(item: Item) -> bytes:
    """The item's file: a lossless WebP, animated for a loop."""
    buf = io.BytesIO()
    images = [Image.fromarray(f) for f in item.frames]
    if item.animated:
        images[0].save(buf, "WEBP", save_all=True, append_images=images[1:],
                       duration=item.ms, loop=0, lossless=True, quality=100, method=6,
                       exact=True)
    else:
        images[0].save(buf, "WEBP", lossless=True, quality=100, method=6, exact=True)
    return buf.getvalue()


def decode(data: bytes) -> List[np.ndarray]:
    """Every frame of an image file, as arrays."""
    im = Image.open(io.BytesIO(data))
    frames = []
    for k in range(getattr(im, "n_frames", 1)):
        im.seek(k)
        frames.append(np.asarray(im.convert(im.mode if im.mode in ("RGB", "RGBA") else "RGBA")))
    return frames


def _opaque_rgb(a: np.ndarray) -> np.ndarray:
    """An RGBA frame whose alpha is all 255, as RGB; anything else unchanged."""
    if a.ndim == 3 and a.shape[2] == 4 and (a[..., 3] == 255).all():
        return a[..., :3]
    return a


def same_pixels(a: Sequence[np.ndarray], b: Sequence[np.ndarray]) -> bool:
    """Whether two loops are the same picture, within float rounding (module docstring)."""
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        x, y = _opaque_rgb(x), _opaque_rgb(y)   # animated WebP decodes opaque frames as RGBA
        if x.shape != y.shape:
            return False
        d = np.abs(x.astype(np.int16) - y.astype(np.int16))
        if d.mean() > MEAN_TOL or (d.max(axis=-1) > FAR).mean() > FAR_SHARE:
            return False
    return True


def manifest(items: Sequence[Item]) -> dict:
    return {
        "about": "Every texture the generator paints, at the game's size. Written by "
                 f"scripts/texture_gallery.py; refresh with `{REFRESH}`.",
        "size": SIZE,
        "groups": [{"id": g, "title": t, "about": a,
                    "items": [{"name": it.name, "file": it.file, "uses": it.uses,
                               "detail": it.detail, "frames": len(it.frames), "ms": it.ms,
                               "alpha": it.alpha}
                              for it in items if it.folder == g]}
                   for g, t, a in GROUPS],
    }


def readme(items: Sequence[Item]) -> str:
    lines = ["# Generated textures", "",
             "Every texture the generator paints, as the game gets it (256 x 256). Written by",
             f"[`scripts/texture_gallery.py`](../../../scripts/texture_gallery.py); after changing a",
             f"texture, its rules or its colours, run `{REFRESH}` and commit the result",
             "(`tests/test_texture_gallery.py` fails until you do). The same pictures, grouped,",
             "are on the [texture gallery page](https://findar.github.io/eq_s3d/textures.html).",
             "", "Each file is a lossless WebP; the liquids are animated, so open one in a browser",
             "to see it move.", ""]
    for g, title, about in GROUPS:
        group = [it for it in items if it.folder == g]
        if not group:
            continue
        lines += [f"## {title}", "", about, "", "| Picture | Material | Used by | How it's drawn |",
                  "|---|---|---|---|"]
        for it in group:
            lines.append(f'| <img src="{it.file}" width="96" alt="{it.name}"> | `{it.name}` | '
                         f"{it.uses.replace('|', '/')} | {it.detail} |")
        lines.append("")
    return "\n".join(lines)


def write(items: Sequence[Item], out: Path = OUT) -> Tuple[int, int, int]:
    """Write every file whose pixels changed, drop files no item has; (written, kept,
    removed)."""
    written = kept = 0
    want = {it.file for it in items}
    for it in items:
        path = out / it.file
        if path.is_file() and same_pixels(decode(path.read_bytes()), it.frames):
            kept += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encode(it))
        written += 1
    removed = 0
    for path in sorted(out.rglob("*")):
        rel = path.relative_to(out).as_posix()
        if path.is_file() and "/" in rel and rel not in want:
            path.unlink()
            removed += 1
    (out / "manifest.json").write_text(json.dumps(manifest(items), indent=1) + "\n",
                                       encoding="utf-8")
    (out / "README.md").write_text(readme(items), encoding="utf-8")
    return written, kept, removed


def stale(items: Sequence[Item], out: Path = OUT) -> List[str]:
    """What differs between the drawn items and the committed files: each a line."""
    problems = []
    want = {it.file for it in items}
    for it in items:
        path = out / it.file
        if not path.is_file():
            problems.append(f"missing: {it.file}")
        elif not same_pixels(decode(path.read_bytes()), it.frames):
            problems.append(f"changed: {it.file}")
    for path in sorted(out.rglob("*")):
        rel = path.relative_to(out).as_posix()
        if path.is_file() and "/" in rel and rel not in want:
            problems.append(f"no longer drawn: {rel}")
    for fname, text in (("manifest.json", json.dumps(manifest(items), indent=1) + "\n"),
                        ("README.md", readme(items))):
        path = out / fname
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            problems.append(f"out of date: {fname}")
    return problems


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="compare with the committed images; exit 1 when any is stale")
    ap.add_argument("--out", type=Path, default=OUT, help="where the images go")
    args = ap.parse_args(argv)
    items = collect()
    if args.check:
        problems = stale(items, args.out)
        if problems:
            print(f"{len(problems)} generated textures are stale; run `{REFRESH}`:")
            print("\n".join(f"  {p}" for p in problems))
            return 1
        print(f"all {len(items)} generated textures are current")
        return 0
    written, kept, removed = write(items, args.out)
    size = sum(p.stat().st_size for p in args.out.rglob("*") if p.is_file())
    print(f"{len(items)} textures in {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}: "
          f"{written} written, {kept} unchanged, {removed} removed ({size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
