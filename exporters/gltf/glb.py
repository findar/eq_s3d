"""
exporters/gltf/glb.py
---------------------
A binary glTF 2.0 file being put together: :class:`Glb` holds the JSON lists and the one buffer,
hands back each thing's index as it is added, and packs both. It knows the file format and nothing
of a scene.
"""

from __future__ import annotations

import io
import json
import struct
from typing import Any, Dict, Optional

import numpy as np
from PIL import Image

VERTICES, INDICES = 34962, 34963            # what a buffer view is for
_COMPONENT = {"f4": 5126, "u1": 5121, "u2": 5123, "u4": 5125}
_SHAPE = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}


class Glb:
    def __init__(self, asset: Dict[str, Any]) -> None:
        self.doc: Dict[str, Any] = {"asset": {"version": "2.0", **asset}}
        self.data = bytearray()

    def add(self, kind: str, thing: Dict[str, Any]) -> int:
        """``thing`` at the end of the ``kind`` list (``nodes``, ``meshes``, ...); its index."""
        things = self.doc.setdefault(kind, [])
        things.append(thing)
        return len(things) - 1

    def _view(self, data: bytes, target: Optional[int] = None) -> int:
        self.data += b"\0" * (-len(self.data) % 4)
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(data)}
        self.data += data
        return self.add("bufferViews", view if target is None else {**view, "target": target})

    def vertices(self, values: np.ndarray, bounds: bool = False) -> int:
        """An accessor of (N, k) vertex values: float32, or integers read as 0 to 1. ``bounds``
        writes the least and greatest, which positions must have."""
        values = values if values.dtype.kind == "u" else values.astype("<f4")
        out: Dict[str, Any] = {"bufferView": self._view(values.tobytes(), VERTICES),
                               "componentType": _COMPONENT[values.dtype.str[1:]],
                               "count": len(values), "type": _SHAPE[values.shape[1]]}
        if values.dtype.kind == "u":
            out["normalized"] = True
        if bounds:
            out["min"], out["max"] = values.min(0).tolist(), values.max(0).tolist()
        return self.add("accessors", out)

    def indices(self, triangles: np.ndarray) -> int:
        # The greatest 16-bit index is kept free: glTF forbids it.
        flat = triangles.ravel().astype("<u2" if triangles.max() < 0xFFFF else "<u4")
        return self.add("accessors", {
            "bufferView": self._view(flat.tobytes(), INDICES),
            "componentType": _COMPONENT[flat.dtype.str[1:]], "count": len(flat), "type": "SCALAR"})

    def image(self, name: str, pixels: np.ndarray) -> int:
        """A picture, (H, W, 3 or 4) uint8, as a PNG inside the file."""
        png = io.BytesIO()
        Image.fromarray(np.ascontiguousarray(pixels)).save(png, format="PNG")
        return self.add("images", {"name": name, "bufferView": self._view(png.getvalue()),
                                   "mimeType": "image/png"})

    def to_bytes(self) -> bytes:
        doc = dict(self.doc)
        if self.data:
            doc["buffers"] = [{"byteLength": len(self.data)}]
        text = json.dumps(doc, separators=(",", ":")).encode("utf-8")
        chunks = b"".join(
            struct.pack("<II", len(body) + -len(body) % 4, kind) + body + pad * (-len(body) % 4)
            for body, kind, pad in ((text, 0x4E4F534A, b" "), (bytes(self.data), 0x004E4942, b"\0"))
            if body)
        return struct.pack("<III", 0x46546C67, 2, 12 + len(chunks)) + chunks
