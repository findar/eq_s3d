"""
analyzer/shipped.py
-------------------
A build's neutral scene as the walk gate and the maps read it: what a player gets, so every
position, turn and size is narrowed to the 32 bits an exported file holds (a scene keeps the
generator's 64).

:class:`ShippedMesh` is one model's mesh, read a column at a time by the names
``core.ter.TerFile.column`` gives them, so the checks take either: a build judges its scene, and
the decor stage's own floor check the mesh it is still working on. :func:`placed_in` is every
object standing in the zone.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Protocol, Sequence

import numpy as np

from scene import Model, Scene

if TYPE_CHECKING:
    from analyzer.footprints import Placed

#: A triangle's flag, in the ``flags`` column: nothing collides with it.
FLAG_PASSABLE = 0x01

_VERTEX = {"x": ("positions", 0), "y": ("positions", 1), "z": ("positions", 2),
           "nx": ("normals", 0), "ny": ("normals", 1), "nz": ("normals", 2),
           "u": ("uv", 0), "v": ("uv", 1)}
_CORNER = {"v1": 0, "v2": 1, "v3": 2}


def _narrow(values: np.ndarray) -> np.ndarray:
    """64-bit floats holding what 32 bits keep of ``values``."""
    return np.asarray(values, dtype=np.float32).astype(np.float64)


class ColumnMesh(Protocol):
    """A mesh the checks can read: a :class:`ShippedMesh`, or the generators' ``TerFile``."""

    materials: Sequence[Any]                # each with a ``name``

    def column(self, name: str) -> np.ndarray: ...


class ShippedMesh:
    """A scene model's mesh and materials. A column is float64 for a vertex, int64 for a
    triangle, and the caller's own to change."""

    def __init__(self, model: Model):
        self.name = model.name
        self.materials = model.materials
        self._mesh = model.mesh

    def column(self, name: str) -> np.ndarray:
        """One field of every vertex (``x`` ... ``v``, ``su``, ``sv``) or triangle (``v1`` ...
        ``v3``, ``material``, ``flags``)."""
        mesh = self._mesh
        if name in _VERTEX:
            field, k = _VERTEX[name]
            return _narrow(getattr(mesh, field)[:, k])
        if name in _CORNER:
            return mesh.triangles[:, _CORNER[name]].astype(np.int64)
        if name == "material":
            return mesh.material.astype(np.int64)
        if name == "flags":
            return np.where(mesh.solid, 0, FLAG_PASSABLE).astype(np.int64)
        if name in ("su", "sv"):
            return self._second_uv(int(name == "sv"))
        raise KeyError(name)

    def _second_uv(self, k: int) -> np.ndarray:
        """The second UV: how much of a blend's first texture shows, and the rest of it. Both are
        0 on a vertex with no weight that no blending triangle uses."""
        mesh = self._mesh
        if mesh.uv2 is not None:
            return _narrow(mesh.uv2[:, k])
        out = np.zeros(len(mesh.positions))
        if mesh.blend is not None:
            blends = np.array([m.second is not None for m in self.materials] + [False])
            at = mesh.blend != 0
            at[mesh.triangles[blends[mesh.material]]] = True        # -1, no material: the last
            out[at] = _narrow(1.0 - mesh.blend[at] if k else mesh.blend[at])
        return out


def placed_in(scene: Scene) -> List["Placed"]:
    """Every object standing in ``scene`` with the model it places, in the scene's order. An
    object whose model the scene doesn't hold raises ``ValueError`` naming it: the gate can't
    judge what it can't see."""
    from analyzer.footprints import Placed

    if not scene.instances:
        return []
    meshes = {m.name: (ShippedMesh(m), m.kind) for m in scene.models}
    where = _narrow([(*i.position, i.yaw, i.pitch, i.roll, i.scale) for i in scene.instances])
    out = []
    for i, values in zip(scene.instances, where.tolist()):
        if i.model not in meshes:
            raise ValueError(f"object {i.name!r} places {i.model!r}, which the scene doesn't hold")
        mesh, kind = meshes[i.model]
        out.append(Placed(i.name, f"{i.model}.mod", mesh, *values, kind=kind))
    return out
