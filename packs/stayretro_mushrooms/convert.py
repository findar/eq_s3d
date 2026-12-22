"""
Turn Stay Retro's PS1 Mushroom Asset Pack into the .glb files this pack holds (run once; the results
are committed).

The download has FBX files only, with no link to their pictures. First, with assimp
(``apt install assimp-utils``), each FBX becomes a .glb, as it is::

    assimp export Mushroom1_SM.fbx Mushroom1_SM.glb -fglb2

then::

    python convert.py <those .glb files' folder> <the download's Textures folder> <this folder>

gives each mesh its picture (MushroomCluster_T.png for the cluster, Mushrooms_T.png for the rest),
cut from 1024 to 256 pixels a side with nearest-neighbour sampling for the game's small textures,
and stands it on its own origin (centred, its foot at 0). Triangles and texture coordinates are as
they were.
"""
import sys
from pathlib import Path

import trimesh
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals

SIDE = 256


def main() -> None:
    src, textures, out = map(Path, sys.argv[1:4])
    pictures = {name: Image.open(textures / name).convert("RGBA").resize((SIDE, SIDE), Image.Resampling.NEAREST)
                for name in ("Mushrooms_T.png", "MushroomCluster_T.png")}
    for f in sorted(src.glob("*.glb")):
        m = trimesh.load(f, force="mesh")
        assert isinstance(m, trimesh.Trimesh) and isinstance(m.visual, TextureVisuals)
        picture = pictures["MushroomCluster_T.png" if "Cluster" in f.name else "Mushrooms_T.png"]
        m.visual = TextureVisuals(uv=m.visual.uv, material=PBRMaterial(
            name=f.stem, baseColorTexture=picture, baseColorFactor=[255, 255, 255, 255],
            metallicFactor=0.0, roughnessFactor=1.0))
        lo, hi = m.bounds
        m.apply_translation([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])
        (out / f.name).write_bytes(trimesh.Scene([m]).export(file_type="glb"))
        print(f.name)


if __name__ == "__main__":
    main()
