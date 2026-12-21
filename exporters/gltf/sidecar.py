"""
exporters/gltf/sidecar.py
-------------------------
The ``<name>.zone.json`` beside a build: what the page shows over the preview, and what the zone
knows of itself that no file for a game holds. The scene gives its size, lights and volumes; the
rest is advice the build worked out, handed in as it is to be read.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Mapping, Optional, Sequence

from scene import Scene

#: A volume is listed under the name the archive gives it, which starts with its kind's letters.
_PREFIX_OF = {"water": "AWT", "lava": "ALV", "pvp": "APK", "zoneline": "ATP", "ice": "ASL",
              "generic": "APV"}


def export(scene: Scene, spec, out, *, rooms: Sequence[dict] = (), gates: Sequence[dict] = (),
           content: Optional[Mapping[str, object]] = None,
           extra: Optional[Mapping[str, object]] = None) -> List[Path]:
    """Write the scene's ``<name>.zone.json`` (the exporters' one interface: ``exporters``).
    ``extra``'s keys go at the top level, last."""
    data = {**_measured(scene), "rooms": list(rooms), "gates": list(gates),
            "content": dict(content or {}), "zone_type": spec.zone_type, **(extra or {})}
    return [out.write_text(f"{scene.name}.zone.json", json.dumps(data, indent=2))]


def _measured(scene: Scene) -> dict:
    mesh = scene.world.mesh
    # Python's own min and max, not NumPy's: of a 0.0 and a -0.0 they always keep the first.
    axes = mesh.positions.T.tolist() if len(mesh.positions) else [[0], [0], [0]]
    volumes = [(v, v.kind if v.kind in _PREFIX_OF else "generic") for v in scene.volumes]
    return {
        "name": scene.name,
        "bounds": {"min": [min(a) for a in axes], "max": [max(a) for a in axes]},
        "metrics": {"vertices": len(mesh.positions), "polygons": len(mesh.triangles),
                    "materials": len(scene.world.materials)},
        "lights": [{"name": x.name, "pos": list(x.position), "color": list(x.colour),
                    "radius": x.radius} for x in scene.lights],
        "regions": [{"name": f"{_PREFIX_OF[kind]}_{v.name}", "kind": kind,
                     "center": list(v.centre), "extent": list(v.half_size)}
                    for v, kind in volumes],
    }
