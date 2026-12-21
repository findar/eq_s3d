"""A test run's failures and skips as GitHub annotations (S-461-Req-5).

A run's log needs a sign-in to read; its annotations don't, so this is how a workflow's result
is read from GitHub's public API. Reads the file ``pytest --junitxml`` wrote:

    python scripts/ci_report.py <junit.xml>
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import Counter

#: GitHub cuts an annotation near 64 KB.
LIMIT = 50_000


def annotation(kind: str, title: str, lines) -> str:
    text = "\n".join(lines)[:LIMIT].replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    return f"::{kind} title={title}::{text}"


def report(path: str) -> list:
    failed, skipped, ran = [], Counter(), 0
    for case in ET.parse(path).getroot().iter("testcase"):
        ran += 1
        name = f"{case.get('classname')}::{case.get('name')}"
        for kind in ("failure", "error"):
            for node in case.findall(kind):
                failed.append(f"{name}: {(node.get('message') or '').splitlines()[0][:200] if node.get('message') else ''}")
        for node in case.findall("skipped"):
            if node.get("type") != "pytest.xfail":
                skipped[(case.get("classname"), (node.get("message") or "")[:160])] += 1
    out = [annotation("notice", f"{ran} tests: {len(failed)} failed, {sum(skipped.values())} skipped",
                      [f"{n} in {where}: {why}" for (where, why), n in sorted(skipped.items())] or ["none skipped"])]
    if failed:
        out.append(annotation("error", f"{len(failed)} failed", failed))
    return out


if __name__ == "__main__":
    print("\n".join(report(sys.argv[1])))
