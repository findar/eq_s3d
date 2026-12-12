"""Painted lava (S-419, P-5-85): the texture pack has no lava picture, so a lava pool's
sheet (``liquid_lava``) and a wilderness's lava ground (``wild_lava``) are painted by the
``lava`` family instead of drawn as a labelled placeholder.

The painter is held to the stone painters' contract (``tests/test_painters.py``): it
wraps, it carries fine detail and it is the same in any process; and it reads as lava:
most of it dark crust, with a bright, red-to-yellow melt.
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
from core.eqg import dds_to_rgb
from core.pfs import PfsArchive
from generators.builder import ZoneBuilder
from generators.textures.base import TextureSpec
from generators.textures.dds import rgba_to_dds
from generators.textures.factory import generate_with_mode, get_provider
from generators.textures.painters import PAINTERS, paint, seed_for
from generators.textures.placeholder import placeholder_dds
from generators.textures.procedural import painted_rgb
from generators.textures.recipes import PAINTED, painted
from tests.test_painters import _lum, edge_energy

#: Each painted material with the colour its build gives it (``semantics.LAVA_COLOR``,
#: ``styles/biomes.json``'s lava).
LAVA = {"liquid_lava": ((226, 92, 24), "liquid"), "wild_lava": ((196, 72, 28), "ground")}


@pytest.fixture(scope="module")
def images():
    return {name: painted_rgb(name, colour) for name, (colour, _) in LAVA.items()}


def test_lava_is_a_registered_painter_and_both_lavas_use_it():
    assert "lava" in PAINTERS
    assert set(PAINTED) == set(LAVA)
    assert {painted(n).family for n in LAVA} == {"lava"}
    assert painted("liquid_water") is None and painted("gnoll_temple_wall") is None


@pytest.mark.parametrize("name", sorted(LAVA))
def test_shape_wrap_and_detail(images, name):
    img = images[name]
    assert img.shape == (256, 256, 3) and img.dtype == np.uint8
    lum = _lum(img)
    for arr in (lum, lum.T):
        inner = np.abs(np.diff(arr, axis=0)).mean()
        wrap = np.abs(arr[-1] - arr[0]).mean()
        assert wrap <= 1.5 * inner, (name, wrap, inner)
    assert edge_energy(img) >= 0.02


@pytest.mark.parametrize("name", sorted(LAVA))
def test_it_reads_as_lava(images, name):
    """Crust and melt both show: a dark share and a bright, warm share (red over green
    over blue), and the pool's open sheet shows more melt than the crusted ground."""
    lum = _lum(images[name])
    assert (lum < 0.1).mean() > 0.2, name
    bright = images[name][lum > 0.35].astype(float)
    assert len(bright) > 0.1 * lum.size, name
    r, g, b = bright.mean(0)
    assert r > g > b, (name, r, g, b)


def test_the_pool_shows_more_melt_than_the_ground(images):
    melt = {n: (_lum(img) > 0.35).mean() for n, img in images.items()}
    assert melt["liquid_lava"] > melt["wild_lava"], melt


def test_colour_follows_the_base():
    params = PAINTED["liquid_lava"].params
    red = paint("lava", params, (226, 92, 24), 3).reshape(-1, 3).mean(0)
    green = paint("lava", params, (60, 200, 40), 3).reshape(-1, 3).mean(0)
    assert red[0] > green[0] and green[1] > red[1]


def test_default_and_library_modes_paint_lava(no_api_keys, monkeypatch):
    for mode in ("", "library"):
        if mode:
            monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", mode)
        for name, (colour, surface_class) in LAVA.items():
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


def test_the_bytes_are_the_same_in_a_fresh_process(images):
    code = ("import hashlib; from generators.textures.procedural import painted_rgb; "
            "print(hashlib.sha256(painted_rgb('liquid_lava', (226, 92, 24)).tobytes()).hexdigest())")
    runs = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                           cwd=Path(__file__).resolve().parent.parent,
                           env={**os.environ, "PYTHONHASHSEED": seed}).stdout.strip()
            for seed in ("1", "2")}
    assert runs == {hashlib.sha256(images["liquid_lava"].tobytes()).hexdigest()}


def test_a_lava_forge_packs_painted_lava_and_names_its_family(tmp_path, no_api_keys):
    """A build's lava pool (no shared build has one: ``test_glb_textures`` builds this
    plan with a GLB and compares two builds, so it can't be reused): the ``.eqg`` packs the
    painted lava, and the sidecar lists it as ``procedural``, family ``lava``."""
    plan = ZonePlan(name="lavat", zone_type="dungeon", dungeon_theme="lava_forge",
                    room_count=10, layout="graph").validate()
    spec = plan_to_spec(plan, seed=1)
    result = ZoneBuilder(spec).build(output_dir=tmp_path, write_glb=False)
    side = json.loads(result.sidecar_path.read_text(encoding="utf-8"))
    lava = [e for e in side["textures"] if e["material"] == "liquid_lava"]
    assert len(lava) == 1 and lava[0]["texture_mode"] == "procedural"
    assert lava[0]["texture_family"] == "lava"
    packed = dds_to_rgb(PfsArchive.from_file(result.eqg_path).get(lava[0]["texture"]))
    assert np.array_equal(packed, painted_rgb("liquid_lava", spec.materials["liquid_lava"].color))
