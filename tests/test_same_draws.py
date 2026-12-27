"""S-492-Req-5: a random-draw test draws the same cases whatever else its process
has loaded (``tests/conftest.py``, section 6).

Two processes draw from one sample property. One is fresh. The other has first
loaded a script and a module with constants of its own, which Hypothesis would
otherwise mix into its draws. Each runs with its own ``PYTHONHASHSEED``.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from hypothesis.internal.conjecture import providers

ROOT = Path(__file__).resolve().parent.parent

#: A module's constants: text, floats and whole numbers no module of ours holds.
EXTRA = "".join(f"A{n} = {987000 + n}\nB{n} = {n}.0625e3\nC{n} = 'qzx-{n}'\n"
                for n in range(300))

#: Loads what it is told to, then prints the first 50 draws of a sample property.
DRAW = """
import importlib.util, json, sys
import tests.conftest
from hypothesis import given, settings, strategies as st

for number, path in enumerate(sys.argv[1:]):
    spec = importlib.util.spec_from_file_location(f"loaded_{number}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

drawn = []

@settings(max_examples=50, derandomize=True, database=None, deadline=None)
@given(st.integers(), st.text(), st.floats(allow_nan=False))
def sample(whole, words, number):
    drawn.append([whole, words, repr(number)])

sample()
print(json.dumps(drawn))
"""


def _draws(hash_seed: int, *loaded: Path) -> list:
    """The sample's draws in a new process that has loaded ``loaded`` first."""
    env = dict(os.environ, PYTHONHASHSEED=str(hash_seed), PYTHONPATH=str(ROOT))
    done = subprocess.run([sys.executable, "-c", DRAW, *map(str, loaded)], cwd=ROOT,
                          env=env, capture_output=True, text=True, check=True)
    return json.loads(done.stdout.splitlines()[-1])


def test_the_draws_are_the_same_whatever_is_loaded(tmp_path):
    assert hasattr(providers, "_get_local_constants"), (
        "this version of Hypothesis has no providers._get_local_constants, which "
        "tests/conftest.py replaces to hold one pool of constants: find what now "
        "gathers the constants of loaded modules and replace that")
    extra = tmp_path / "extra_constants.py"
    extra.write_text(EXTRA, encoding="utf-8")
    fresh = _draws(1)
    loaded = _draws(2, ROOT / "scripts" / "heavy.py", extra)
    assert len(fresh) == 50
    assert fresh == loaded
