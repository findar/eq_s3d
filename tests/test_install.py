"""An install leaves nothing out (S-491): ``pyproject.toml`` read against the code and the
tracked files, with no install and no build. ``scripts/check_install.py`` is the real thing."""
from __future__ import annotations

import ast
import subprocess
import tomllib
from fnmatch import fnmatchcase
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
FIND = PROJECT["tool"]["setuptools"]["packages"]["find"]
MODULES = PROJECT["tool"]["setuptools"]["py-modules"]

#: Folders a module of the package looks up that an install leaves out on purpose.
LOOKED_UP_NOT_INSTALLED = {
    # textures/brief.py ``write_brief`` copies scripts/check_textures.py into an artist's brief;
    # only scripts/ calls it, never a build.
    "scripts",
}


def _included(package: str) -> bool:
    return (any(fnmatchcase(package, p) for p in FIND["include"])
            and not any(fnmatchcase(package, p) for p in FIND.get("exclude", [])))


@lru_cache(maxsize=None)
def _tracked() -> tuple[str, ...]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
    return tuple(filter(None, out.stdout.decode("utf-8").split("\0")))


@lru_cache(maxsize=None)
def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8-sig"))


def _package_modules() -> list[Path]:
    return [ROOT / f for f in _tracked()
            if f.endswith(".py") and "/" in f and _included(f.rsplit("/", 1)[0].replace("/", "."))]


def _place(node: ast.expr, module: Path, names: dict) -> tuple[str, ...] | None:
    """The path ``node`` names, as parts below the repository's root, or None when it names
    none: ``Path(__file__)``, ``.resolve()``, ``.parent``, ``.parents[n]``, ``/ "x"`` and the
    names assigned from those."""
    if isinstance(node, ast.Name):
        return names.get(node.id)
    if isinstance(node, ast.Call):
        if (isinstance(node.func, ast.Name) and node.func.id == "Path" and len(node.args) == 1
                and isinstance(node.args[0], ast.Name) and node.args[0].id == "__file__"):
            return module.relative_to(ROOT).parts
        if isinstance(node.func, ast.Attribute) and node.func.attr == "resolve":
            return _place(node.func.value, module, names)
        return None
    if isinstance(node, ast.Attribute) and node.attr == "parent":
        base = _place(node.value, module, names)
        return base[:-1] if base else None
    if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Attribute)
            and node.value.attr == "parents" and isinstance(node.slice, ast.Constant)):
        base = _place(node.value.value, module, names)
        up = node.slice.value + 1
        return base[:-up] if base is not None and len(base) >= up else None
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        base = _place(node.left, module, names)
        if (base is not None and isinstance(node.right, ast.Constant)
                and isinstance(node.right.value, str)):
            return base + tuple(node.right.value.split("/"))
    return None


def _looked_up() -> dict[str, str]:
    """Each top-level folder a package module builds a path into, with one module that does."""
    found: dict[str, str] = {}
    for module in _package_modules():
        nodes = list(ast.walk(_tree(module)))
        names: dict = {}
        for _ in range(3):              # a name built from a name built from a name
            for node in nodes:
                if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
                    place = _place(node.value, module, names)
                    for target in getattr(node, "targets", None) or [node.target]:
                        if place is not None and isinstance(target, ast.Name):
                            names[target.id] = place
        for node in nodes:
            place = _place(node, module, names) if isinstance(node, ast.expr) else None
            if place and (ROOT / place[0]).is_dir():
                found.setdefault(place[0], module.relative_to(ROOT).as_posix())
    return found


def test_every_folder_a_module_looks_up_is_installed():
    looked_up = _looked_up()
    assert {"assets", "packs", "rules", "styles", *LOOKED_UP_NOT_INSTALLED} <= set(looked_up)
    missing = {f: m for f, m in looked_up.items()
               if not _included(f) and f not in LOOKED_UP_NOT_INSTALLED}
    assert not missing, f"looked up from the root but not installed (folder: by): {missing}"


def test_every_tracked_rule_and_style_file_is_installed():
    globs = PROJECT["tool"]["setuptools"]["package-data"]["*"]
    left_out = []
    for f in _tracked():
        if not f.startswith(("rules/", "styles/")):
            continue
        folder, _, name = f.rpartition("/")
        # a dot in a folder's name stops setuptools; "*" matches no hidden file
        if not (_included(folder.replace("/", ".")) and "." not in folder
                and any(fnmatchcase(name, g) for g in globs) and not name.startswith(".")):
            left_out.append(f)
    assert not left_out


def _versions(lines) -> dict[str, str]:
    pins = (line.split("#")[0].strip() for line in lines)
    return dict(pin.split("==") for pin in pins if "==" in pin)


def test_the_libraries_are_requirements_txts():
    ours = _versions(PROJECT["project"]["dependencies"])
    assert set(ours) == {"numpy", "scipy", "trimesh", "Pillow", "python-dotenv"}
    pinned = _versions((ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines())
    assert ours == {name: pinned[name] for name in ours}


def _imports(path: Path):
    """Every module name ``path`` imports, at any depth of its code."""
    package = path.relative_to(ROOT).parts[:-1]
    for node in ast.walk(_tree(path)):
        if isinstance(node, ast.Import):
            yield from (a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = list(package[:len(package) - node.level + 1]) if node.level else []
            module = ".".join(base + ([node.module] if node.module else []))
            yield module
            yield from (f"{module}.{a.name}" for a in node.names)


def test_every_package_main_reaches_is_installed():
    seen: set[Path] = set()
    tops: set[str] = set()
    todo = [ROOT / "main.py"]
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        for name in _imports(path):
            parts = name.split(".")
            for i in range(1, len(parts) + 1):
                stem = ROOT.joinpath(*parts[:i])
                for found in (stem.with_suffix(".py"), stem / "__init__.py"):
                    if found.is_file():
                        tops.add(parts[0])
                        if parts[0] != "server":       # --edit's alone: it says so without it
                            todo.append(found)
    assert {"ai", "core", "exporters", "generators", "scene", "server"} <= tops
    assert not {t for t in tops if t != "server" and t not in MODULES and not _included(t)}
    assert PROJECT["project"]["scripts"] == {"eq-s3d": "main:main"} and "main" in MODULES


def test_a_push_to_an_installed_folder_runs_the_install_check():
    workflow = (ROOT / ".github" / "workflows" / "install.yml").read_text(encoding="utf-8")
    for pattern in FIND["include"]:
        assert f"- {pattern.rstrip('*')}/**\n" in workflow
