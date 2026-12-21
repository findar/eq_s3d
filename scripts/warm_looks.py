"""Build every waiting look link ahead, so each opens at once (step 342, S-342-Req-3).

Reads the ``OPEN.md`` "Waiting on the user" rows, every acceptance file they link, and every
``Link to test`` in those files with ``generate=1`` and a pinned ``seed``; sends each one's
generate to the server with ``warm`` set. The server keeps the build under its warm key
(``server/app.py`` ``warm_key``: the resolved plan, the seeds, the Textures choice and the
running source), and answers the user's own generate from the link with it. A link with no
seed builds fresh every time by design, so it is skipped.

    python scripts/warm_looks.py                       # the lead's server, 127.0.0.1:8010
    python scripts/warm_looks.py --server http://127.0.0.1:8020 --list

Run it after the server restarts on new code (a warm build is only answered by the code that
made it). The builds run one after another, so start it in the background.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ai.schema import DEFAULT_DECOR  # noqa: E402

#: The address keys that ride at the body's top level (web/src/address.ts TOP_KEYS); every
#: other key is a ``controls`` key. ``focus`` and ``generate`` are the page's own.
TOP = {"mode", "seed", "textures"}
PAGE_ONLY = {"generate", "focus"}
INTS = {"room_count", "locks", "decor_seed", "rooms_seed"}
FLOATS = {"winding", "hall_length"}
CHECKS = {"districts"}
LINK_RE = re.compile(r"\[Link to test\]\((https?://[^)\s]+)\)")
ACCEPTANCE_RE = re.compile(r"\((docs/acceptance/[^)#\s]+\.md)")


def waiting_files(open_md: Path) -> list[Path]:
    """The acceptance files the "Waiting on the user" rows link, in order, once each."""
    text = open_md.read_text(encoding="utf-8")
    m = re.search(r"^## Waiting on the user\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    out: list[Path] = []
    for rel in ACCEPTANCE_RE.findall(m.group(1)):
        p = ROOT / rel
        if p not in out and p.is_file():
            out.append(p)
    return out


def look_links(md: Path) -> list[str]:
    """A file's ``Link to test`` URLs that generate."""
    return [u for u in LINK_RE.findall(md.read_text(encoding="utf-8"))
            if dict(parse_qsl(urlsplit(u).query)).get("generate") in ("1", "true")]


#: Zone types with the Landscape group (web/src/panel.ts CONTROL_ZONE_TYPES "edges"): the page
#: sends every side's edge, the trees, the Sites and who builds them, set or not.
LANDSCAPE_TYPES = ("wilderness", "outdoor_dungeon")


def page_default(select_id: str) -> str:
    """A select's value as the page opens (web/index.html: the option marked selected, else
    the first)."""
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    m = re.search(rf'<select id="{re.escape(select_id)}">(.*?)</select>', html, re.S)
    if not m:
        return ""
    options = re.findall(r"<option([^>]*)>([^<]*)</option>", m.group(1))
    pick = next((o for o in options if "selected" in o[0]), options[0] if options else ("", ""))
    value = re.search(r'value="([^"]*)"', pick[0])
    return value.group(1) if value else pick[1].strip()


def _value(key: str, raw: str):
    if key in INTS:
        return int(raw)
    if key in FLOATS:
        return float(raw)
    if key in CHECKS:
        return raw.lower() in ("1", "true", "on")
    return raw


def link_body(url: str) -> dict:
    """The generate body a look link sends (``web/src/main.ts`` ``doGenerate`` from the
    fields ``address.ts`` fills), plus ``warm``. The server keys on the resolved plan, so a
    default the page spells out and this leaves out meet. A link that asks for a zone in words
    (S-464) is a ValueError."""
    q = dict(parse_qsl(urlsplit(url).query, keep_blank_values=True))
    if q.get("mode") in ("describe", "prompt") or "prompt" in q:
        raise ValueError("the link asks for a zone from a description; the page builds none")
    body: dict = {"warm": True}
    if "seed" in q:
        body["seed"] = int(q["seed"])
    if q.get("textures") in ("recipe", "library"):
        body["textures"] = q["textures"]
    controls: dict = {"zone_type": q.get("zone_type", "dungeon")}
    for key, raw in q.items():
        if key in TOP or key in PAGE_ONLY or key == "zone_type":
            continue
        if key == "edges":
            controls["edges"] = dict(part.split(":", 1) for part in raw.split(",") if ":" in part)
        elif key == "district_plan":
            plan = []
            for entry in raw.split(","):
                theme, _, race = entry.partition(":")
                plan.append({"purpose": theme, "race": race} if race else {"purpose": theme})
            controls["district_plan"] = plan
        elif key == "decor_layers":
            controls["decor_layers"] = [raw] if raw else []
        else:
            controls[key] = _value(key, raw)
    # The page's Decor box opens on the default (its list from /api/controls) and sends it.
    controls.setdefault("decor", DEFAULT_DECOR)
    if controls["zone_type"] in LANDSCAPE_TYPES:
        edges = controls.get("edges", {})
        controls["edges"] = {s: edges.get(s, page_default(f"edge-{s.lower()}")) for s in "NESW"}
        for key in ("trees", "sites", "inhabitant"):
            controls.setdefault(key, page_default(key))
    body["controls"] = controls
    return body


def warm(server: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(f"{server.rstrip('/')}/api/generate", method="POST",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--server", default="http://127.0.0.1:8010", help="the server the links open on")
    ap.add_argument("--open-md", type=Path, default=ROOT / "OPEN.md")
    ap.add_argument("--list", action="store_true", help="list the links, build nothing")
    ap.add_argument("--timeout", type=float, default=900.0, help="seconds one build may take")
    args = ap.parse_args(argv)

    links: list[tuple[Path, str]] = []
    for md in waiting_files(args.open_md):
        for url in look_links(md):
            if all(url != u for _, u in links):
                links.append((md, url))
    pinned = [(md, u) for md, u in links if "seed" in dict(parse_qsl(urlsplit(u).query))]
    print(f"{len(links)} look links in {len({md for md, _ in links})} waiting acceptance files; "
          f"{len(pinned)} pin a seed")
    if args.list:
        for md, url in pinned:
            print(f"  {md.name}: {url}")
        return 0
    t0 = time.monotonic()
    done = failed = 0
    for i, (md, url) in enumerate(pinned, 1):
        t = time.monotonic()
        try:
            got = warm(args.server, link_body(url), args.timeout)
            done += 1
            print(f"[{i}/{len(pinned)}] {time.monotonic() - t:6.1f}s {got['id']} seed {got['seed']} "
                  f"({md.name})", flush=True)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            failed += 1
            print(f"[{i}/{len(pinned)}] failed ({md.name}): {exc}: {url}", flush=True)
    print(f"warmed {done} of {len(pinned)} ({failed} failed) in {time.monotonic() - t0:.0f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
