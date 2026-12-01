"""Step 62 task 1 (S-62-Req-1, P-7-11): the two sides of a Threshold always differ in light.

Each Purpose has its own light (``rules/lights/districts.toml``); two lights read alike under
30 degrees of hue apart and under x1.4 in level (``semantics.lights_alike``).
"""

import itertools
import random

import pytest

from generators import semantics
from generators.layout import LayoutGenerator
from generators.zone_spec import LightSpec, RoomSpec, ZoneSpec

PURPOSES = sorted(semantics.ARCHETYPES)


def test_every_purpose_has_a_light():
    assert set(semantics.PURPOSE_LIGHTS) == set(PURPOSES)


@pytest.mark.parametrize("a,b", list(itertools.combinations(PURPOSES, 2)))
def test_two_purposes_light_apart(a, b):
    """Any two Purposes may meet at a Threshold (the relaxed tier allows any distinct pair)."""
    assert not semantics.lights_alike(semantics.purpose_light(a), semantics.purpose_light(b))


@pytest.mark.parametrize("purpose", PURPOSES)
def test_one_purposes_conditions_light_apart(purpose):
    """A repeated Purpose meets itself at another condition (as built, abandoned, ruined)."""
    for la, lb in itertools.combinations(range(len(semantics.VARIANTS)), 2):
        assert not semantics.lights_alike(semantics.purpose_light(purpose, la),
                                          semantics.purpose_light(purpose, lb))


def test_alike_margin():
    warm = (1.0, 0.55, 0.15)
    assert semantics.lights_alike(warm, tuple(c * 0.8 for c in warm))
    assert not semantics.lights_alike(warm, tuple(c * 0.7 for c in warm))   # x1.43
    assert not semantics.lights_alike(warm, (0.45, 0.6, 0.85))              # other hue
    grey = (0.5, 0.5, 0.48)
    assert semantics.lights_alike(grey, (0.36, 0.48, 0.68))                 # grey: level only
    assert not semantics.lights_alike(grey, (0.45, 0.6, 0.85))


def test_separate_threshold_lights_dims_an_alike_child():
    spec = ZoneSpec(name="t")
    for i in range(2):
        r = RoomSpec(f"room_{i}", center_x=i * 300.0, center_y=0.0)
        spec.rooms.append(r)
        spec.lights.append(LightSpec(f"l{i}", r.center_x, r.center_y, 20.0,
                                     r=0.9, g=0.5, b=0.15))
    semantics.separate_threshold_lights(spec, [(0, 1)])
    a, b = spec.lights
    assert not semantics.lights_alike((a.r, a.g, a.b), (b.r, b.g, b.b))
    assert (a.r, a.g, a.b) == (0.9, 0.5, 0.15) and b.r < a.r


def _end_light(spec, i):
    for lt in spec.lights:
        if lt.id.startswith(f"light_{i}_"):
            return (lt.r, lt.g, lt.b)
    return None


@pytest.mark.slow
@pytest.mark.parametrize("engine", ["graph", "classic"])
@pytest.mark.parametrize("plan", [None, ["tomb", "sunken_ruin"], ["fortress", "cave", "warren"]])
def test_no_threshold_joins_alike_light(engine, plan):
    """Districted seeds 1-40: every Threshold's two end rooms light apart."""
    n = 16 if plan and len(plan) == 3 else 12
    checked = 0
    for seed in range(1, 41):
        spec = LayoutGenerator("dungeon", seed=seed, engine=engine).generate(
            f"dl_{seed}", room_count=n, districts=True, district_plan=plan,
            dungeon_theme=plan[0] if plan else "fortress")
        if len(spec.districts) < 2:
            continue
        idx = {r.id: i for i, r in enumerate(spec.rooms)}
        for c in spec.corridors:
            if not c.threshold:
                continue
            la, lb = _end_light(spec, idx[c.from_room]), _end_light(spec, idx[c.to_room])
            assert la and lb, (seed, c.id)
            assert not semantics.lights_alike(la, lb), (seed, c.id, la, lb)
            checked += 1
    assert checked >= 40
