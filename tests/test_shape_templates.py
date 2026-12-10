"""Room shapes as data (roadmap step 398, S-398-Req-1 and S-398-Req-2): ``rules/shapes/``.

Today's five templates order a room's Cells exactly as the per-shape code they replaced
(``_score``, restated below), so every room draws as it did; a sixth template added in a rule
file alone draws through ``WallStyle.draw`` and holds step 396's contract.
"""

from __future__ import annotations

import math
import random
import shutil
from pathlib import Path

import numpy as np
import pytest

from generators import outline_contract as C
from generators import shape_templates as T
from generators.outline import COMPLEXES, SHAPES
from generators.semantics import CORRIDOR_WIDTH_H
from generators.topology.ruleset import RuleSetError
from generators.wall_styles import STYLE_SHAPES
from tests.test_outline_contract import KNOWN, STYLES, draw_case


def _old_score(shape: str, u: float, v: float, wide: bool, su: int, sv: int) -> float:
    """``outline._score`` before step 398, the per-shape code the templates replace."""
    au, av = abs(u), abs(v)
    if shape == "cut":
        return au + av
    if shape == "cross":
        return min(au, av)
    if shape == "long":
        return av + 0.2 * au if wide else au + 0.2 * av
    if shape == "ell":
        arm_u = av if su * u >= 0 else math.hypot(u, v)
        arm_v = au if sv * v >= 0 else math.hypot(u, v)
        return min(arm_u, arm_v)
    return math.hypot(u, v)


def test_shapes_are_the_rules_templates():
    assert SHAPES == ("blob", "long", "cut", "ell", "cross") == tuple(T.load_templates())
    assert STYLE_SHAPES == ("rect",) + SHAPES
    assert T.MIN_WIDTH_H == CORRIDOR_WIDTH_H + C.CLEAR_H


def test_todays_templates_order_cells_as_the_code_did():
    """S-398-Req-2: each of today's templates' fields is the old formula, to the last bit, at
    every Box point, either way round and flipped either way."""
    rng = random.Random(398)
    pts = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(4000)]
    pts += [(0.0, 0.0), (1.0, 0.0), (0.0, -1.0), (-1.0, 1.0), (0.5, -0.5), (-0.0, 0.25)]
    u, v = np.array(pts).T
    for name in SHAPES:
        tpl = T.template(name)
        for wide in (True, False):
            for su in (-1, 1):
                for sv in (-1, 1):
                    got = tpl.field(u, v, T.Placement.today(tpl, wide, su, sv))
                    want = np.array([_old_score(name, a, b, wide, su, sv) for a, b in pts])
                    assert np.array_equal(got, want), (name, wide, su, sv)


def test_round_field_is_math_hypot():
    rng = np.random.default_rng(1)
    x = rng.uniform(-1.2, 1.2, 20000) * 10.0 ** rng.integers(-6, 3, 20000)
    y = rng.uniform(-1.2, 1.2, 20000)
    x[:3], y[:3] = 0.0, (0.0, 2.0, -1.0)
    assert np.array_equal(T.hypot(x, y), [math.hypot(a, b) for a, b in zip(x, y)])


TEE = """
[tee]
description = "A T: a bar along one long side and a stem from its middle to the other."
turn = "long_side"
mirror = true
parts = [
  { kind = "capsule", from = [-1, 0.5], to = [1, 0.5], radius = 0.5, min_width_h = 4 },
  { kind = "capsule", from = [0, -1], to = [0, 0.5], radius = 0.5, min_width_h = 4 },
]
facet = { cut = [0.20, 0.32] }
"""


def _corners(outline, box):
    """The floor's share of each corner square past half way to the Box's sides."""
    x0, y0, x1, y1 = box
    xs, ys = np.linspace(x0, x1, 81)[1:-1], np.linspace(y0, y1, 81)[1:-1]
    floor = outline.contains_grid(xs, ys)
    u, v = (xs - (x0 + x1) / 2) / ((x1 - x0) / 2), (ys - (y0 + y1) / 2) / ((y1 - y0) / 2)
    return {(su, sv): float(floor[(su * u > 0.5)[:, None] & (sv * v > 0.5)[None, :]].mean())
            for su in (-1, 1) for sv in (-1, 1)}


def test_a_sixth_template_from_data_alone(tmp_path: Path):
    """Stage D needs no code: a T in a rule file of its own loads beside today's five, draws
    through ``WallStyle.draw`` in every complex holding the contract, and reads as a T."""
    shutil.copy(T.SHAPES_DIR / "templates.toml", tmp_path)
    (tmp_path / "tee.toml").write_text(TEE, encoding="utf-8")
    tee = T.load_templates(tmp_path)["tee"]
    assert list(T.load_templates(tmp_path)) == ["tee"] + list(SHAPES)
    for complex_ in COMPLEXES:
        for seed in range(6):
            r = random.Random(seed)
            case = dict(shape=tee, complex=complex_, h=6.0, w_h=r.uniform(12, 24), aspect=r.uniform(1, 2),
                        across=r.random() < 0.5, height_h=4.0, finish_t=0.5,
                        doors=[(r.choice("NSEW"), r.random()) for _ in range(r.randint(1, 3))], slots=[],
                        seed=seed)
            outline, box, doors, slots, h, height = draw_case(**case)
            new = [str(b) for b in C.check(outline, box, doors, h, slots=slots, height=height)
                   if b.rule not in KNOWN]
            assert not new, (complex_, seed, new)
    # With no doors to pull it, a grid room at its least fill is a T: the two emptiest corners
    # are the stem's, beside each other, and far emptier than the bar's.
    style = STYLES["grid"].at_finish(STYLES["grid"].finish[0])
    for seed in range(6):
        box = (-60.0, -40.0, 60.0, 40.0) if seed % 2 else (-40.0, -60.0, 40.0, 60.0)
        share = _corners(style.draw(box, [], [], tee, 6.0, random.Random(seed)), box)
        low, _, _, _ = order = sorted(share, key=share.get)
        assert low[0] == order[1][0] or low[1] == order[1][1], share
        assert (share[order[2]] + share[order[3]]) - (share[order[0]] + share[order[1]]) >= 1.0, share


def test_a_bad_template_names_its_fields(tmp_path: Path):
    bad = tmp_path / "bad.toml"
    bad.write_text("""
[rect]
description = "taken"
parts = [ { kind = "ellipse", at = [0, 0], radii = [1, 1], min_width_h = 4 } ]
facet = { cut = [0.2, 0.3] }

[slant]
description = "a capsule off the axes, a part too thin, an unknown kind"
parts = [
  { kind = "capsule", from = [-1, -1], to = [1, 1], radius = 1, min_width_h = 4 },
  { kind = "ellipse", at = [0, 0], radii = [1, 1], min_width_h = 3 },
  { kind = "blob", at = [0, 0] },
]
facet = { bite = [0.4, 0.5] }
""", encoding="utf-8")
    with pytest.raises(RuleSetError) as exc:
        T.load_templates(tmp_path)
    text = str(exc.value)
    for want in ("top level › rect", "slant.parts[0] › to", "slant.parts[1] › min_width_h",
                 "slant.parts[2] › kind", "slant.facet › cut"):
        assert want in text, text


def test_an_unknown_shape_is_refused():
    with pytest.raises(ValueError, match="shape 'tee'"):
        T.template("tee")
