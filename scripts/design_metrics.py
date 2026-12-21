r"""Measure the code's shape for the design review (step 347, task 1).

Read only: it parses the source and reads git history, and writes nothing.

Sections (pick with ``--only``; default all):

- ``sizes``: lines per package and the modules of 1000 lines or more.
- ``imports``: the internal import graph (``ai``, ``analyzer``, ``core``,
  ``generators``, ``server``, ``main``): fan-in, fan-out, and the cycles
  (strongly connected components), counted twice: module-level imports only, and
  with the function-level (lazy) imports that hide a cycle from Python.
- ``functions``: every function or method of more than 150 lines.
- ``churn``: per code file, the commits and the distinct ``Task:`` slices that
  touched it, and the file pairs most often changed by the same slice.
- ``conflicts``: re-merges every two-parent merge in memory
  (``git merge-tree --write-tree``, no checkout touched) and counts the files
  that conflicted.

Usage::

    python scripts/design_metrics.py
    python scripts/design_metrics.py --only conflicts --since 2026-11-01
"""

from __future__ import annotations

import argparse
import ast
import itertools
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("ai", "analyzer", "core", "exporters", "generators", "scene", "server")
CODE_RE = re.compile(rf"^({'|'.join(PACKAGES)})/.*\.py$|^main\.py$")
TASK_RE = re.compile(r"^Task:\s*([^/\s]+)/", re.M)


def _modules() -> Dict[str, Path]:
    mods = {"main": ROOT / "main.py"}
    for pkg in PACKAGES:
        for p in (ROOT / pkg).rglob("*.py"):
            rel = p.relative_to(ROOT).with_suffix("")
            parts = list(rel.parts)
            if parts[-1] == "__init__":
                parts = parts[:-1]
            mods[".".join(parts)] = p
    return mods


def _lines(p: Path) -> int:
    return sum(1 for _ in p.open(encoding="utf-8", errors="replace"))


def sizes(mods: Dict[str, Path]) -> None:
    print("## Sizes")
    by_pkg: Counter = Counter()
    n_pkg: Counter = Counter()
    rows = []
    for name, p in mods.items():
        n = _lines(p)
        top = ".".join(name.split(".")[:2]) if name.startswith("generators.") and len(name.split(".")) > 2 else name.split(".")[0]
        by_pkg[top] += n
        n_pkg[top] += 1
        rows.append((n, name))
    total = sum(by_pkg.values())
    print(f"total {total} lines in {len(mods)} modules")
    for k, v in by_pkg.most_common():
        print(f"  {k:28s} {v:6d} lines  {n_pkg[k]:3d} modules")
    print("modules >= 1000 lines:")
    for n, name in sorted(rows, reverse=True):
        if n >= 1000:
            print(f"  {n:6d}  {name}")
    print()


def _resolve(name: str, mods: Dict[str, Path]) -> str | None:
    while name:
        if name in mods:
            return name
        name = name.rpartition(".")[0]
    return None


def _imports(mods: Dict[str, Path]) -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]]]:
    """(top-level edges, lazy edges) between internal modules."""
    top: Dict[str, Set[str]] = defaultdict(set)
    lazy: Dict[str, Set[str]] = defaultdict(set)
    for name, p in mods.items():
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        is_pkg = p.name == "__init__.py"
        base = name if is_pkg else name.rpartition(".")[0]

        def targets(node):
            if isinstance(node, ast.Import):
                return [a.name for a in node.names]
            if node.level:
                b = base
                for _ in range(node.level - 1):
                    b = b.rpartition(".")[0]
                mod = f"{b}.{node.module}" if node.module else b
            else:
                mod = node.module or ""
            # "from pkg import submodule" names a module too
            return [mod] + [f"{mod}.{a.name}" for a in node.names]

        def walk(node, in_func: bool, in_typecheck: bool):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.Import, ast.ImportFrom)) and not in_typecheck:
                    for t in targets(child):
                        r = _resolve(t, mods)
                        if r and r != name:
                            (lazy if in_func else top)[name].add(r)
                    continue
                f = in_func or isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                tc = in_typecheck or (isinstance(child, ast.If) and "TYPE_CHECKING" in ast.unparse(child.test))
                walk(child, f, tc)

        walk(tree, False, False)
    return top, lazy


def _sccs(graph: Dict[str, Set[str]], nodes) -> List[List[str]]:
    index, low, stack, on, out = {}, {}, [], set(), []
    counter = itertools.count()
    sys.setrecursionlimit(10000)

    def strong(v):
        index[v] = low[v] = next(counter)
        stack.append(v)
        on.add(v)
        for w in graph.get(v, ()):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                out.append(sorted(comp))

    for v in nodes:
        if v not in index:
            strong(v)
    return sorted(out, key=len, reverse=True)


def imports(mods: Dict[str, Path]) -> None:
    print("## Imports")
    top, lazy = _imports(mods)
    both = {m: top.get(m, set()) | lazy.get(m, set()) for m in mods}
    n_top = sum(len(v) for v in top.values())
    n_lazy = sum(len(lazy.get(m, set()) - top.get(m, set())) for m in mods)
    print(f"edges: {n_top} module-level, {n_lazy} more only inside functions (lazy)")
    fan_in: Counter = Counter()
    for m, ts in both.items():
        for t in ts:
            fan_in[t] += 1
    print("fan-in (modules importing it, incl. lazy), top 15:")
    for m, n in fan_in.most_common(15):
        print(f"  {n:4d}  {m}")
    print("fan-out (internal modules it imports, incl. lazy), top 15:")
    for m in sorted(both, key=lambda m: -len(both[m]))[:15]:
        print(f"  {len(both[m]):4d}  {m}  ({len(lazy.get(m, set()) - top.get(m, set()))} lazy)")
    for label, g in (("module-level only", top), ("with lazy imports", both)):
        comps = _sccs(g, list(mods))
        print(f"cycles, {label}: {len(comps)} component(s)")
        for c in comps:
            shown = ", ".join(c) if len(c) <= 12 else ", ".join(c[:12]) + f", ... (+{len(c) - 12})"
            print(f"  [{len(c)}] {shown}")
    private: Counter = Counter()
    for name, p in mods.items():
        for node in ast.walk(ast.parse(p.read_text(encoding="utf-8", errors="replace"))):
            if isinstance(node, ast.ImportFrom) and node.module and not node.level:
                src = _resolve(node.module, mods)
                if src and src != name:
                    k = sum(1 for a in node.names if a.name.startswith("_") and not a.name.startswith("__"))
                    if k:
                        private[(name, src)] += k
    print(f"private names (_x) imported across modules: {sum(private.values())} in {len(private)} module pairs; top 12:")
    for (a, b), n in private.most_common(12):
        print(f"  {n:4d}  {a} <- {b}")
    lazy_counts = Counter({m: len(lazy.get(m, set()) - top.get(m, set())) for m in mods})
    print("most lazy (function-level) internal imports:")
    for m, n in lazy_counts.most_common(10):
        print(f"  {n:4d}  {m}")
    print()


def functions(mods: Dict[str, Path], limit: int = 150) -> None:
    print(f"## Functions over {limit} lines")
    rows = []
    for name, p in mods.items():
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                n = node.end_lineno - node.lineno + 1
                if n > limit:
                    rows.append((n, f"{name}.{node.name}", node.lineno))
    for n, fn, line in sorted(rows, reverse=True):
        print(f"  {n:5d}  {fn}  (line {line})")
    print(f"{len(rows)} functions over {limit} lines; {sum(r[0] for r in rows)} lines in them")
    print()


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8", "replace")


def churn(since: str | None) -> None:
    print("## Churn (non-merge commits)")
    args = ["log", "--no-merges", "--name-only", "--format=@@%H%n%B%n@@F"]
    if since:
        args.append(f"--since={since}")
    out = _git(*args)
    commits: Counter = Counter()
    slices: Dict[str, Set[str]] = defaultdict(set)
    per_slice: Dict[str, Set[str]] = defaultdict(set)
    n_commits = 0
    for block in out.split("@@")[1:]:
        if not block.startswith("F"):
            body = block
            m = TASK_RE.findall(body)
            cur = set(m)
            n_commits += 1
            continue
        files = [f for f in block[1:].split("\n") if CODE_RE.match(f.strip())]
        for f in files:
            f = f.strip()
            commits[f] += 1
            for s in cur:
                slices[f].add(s)
                per_slice[s].add(f)
    print(f"{n_commits} commits read")
    print("code files touched by the most slices (Task: trailers), top 20:")
    for f in sorted(slices, key=lambda f: -len(slices[f]))[:20]:
        print(f"  {len(slices[f]):4d} slices  {commits[f]:4d} commits  {f}")
    pairs: Counter = Counter()
    for s, fs in per_slice.items():
        for a, b in itertools.combinations(sorted(fs), 2):
            pairs[(a, b)] += 1
    print("code file pairs changed by the same slice, top 20:")
    for (a, b), n in pairs.most_common(20):
        print(f"  {n:4d}  {a} + {b}")
    print(f"{len(per_slice)} slices with code commits")
    print()


def conflicts(since: str | None) -> None:
    print("## Merge conflicts (re-merged in memory)")
    args = ["log", "--merges", "--format=%H %P"]
    if since:
        args.append(f"--since={since}")
    files: Counter = Counter()
    n = n_conf = 0
    for line in _git(*args).splitlines():
        parts = line.split()
        if len(parts) != 3:
            continue
        n += 1
        r = subprocess.run(
            ["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", parts[1], parts[2]],
            cwd=ROOT, capture_output=True,
        )
        if r.returncode == 1:
            n_conf += 1
            names = r.stdout.decode("utf-8", "replace").splitlines()[1:]
            for f in {x.strip() for x in names if x.strip()}:
                files[f] += 1
    print(f"{n_conf} of {n} merges conflicted")
    print("files by conflicted merges, top 30:")
    for f, k in files.most_common(30):
        kind = "code" if CODE_RE.match(f) else ("test" if f.startswith("tests/") else "doc/other")
        print(f"  {k:4d}  {kind:9s} {f}")
    print()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", default="sizes,imports,functions,churn,conflicts")
    ap.add_argument("--since", default=None, help="git --since for churn and conflicts")
    a = ap.parse_args(argv)
    want = set(a.only.split(","))
    mods = _modules()
    if "sizes" in want:
        sizes(mods)
    if "imports" in want:
        imports(mods)
    if "functions" in want:
        functions(mods)
    if "churn" in want:
        churn(a.since)
    if "conflicts" in want:
        conflicts(a.since)
    return 0


if __name__ == "__main__":
    sys.exit(main())
