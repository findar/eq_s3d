"""
core/eqg.py
-----------
High-level orchestration: assemble a complete .eqg archive from a TerFile,
ZonFile, texture DDS bytes, and optional model files.

Also provides GLB export for the browser preview viewer.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, TYPE_CHECKING

from .pfs import PfsArchive
from .ter import PROP_DIFFUSE, PROP_DIFFUSE1, SHADER_BLEND, TerFile
from .zon import ZonFile

if TYPE_CHECKING:  # avoid a runtime import cycle; only needed for typing.
    from .paths import OutputRoot


def _checked_parent(path: Path, root: Optional["OutputRoot"]) -> Path:
    """Resolve ``path``, confining it to ``root`` and creating its parent.

    When ``root`` is given, the path is asserted to lie inside the
    Output_Directory (``OutputRoot.path`` raises ``OutsideOutputError`` on an
    escaping path) BEFORE the parent directory is created or anything is
    written. When ``root`` is ``None`` the path is used as-is (the legacy,
    unconfined behaviour kept for direct callers/tests). Returns the path whose
    parent now exists.
    """
    out_path = Path(path)
    if root is not None:
        # ``OutputRoot.path`` joins onto the root (an absolute part replaces the
        # root via ``joinpath``) and asserts the result lies inside it — so an
        # absolute path already under the root passes, and an escaping one
        # raises ``OutsideOutputError`` before any mkdir/write.
        out_path = root.path(str(out_path))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    return out_path


#: Water surfaces drawn see-through in the GLB preview (step 51): the flooded
#: rooms' and the wilderness's visible water (``FLOOD_MATERIAL`` and
#: ``WATER_SURFACE_MATERIAL``, both ``liquid_water``). The viewer gives them a
#: moving procedural texture (``web/src/water.ts``); these flags make any glTF
#: viewer show them as water too.
PREVIEW_WATER = frozenset({"liquid_water", "liquid_waterfall"})   # its fall: step 421
#: Materials the client never draws, left out of the GLB preview: a railed well's
#: clear panel (step 322, ``generators.geometry.RAIL_CLEAR``), collided with in the
#: client, its rail drawn on it; a zone's invisible shell (S-326,
#: ``generators.textures.library.HIDDEN_MATERIAL``).
PREVIEW_HIDDEN = frozenset({"rail_clear", "zone_shell"})
PREVIEW_WATER_ALPHA = 180        # of 255: the floor shows through
PREVIEW_WATER_ROUGHNESS = 0.2    # glossy: the sun's highlight reads as a sheen

#: The glTF sampler a ``nearest`` material's texture takes (step 224): nearest
#: magnification keeps pixel art crisp up close, trilinear minification
#: (mipmaps) keeps far ground from shimmering, and repeat wrapping as before.
NEAREST_SAMPLER = {"magFilter": 9728, "minFilter": 9987,   # NEAREST, LINEAR_MIPMAP_LINEAR
                   "wrapS": 10497, "wrapT": 10497}         # REPEAT


#: The glow a lava material takes in the GLB preview (step 251): its own texture as the
#: emissive map at full strength, so three.js draws it lit in a dark room. The ``.eqg``
#: is untouched.
PREVIEW_LAVA_EMISSIVE = [1.0, 1.0, 1.0]


def is_preview_lava(name) -> bool:
    """Whether a material glows in the GLB preview: ``liquid_lava`` (the pools') and
    any ``*_lava*`` surface (the wilderness's ``wild_lava``)."""
    return bool(name) and (name == "liquid_lava" or "_lava" in name)


#: The GLB's per-vertex weight of a blend material (step 268): a custom attribute (glTF
#: wants a leading underscore), 1 where the primitive shows its base-colour texture and 0
#: where it shows its second, the TER's second UV ``su``. The viewer mixes by it.
BLEND_ATTRIBUTE = "_blend"


def blend_textures(mat) -> Optional[tuple]:
    """A blend material's (``e_TextureDiffuse0``, ``e_TextureDiffuse1``) file names, or
    ``None`` for any other material."""
    if mat.shader != SHADER_BLEND:
        return None
    tex = {p.name: p.value_s for p in mat.properties}
    if PROP_DIFFUSE not in tex or PROP_DIFFUSE1 not in tex:
        return None
    return tex[PROP_DIFFUSE], tex[PROP_DIFFUSE1]


def _blend_second_textures(glb: bytes, names) -> bytes:
    """*glb* with each blend material named in *names* carrying its second texture as
    ``extras.blend.texture`` (a texture index, its own entry over the same image, on the
    base texture's sampler) instead of the ``emissiveTexture`` trimesh wrote it in (glTF
    has no slot for a second base colour). Unchanged when no material matches."""
    names = set(names)
    magic, version, json_type, doc, rest = _glb_json(glb)
    hits = [m for m in doc.get("materials", []) if m.get("name") in names
            and m.get("emissiveTexture") is not None]
    if not hits:
        return glb
    textures = doc.setdefault("textures", [])
    for mat in hits:
        second = textures[mat.pop("emissiveTexture")["index"]]
        mat.pop("emissiveFactor", None)
        entry = {"source": second["source"]}
        base = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if base is not None and "sampler" in textures[base["index"]]:
            entry["sampler"] = textures[base["index"]]["sampler"]
        textures.append(entry)
        mat.setdefault("extras", {})["blend"] = {"texture": len(textures) - 1}
    return _glb_pack(magic, version, json_type, doc, rest)


def _frame_textures(glb: bytes, frames) -> bytes:
    """*glb* with each material named in *frames* ({name: (pictures, ms)}, S-419) carrying
    its frame-flip loop as ``extras.frames``: ``{"textures": [texture index per frame],
    "ms": each frame's time}``, the first its own base-colour texture, the rest PNGs
    added to the binary chunk on the same sampler. The preview flips them; the ``.eqg``
    carries the same loop its own way. Unchanged when no textured material matches."""
    import io
    import struct

    import numpy as np
    from PIL import Image

    if not frames:
        return glb
    magic, version, json_type, doc, rest = _glb_json(glb)
    hits = [m for m in doc.get("materials", []) if m.get("name") in frames
            and m.get("pbrMetallicRoughness", {}).get("baseColorTexture") is not None]
    if not hits or len(doc.get("buffers", [])) != 1:
        return glb
    bin_len, bin_type = struct.unpack_from("<II", rest, 0)
    data = bytearray(rest[8:8 + bin_len])
    tail = rest[8 + bin_len:]
    views = doc.setdefault("bufferViews", [])
    images = doc.setdefault("images", [])
    textures = doc["textures"]
    for mat in hits:
        pictures, ms = frames[mat["name"]]
        first = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        indices = [first]
        for rgb in pictures[1:]:
            png = io.BytesIO()
            Image.fromarray(np.asarray(rgb, dtype=np.uint8)).save(png, format="PNG")
            data += b"\0" * (-len(data) % 4)
            views.append({"buffer": 0, "byteOffset": len(data), "byteLength": png.tell()})
            data += png.getvalue()
            images.append({"bufferView": len(views) - 1, "mimeType": "image/png"})
            entry = {"source": len(images) - 1}
            if "sampler" in textures[first]:
                entry["sampler"] = textures[first]["sampler"]
            textures.append(entry)
            indices.append(len(textures) - 1)
        mat.setdefault("extras", {})["frames"] = {"textures": indices, "ms": int(ms)}
    data += b"\0" * (-len(data) % 4)
    doc["buffers"][0]["byteLength"] = len(data)
    rest = struct.pack("<II", len(data), bin_type) + bytes(data) + tail
    return _glb_pack(magic, version, json_type, doc, rest)


def _glb_json(glb: bytes):
    """(magic, version, json chunk type, the glTF JSON, the bytes after the JSON chunk)."""
    import json
    import struct

    magic, version, _ = struct.unpack_from("<III", glb, 0)
    json_len, json_type = struct.unpack_from("<II", glb, 12)
    return magic, version, json_type, json.loads(glb[20:20 + json_len]), glb[20 + json_len:]


def _glb_pack(magic, version, json_type, doc, rest) -> bytes:
    """A GLB of *doc* as its JSON chunk (space-padded to 4 bytes) and *rest* after it."""
    import json
    import struct

    chunk = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    chunk += b" " * (-len(chunk) % 4)
    total = 12 + 8 + len(chunk) + len(rest)
    return (struct.pack("<III", magic, version, total)
            + struct.pack("<II", len(chunk), json_type) + chunk + rest)


def _emissive_lava(glb: bytes) -> bytes:
    """*glb* with every lava material (``is_preview_lava``) glowing: its base-colour
    texture is also its emissive texture (the same texture, so its sampler too) at
    ``PREVIEW_LAVA_EMISSIVE``. Returns *glb* unchanged when no textured lava is in it."""
    magic, version, json_type, doc, rest = _glb_json(glb)
    hits = [m for m in doc.get("materials", []) if is_preview_lava(m.get("name"))
            and m.get("pbrMetallicRoughness", {}).get("baseColorTexture") is not None]
    if not hits:
        return glb
    for mat in hits:
        mat["emissiveTexture"] = dict(mat["pbrMetallicRoughness"]["baseColorTexture"])
        mat["emissiveFactor"] = list(PREVIEW_LAVA_EMISSIVE)
    return _glb_pack(magic, version, json_type, doc, rest)


def _nearest_samplers(glb: bytes, names) -> bytes:
    """*glb* with every texture of a material named in *names* sampled by
    ``NEAREST_SAMPLER``; other textures keep the glTF default sampler (trimesh
    writes none). A texture shared with a material not in *names* is copied, so
    only the named materials change. Returns *glb* unchanged when no material
    matches."""
    names = set(names)
    magic, version, json_type, doc, rest = _glb_json(glb)
    mats = doc.get("materials", [])
    textures = doc.get("textures", [])
    refs = [(m.get("name") in names, m.get("pbrMetallicRoughness", {}).get("baseColorTexture"))
            for m in mats]
    hits = [ref for wanted, ref in refs if wanted and ref is not None]
    if not hits:
        return glb
    other = {ref["index"] for wanted, ref in refs if not wanted and ref is not None}
    samplers = doc.setdefault("samplers", [])
    samplers.append(dict(NEAREST_SAMPLER))
    sampler = len(samplers) - 1
    moved: Dict[int, int] = {}
    for ref in hits:
        ti = ref["index"]
        if ti in other:
            if ti not in moved:
                textures.append(dict(textures[ti]))
                moved[ti] = len(textures) - 1
            ti = ref["index"] = moved[ti]
        textures[ti]["sampler"] = sampler
    return _glb_pack(magic, version, json_type, doc, rest)


def _nearest_blends(ter: TerFile, nearest) -> set:
    """The blend materials of *ter* whose first texture is that of a material named in
    *nearest* (pixel art): they sample it, and their second, the same way."""
    first = {}
    for m in ter.materials:
        if m.name in set(nearest):
            for p in m.properties:
                if p.name == PROP_DIFFUSE:
                    first[p.value_s.lower()] = True
    return {m.name for m in ter.materials
            if blend_textures(m) is not None and blend_textures(m)[0].lower() in first}


def _extra_trimesh(v, f, colors, normals):
    """One of ``write_glb``'s extra meshes (the trees' ``vegetation`` node, a Site's, the
    decor's) as a trimesh: float32 vertices and normals, int32 faces, uint8 colours.

    Built once, written once and dropped, so its caches never go stale: they are held
    from the start (step 113). Otherwise trimesh checks them by hashing every array
    (blake2b without ``xxhash``), about 0.1 s for a huge dense zone's trees. The arrays
    written are the same."""
    import numpy as np
    import trimesh

    mesh = trimesh.Trimesh(vertices=np.asarray(v, dtype=np.float32),
                           faces=np.asarray(f, dtype=np.int32), process=False)
    mesh._cache._lock += 1          # Cache.verify returns at once while locked
    mesh.visual._cache._lock += 1
    mesh.vertex_normals = np.asarray(normals, dtype=np.float32)
    mesh.visual.vertex_colors = np.asarray(colors, dtype=np.uint8)
    return mesh


def dds_to_rgb(data: bytes):
    """Decode an uncompressed 32-bit A8R8G8B8 DDS (the format the texture
    providers write) to an (H, W, 3) uint8 RGB array, top row first. Raises
    ``ValueError`` for anything else (compressed or other layouts)."""
    import struct

    import numpy as np

    if len(data) < 128 or data[:4] != b"DDS ":
        raise ValueError("not a DDS file")
    height, width = struct.unpack_from("<II", data, 12)
    bits, rmask, gmask, bmask = struct.unpack_from("<IIII", data, 88)
    if (bits, rmask, gmask, bmask) != (32, 0x00FF0000, 0x0000FF00, 0x000000FF):
        raise ValueError(f"unsupported DDS pixel format ({bits} bpp)")
    body = data[128:128 + width * height * 4]
    if len(body) != width * height * 4:
        raise ValueError("DDS pixel data is truncated")
    bgra = np.frombuffer(body, dtype=np.uint8).reshape(height, width, 4)
    return np.ascontiguousarray(bgra[..., 2::-1])


def dds_alpha(data: bytes):
    """The alpha of an A8R8G8B8 DDS as an (H, W) uint8 array, or ``None`` when it is
    solid (every texel 255) or not that format. A see-through painted liquid's
    (step 421) is the only kind the builders write."""
    import struct

    import numpy as np

    try:
        dds_to_rgb(data)
    except ValueError:
        return None
    height, width = struct.unpack_from("<II", data, 12)
    alpha = np.frombuffer(data[128:128 + width * height * 4], dtype=np.uint8)[3::4]
    return None if alpha.min() == 255 else alpha.reshape(height, width).copy()


# ---------------------------------------------------------------------------
# EQG builder
# ---------------------------------------------------------------------------

class EqgZone:
    """
    Assembles and writes a complete EQG zone archive.

    Usage::

        zone = EqgZone("myzone")
        zone.set_terrain(ter_file)
        zone.set_placement(zon_file)
        zone.add_texture("stone_wall_01.dds", dds_bytes)
        zone.write("output/myzone.eqg")
    """

    def __init__(self, zone_name: str):
        self.zone_name = zone_name.lower()
        self._terrain:   Optional[TerFile] = None
        self._pack_terrain: bool = True   # whether set_terrain is also packed
        self._placement: Optional[ZonFile] = None
        self._textures:  Dict[str, bytes]  = {}
        self._models:    Dict[str, bytes]  = {}   # name → raw TER/MOD bytes
        self.glb_warnings: list = []             # set by write_glb

    # ------------------------------------------------------------------
    # Setters
    # ------------------------------------------------------------------

    def set_terrain(self, ter: TerFile, pack: bool = True) -> "EqgZone":
        """
        Set the terrain mesh.

        If *pack* is True, the terrain is written to the archive as
        `<zone_name>.ter`. Set pack=False when the terrain has already been
        added via add_model() under a custom filename (e.g. ter_<zone>.ter)
        and you only want this handle for GLB export.
        """
        self._terrain = ter
        self._pack_terrain = pack
        return self

    def set_placement(self, zon: ZonFile) -> "EqgZone":
        self._placement = zon
        return self

    def add_texture(self, filename: str, dds_bytes: bytes) -> "EqgZone":
        self._textures[filename.lower()] = dds_bytes
        return self

    def add_model(self, filename: str, ter_bytes: bytes) -> "EqgZone":
        self._models[filename.lower()] = ter_bytes
        return self

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def build_archive(self) -> PfsArchive:
        """Pack everything into a PfsArchive (without writing to disk)."""
        arc = PfsArchive()

        if self._terrain is not None and self._pack_terrain:
            arc.add(f"{self.zone_name}.ter", self._terrain.to_bytes())

        if self._placement is not None:
            arc.add(f"{self.zone_name}.zon", self._placement.to_bytes())

        for fname, data in self._textures.items():
            arc.add(fname, data)

        for fname, data in self._models.items():
            arc.add(fname, data)

        return arc

    def write(self, path: str | Path,
              root: Optional["OutputRoot"] = None) -> Path:
        """Write the .eqg archive to *path*.

        When *root* is given the path is confinement-checked against the
        Output_Directory (``OutsideOutputError`` on an escaping path, before any
        write); when ``None`` the path is used as-is (legacy direct callers).
        """
        out_path = _checked_parent(path, root)
        self.build_archive().write_file(out_path)
        return out_path

    # ------------------------------------------------------------------
    # GLB export (for browser preview)
    # ------------------------------------------------------------------

    def write_glb(self, path: str | Path,
                  material_colors: Optional[Dict[int, tuple]] = None,
                  room_pacing: Optional[list] = None,
                  gates: Optional[list] = None,
                  content: Optional[dict] = None,
                  zone_type: Optional[str] = None,
                  extra: Optional[dict] = None,
                  root: Optional["OutputRoot"] = None,
                  extra_meshes: Optional[list] = None,
                  textures: Optional[Dict[int, bytes]] = None,
                  nearest=None, frames=None) -> Optional[Path]:
        """
        Export the zone terrain as a GLB file for browser preview.

        *textures* optionally maps a material index → its packed DDS bytes.
        With it, the ``terrain`` node holds one primitive per material in use,
        each carrying the TER's UVs and that DDS as its base-colour image
        (placeholder textures spec Req 6); a material whose DDS can't be
        decoded keeps its base colour and is listed in ``self.glb_warnings``.
        Without it the GLB is written exactly as before.

        *nearest* optionally names materials whose texture is pixel art (the
        ``library`` Texture_Mode's, step 224): their textures take
        ``NEAREST_SAMPLER`` in the GLB so a viewer keeps the pixels sharp.
        A lava material (``is_preview_lava``) glows: its texture is also its
        emissive map (step 251). A blend material (step 268) carries both its
        textures (the second in ``extras.blend.texture``) and its weight per
        vertex (``BLEND_ATTRIBUTE``), its textures read from the packed DDS by
        file name; it takes the nearest sampler when the plain material with
        its first texture does. *frames* optionally maps a material name to its
        frame-flip loop (pictures, ms; S-419): its material carries the loop in
        ``extras.frames`` (``_frame_textures``). None of this touches the ``.eqg``.

        *extra_meshes* optionally adds named meshes beside the terrain, each a
        ``(name, vertices (V,3), faces (F,3), vertex_colors (V,4) uint8,
        vertex_normals (V,3))`` tuple (e.g. the trees' ``vegetation`` mesh).
        With any, the GLB is a scene with a ``terrain`` node plus one node per
        extra; with none, the output is the single terrain mesh as before.

        *material_colors* optionally maps a material index → (r,g,b) 0-255 so
        the preview reflects the zone's real palette instead of arbitrary hues.
        The GLB does not carry the actual DDS textures (that would need UV
        unwrap + texture packing); per-material base colour is a faithful,
        lightweight stand-in that shows the intended look.

        *extra* is merged into the companion sidecar exactly as for
        ``write_sidecar`` (e.g. the wilderness advisory keys).

        Requires *trimesh*.  Returns None if trimesh is unavailable or there is
        no terrain data.
        """
        if self._terrain is None:
            return None

        try:
            import numpy as np
            import trimesh
        except ImportError:
            return None

        ter = self._terrain
        if not ter.vertices or not ter.polygons:
            return None

        # Build vertex arrays
        verts = np.array(
            [[v.x, v.y, v.z] for v in ter.vertices], dtype=np.float32
        )
        hidden = {m.index for m in ter.materials if m.name in PREVIEW_HIDDEN}
        faces = np.array(
            [[p.v1, p.v2, p.v3] for p in ter.polygons if p.material not in hidden],
            dtype=np.int32,
        ).reshape(-1, 3)
        normals = np.array(
            [[v.nx, v.ny, v.nz] for v in ter.vertices], dtype=np.float32
        )

        mesh = trimesh.Trimesh(
            vertices=verts,
            faces=faces,
            vertex_normals=normals,
            process=False,
        )

        # Colour each VERTEX by the base colour of the material its polygons
        # use. If material_colors isn't supplied, fall back to distinct hues so
        # materials are at least distinguishable. Per-vertex colours avoid
        # trimesh's face→vertex conversion (needs scipy).
        import colorsys
        n_mats = max(1, len(ter.materials))
        vertex_colors = np.full((len(verts), 4), 180, dtype=np.uint8)
        vertex_colors[:, 3] = 255
        for poly in ter.polygons:
            mat_idx = poly.material if poly.material >= 0 else 0
            if material_colors and mat_idx in material_colors:
                r, g, b = material_colors[mat_idx]
                rgba = [int(r), int(g), int(b), 255]
            else:
                hue = (mat_idx % n_mats) / n_mats
                r, g, b = colorsys.hsv_to_rgb(hue, 0.45, 0.75)
                rgba = [int(r * 255), int(g * 255), int(b * 255), 255]
            for vi in (poly.v1, poly.v2, poly.v3):
                if 0 <= vi < len(verts):
                    vertex_colors[vi] = rgba
        mesh.visual.vertex_colors = vertex_colors

        # Confinement-check (and create the parent of) the GLB path before
        # trimesh writes it; trimesh writes only to this one checked path.
        out_path = _checked_parent(path, root)
        self.glb_warnings = []
        if textures:
            scene = self._textured_terrain_scene(ter, textures, vertex_colors)
            for name, v, f, colors, normals in extra_meshes or []:
                scene.add_geometry(_extra_trimesh(v, f, colors, normals),
                                   node_name=name, geom_name=name)
            glb = scene.export(file_type="glb")
            if nearest:
                glb = _nearest_samplers(glb, set(nearest) | _nearest_blends(ter, nearest))
            glb = _blend_second_textures(
                glb, [m.name for m in ter.materials if blend_textures(m) is not None])
            glb = _frame_textures(glb, frames)
            out_path.write_bytes(_emissive_lava(glb))
        elif extra_meshes:
            scene = trimesh.Scene()
            scene.add_geometry(mesh, node_name="terrain", geom_name="terrain")
            for name, v, f, colors, normals in extra_meshes:
                scene.add_geometry(_extra_trimesh(v, f, colors, normals),
                                   node_name=name, geom_name=name)
            scene.export(str(out_path))
        else:
            mesh.export(str(out_path))

        # Emit a companion .zone.json sidecar carrying lights, regions, and
        # metadata so the browser viewer can render overlays. Named
        # <zone>.zone.json next to the GLB (its parent is already created and
        # confined, so it rides inside the same Output_Directory).
        self._write_glb_sidecar(out_path, room_pacing, gates, content,
                                zone_type, extra=extra, root=root)

        return out_path

    def _textured_terrain_scene(self, ter: TerFile, textures: Dict[int, bytes],
                                vertex_colors):
        """A trimesh Scene whose ``terrain`` node holds one primitive per
        material in use. Each primitive copies its triangles' vertices from
        the TER (a vertex shared by two materials appears in both) with their
        normals and UVs; a decodable DDS becomes its base-colour image, and a
        material without one keeps its base colour as vertex colours."""
        import numpy as np
        import trimesh
        from PIL import Image

        verts = np.array([[v.x, v.y, v.z] for v in ter.vertices], dtype=np.float32)
        normals = np.array([[v.nx, v.ny, v.nz] for v in ter.vertices], dtype=np.float32)
        # trimesh stores V with an OpenGL (bottom-left) origin and writes
        # 1 − v into the glTF, so hand it 1 − v: the GLB then carries the TER's
        # own v. EQ (Direct3D) and glTF both put v = 0 at the image's top row.
        uv = np.array([[v.u, 1.0 - v.v] for v in ter.vertices], dtype=np.float64)
        weight = ter.column("su").astype(np.float32)
        faces = np.array([[p.v1, p.v2, p.v3] for p in ter.polygons], dtype=np.int64)
        mats = np.array([p.material for p in ter.polygons], dtype=np.int64)

        scene = trimesh.Scene()
        scene.graph.update(frame_from=scene.graph.base_frame, frame_to="terrain")
        for mi in sorted(set(mats.tolist())):
            if 0 <= mi < len(ter.materials) and ter.materials[mi].name in PREVIEW_HIDDEN:
                continue
            sub = faces[mats == mi]
            used, inverse = np.unique(sub.ravel(), return_inverse=True)
            mesh = trimesh.Trimesh(vertices=verts[used], faces=inverse.reshape(-1, 3),
                                   vertex_normals=normals[used], process=False)
            name = (ter.materials[mi].name if 0 <= mi < len(ter.materials)
                    else f"material_{mi}")
            image = second = None
            pair = blend_textures(ter.materials[mi]) if 0 <= mi < len(ter.materials) else None
            if pair is not None:
                # Step 268: both textures from the packed DDS, the weight per vertex.
                try:
                    image, second = (Image.fromarray(dds_to_rgb(self._textures[f.lower()]))
                                     for f in pair)
                except Exception:  # noqa: BLE001 — fall back to base colour
                    image = second = None
            elif mi in textures:
                try:
                    image = Image.fromarray(dds_to_rgb(textures[mi]))
                    alpha = dds_alpha(textures[mi]) if name in PREVIEW_WATER else None
                    if alpha is not None:
                        image.putalpha(Image.fromarray(alpha))
                except Exception:  # noqa: BLE001 — fall back to base colour
                    image = None
            if second is not None:
                material = trimesh.visual.material.PBRMaterial(
                    name=name, baseColorTexture=image, emissiveTexture=second,
                    metallicFactor=0.0, roughnessFactor=1.0)
                mesh.visual = trimesh.visual.TextureVisuals(uv=uv[used], material=material)
                mesh.vertex_attributes[BLEND_ATTRIBUTE] = weight[used]
            elif image is not None:
                if name in PREVIEW_WATER:
                    # Step 51: preview-only water. The packed DDS stays the
                    # image; the surface is see-through, glossy and seen
                    # from both sides. The .eqg is untouched.
                    material = trimesh.visual.material.PBRMaterial(
                        name=name, baseColorTexture=image,
                        # A see-through painted liquid (step 421) carries its
                        # own alpha, the one the client blends by.
                        baseColorFactor=[255, 255, 255, 255 if image.mode == "RGBA"
                                         else PREVIEW_WATER_ALPHA],
                        alphaMode="BLEND", doubleSided=True,
                        metallicFactor=0.0, roughnessFactor=PREVIEW_WATER_ROUGHNESS)
                else:
                    material = trimesh.visual.material.PBRMaterial(
                        name=name, baseColorTexture=image,
                        metallicFactor=0.0, roughnessFactor=1.0)
                mesh.visual = trimesh.visual.TextureVisuals(uv=uv[used], material=material)
            else:
                self.glb_warnings.append(f"texture_preview_fallback:{name}")
                mesh.visual.vertex_colors = vertex_colors[used]
            scene.add_geometry(mesh, node_name=f"terrain_{name}", geom_name=name,
                               parent_node_name="terrain")
        return scene

    # ------------------------------------------------------------------
    # Sidecar (.zone.json)
    # ------------------------------------------------------------------

    def _build_sidecar_dict(self, rooms: Optional[list] = None,
                            gates: Optional[list] = None,
                            content: Optional[dict] = None,
                            zone_type: Optional[str] = None,
                            extra: Optional[dict] = None) -> dict:
        """Build the ``<name>.zone.json`` sidecar dict.

        Shared by the GLB-export path (``write_glb`` → ``_write_glb_sidecar``)
        and the standalone writer (``write_sidecar``) so the two can never
        diverge. The advisory pacing/gating data (rooms, gates) and the
        content layer ride in the sidecar, never in the binary. ``extra`` is
        merged in last for pipeline fields (format/warnings/validated/attempts/
        seed) and the ``zone_type`` top-level key.
        """
        ter = self._terrain
        zs = [v.z for v in ter.vertices] if ter else [0]
        xs = [v.x for v in ter.vertices] if ter else [0]
        ys = [v.y for v in ter.vertices] if ter else [0]

        data = {
            "name": self.zone_name,
            "bounds": {
                "min": [min(xs), min(ys), min(zs)],
                "max": [max(xs), max(ys), max(zs)],
            },
            "metrics": {
                "vertices": len(ter.vertices) if ter else 0,
                "polygons": len(ter.polygons) if ter else 0,
                "materials": len(ter.materials) if ter else 0,
            },
            "lights": [],
            "regions": [],
            "rooms": rooms or [],
            "gates": gates or [],
            # Content / semantic layer (dungeon_theme/dungeon_race/
            # elemental_tint — field names unchanged, Req 11.6). The zone type
            # is a separate top-level key. No legacy ``theme`` key (Req 11.1).
            "content": content or {},
            "zone_type": zone_type or "",
        }

        if self._placement is not None:
            for lt in self._placement.lights:
                data["lights"].append({
                    "name": lt.name,
                    "pos": [lt.x, lt.y, lt.z],
                    "color": [lt.r, lt.g, lt.b],
                    "radius": lt.radius,
                })
            for reg in self._placement.regions:
                # Classify by name prefix
                prefix = reg.name.split("_")[0].upper() if "_" in reg.name else ""
                kind = {
                    "AWT": "water", "ALV": "lava", "APK": "pvp",
                    "ATP": "zoneline", "ASL": "ice", "APV": "generic",
                }.get(prefix, "generic")
                data["regions"].append({
                    "name": reg.name,
                    "kind": kind,
                    "center": [reg.center_x, reg.center_y, reg.center_z],
                    "extent": [reg.extend_x, reg.extend_y, reg.extend_z],
                })

        if extra:
            data.update(extra)

        return data

    def write_sidecar(self, path: str | Path, *,
                      rooms: Optional[list] = None,
                      gates: Optional[list] = None,
                      content: Optional[dict] = None,
                      extra: Optional[dict] = None,
                      root: Optional["OutputRoot"] = None) -> Path:
        """Write the ``<name>.zone.json`` sidecar to *path*.

        Standalone writer used by the build path on EVERY build (not only when
        a GLB is exported). Produces the same dict shape as the GLB-export
        sidecar via the shared ``_build_sidecar_dict`` helper, then merges
        *extra* for pipeline fields (format/warnings/validated/attempts/seed)
        and the ``zone_type`` top-level key. When *root* is given the path is
        confinement-checked against the Output_Directory. Returns the written
        path.
        """
        import json

        out_path = _checked_parent(path, root)
        data = self._build_sidecar_dict(
            rooms=rooms, gates=gates, content=content, extra=extra,
        )
        out_path.write_text(json.dumps(data, indent=2))
        return out_path

    def _write_glb_sidecar(self, glb_path: Path, room_pacing: Optional[list] = None,
                           gates: Optional[list] = None,
                           content: Optional[dict] = None,
                           zone_type: Optional[str] = None,
                           extra: Optional[dict] = None,
                           root: Optional["OutputRoot"] = None) -> None:
        """Write a <name>.zone.json next to the GLB with lights/regions/metrics."""
        import json

        data = self._build_sidecar_dict(
            rooms=room_pacing, gates=gates, content=content, zone_type=zone_type,
            extra=extra,
        )

        sidecar = glb_path.with_suffix("")  # strip .glb
        sidecar = sidecar.with_suffix(".zone.json")
        sidecar = _checked_parent(sidecar, root)
        sidecar.write_text(json.dumps(data, indent=2))

    def __repr__(self) -> str:
        return (
            f"EqgZone({self.zone_name!r}, "
            f"terrain={'yes' if self._terrain else 'no'}, "
            f"textures={len(self._textures)})"
        )
