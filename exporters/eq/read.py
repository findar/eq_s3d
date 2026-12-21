"""
exporters/eq/read.py
--------------------
An ``.eqg`` read back, for whoever holds only the file: tests, scripts, the command line, the
room view. A build's own gate and maps read its scene and never come here.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, List, Optional, Tuple

import numpy as np

from core.pfs import PfsArchive
from core.ter import FLAG_PASSABLE, TerFile
from core.zon import ZonFile
from scene import Instance, Material, Mesh, Model, Scene

if TYPE_CHECKING:
    from analyzer.footprints import Placed

#: What a placed object is, by how the exporters' ZON names it (``Model.kind``).
_KIND_OF = {"veg_": "tree", "site_": "structure", "decor_": "prop", "ladder_": "ladder"}


def read_scene(eqg_path: str | Path) -> Scene:
    """The zone at ``eqg_path`` as the walk gate and the maps read it: its mesh, and every object
    it places with its model. It leaves out what they don't look at: pictures, lights, regions,
    models that stand nowhere, and what a material is made of (it keeps its name). A blend stays
    the second UV the file has. Not a scene to export again."""
    path = Path(eqg_path)
    arc = PfsArchive.from_file(path)
    data, name = ter_bytes_from_eqg(path, arc=arc)
    out = Scene(name, _model(f"ter_{name}", "world", TerFile.from_bytes(data, name=name)))
    kinds = {}
    for p in placed_models(path, arc=arc):
        model = p.model_name.lower().rpartition(".")[0]
        if model not in kinds:
            kinds[model] = _KIND_OF.get(p.name.lower().partition("_")[0] + "_", "")
            out.models.append(_model(model, kinds[model], p.model))
        out.instances.append(Instance(p.name, model, (p.x, p.y, p.z), yaw=p.yaw, pitch=p.pitch,
                                      roll=p.roll, scale=p.scale))
    return out


def _model(name: str, kind: str, ter: TerFile) -> Model:
    def columns(*names: str) -> np.ndarray:
        return np.stack([ter.column(n) for n in names], axis=1)

    mesh = Mesh(positions=columns("x", "y", "z"), normals=columns("nx", "ny", "nz"),
                uv=columns("u", "v"), triangles=columns("v1", "v2", "v3"),
                material=ter.column("material"), solid=(ter.column("flags") & FLAG_PASSABLE) == 0,
                uv2=columns("su", "sv"))
    return Model(name, kind, mesh, [Material(m.name) for m in ter.materials])


def load_ter_from_eqg(eqg_path: str | Path) -> Tuple[TerFile, str]:
    """
    Load the zone's terrain TER out of its .eqg. Returns (ter, zone_name).

    The builder packs the ground mesh as ``ter_<zone>.ter`` (RoF2 convention),
    so try that first, then any .ter in the archive.
    """
    ter_data, zone_name = ter_bytes_from_eqg(eqg_path)
    return TerFile.from_bytes(ter_data, name=zone_name), zone_name


def ter_bytes_from_eqg(eqg_path: str | Path, *,
                       arc: Optional[PfsArchive] = None) -> Tuple[bytes, str]:
    """The raw bytes of the TER :func:`load_ter_from_eqg` loads, and the zone name.
    ``arc`` is the archive already read from ``eqg_path``, if the caller has it."""
    path = Path(eqg_path)
    zone_name = path.stem.lower()
    if arc is None:
        arc = PfsArchive.from_file(path)

    ter_data = arc.get(f"ter_{zone_name}.ter")
    if ter_data is None:
        ter_data = arc.get(f"{zone_name}.ter")
    if ter_data is None:
        ter_files = arc.get_by_extension("ter")
        if not ter_files:
            raise ValueError(f"No .ter mesh found in {path}")
        ter_data = ter_files[0].data
    return ter_data, zone_name


def placed_models(eqg_path: str | Path, *,
                  arc: Optional[PfsArchive] = None) -> List["Placed"]:
    """Every ZON object the ``.eqg`` places with the model it places
    (``analyzer.footprints.placed_from_zon``), the terrain's own object left
    out. Empty when there is no archive at ``eqg_path``, it has no ZON, or the ZON
    places only terrain.
    ``arc`` is the archive already read from ``eqg_path``, if the caller has it."""
    from analyzer.footprints import placed_from_zon

    if arc is None:
        if not Path(eqg_path).is_file():
            return []
        arc = PfsArchive.from_file(Path(eqg_path))
    zon_name = next((f for f in arc.list_files() if f.lower().endswith(".zon")), None)
    if zon_name is None:
        return []
    zon = ZonFile.from_bytes(arc.get(zon_name))
    wanted = {zon.models[o.model_id] for o in zon.objects}
    wanted = {f for f in wanted if not f.lower().endswith(".ter")}
    if not wanted:
        return []
    models = {f: TerFile.from_bytes(arc.get(f), name=f) for f in wanted if arc.get(f) is not None}
    return placed_from_zon(zon, models)
