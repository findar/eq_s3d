"""
scene
-----
The neutral output of a build: meshes, materials, textures, models and where they stand, lights,
volumes and markers. Plain data and numpy arrays, no EverQuest format and no engine's. Every
export (``exporters/``) is written from a :class:`Scene`, and so is one loaded back with
:func:`load`, with nothing regenerated.

Units and axes are the generator's own: EverQuest units, Z up, right-handed, angles in radians.
Each exporter converts.

What only one exporter needs rides in ``extras[<exporter>]``, on a Texture, Material, Model,
Instance or Light. No other exporter reads it, and that exporter must do without it (a scene
made elsewhere has none), so it is a hint. It holds what JSON holds, plus numpy arrays: lists,
never tuples. The keys of ``extras["eq"]``, and what an absent one means:

==========  ===============  ==================================================================
On          Key              What it is
==========  ===============  ==================================================================
Texture     ``file``         its archive entry's name; else ``<name>.dds``
Material    ``shader``       the EverQuest shader; else the one for ``surface`` and ``second``
Material    ``properties``   every shader property as ``[name, type, value]``, in the order
                             written (it decides the file's string table); else its textures'
Model       ``file``         its archive entry's name; else ``<name>.mod`` (``.ter``: the world)
Model       ``listed``       its name in the ZON's model list, in the case it is written there,
                             or None when it is packed but not listed; else ``file``
Model       ``version``      the TER layout, 2 or 3 (3 adds the colour and second UV); else 3
                             when the mesh has either
Model       ``blend_rest``   the second UV's other half, beside ``Mesh.blend``: (N,) float64;
                             else ``1 - blend``
Model       ``sky``          on the world: ``"indoor"`` when no sky reaches it, so the archive
                             stores the light of it and of what stands in it; else no light
                             is stored
==========  ===============  ==================================================================

An Instance and a Light need no key today: the ZON takes their own names and values.
"""

from .store import VERSION, load, save
from .types import (ADDS, CUTOUT, HIDDEN, METRES_PER_UNIT, OPAQUE, SEE_THROUGH, Instance, Light, Marker,
                    Material, Mesh, Model, Scene, Texture, Volume)

__all__ = ["ADDS", "CUTOUT", "HIDDEN", "METRES_PER_UNIT", "OPAQUE", "SEE_THROUGH", "VERSION", "Instance",
           "Light", "Marker", "Material", "Mesh", "Model", "Scene", "Texture", "Volume", "load", "save"]
