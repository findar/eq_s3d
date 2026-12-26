"""
scripts/check_pack.py
---------------------
Check asset packs (``packs/``: what a pack is, and what its ``pack.toml`` may say)::

    python scripts/check_pack.py <folder> ...               # every fault; exits 1 on one
    python scripts/check_pack.py --recipes <folder> ...     # and the recipes they can't fill
    python scripts/check_pack.py --recipes                  # the packs a build reads

With no folder it checks the packs a build reads (``builder.pack_folders``): the fixture pack,
``packs/fixture``, unless ``EQ_S3D_PACKS`` names others.

A good pack's models are listed with their sizes: a player is 6 units, 1.83 metres, tall. A pack is
refused for what ``packs.load`` refuses, and for what needs more than the pack to see:

- a model for the floor or a table that would trap a player on open ground (the wilderness gate's
  measure, :func:`open_ground`) and isn't marked ``indoors = true``;
- a ``looks`` that is no room tag;
- a model the EverQuest export can't write;
- a texture picture that doesn't fit the texture sheet (``styles/texture_sheet.json``): a
  ``[textures]`` entry whose ``slot`` is not the one its material takes, a picture of it that isn't
  the sheet's ``tile_px`` square, or ``frames`` on a material that is no liquid; a ``[picks]``
  picture with a side that doesn't divide ``tile_px``.

``--recipes`` names each line of ``rules/decor/rooms.toml`` and its layers that no model of these
packs, together, can fill in every room: a kind and Mount with only models of a Set other than
``neutral`` is empty in the rooms of the rest. A Site's lines need one not marked ``indoors``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from core.ter import TerFile  # noqa: E402
from exporters import eq  # noqa: E402
from packs import NEUTRAL, Fault, Pack, PackError, PackModel, load  # noqa: E402
from scene import METRES_PER_UNIT, Mesh, Model, Scene  # noqa: E402


def ter_of(pack: Pack, model: PackModel) -> TerFile:
    """The model as the EverQuest export writes it."""
    none = np.zeros((0, 3))
    world = Model("world", "world", Mesh(none, none, none[:, :2], none, none[:, 0], none[:, 0]))
    files = eq.entries(Scene("pack", world, [model.model], textures={
        m.texture: pack.textures[m.texture] for m in model.model.materials if m.texture}))
    name = f"{model.model.name}.mod"
    return TerFile.from_bytes(files[name], name=name)


#: The fine raster a model is judged on alone (u), and how far it reaches past the model.
JUDGE_STEP = 0.5
JUDGE_PAD = 12.0


def open_ground(ter, scale: float) -> bool:
    """Whether the wilderness Footprint gate takes this model (its TER, model space) at
    ``scale`` on open ground, whatever its yaw or the raster's offset.

    Judged on a fine raster: the ground a player (half-width 1.5 u) stands on beside it must
    all lie within reach of open ground a body twice as wide (3 u: a strip the gate's 2 u
    raster always keeps joined, at any angle) reaches from outside; a pocket fails. And the
    gate's own opening measure must not find it Enterable. The model is judged standing on its
    bottom, as placement stands it (task 13), not on its origin. A Prop stands at the lowest of its
    ground, so it may sit up to ``placement.FLAT`` below the ground round it, which moves
    the gate's band up its model: the ground stood on is read with the band's least (its
    floor raised by ``FLAT``), the way out with its most (its head raised by ``FLAT``), and
    the opening at both heights."""
    from scipy.ndimage import binary_dilation, label

    from analyzer.footprints import (PLAYER_HALF_WIDTH, HEAD_HEIGHT, collidable_triangles,
                                     coverage, flat_raster, measure_opening)
    from analyzer.traverse import AgentModel
    from generators.decor.placement import FLAT, LIFT

    local = collidable_triangles(ter)
    if not len(local):
        return True
    # Placement stands a model on its bottom, LIFT over the ground (room-decor task 13).
    bottom = min(p.z for p in ter.vertices)
    local = local - np.array([0.0, 0.0, bottom - LIFT / scale])
    tris = local * scale
    low = AgentModel().max_step_up
    # Where the band's floor or head crosses a corner of the model as it sinks, and between.
    zs = np.unique(np.round(tris[:, :, 2], 2))
    events = {round(z - edge + d, 2) for z in zs for edge in (low, HEAD_HEIGHT) for d in (-0.02, 0.02)}
    sinks = sorted({0.0, FLAT / 2, FLAT} | {e for e in events if 0.0 < e < FLAT})
    for dz in (0.0, FLAT / 2, FLAT):
        if measure_opening(local - np.array([0.0, 0.0, dz / scale]), scale).enterable:
            return False
    reach = float(np.abs(tris[:, :, :2]).max()) + JUDGE_PAD
    ground = flat_raster(-reach, -reach, reach, reach, JUDGE_STEP)
    owners = np.zeros(len(tris), dtype=np.int32)
    grow = int(np.ceil((PLAYER_HALF_WIDTH + JUDGE_STEP) / JUDGE_STEP))
    for dz in sinks:
        def free(radius):
            return ~coverage(ground, tris, owners, radius, low + dz, HEAD_HEIGHT + dz).covered
        stand, wide = free(PLAYER_HALF_WIDTH), free(2 * PLAYER_HALF_WIDTH)
        labels, _ = label(wide)
        border = set(np.unique(np.r_[labels[0], labels[-1], labels[:, 0], labels[:, -1]])) - {0}
        near = binary_dilation(np.isin(labels, list(border)), iterations=grow)
        if (stand & ~near).any():
            return False
    return True


#: The texture sheet's slot of a material that loops.
LOOPS = "liquid"


def sheet_faults(pack: Pack) -> List[Fault]:
    """What is wrong with its texture art against the texture sheet."""
    from generators.textures.sheet import load_sheet, slot_of

    tile = load_sheet()["tile_px"]
    out = []
    for named in pack.sheets.named.values():
        for material in named.fills:
            slot = slot_of(material)
            where = "slot" if material == named.material else "materials"
            if slot is None:
                out.append(Fault(named.material, where, f"no slot of the texture sheet takes "
                                                        f"{material}: is it a material a build names?"))
            elif slot["kind"] != named.slot:
                out.append(Fault(named.material, where, f"{named.picture.file} fills {material}, "
                                                        f"which takes the {slot['kind']} slot "
                                                        f"({slot['name']}), not {named.slot}"))
            elif slot["layout"] == "none":
                out.append(Fault(named.material, where, f"the {slot['kind']} slot draws no "
                                                        "picture: leave it out"))
        if named.frames and named.slot != LOOPS:
            out.append(Fault(named.material, "frames", f"only a {LOOPS} loops, and this is in the "
                                                       f"{named.slot} slot"))
        if named.repeat is not None and named.slot != LOOPS:
            out.append(Fault(named.material, "repeat", f"only a {LOOPS} says how large it is laid, "
                                                       f"and this is in the {named.slot} slot"))
        for field, picture in named.pictures:
            if picture.size != (tile, tile):
                out.append(Fault(named.material, field,
                                 f"{picture.file} is {picture.size[0]} x {picture.size[1]}: the "
                                 f"{named.slot} slot's picture is {tile} x {tile} pixels"))
    picks = pack.sheets.picks
    for stem, picture in (picks.pictures if picks else {}).items():
        if any(side > tile or tile % side for side in picture.size):
            out.append(Fault("picks", picture.file,
                             f"it is {picture.size[0]} x {picture.size[1]}: a picked picture's "
                             f"sides each divide the tile, {tile} pixels"))
    return out


def faults(pack: Pack) -> List[Fault]:
    """What ``packs.load`` can't see is wrong with it."""
    from generators.tags import tag_names

    out, tags = sheet_faults(pack), tag_names()
    for model in pack.models.values():
        name = model.key.partition(".")[2]
        out += [Fault(name, "looks", f"{look!r} is no room tag: there are {', '.join(tags)}")
                for look in model.looks if look not in tags]
        try:
            ter = ter_of(pack, model)
        except Exception as e:      # noqa: BLE001 - whatever it is, the model can't be exported
            out.append(Fault(name, "file", f"the EverQuest export can't write it: {e}"))
            continue
        if model.mount in ("floor", "raised") and not model.indoors and not open_ground(ter, 1.0):
            out.append(Fault(name, "indoors", "a player could get stuck in or under it on open "
                                              "ground: write indoors = true"))
    return out


def recipe_gaps(packs: Sequence[Pack]) -> List[str]:
    """Each recipe line these packs leave empty in some room, as ``file: entry field: wants``."""
    from generators.decor.rules import MOUNTS_FILLING, asks, layer_names, load_decor

    have: Dict[bool, Set[Tuple[str, str]]] = {
        site: {(m.kind, m.mount) for p in packs for m in p.models.values()
               if m.set == NEUTRAL and not (site and m.indoors)} for site in (False, True)}
    out: Dict[str, None] = {}
    for layers in ((), *((name,) for name in layer_names())):
        for (file, entry, field), kinds, mount in asks(load_decor(layers=layers)):
            filled = have[entry.startswith("sites.")]
            if not any((k, m) in filled for k in kinds for m in MOUNTS_FILLING[mount]):
                out[f"{file}: {entry} {field}: no {' or '.join(kinds)} for the {mount}"] = None
    return list(out)


def report(pack: Pack) -> None:
    sheets = pack.sheets
    art = (f", {len(sheets.named)} named textures" if sheets.named else "") + (
        f", {len(sheets.picks.pictures)} picked pictures" if sheets.picks else "")
    print(f"{pack.name}: {len(pack.models)} models, {len(pack.textures)} pictures{art}; "
          f"{pack.licence}, by {pack.author}, from {pack.source}"
          f"{'' if pack.may_commit else '; keep it out of a public repository'}")
    for named in sheets.named.values():
        print(f"  {named.material:<24} {named.slot:<14} {named.picture.file}"
              + (f", {len(named.frames)} more frames" if named.frames else "")
              + "".join(f", {v} {p.file}" for v, p in named.variants.items()))
    for m in pack.models.values():
        size = (m.width, m.depth, m.height + m.below)
        print(f"  {m.key.partition('.')[2]:<24} {m.kind + ', ' + m.mount:<24} {m.set:<10} "
              f"{' x '.join(f'{v:.1f}' for v in size):>18} u "
              f"{' x '.join(f'{v * METRES_PER_UNIT:.2f}' for v in size):>18} m "
              f"{len(m.model.mesh.triangles):>6} triangles")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="*", type=Path,
                    help="pack folders (default: the packs a build reads, the fixture pack unless "
                         "EQ_S3D_PACKS names others)")
    ap.add_argument("--recipes", action="store_true",
                    help="also name the recipe lines these packs together can't fill")
    args = ap.parse_args(argv)
    if not args.folder:
        from generators.builder import pack_folders
        args.folder = list(pack_folders())
    good, bad = [], 0
    named: Dict[str, Path] = {}
    for folder in args.folder:
        try:
            pack = load(folder)
        except PackError as e:
            print(e)
            bad += len(e.faults)
            continue
        if pack.name in named:          # a build refuses the two together (builder.Shelf)
            print(f"{folder}: a second pack named {pack.name!r} (the first is {named[pack.name]}): "
                  "rename one in its pack.toml")
            bad += 1
            continue
        named[pack.name] = folder
        found = faults(pack)
        report(pack)
        for warning in pack.warnings:
            print(f"  warning: {warning}")
        for fault in found:
            print(f"  {fault}")
        bad += len(found)
        good.append(pack)
    if args.recipes:
        gaps = recipe_gaps(good)
        print("\n".join(gaps + [f"{len(gaps)} recipe lines have no model"]))
        bad += len(gaps)
    print(f"{bad} faults" if bad else "good")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
