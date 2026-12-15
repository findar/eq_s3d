"""
scripts/pages_smoke.py
----------------------
Open the built GitHub Pages site in headless Chromium, let it generate a dungeon in the
browser, and save a screenshot. Then build every zone type, and check that an edit saved on the
rules page is kept across a reload and goes away on reset, and that the rules page draws its
graph preview and redraws it after an edit. The Pages workflow runs it before it
deploys.

    python scripts/pages_smoke.py http://localhost:8080/eq_s3d/ --shot pages-smoke.png

Needs ``pip install playwright`` and ``playwright install chromium``. It fails (exit 1) when
the in-browser Python doesn't start, the build fails, or nothing is drawn in time.
"""

from __future__ import annotations

import argparse
import base64
import re
import sys
import time

QUERY = "?mode=controls&zone_type=dungeon&room_count=6&seed=1&generate=1"
BUILT = re.compile(r"^v\d+ · seed \d+ · [\d,]+ polys$")

# In the page: generate each enabled zone type once, with its default controls and decor.
OTHERS_JS = """async (timeout) => {
  const types = (await (await fetch("/api/zone_types")).json()).zone_types
    .filter((t) => t.enabled).map((t) => t.name);
  const out = [];
  for (const zt of types) {
    const t0 = performance.now();
    const res = await fetch("/api/generate", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: "controls", seed: 2, controls: { zone_type: zt } }) });
    const text = await res.text();
    let note = "";
    try { const j = JSON.parse(text); note = res.ok ? `${j.polygons} polys` : String(j.detail).slice(0, 300); }
    catch { note = text.slice(0, 300); }
    out.push({ zone_type: zt, status: res.status, seconds: (performance.now() - t0) / 1000, note });
  }
  return out;
}"""


MARK = "# pages smoke edit"

# In the page: save a small edit to the first TOML rule file; return its path.
EDIT_JS = """async (mark) => {
  const fams = (await (await fetch("/api/rules")).json()).families;
  const rel = fams.flatMap((f) => f.files).find((f) => f.endsWith(".toml"));
  const text = (await (await fetch("/api/rules/file/" + rel)).json()).text;
  const res = await fetch("/api/rules/save", { method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path: rel, text: text + "\\n" + mark + "\\n" }) });
  if (!res.ok) throw new Error("save: HTTP " + res.status + " " + (await res.text()));
  return rel;
}"""

# In the page: what the rule file holds now, and the saved edits' paths.
STATE_JS = """async (rel) => {
  const text = (await (await fetch("/api/rules/file/" + rel)).json()).text;
  return { text, saved: (await window.eqBrowserEdits.list()).map((e) => e.path),
           zip: (await window.eqBrowserEdits.exportZip()).size };
}"""


def check_edits(page, url: str, shot: str) -> list[str]:
    """Save an edit, reload, check it came back; reset, reload, check it's gone. Returns the
    failures (none: it works)."""
    rel = page.evaluate(EDIT_JS, MARK)
    page.wait_for_timeout(500)
    saved = page.evaluate(STATE_JS, rel)
    print(f"edits: saved rules/{rel}; stored {saved['saved']}, zip {saved['zip']} bytes")
    page.locator("#browser-edits button").last.click()
    page.wait_for_timeout(300)
    page.screenshot(path=shot)
    page.goto(url)
    after = page.evaluate(STATE_JS, rel)
    page.evaluate("async () => window.eqBrowserEdits.reset(false)")
    page.goto(url)
    reset = page.evaluate(STATE_JS, rel)
    print(f"edits: after reload stored {after['saved']}; after reset stored {reset['saved']}")
    bad = []
    if f"rules/{rel}" not in saved["saved"] or saved["zip"] <= 22:
        bad.append("the saved edit wasn't stored")
    if MARK not in after["text"]:
        bad.append("the saved edit didn't come back after a reload")
    if MARK in reset["text"] or reset["saved"]:
        bad.append("reset didn't restore the site's file")
    return bad


def wait_built(page, timeout: float) -> str:
    """Wait for the page's status line to say a zone was drawn; the last status."""
    start = time.monotonic()
    status = ""
    while time.monotonic() - start < timeout:
        status = page.locator("#status").inner_text().strip()
        if BUILT.match(status) or "see console" in status:
            break
        note = page.locator("#browser-backend-note")
        if note.count() and "didn't start" in note.inner_text():
            break
        time.sleep(2)
    return status


def phone_shots(browser, url: str, timeout: float, prefix: str) -> list[str]:
    """The page at a phone's size: the zone with the side bars folded (how a phone opens it),
    then with the Controls opened, then the side panel (which folds the Controls: one at a
    time on a phone). Saves ``<prefix>-folded.png``, ``-controls.png`` and ``-panel.png``.
    Returns the failures."""
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(url + QUERY)
    status = wait_built(page, timeout)
    bad = []
    if not BUILT.match(status):
        bad.append(f"no zone drawn at phone size ({status!r})")
    page.wait_for_timeout(3000)
    body = page.evaluate("() => document.body.className")
    if "panel-collapsed" not in body or "controls-open" in body:
        bad.append(f"the side bars didn't start folded at phone size ({body!r})")
    canvas_w = page.evaluate("() => document.getElementById('viewport').clientWidth")
    if canvas_w < 380:
        bad.append(f"the 3D view isn't the phone's width when folded ({canvas_w}px)")
    page.screenshot(path=f"{prefix}-folded.png")
    page.locator("#controls-toggle").click()
    page.wait_for_timeout(800)
    page.screenshot(path=f"{prefix}-controls.png")
    page.locator("#panel-toggle").click()
    page.wait_for_timeout(800)
    page.screenshot(path=f"{prefix}-panel.png")
    body = page.evaluate("() => document.body.className")
    if "panel-collapsed" in body or "controls-open" in body:
        bad.append(f"opening the panel on a phone didn't fold the Controls ({body!r})")
    print(f"phone: {status!r}; folded view {canvas_w}px wide; after both taps {body!r}")
    ctx.close()
    return bad


RULE_FILE = "topology/classic_eq.toml"


def preview_shots(browser, url: str, timeout: float, prefix: str) -> list[str]:
    """The rules page's graph preview, on a wide screen and a phone: open the classic set, wait
    for the sample graphs, open the first rule that fired, then edit its text (unsaved) and
    check the preview redraws. Saves ``<prefix>.png``, ``-rule.png`` and ``-phone.png``.
    Returns the failures."""
    bad = []
    for name, view, mobile in (("", {"width": 1600, "height": 1000}, False),
                               ("-phone", {"width": 390, "height": 844}, True)):
        ctx = browser.new_context(viewport=view, device_scale_factor=2 if mobile else 1,
                                  is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        page.goto(url + "rules.html?file=" + RULE_FILE)
        figs = page.locator("#pv-body .pv-grid figure")
        try:
            figs.first.wait_for(timeout=timeout * 1000)
        except Exception:  # noqa: BLE001 - reported below
            pass
        status = page.locator("#pv-status").inner_text() if page.locator("#pv-status").count() else ""
        n = figs.count()
        cards = page.locator("#pv-body details.pv-rule").count()
        print(f"preview{name or ' (wide)'}: {n} sample graphs, {cards} rule cards; {status!r}")
        if n < 6 or not cards:
            bad.append(f"the rules page drew no graph preview{name} ({n} samples, {cards} rules, {status!r})")
            ctx.close()
            continue
        page.wait_for_timeout(500)
        if not mobile:
            page.screenshot(path=f"{prefix}.png")
            card = page.locator("#pv-body details.pv-rule:has(.pv-row)").first
            card.locator("summary").click()
            card.scroll_into_view_if_needed()
            page.wait_for_timeout(400)
            page.screenshot(path=f"{prefix}-rule.png")
            # An unsaved edit redraws the preview: rename a rule's description.
            before = page.locator("#pv-body").inner_html()
            text = page.locator("#text")
            value = text.input_value()
            old = 'description = "The way through gets one placeholder longer"'
            if old in value:
                text.fill(value.replace(old, 'description = "Edited in the smoke test"'))
                text.dispatch_event("input")
                try:
                    page.wait_for_function(
                        "() => document.getElementById('pv-body').textContent"
                        ".includes('Edited in the smoke test')", timeout=120_000)
                except Exception:  # noqa: BLE001 - reported below
                    bad.append("the preview didn't redraw after an edit")
                if page.locator("#pv-body").inner_html() == before:
                    bad.append("the preview stayed the same after an edit")
        else:
            page.locator("#pv-body details.pv-rule:has(.pv-row)").first.locator("summary").click()
            page.wait_for_timeout(400)
            page.locator("#preview").scroll_into_view_if_needed()
            wide = page.evaluate("() => document.documentElement.scrollWidth")
            if wide > view["width"] + 2:
                bad.append(f"the rules page scrolls sideways on a phone ({wide}px)")
            page.screenshot(path=f"{prefix}-phone.png", full_page=False)
        ctx.close()
    return bad


def print_shot(path: str) -> None:
    """The picture as base64 in the log, between markers, for a reader without the artifact."""
    try:
        data = base64.b64encode(open(path, "rb").read()).decode("ascii")
    except OSError:
        return
    print(f"SHOT-BEGIN {path}")
    for i in range(0, len(data), 4000):
        print(data[i:i + 4000])
    print(f"SHOT-END {path}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url", help="the site's address, e.g. http://localhost:8080/eq_s3d/")
    ap.add_argument("--shot", default="pages-smoke.png", help="where to save the screenshot")
    ap.add_argument("--edits-shot", default="pages-edits.png",
                    help="where to save the screenshot of the edits menu")
    ap.add_argument("--phone-shots", default="pages-phone",
                    help="file prefix of the phone-size screenshots (-folded, -controls, -panel .png)")
    ap.add_argument("--preview-shots", default="pages-rules",
                    help="file prefix of the rules page's graph preview screenshots")
    ap.add_argument("--print-shots", action="store_true",
                    help="also print the phone screenshots into the log as base64")
    ap.add_argument("--timeout", type=float, default=900, help="seconds to wait for the build")
    args = ap.parse_args(argv)

    from playwright.sync_api import sync_playwright

    log: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                          "--ignore-gpu-blocklist"])
        page = browser.new_page(viewport={"width": 1400, "height": 860})
        page.on("console", lambda m: log.append(f"[{m.type}] {m.text}"))
        page.on("pageerror", lambda e: log.append(f"[pageerror] {e}"))
        start = time.monotonic()
        page.goto(args.url.rstrip("/") + "/" + QUERY)
        status = ""
        note_seen = ""
        while time.monotonic() - start < args.timeout:
            status = page.locator("#status").inner_text().strip()
            note = page.locator("#browser-backend-note")
            if note.count():
                text = note.inner_text()
                if text != note_seen:
                    note_seen = text
                    print(f"{time.monotonic() - start:6.1f}s  {text}", flush=True)
                if "didn't start" in text:
                    break
            if BUILT.match(status) or "see console" in status:
                break
            time.sleep(2)
        elapsed = time.monotonic() - start
        # Let the frame settle, then keep the picture.
        page.wait_for_timeout(3000)
        page.screenshot(path=args.shot)
        # Then every enabled zone type, straight through the routes (the page's fetch goes to
        # the in-browser Python), so a failure in any generator shows here too.
        others, edit_failures = [], []
        if BUILT.match(status):
            others = page.evaluate(OTHERS_JS, args.timeout * 1000)
            edit_failures = check_edits(page, args.url.rstrip("/") + "/", args.edits_shot)
        phone_failures = phone_shots(browser, args.url.rstrip("/") + "/", args.timeout,
                                     args.phone_shots) if BUILT.match(status) else []
        preview_failures = preview_shots(browser, args.url.rstrip("/") + "/", args.timeout,
                                         args.preview_shots) if BUILT.match(status) else []
        browser.close()
    if args.print_shots:
        for which in ("folded", "controls", "panel"):
            print_shot(f"{args.phone_shots}-{which}.png")
        for which in ("", "-rule", "-phone"):
            print_shot(f"{args.preview_shots}{which}.png")

    print(f"{elapsed:6.1f}s  status: {status!r}")
    print("console:")
    for line in log[-60:]:
        print("  " + line)
    if not BUILT.match(status):
        print("FAILED: no dungeon was built and drawn", file=sys.stderr)
        return 1
    print("every zone type through /api/generate:")
    for o in others:
        print(f"  {o['zone_type']:<18} HTTP {o['status']}  {o['seconds']:6.1f}s  {o['note']}")
    bad = [o["zone_type"] for o in others if o["status"] != 200]
    if bad:
        print(f"FAILED: {', '.join(bad)} didn't build", file=sys.stderr)
        return 1
    if edit_failures or phone_failures or preview_failures:
        print("FAILED: " + "; ".join(edit_failures + phone_failures + preview_failures),
              file=sys.stderr)
        return 1
    print(f"OK: a dungeon was generated and drawn in the browser in {elapsed:.0f} s; "
          f"screenshot {args.shot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
