"""Painted lava (S-419, P-5-85): the texture pack has no lava picture, so a lava pool's
sheet (``liquid_lava``) and a wilderness's lava ground (``wild_lava``) are painted instead
of drawn as a labelled placeholder: the ground by the ``lava`` family, the pool (since
2026-12-15, step 421) by the painted liquid ``lava``, that family's heavy fire with crust
spots that come and go over the whole texture.

The painter is held to the stone painters' contract (``tests/test_painters.py``): it
wraps, it carries fine detail and it is the same in any process; and it reads as lava:
glowing red-to-yellow veins over a molten body, in the pack's water style (its 64 px
repeat, drawn sharp), as stock EverQuest's lava is a swirl of hot veins.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

import generators.textures.painters.natural  # noqa: F401  (registers lava)
from ai.expand import plan_to_spec
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from generators.builder import ZoneBuilder
from generators.textures.base import TextureSpec
from generators.textures.dds import dds_to_rgb, rgba_to_dds
from generators.textures.factory import generate_with_mode, get_provider, texture_mode
from generators.textures.painters import PAINTERS, paint, seed_for
from generators.textures.placeholder import placeholder_dds
from generators.textures.procedural import painted_frames, painted_rgb
from generators.textures.recipes import PAINTED, frame_count, frame_ms, painted
from tests.test_painters import _lum, edge_energy

#: Each painted material with the colour its build gives it (``semantics.LAVA_COLOR``,
#: ``styles/biomes.json``'s lava).
LAVA = {"liquid_lava": ((226, 92, 24), "liquid"), "wild_lava": ((196, 72, 28), "ground")}


@pytest.fixture(scope="module")
def images():
    return {name: painted_rgb(name, colour) for name, (colour, _) in LAVA.items()}


def test_lava_is_a_registered_painter_and_both_lavas_use_it():
    assert "lava" in PAINTERS
    # Besides the lava ground, only the painted liquids (step 421) have painter recipes;
    # the pool's lava is one of them, drawn over the lava family's heavy fire.
    assert {n for n in PAINTED if painted(n).family != "liquid"} == {"wild_lava"}
    assert painted("wild_lava").family == "lava"
    assert painted("liquid_lava").family == "liquid" and painted("liquid_lava").params == {"kind": "lava"}
    assert painted("liquid_water") is None and painted("gnoll_temple_wall") is None


@pytest.mark.parametrize("name", sorted(LAVA))
def test_shape_wrap_and_detail(images, name):
    img = images[name]
    assert img.shape == (256, 256, 3) and img.dtype == np.uint8
    lum = _lum(img)
    for arr in (lum, lum.T):
        # The pack's water seam is no sharper than its busiest row of pixels, and so
        # is lava's, drawn from it.
        rows = np.abs(np.diff(arr, axis=0)).mean(axis=1)
        wrap = np.abs(arr[-1] - arr[0]).mean()
        assert wrap <= rows.max(), (name, wrap, rows.max())
    assert edge_energy(img) >= 0.02


@pytest.mark.parametrize("name", sorted(LAVA))
def test_it_reads_as_lava(images, name):
    """Hot veins show on every lava: a bright, warm share (red over green over blue)
    with a yellow-white core, and the whole tile warm."""
    img = images[name]
    lum = _lum(img)
    bright = img[lum > 0.35].astype(float)
    assert len(bright) > 0.05 * lum.size, name
    r, g, b = bright.mean(0)
    assert r > g > b, (name, r, g, b)
    assert (img.reshape(-1, 3).astype(int).sum(1) > 560).any(), name    # vein core
    r, g, b = img.reshape(-1, 3).mean(0)
    assert r > 2 * g and g > b, (name, r, g, b)


def test_the_pool_shows_more_melt_than_the_ground(images):
    """The pool's open sheet is mostly melt; the wilderness ground is mostly cooled skin."""
    melt = {n: (_lum(img) > 0.35).mean() for n, img in images.items()}
    skin = {n: (_lum(img) < 0.1).mean() for n, img in images.items()}
    assert melt["liquid_lava"] > 0.3 > melt["wild_lava"], melt
    assert skin["wild_lava"] > 0.3 > skin["liquid_lava"], skin


@pytest.mark.parametrize("name", ["wild_lava"])
def test_it_keeps_the_packs_liquid_scale(images, name):
    """Lava sits beside the pack's water and slime (``floor_ground_water``): its
    picture repeats at the water's 64 px, and the preview draws it sharp, as it does
    the pack's pictures."""
    from generators.builder import pixel_art
    from generators.textures.library import load_png

    period = load_png("floor_ground_water").shape[0]
    img = images[name]
    assert (np.roll(img, period, axis=0) == img).all()
    assert (np.roll(img, period, axis=1) == img).all()
    assert pixel_art(name, "procedural") and not pixel_art(name, "placeholder")
    assert not pixel_art("gnoll_temple_wall", "procedural")


def test_colour_follows_the_base():
    params = PAINTED["wild_lava"].params
    red = paint("lava", params, (226, 92, 24), 3).reshape(-1, 3).mean(0)
    green = paint("lava", params, (60, 200, 40), 3).reshape(-1, 3).mean(0)
    assert red[0] > green[0] and green[1] > red[1]


def test_default_and_library_modes_paint_lava(no_api_keys, monkeypatch):
    """The pool's lava is the accepted pack's by default since step 503 task 2; ours is what
    ``library`` draws, and the ground's in both."""
    for mode in ("", "library"):
        if mode:
            monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", mode)
        for name, (colour, surface_class) in LAVA.items():
            if not mode and name == "liquid_lava":
                assert generate_with_mode(TextureSpec(name=name, base_color=colour,
                                                      surface_class=surface_class))[1] == "pack"
                continue
            assert get_provider(surface_class=surface_class, name=name).name == "procedural"
            spec = TextureSpec(name=name, base_color=colour, surface_class=surface_class)
            data, got = generate_with_mode(spec)
            assert got == "procedural"
            assert data == rgba_to_dds(painted_rgb(name, colour))
            assert data != placeholder_dds(name, colour, surface_class)


def test_procedural_mode_paints_lava_and_placeholder_mode_keeps_its_label(no_api_keys,
                                                                          monkeypatch):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    for name, (colour, surface_class) in LAVA.items():
        spec = TextureSpec(name=name, base_color=colour, surface_class=surface_class)
        assert generate_with_mode(spec)[0] == rgba_to_dds(painted_rgb(name, colour))
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    for name, (colour, surface_class) in LAVA.items():
        assert get_provider(surface_class=surface_class, name=name).name == "placeholder"


@pytest.mark.parametrize("name", sorted(LAVA))
def test_the_loop_churns_and_closes(images, name):
    """Stock lava flips frames, so painted lava is a loop of ``frame_count`` pictures: the
    first is the still, each keeps the pack's 64 px repeat, each differs from the next
    a little (a churn, not a cut), and the last leads back to the first as gently."""
    frames = painted_frames(name, LAVA[name][0])
    n = frame_count(name)
    assert len(frames) == n >= 4
    assert np.array_equal(frames[0], images[name])
    lums = [_lum(f) for f in frames]
    steps = [np.abs(lums[k] - lums[(k + 1) % n]).mean() for k in range(n)]
    assert all(0.005 < d < 0.2 for d in steps), steps
    assert len({f.tobytes() for f in frames}) == n
    # The ground keeps the pack's 64 px repeat; the pool's crust spots are scattered over
    # the whole texture, so it repeats only at its own edge.
    step = 64 if name == "wild_lava" else 256
    for f in frames:
        assert (np.roll(f, step, axis=0) == f).all() and (np.roll(f, step, axis=1) == f).all()


def test_the_bytes_are_the_same_in_a_fresh_process(images):
    code = ("import hashlib; from generators.textures.procedural import painted_frames, painted_rgb; "
            "print(hashlib.sha256(painted_rgb('liquid_lava', (226, 92, 24)).tobytes()).hexdigest())")
    runs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                           cwd=Path(__file__).resolve().parent.parent,
                           env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip()
            for seed in ("1", "2")}
    assert runs == {hashlib.sha256(images["liquid_lava"].tobytes()).hexdigest()}


def test_a_lava_forge_packs_painted_lava_and_names_its_family(tmp_path, no_api_keys):
    """A build's lava pool (no shared build has one: ``test_glb_textures`` builds this
    plan with a GLB and compares two builds, so it can't be reused): the ``.eqg`` packs the
    painted lava, and the sidecar lists it as ``procedural``, family ``liquid``. Built in
    ``procedural`` mode: by default the accepted pack's lava is drawn (step 503 task 2)."""
    plan = ZonePlan(name="lavat", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()
    spec = plan_to_spec(plan, seed=1)
    with texture_mode("procedural"):
        result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    lava = [e for e in side["textures"] if e["material"] == "liquid_lava"]
    assert len(lava) == 1 and lava[0]["texture_mode"] == "procedural"
    assert lava[0]["texture_family"] == "liquid"
    arc = PfsArchive.from_file(result.eqg_path)
    packed = dds_to_rgb(arc.get(lava[0]["texture"]))
    colour = spec.materials["liquid_lava"].color
    assert np.array_equal(packed, painted_rgb("liquid_lava", colour))
    # The loop (S-419): the other frames beside it and the list the client reads.
    n, ms = frame_count("liquid_lava"), frame_ms("liquid_lava")
    assert lava[0]["frames"] == n == 16 and lava[0]["frame_ms"] == ms
    stem = lava[0]["texture"][:-4]
    files = [f"{stem}.dds"] + [f"{stem}_f{k:02d}.dds" for k in range(1, n)]
    assert arc.get(f"{stem}.txt").decode("ascii").split() == [str(n), str(ms), *files]
    for rgb, fname in zip(painted_frames("liquid_lava", colour), files):
        assert np.array_equal(dds_to_rgb(arc.get(fname)), rgb), fname
    assert not [e for e in side["textures"] if "frames" in e and e["material"] != "liquid_lava"]


def test_placeholder_mode_packs_no_loop(tmp_path, no_api_keys, monkeypatch):
    """A labelled lava placeholder stands still: no frames, no list."""
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    plan = ZonePlan(name="lavap", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()
    result = ZoneBuilder(plan_to_spec(plan, seed=1)).build(output_dir=tmp_path, write_glb=False)
    names = PfsArchive.from_file(result.eqg_path).list_files()
    assert not [n for n in names if n.endswith(".txt") or "_f0" in n], names
