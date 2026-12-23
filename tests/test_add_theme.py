"""Adding a theme is one new file and no code (re-architecture phase 4d, step 2).

One made-up theme file (``tests/fixtures/themes/made_up.toml``) is copied to a temporary
folder, the folder is named in the setting the theme loader reads (:data:`THEMES_SETTING`), and
a fresh process makes six checks: the theme is offered, a plan keeps it, the spec carries its
colours and words, each of its surfaces takes the file's recipe row, it has what the file says
it has (its water, its slime, its ladder's wood, the theme it sits beside), and the zone builds
and passes the walk gate and the format gate.

The process is a new one because modules take the list of themes when they load, and one copies
it: a patch in this process would test the patch, not the loader. Nothing here patches a
module, adds to a list or writes under the repository; that is what "one file, no code" means.

Written before the work, so it is a strict expected failure until phase 4d step 6 builds the
list of themes from the folder. Slice: ``docs/pillars/P-9-engineering/slices/S-476-add-theme-test``.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent          # this checkout, a worktree's own
FIXTURE = ROOT / "tests" / "fixtures" / "themes" / "made_up.toml"

#: The setting that names more theme folders: one or more, separated by ``os.pathsep``, each
#: holding ``<name>.toml`` theme files, read as well as the shipped ones (as ``EQ_S3D_PACKS``
#: names packs). The loader's own name for it is ``ai.themes.THEMES_SETTING`` (phase 4d step 3
#: settled it); it is written out here so the test imports nothing of ours.
THEMES_SETTING = "EQ_S3D_THEMES"

#: Settings of the caller's that would change what the build draws.
_DROPPED = ("EQ_S3D_PACKS", "EQ_S3D_TEXTURE_PROVIDER")

#: Run with ``-c`` from the repository root: argv is the theme file and the build's folder.
#: It prints the first check that fails as ``check <n>: <what>`` and exits 1.
DRIVER = r'''
import sys, tomllib, traceback
from pathlib import Path

theme_file, out = Path(sys.argv[1]), Path(sys.argv[2])
THEME = theme_file.stem
theme = tomllib.loads(theme_file.read_text(encoding="utf-8"))
state = {}


def offered():
    from ai.schema import VALID_DUNGEON_THEMES
    assert THEME in VALID_DUNGEON_THEMES, (
        f"{THEME!r} is not offered: VALID_DUNGEON_THEMES is {list(VALID_DUNGEON_THEMES)}")
    assert VALID_DUNGEON_THEMES[-1] == THEME, (
        f"{THEME!r} is not last (its place is {theme['place']}): {list(VALID_DUNGEON_THEMES)}")


def kept():
    from ai.schema import ZonePlan
    plan = ZonePlan(name="add_theme", zone_type="dungeon", layout="classic",
                    dungeon_theme=THEME).validate()
    assert plan.dungeon_theme == THEME, (
        f"the plan dropped the theme: dungeon_theme is {plan.dungeon_theme!r}")
    state["plan"] = plan


def in_the_spec():
    from ai.expand import plan_to_spec
    spec = plan_to_spec(state["plan"], seed=7)
    assert spec.dungeon_theme == THEME, f"spec.dungeon_theme is {spec.dungeon_theme!r}"
    held = {(tuple(m.color), m.description) for m in spec.materials.values()}
    for role in ("floor", "wall"):
        want = (tuple(theme["colours"][role]["rgb"]), theme["colours"][role]["words"])
        assert want in held, f"no material has the file's {role} colour and words {want}"
    state["spec"] = spec


def its_surfaces():
    from generators.textures.recipes import resolve
    rows = theme.get("surfaces", [])
    assert rows, "the file has no [[surfaces]] rows to check"
    for row in rows:
        name = f"{THEME}_{row['surface']}"
        got = resolve(name)
        assert got is not None, f"{name} resolves to no recipe"
        assert got.source == "theme", (
            f"{name} takes a recipe found by {got.source!r}, not the file's row")
        assert got.family == row["family"], (
            f"{name} is drawn as {got.family!r}, the file's row says {row['family']!r}")


def what_it_has():
    from generators.liquid_looks import slime_look, water_look
    liquids = theme.get("liquids", {})
    got, want = water_look(state["spec"]), liquids["water"]
    assert got == want, f"its water: the water is {got!r}, the file's is {want!r}"
    got, want = slime_look(state["spec"]), liquids.get("slime", "slime")
    assert got == want, f"its slime: the slime is {got!r}, expected {want!r}"

    from generators.ladder import wood_texture
    assert "wood" in theme, "its wood: the file has no [wood] to check"
    got, want = wood_texture(THEME), f"ladder_{THEME}.dds"
    assert got == want, f"its wood: a ladder wears {got!r}, not the theme's own {want!r}"

    from generators.districts import COMPATIBLE
    beside = theme.get("beside", [])
    assert beside, "its neighbour: the file names no theme beside it to check"
    for other in beside:
        assert THEME in COMPATIBLE.get(other, ()), (
            f"its neighbour: {THEME!r} is not beside {other!r}: "
            f"COMPATIBLE[{other!r}] is {list(COMPATIBLE.get(other, ()))}")
        assert other in COMPATIBLE.get(THEME, ()), (
            f"its neighbour: {other!r} is not beside {THEME!r}: "
            f"COMPATIBLE[{THEME!r}] is {list(COMPATIBLE.get(THEME, ()))}")


def builds_and_passes():
    from analyzer.rof2check import check_eqg
    from generators.builder import ZoneBuilder
    from generators.pipeline import judge_walk
    spec = state["spec"]
    result = ZoneBuilder(spec).build(output_dir=out)
    walk = judge_walk(result, spec)
    assert walk.passed, (
        f"the walk gate failed: {walk.reachable_rooms}/{walk.total_rooms} rooms reached")
    fmt = check_eqg(result.eqg_path, spec, sidecar_path=result.sidecar_path)
    assert fmt.passed, f"the format gate failed: {list(fmt.failed_checks)}"


for n, check in enumerate((offered, kept, in_the_spec, its_surfaces, what_it_has,
                           builds_and_passes), 1):
    try:
        check()
    except AssertionError as err:
        print(f"check {n}: {err}")
        sys.exit(1)
    except Exception as err:
        traceback.print_exc()
        print(f"check {n}: {type(err).__name__}: {err}")
        sys.exit(1)
print("all 6 checks passed")
'''


@pytest.mark.slow
@pytest.mark.xfail(strict=True, reason="re-architecture phase 4d step 6: the list of themes "
                                       "comes from the theme files; until then a made-up "
                                       "theme is not offered")
def test_a_new_theme_is_one_file_and_no_code(tmp_path):
    themes = tmp_path / "themes"
    themes.mkdir()
    shutil.copy(FIXTURE, themes / FIXTURE.name)
    env = {k: v for k, v in os.environ.items() if k not in _DROPPED}
    env[THEMES_SETTING] = str(themes)

    run = subprocess.run(
        [sys.executable, "-c", DRIVER, str(themes / FIXTURE.name), str(tmp_path / "build")],
        cwd=ROOT, env=env, capture_output=True, text=True)

    assert run.returncode == 0, f"the driver stopped:\n{run.stdout}\n{run.stderr}"
