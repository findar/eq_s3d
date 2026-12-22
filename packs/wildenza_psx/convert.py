"""
Turn Wildenza's downloaded .glb files into the ones this pack holds (run once; the results are committed).

    python convert.py <source.glb> <out folder> [--split] [--prefix NAME_]

Two things change, nothing else:

- Some of the files draw their picture as glow (black base colour, the picture as the emissive
  texture), which the pack loader doesn't read. The picture becomes the base colour, and the glow
  goes.
- Each object is stood on its own origin (centred, its foot at 0), its node transform baked in:
  the files keep the place each object had in the author's scene, often metres from the origin.
  ``--split`` writes each object of a file that holds many as its own file.

Each written file holds one mesh: its triangles, normals, texture coordinates and picture as they were.
"""
import argparse
from pathlib import Path

import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals


def unglow(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    vis = mesh.visual
    mat = getattr(vis, "material", None)
    if isinstance(vis, TextureVisuals) and isinstance(mat, PBRMaterial):
        picture = mat.baseColorTexture or mat.emissiveTexture
        mesh.visual = TextureVisuals(uv=vis.uv, material=PBRMaterial(
            name=mat.name, baseColorTexture=picture, baseColorFactor=[255, 255, 255, 255],
            metallicFactor=0.0, roughnessFactor=1.0, doubleSided=mat.doubleSided,
            alphaMode=mat.alphaMode, alphaCutoff=mat.alphaCutoff))
    return mesh


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--split", action="store_true")
    ap.add_argument("--prefix", default="")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    scene = trimesh.load(a.source, force="scene")
    assert isinstance(scene, trimesh.Scene)
    if not a.split:
        meshes = []
        for node in scene.graph.nodes_geometry:
            transform, geom = scene.graph[node]
            m = scene.geometry[geom].copy()
            m.apply_transform(transform)
            meshes.append(unglow(m))
        lo = np.min([m.bounds[0] for m in meshes], 0); hi = np.max([m.bounds[1] for m in meshes], 0)
        for m in meshes:
            m.apply_translation([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])
        (a.out / a.source.name).write_bytes(trimesh.Scene(meshes).export(file_type="glb"))
        return
    for node in scene.graph.nodes_geometry:
        transform, geom = scene.graph[node]
        m = scene.geometry[geom].copy()
        m.apply_transform(transform)
        lo, hi = m.bounds
        m.apply_translation([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])   # glTF is Y up
        name = a.prefix + str(node).replace(" ", "_").replace(".", "_")
        (a.out / f"{name}.glb").write_bytes(trimesh.Scene([unglow(m)]).export(file_type="glb"))
        print(name)


if __name__ == "__main__":
    main()
