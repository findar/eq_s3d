"""The site's code bundle (``scripts/build_pages.py``) carries the licence with the code."""

import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_pages  # noqa: E402


def test_the_bundle_holds_the_licence_the_credits_and_the_readme(tmp_path):
    bundle = tmp_path / "eq_s3d.zip"
    build_pages.build_python_bundle(bundle)
    with zipfile.ZipFile(bundle) as zf:
        assert {"LICENSE", "CREDITS.md", "README.md"} <= set(zf.namelist())
