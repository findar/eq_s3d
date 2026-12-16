"""
generators/vegetation/planted.py
--------------------------------
Trees stood by hand: a room-graph zone's ``ZoneSpec.plants`` (``PlantSpec``) as the
same ``Vegetation`` a wilderness build places, so the builder packs the models and
their bark and leaf textures, adds a ZON object per plant and draws them in the GLB
the one way. The material test zone stands one of each Species in a room with it.

A plant's Species is looked up in its own kit, so one zone can mix kits; Species
names are unique across ``styles/vegetation.json`` (they name the textures).
"""

from __future__ import annotations

import math
import zlib
from typing import Dict, List, Optional

from generators.zone_spec import ZoneSpec


def _seed(base: int, *parts: str) -> int:
    return zlib.crc32("|".join((str(base),) + parts).encode("utf-8")) & 0x7FFFFFFF


def planted_vegetation(spec: ZoneSpec):
    """The ``Vegetation`` for ``spec.plants``, or ``None`` with none. A plant whose
    kit or Species is unknown is left out with a ``vegetation_species_missing``
    warning."""
    if not spec.plants:
        return None
    from generators.vegetation.kit import load_vegetation_kit
    from generators.vegetation.models import model_name, tree_model
    from generators.vegetation.placement import Placement, TreeInstance
    from generators.vegetation.textures import (
        bark_texture, bark_texture_name, leaf_texture, leaf_texture_name)
    from generators.wilderness.build import Vegetation

    base = int(spec.seed) & 0x7FFFFFFF
    warnings: List[str] = []
    species: Dict[str, object] = {}
    instances: List[TreeInstance] = []
    for p in spec.plants:
        kit = load_vegetation_kit(p.kit)
        sp = kit.species.get(p.species) if kit is not None else None
        if sp is None:
            warnings.append(f"vegetation_species_missing:{p.kit}/{p.species}")
            continue
        species[sp.name] = sp
        instances.append(TreeInstance(species=sp.name, x=float(p.x), y=float(p.y),
                                      z=float(p.z), yaw=float(p.yaw), scale=float(p.scale),
                                      radius=sp.trunk_radius * float(p.scale)))
    if not instances:
        return None
    models, textures, model_index = {}, {}, {}
    for name in sorted(species):
        sp = species[name]
        fname = model_name(sp)
        model_index[name] = fname
        models[fname] = tree_model(sp, _seed(base, "plant", "model", name))
        tex_seed = _seed(base, "plant", "texture", name)
        textures[bark_texture_name(sp)] = bark_texture(sp, tex_seed)
        textures[leaf_texture_name(sp)] = leaf_texture(sp, tex_seed)
    counts: Dict[str, int] = {}
    for t in instances:
        counts[t.species] = counts.get(t.species, 0) + 1
    placement = Placement(instances=instances, target=len(instances), eligible_area=0.0,
                          grove_count=0, counts=counts)
    report = {"kit": "planted", "kits": sorted({p.kit for p in spec.plants}),
              "counts": dict(sorted(counts.items())), "total": len(instances),
              "models": sorted(models)}
    return Vegetation(placement=placement, models=models, textures=textures,
                      model_index=model_index, report=report, warnings=tuple(warnings),
                      species=species)
