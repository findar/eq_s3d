"""Conformance and the recipe texture mode (interesting textures spec task 6,
Req 4.4, 5, 7; property Y5).

Recipe textures are graded into the theme's classic Look_Stats band (except a
family's listed exemptions); dungeon and city builds draw them by default and
record family and Look_Stats; placeholder still works by override;
wilderness surfaces and trees are as in step 3; and procedural textures are
the same in any process.
"""

import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st

import generators.textures.painters.natural  # noqa: F401
from ai.expand import plan_to_spec
from generators.textures.matched import carve, layout, matched_of
from ai.schema import ZonePlan
from core.pfs import PfsArchive
from generators.builder import ZoneBuilder, paint_name
from generators.textures import factory
from generators.textures.base import TextureProvider, TextureSpec
from generators.textures.conformance import (
    EXEMPT, LOOK_KEYS, grade, look_band, look_stats, out_of_band, theme_for)
from generators.textures.dds import dds_to_rgb
from generators.textures.painters import paint, seed_for
from generators.textures.library import pick as library_pick
from generators.textures.placeholder import placeholder_dds
from generators.textures.procedural import ProceduralProvider, RecipeProvider, with_mean
from generators.textures.recipes import load_recipes, painted, plain_rock, resolve
from generators.textures.sheet import inside_shade
from tests.pbt_helpers import scaled

FAMILIES = sorted(load_recipes().families)


def _saturation(c):
    return (max(c) - min(c)) / max(max(c), 1)


# Tinted, earthy base colours, like every palette colour: today's palettes run
# from saturation 0.09 (city floor (130, 125, 118)) to 0.31 (lava forge wall
# (104, 82, 72)); the strategy allows 0.08-0.6. A neutral grey base has no hue
# to saturate, and near-pure neon primaries saturate past the band when their
# one bright channel clips; Req 5.1 lets a base colour outside the band keep
# that statistic (the neutral case is tested below).
COLOURS = st.tuples(*(st.integers(30, 220),) * 3).filter(
    lambda c: 0.08 <= _saturation(c) <= 0.6)


@settings(max_examples=scaled(40), deadline=None)
@given(family=st.sampled_from([f for f in FAMILIES if f not in EXEMPT]),
       theme=st.sampled_from(["dungeon", "city"]),
       colour=COLOURS, seed=st.integers(0, 2**31 - 1))
def test_y5_graded_textures_lie_in_the_classic_band(family, theme, colour, seed):
    params = load_recipes().families[family]
    stats = look_stats(grade(paint(family, params, colour, seed), theme, family))
    assert list(out_of_band(stats, theme, family)) == [], (family, theme, colour, stats)


def _palette_colours(family):
    """The base colours the recipes actually give an exempt family."""
    from generators import semantics
    pals = {**semantics._THEME_PALETTES, **semantics._TINT_PALETTES}
    out = []
    for key, pal in pals.items():
        for surface, (colour, _) in pal.items():
            r = resolve(f"{key}_{surface}")
            if r and r.family == family:
                out.append((key, colour))
    if family == "sky":
        out.append(("city", (120, 140, 170)))    # layout's city ceiling palette
    for e in load_recipes().entries:             # a recipe that sets its own colour
        colour = dict(e.params).get("color")     # (the kept marbles) keeps it
        if e.family == family and colour is not None:
            out.append((e.value, tuple(colour)))
    return out


@pytest.mark.parametrize("family", sorted(EXEMPT))
def test_y5_exempt_families_in_band_on_their_own_colours(family):
    """An exempt statistic is set by the material's own colour (pale ice, sky
    blue); on those colours every other statistic is in the band."""
    cases = _palette_colours(family)
    assert cases
    for key, colour in cases:
        theme = theme_for(key)
        rgb = grade(paint(family, load_recipes().families[family], colour, 1), theme, family)
        assert list(out_of_band(look_stats(rgb), theme, family)) == [], (key, colour)


def test_grading_moves_toward_the_classic_median():
    """A pale, grey texture comes out darker and more saturated, nearer the
    dungeon median than it went in."""
    params = load_recipes().families["dressed_stone"]
    raw = paint("dressed_stone", params, (170, 165, 160), 3)
    before, after = look_stats(raw), look_stats(grade(raw, "dungeon", "dressed_stone"))
    band = look_band("dungeon")
    for key in ("lum_mean", "saturation"):
        assert abs(after[key] - band[key]["p50"]) < abs(before[key] - band[key]["p50"])


def test_a_neutral_base_stays_neutral():
    """Req 5.1's base-colour exception: grading can't invent a hue, so a grey
    base keeps saturation 0 while its brightness and contrast are graded."""
    raw = paint("brick", load_recipes().families["brick"], (30, 30, 30), 1)
    stats = look_stats(grade(raw, "dungeon", "brick"))
    assert stats["saturation"] == 0
    assert list(out_of_band(stats, "dungeon", "brick")) == ["saturation"]


def test_exempt_families_keep_their_exempt_statistics():
    raw = paint("sky", load_recipes().families["sky"], (120, 140, 170), 5)
    assert np.array_equal(grade(raw, "city", "sky"), raw)
    assert set(EXEMPT) <= set(FAMILIES)


@pytest.mark.parametrize("name, theme", [("city_wall", "city"), ("city", "city"),
                                         ("gnoll_temple_wall", "dungeon"),
                                         ("dungeon_floor", "dungeon")])
def test_theme_for(name, theme):
    assert theme_for(name.rpartition("_")[0] or name) == theme


# ---------------------------------------------------------------------------
# Builds
# ---------------------------------------------------------------------------

SPECS = {
    "dungeon": lambda: plan_to_spec(ZonePlan(
        name="conf", room_count=8, dungeon_theme="temple", dungeon_race="gnoll"), seed=7),
    "city": lambda: plan_to_spec(ZonePlan(name="conf", zone_type="city"), seed=7),
    "wilderness": lambda: plan_to_spec(ZonePlan(name="conf", zone_type="wilderness"), seed=7,
                                       edges={"N": "zoneline", "E": "river"}),
}


def _build(tmp_path, kind, sub="a"):
    spec = SPECS[kind]()
    r = ZoneBuilder(spec).build(output_dir=tmp_path / f"{kind}_{sub}", write_glb=False)
    side = json.loads(r.sidecar_path.read_text(encoding="utf-8"))
    return spec, PfsArchive.from_file(r.eqg_path), side


@pytest.mark.parametrize("kind", ["dungeon", "city"])
def test_room_graph_builds_draw_recipe_textures_under_recipe(tmp_path, no_api_keys, monkeypatch, kind):
    # S-241: the default draws rooms from the library; Recipe (``procedural``) still paints them.
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    spec, arc, side = _build(tmp_path, kind)
    # Room surfaces; a pool's liquid (step 328) is no recipe's.
    room = [e for e in side["textures"] if e["surface_class"] in ("floor", "wall", "ceiling")]
    assert room
    for e in room:
        recipe = resolve(e["material"])
        assert e["texture_mode"] == "procedural" and e["texture_family"] == recipe.family
        rgb = dds_to_rgb(arc.get(e["texture"]))
        stats = look_stats(rgb)
        assert e["look_stats"] == {k: round(v, 4) for k, v in stats.items()}
        if plain_rock(e["material"]) != e["material"]:      # a rock passage's dark copy
            light = dds_to_rgb(arc.get(spec.materials[plain_rock(e["material"])].texture))
            assert np.array_equal(rgb, np.rint(light * inside_shade()))
            continue
        assert list(out_of_band(stats, theme_for(e["texture_set"]), recipe.family)) == []
        if factory.cut_frame_wall(e["material"]):
            continue    # cut from its wall (a long passage's frames, step 497): no recipe's paint
        colour = spec.materials[e["material"]].color
        matched = matched_of(e["material"])
        # A wall's matched tile (its frieze or panel, Dec 19) is its wall's picture, carved.
        name = matched[0] if matched else e["material"]
        mean = recipe.params.get("mean")     # a picked colour (S-500) is painted and kept
        want = grade(paint(recipe.family, recipe.params, mean or colour, seed_for(name)),
                     theme_for(name.rpartition("_")[0]), recipe.family)
        if mean:
            want = with_mean(want, mean)
        if matched:
            want = carve(want, matched[1], recipe.params[matched[1]], layout(want))
        assert np.array_equal(rgb, want)


def test_wilderness_surfaces_and_trees_are_as_in_step_3(tmp_path, no_api_keys, monkeypatch):
    spec, arc, side = _build(tmp_path, "wilderness", "default")
    for e in side["textures"]:
        if e["surface_class"]:
            # S-219: the texture library draws what it has a texture for.
            colour = spec.materials[e["material"]].color
            # Step 420: open water is painted as its zone's liquid, before any library water.
            drawn = paint_name(e["material"], e["texture"])
            if drawn != e["material"]:
                assert e["texture_mode"] == "procedural" and e["texture_family"] == "liquid"
                continue
            if library_pick(e["material"], e["surface_class"]):
                assert e["texture_mode"] == "library" and "texture_family" not in e
                continue
            # S-419: lava, which the pack lacks, is painted.
            if painted(e["material"]):
                assert e["texture_mode"] == "procedural" and e["texture_family"] == "lava"
                continue
            assert e["texture_mode"] == "placeholder" and "texture_family" not in e
            assert arc.get(e["texture"]) == placeholder_dds(e["material"], colour, e["surface_class"])
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
    _, noise_arc, _ = _build(tmp_path, "wilderness", "procedural")
    for e in side["textures"]:
        if e["texture_mode"] == "vegetation":
            assert arc.get(e["texture"]) == noise_arc.get(e["texture"])


def test_placeholder_override_still_draws_placeholders(tmp_path, no_api_keys, monkeypatch):
    monkeypatch.setenv("EQ_S3D_TEXTURE_PROVIDER", "placeholder")
    _, _, side = _build(tmp_path, "dungeon")
    assert {e["texture_mode"] for e in side["textures"]} == {"placeholder"}


def test_a_failing_provider_falls_back_to_the_recipe_or_noise(monkeypatch):
    """A provider that can't draw never stops a build: a room surface with a recipe takes it,
    anything else the layered noise."""
    class Broken(TextureProvider):
        name = "broken"

        def available(self):
            return True

        def generate(self, spec):
            raise RuntimeError("no picture")

    monkeypatch.setattr(factory, "_forced", Broken())
    wall = TextureSpec(name="gnoll_temple_wall", base_color=(135, 122, 100), surface_class="wall")
    bark = TextureSpec(name="veg_broadleaf_bark", base_color=(90, 70, 50))
    assert factory.generate_with_mode(wall) == (RecipeProvider().generate(wall), "procedural")
    assert factory.generate_with_mode(bark) == (ProceduralProvider().generate(bark), "procedural")


def test_unresolvable_names_fall_back_to_noise():
    spec = TextureSpec(name="wild_plains", base_color=(104, 132, 70), surface_class="ground")
    assert RecipeProvider().generate(spec) == ProceduralProvider().generate(spec)


def test_procedural_textures_are_the_same_in_a_fresh_process():
    """Req 4.4: recipe textures and the unseeded noise path (formerly seeded
    by the salted ``hash()``) give the same bytes under another hash seed."""
    cases = [("gnoll_temple_wall", (135, 122, 100), "wall"),
             ("city_ceiling", (120, 140, 170), "ceiling")]
    noise = ("wild_plains", (104, 132, 70), "")

    def digests():
        out = [hashlib.sha256(RecipeProvider().generate(
            TextureSpec(name=n, base_color=c, surface_class=s))).hexdigest() for n, c, s in cases]
        out.append(hashlib.sha256(ProceduralProvider().generate(
            TextureSpec(name=noise[0], base_color=noise[1]))).hexdigest())
        return out

    code = (
        "import hashlib\n"
        "from generators.textures.base import TextureSpec\n"
        "from generators.textures.procedural import ProceduralProvider, RecipeProvider\n"
        f"for n, c, s in {cases!r}:\n"
        "    print(hashlib.sha256(RecipeProvider().generate(TextureSpec(name=n, base_color=c, surface_class=s))).hexdigest())\n"
        f"print(hashlib.sha256(ProceduralProvider().generate(TextureSpec(name={noise[0]!r}, base_color={noise[1]!r}))).hexdigest())\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         check=True, env={**os.environ, "PYTHONHASHSEED": "99"})
    assert out.stdout.split() == digests()


# ---------------------------------------------------------------------------
# Task 10: recipe textures add at most 2 s (Req 8, Y7)
# ---------------------------------------------------------------------------

TEXTURE_BUDGET_S = 2.0
#: What ``_reference_s`` reads on the idle machine (Ryzen 5 3600): the highest of 21
#: quiet readings (0.67 to 0.75), so that an idle machine's builds are not scaled at all.
REFERENCE_QUIET_S = 0.75


def _reference_s():
    """CPU time of a fixed piece of work that touches no build code: half interpreter, half
    big-array numpy, the mix a build is. It reads how far a CPU second stretches right now."""
    import time

    a = np.random.default_rng(0).random((2048, 1024))
    t0 = time.process_time()
    counts = {}
    for i in range(1_500_000):
        counts[i & 1023] = counts.get(i & 1023, 0) + i * 3 % 7
    x = a
    for _ in range(8):
        x = np.sqrt(x * 0.9 + a[::-1] * 0.1)
        x = np.floor(x * 7) / 7 + a * 0.3
    return time.process_time() - t0


def _drawing_s(spec, out, monkeypatch):
    """CPU seconds one painted build (EQG + GLB) of a copy of ``spec`` spends drawing its
    textures, the texture caches cleared: the time inside ``factory.generate_with_mode``,
    a picture drawn for another one (a wall read for its frame) counted once."""
    import copy
    import time

    import generators.textures.factory as factory

    real = factory.generate_with_mode
    depth, seconds = 0, 0.0

    def timed(texture):
        nonlocal depth, seconds
        depth += 1
        t0 = time.process_time()
        try:
            return real(texture)
        finally:
            depth -= 1
            if not depth:
                seconds += time.process_time() - t0

    factory._cache.clear()
    factory._walls.clear()
    with monkeypatch.context() as patch:
        patch.setenv("EQ_S3D_TEXTURE_PROVIDER", "procedural")
        patch.setattr(factory, "generate_with_mode", timed)
        ZoneBuilder(copy.deepcopy(spec)).build(output_dir=out)
    assert seconds > 0, "the build drew no texture through the factory"
    return seconds


@pytest.mark.slow
@pytest.mark.timed
def test_y7_recipe_textures_add_at_most_2s(tmp_path, no_api_keys, monkeypatch):
    """What a 30-room themed dungeon (EQG + GLB) in the recipe mode spends drawing its
    textures, in CPU time: warmed, the median of three. The drawing alone is timed, not the
    difference from a placeholder build, which paints pictures of its own (the wall joints
    the laid pillars read), so that difference hides part of the drawing.

    CPU time still moves with the machine's load: a worker on the same core's other hardware
    thread stretches every CPU second by about half (P-9-46). So each build is divided by the
    stretch of the fixed reference work timed just before and after it, never by less than 1:
    on an idle machine the budget is plain seconds."""
    spec = plan_to_spec(ZonePlan(
        name="tbig", room_count=30, dungeon_theme="temple", dungeon_race="gnoll"), seed=7)
    _drawing_s(spec, tmp_path / "warm", monkeypatch)
    raw, quiet = [], []
    refs = [_reference_s()]
    for k in range(3):
        raw.append(_drawing_s(spec, tmp_path / f"painted{k}", monkeypatch))
        refs.append(_reference_s())
        stretch = max(1.0, (refs[-2] + refs[-1]) / 2 / REFERENCE_QUIET_S)
        quiet.append(raw[-1] / stretch)
    drawing = float(np.median(quiet))
    report = (
        f"recipe textures take {drawing:.2f}s to draw at the idle machine's speed (budget "
        f"{TEXTURE_BUDGET_S:g}s); raw CPU {raw} reference {refs}")
    print(report)
    assert drawing <= TEXTURE_BUDGET_S, report
