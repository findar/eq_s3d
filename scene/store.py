"""
scene/store.py
--------------
A scene as a file: a zip (numpy's ``.npz``) of its arrays and one JSON document that holds the
rest, with ``{"$array": n}`` where array ``n`` goes. Nothing in it is run when it is read (no
pickle), since a scene file may come from someone else.
"""

from __future__ import annotations

import dataclasses
import json
import zipfile
from os import PathLike
from typing import Any, Dict, List, Union

import numpy as np

from .types import (Instance, Light, Marker, Material, Mesh, Model, Scene, Texture, Volume)

#: The layout below. Raise it with any change an older ``load`` would misread.
VERSION = 1
_DOC = "scene"
_ARRAY = "$array"

Path = Union[str, "PathLike[str]"]


def save(scene: Scene, path: Path) -> None:
    """Write ``scene`` to ``path``, under exactly that name."""
    arrays: Dict[str, np.ndarray] = {}
    doc = json.dumps({"version": VERSION, "scene": _pack(scene, arrays)})
    arrays[_DOC] = np.frombuffer(doc.encode("utf-8"), dtype=np.uint8)
    with open(path, "wb") as fh:            # given a name, numpy would add .npz to it
        np.savez_compressed(fh, allow_pickle=False, **arrays)


def load(path: Path) -> Scene:
    """The scene saved at ``path``. ``ValueError`` when it is no scene file or of a layout this
    code doesn't read."""
    try:
        with np.load(path, allow_pickle=False) as packed:
            arrays = {name: packed[name] for name in packed.files}
        doc = json.loads(arrays[_DOC].tobytes().decode("utf-8"))
        version = doc["version"]
        if version == VERSION:
            return _scene(_unpack(doc["scene"], arrays))
    except (AttributeError, KeyError, TypeError, ValueError, zipfile.BadZipFile) as exc:
        raise ValueError(f"{path} is not a scene file: {exc}") from exc
    raise ValueError(f"{path} is a scene file of version {version}; this code reads {VERSION}")


def _pack(value: Any, arrays: Dict[str, np.ndarray]) -> Any:
    if isinstance(value, np.ndarray):
        if value.dtype.hasobject:
            raise TypeError("a scene can't hold an array of objects")
        key = str(len(arrays))
        arrays[key] = value
        return {_ARRAY: key}
    if dataclasses.is_dataclass(value):
        # A field's tuple is a tuple again when its class is made; one in ``extras`` would
        # come back a list, so ``_pack`` refuses it below.
        fields = {k: list(v) if isinstance(v, tuple) else v for k, v in vars(value).items()}
        return _pack(fields, arrays)
    if isinstance(value, dict):
        if not all(isinstance(k, str) for k in value) or _ARRAY in value:
            raise TypeError(f"a scene's dict has string keys, none of them {_ARRAY!r}")
        return {k: _pack(v, arrays) for k, v in value.items()}
    if isinstance(value, list):
        return [_pack(v, arrays) for v in value]
    if value is None or type(value) in (bool, int, float, str):
        return value
    raise TypeError(f"a scene can't hold a {type(value).__name__}: {value!r}")


def _unpack(value: Any, arrays: Dict[str, np.ndarray]) -> Any:
    if isinstance(value, dict):
        if _ARRAY in value:
            return arrays[value[_ARRAY]]
        return {k: _unpack(v, arrays) for k, v in value.items()}
    if isinstance(value, list):
        return [_unpack(v, arrays) for v in value]
    return value


def _model(d: Dict[str, Any]) -> Model:
    materials: List[Material] = [Material(**m) for m in d["materials"]]
    return Model(**{**d, "mesh": Mesh(**d["mesh"]), "materials": materials})


def _scene(d: Dict[str, Any]) -> Scene:
    return Scene(
        name=d["name"],
        world=_model(d["world"]),
        models=[_model(m) for m in d["models"]],
        instances=[Instance(**i) for i in d["instances"]],
        lights=[Light(**x) for x in d["lights"]],
        volumes=[Volume(**v) for v in d["volumes"]],
        markers=[Marker(**m) for m in d["markers"]],
        textures={name: Texture(**t) for name, t in d["textures"].items()})
