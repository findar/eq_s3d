"""
scripts/pages_smoke.py
----------------------
Open the built GitHub Pages site in headless Chromium, let it generate a dungeon in the
browser, and save a screenshot. Then build every zone type, and check that an edit saved on the
rules page is kept across a reload and goes away on reset, that the rules page draws its
graph preview and redraws it after an edit, and that the rule editor the viewer opens in a new
tab hands its saves back: an edit saved there is what the viewer tab's next build reads, and a
reset in one tab reaches the other. Then the rule editor's Save button, clicked: the button and
the status line show the save, the button is greyed until the next change, and a save that
gets no answer or is refused says why. Then the first-visit tutorials: each page shows its own
once, not again after a reload, and again from its ? button. The decorations page draws a
card's picture and an opened piece with no error on the console. The Pages workflow runs it
before it deploys.

    python scripts/pages_smoke.py http://localhost:8080/eq_s3d/ --shot pages-smoke.png

It also checks the accepted art packs (S-483, S-501): the first dungeon, asked for with no art
pack, draws materials from the default one, and built again from the page with Recipe textures
draws none; and the baseline page shows a row for every theme, the first with its count and a
link that asks for the pack. ``--no-pack-checks`` leaves these two out.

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


# Mark both tutorials (web/src/tour.ts) as seen, so they don't cover the pages under test.
TOURS_SEEN_JS = """try {
  localStorage.setItem("eq_s3d.tour.viewer.v1", "smoke");
  localStorage.setItem("eq_s3d.tour.rules.v1", "smoke");
} catch (e) {}"""


def quiet_context(browser, **kw):
    """A browser context whose pages have already seen the tutorials."""
    ctx = browser.new_context(**kw)
    ctx.add_init_script(TOURS_SEEN_JS)
    return ctx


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
        if BUILT.match(status) or "see console" in status or status.endswith("not built"):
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
    ctx = quiet_context(browser, viewport={"width": 390, "height": 844}, device_scale_factor=2,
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
    bad += rules_tab_on_phone(page, f"{prefix}-rules.png")
    ctx.close()
    return bad


# ---- The rule editor in its own tab (web/src/ruleslink.ts) ----

DEEP = '{id = "d", kind = "deep",     size = "huge"}'
DEEP_EDITED = '{id = "d", kind = "deep",     size = "small"}'

# In the editor's tab: open the classic set, make the deep end small in the text view.
EDITOR_EDIT_JS = """async ([rel, from, to]) => {
  await window.eqRulesOpen(rel);
  document.getElementById("view-text").click();
  const t = document.getElementById("text");
  const before = t.value;
  t.value = before.replace(from, to);
  t.dispatchEvent(new Event("input"));
  return { changed: t.value !== before };
}"""

# In the viewer: what the last build used and what its own Python holds.
VIEWER_STATE_JS = """async (rel) => ({
  ruleSet: document.getElementById("rule-set").value,
  option: document.getElementById("rule-set").selectedOptions[0]?.textContent ?? "",
  note: document.getElementById("rules-state-text").textContent,
  text: (await (await fetch("/api/rules/file/" + rel)).json()).text,
  saved: (await window.eqBrowserEdits.list()).map((e) => e.path),
})"""

# In any page: the rule file as that page's own Python has it.
FILE_TEXT_JS = """async (rel) => (await (await fetch("/api/rules/file/" + rel)).json()).text"""


def open_editor_tab(page, timeout_ms: float = 900_000):
    """Press Rules in the viewer: the rule editor's new tab, once its file list is drawn."""
    with page.context.expect_page(timeout=20_000) as info:
        page.locator("#open-rules").click()
    editor = info.value
    editor.wait_for_selector("#files button", timeout=timeout_ms)
    return editor


def rules_tab_round_trip(page, timeout: float, prefix: str) -> list[str]:
    """In the viewer: press Rules, edit the classic set in the editor's tab, press Build in the
    viewer there, and check the viewer tab (no third tab) built with that set from the edited
    file, though it runs a Python of its own. Then reset the edits in the viewer and check the
    editor's tab follows. Saves ``<prefix>.png`` (the editor tab) and ``<prefix>-built.png``
    (the viewer after the build). Returns the failures."""
    bad = []
    editor = open_editor_tab(page, timeout * 1000)
    got = editor.evaluate(EDITOR_EDIT_JS, [RULE_FILE, DEEP, DEEP_EDITED])
    if not got["changed"]:
        editor.close()
        return [f"the smoke test's edit didn't apply to {RULE_FILE} (the start node changed?)"]
    editor.wait_for_function(
        "() => document.getElementById('status').textContent.includes('Not saved yet')", timeout=60_000)
    editor.locator("#build-rooms").fill("8")
    editor.locator("#build-seed").fill("1")
    editor.wait_for_timeout(500)
    editor.screenshot(path=f"{prefix}.png")
    page.evaluate("() => { document.getElementById('status').textContent = 'waiting for the rules build'; }")
    editor.locator("#build-link").click()
    status = wait_built(page, timeout)
    page.wait_for_timeout(2000)
    page.screenshot(path=f"{prefix}-built.png")
    state = page.evaluate(VIEWER_STATE_JS, RULE_FILE)
    tabs = len(page.context.pages)
    msg = editor.locator("#build-msg").inner_text()
    print(f"rules tab: built {status!r} with rule set {state['ruleSet']!r} ({state['option']!r}); "
          f"note {state['note']!r}; stored {state['saved']}; {tabs} tabs; editor says {msg!r}")
    if not BUILT.match(status):
        bad.append(f"the editor's Build didn't build in the viewer tab ({status!r})")
    if tabs != 2:
        bad.append(f"the editor's Build opened another tab ({tabs} tabs) instead of using the viewer's")
    if state["ruleSet"] != "classic_eq":
        bad.append(f"the editor's Build didn't pick the edited set ({state['ruleSet']!r})")
    if DEEP_EDITED not in state["text"] or f"rules/{RULE_FILE}" not in state["saved"]:
        bad.append("the edit saved in the editor's tab isn't in the viewer's files")
    if RULE_FILE not in state["note"] or "your edit" not in state["option"]:
        bad.append(f"the viewer doesn't say the build uses your edited rules ({state['note']!r})")
    # A reset in the viewer reaches the editor's tab (browser/boot.ts, BroadcastChannel).
    page.evaluate("async () => window.eqBrowserEdits.reset(false)")
    try:
        editor.wait_for_function(
            "async ([rel, mark]) => !(await (await fetch('/api/rules/file/' + rel)).json()).text.includes(mark)",
            arg=[RULE_FILE, DEEP_EDITED], timeout=60_000, polling=1000)
    except Exception:  # noqa: BLE001 - reported below
        bad.append("a reset in the viewer didn't reach the editor's tab")
    editor.close()
    return bad


def rules_tab_on_phone(page, shot: str) -> list[str]:
    """The rule editor's tab, opened from the viewer at a phone's size: no sideways scroll.
    Saves ``shot``. Returns the failures."""
    editor = open_editor_tab(page)
    editor.evaluate("async (rel) => window.eqRulesOpen(rel)", RULE_FILE)
    editor.wait_for_timeout(1500)
    editor.screenshot(path=shot)
    wide = editor.evaluate("() => document.documentElement.scrollWidth")
    print(f"phone: the rule editor's tab is {wide}px wide")
    editor.close()
    if wide > 392:
        return [f"the rule editor scrolls sideways on a phone ({wide}px)"]
    return []


# ---- A save you can see (web/src/rules.ts save(); step 417 task 6) ----

SAVE_FILE = "rooms/layouts.toml"

# In the editor: note every state the Save button and the status line pass through.
SAVE_WATCH_JS = """() => {
  const b = document.getElementById("save"), s = document.getElementById("status");
  window.__saveSeen = [];
  const note = () => window.__saveSeen.push({ label: b.textContent, state: b.dataset.state || "",
    off: b.disabled, cls: s.className, text: s.textContent });
  for (const el of [b, s]) {
    new MutationObserver(note).observe(el, { attributes: true, childList: true, characterData: true, subtree: true });
  }
  note();
}"""

# In the editor: the Save button and the status line now, and every state seen since the watch.
SAVE_STATE_JS = """() => {
  const b = document.getElementById("save"), s = document.getElementById("status");
  return { label: b.textContent, state: b.dataset.state || "", off: b.disabled, cls: s.className,
           text: s.textContent, seen: window.__saveSeen || [] };
}"""

# In the editor: add a comment line in the text view (a change the loader takes).
SAVE_EDIT_JS = """(line) => {
  document.getElementById("view-text").click();
  const t = document.getElementById("text");
  t.value = t.value + "\\n" + line + "\\n";
  t.dispatchEvent(new Event("input"));
}"""

# In the editor: make the page's next posts to the save route get no answer ("throw"), or a
# refusal ("refuse"), or go through again ("").
SAVE_BREAK_JS = """(how) => {
  const real = window.__realFetch ?? (window.__realFetch = window.fetch);
  const isSave = (u) => String(u?.url ?? u).includes("/api/rules/save");
  if (how === "throw") {
    window.fetch = (u, o) => isSave(u) ? Promise.reject(new TypeError("smoke: no answer")) : real(u, o);
  } else if (how === "refuse") {
    window.fetch = (u, o) => isSave(u)
      ? Promise.resolve(new Response(JSON.stringify({ detail: "smoke: refused" }),
                                     { status: 400, headers: { "Content-Type": "application/json" } }))
      : real(u, o);
  } else {
    window.fetch = real;
  }
}"""

SAVE_LIT_JS = """() => {
  const b = document.getElementById("save");
  return !b.disabled && b.textContent === "Save"
    && document.getElementById("status").textContent.includes("Not saved yet");
}"""


def save_sign(browser, url: str, timeout: float, shot: str) -> list[str]:
    """The rule editor's Save button, clicked (not the route called): with nothing to save it is
    greyed; after a change the loader takes, a click shows "Saving…" then "Saved ✓" on the
    button and "Saved <path>" in the status line (its own look, not the check's line), and the
    button is then greyed until the next change. A save that gets no answer, and one the
    server refuses, each say why in the status line in the bad colour and leave Save lit.
    Saves ``shot`` (just after the save). Returns the failures."""
    bad = []
    ctx = quiet_context(browser, viewport={"width": 1400, "height": 860})
    page = ctx.new_page()
    try:
        page.goto(url + "rules.html?file=" + SAVE_FILE)
        page.wait_for_function(
            "() => document.getElementById('status').textContent.includes('The loader takes it')",
            timeout=timeout * 1000)
        page.evaluate(SAVE_WATCH_JS)
        start = page.evaluate(SAVE_STATE_JS)
        if not start["off"]:
            bad.append("Save is lit with nothing to save")

        # A save that works.
        page.evaluate(SAVE_EDIT_JS, MARK + " save")
        page.wait_for_function(SAVE_LIT_JS, timeout=60_000)
        before = page.evaluate(SAVE_STATE_JS)
        page.locator("#save").click()
        page.wait_for_function(
            "() => document.getElementById('status').classList.contains('saved')", timeout=120_000)
        page.screenshot(path=shot)
        saved = page.evaluate(SAVE_STATE_JS)
        page.wait_for_function(
            "() => document.getElementById('save').textContent === 'Save'", timeout=30_000)
        after = page.evaluate(SAVE_STATE_JS)
        seen = after["seen"]
        print(f"save: before {before['text']!r}; saved {saved['text']!r} ({saved['cls']!r}); button "
              f"{[x['label'] for i, x in enumerate(seen) if not i or seen[i - 1]['label'] != x['label']]}; "
              f"then greyed: {after['off']}")
        if not any(x["state"] == "busy" and x["off"] for x in seen):
            bad.append("the Save button didn't show the save on its way")
        if not any(x["state"] == "saved" and "Saved" in x["label"] for x in seen):
            bad.append("the Save button didn't show the save was done")
        if f"Saved {SAVE_FILE}" not in saved["text"] or "saved" not in saved["cls"].split():
            bad.append(f"the status line doesn't say Saved {SAVE_FILE} ({saved['text']!r})")
        if saved["text"] == before["text"] or saved["cls"] == before["cls"]:
            bad.append("the status line after a save reads like the line before it")
        if not after["off"]:
            bad.append("Save stayed lit after a save, with nothing more to save")
        if MARK + " save" not in page.evaluate(FILE_TEXT_JS, SAVE_FILE):
            bad.append("the Save button's save didn't reach the file")

        # The next change lights it again; then a save with no answer, and a refused one.
        for how, want in (("throw", "smoke: no answer"), ("refuse", "smoke: refused")):
            page.evaluate(SAVE_EDIT_JS, f"{MARK} {how}")
            try:
                page.wait_for_function(SAVE_LIT_JS, timeout=60_000)
            except Exception:  # noqa: BLE001 - reported below
                bad.append("Save didn't light again at the next change")
                break
            page.evaluate(SAVE_BREAK_JS, how)
            page.locator("#save").click()
            try:
                page.wait_for_function(
                    "() => document.getElementById('status').classList.contains('bad')", timeout=60_000)
            except Exception:  # noqa: BLE001 - reported below
                pass
            failed = page.evaluate(SAVE_STATE_JS)
            page.evaluate(SAVE_BREAK_JS, "")
            print(f"save ({how}): {failed['text']!r} ({failed['cls']!r}); button {failed['label']!r}, "
                  f"greyed: {failed['off']}")
            if "bad" not in failed["cls"].split() or "Not saved" not in failed["text"] \
                    or want not in failed["text"]:
                bad.append(f"a save that fails ({how}) doesn't say why ({failed['text']!r})")
            if failed["off"] or failed["label"] != "Save":
                bad.append(f"Save isn't lit after a save that fails ({how})")
    except Exception as e:  # noqa: BLE001 - reported
        bad.append(f"the Save button's check stopped ({e})")
    ctx.close()
    return bad


# ---- The first-visit tutorials (web/src/tour.ts) ----

def tour_steps(page) -> int:
    """How many steps the open tutorial has ("1 of 8" -> 8)."""
    return int(page.locator(".tour-count").text_content().split(" of ")[-1])


def finish_tour(page) -> None:
    for _ in range(20):
        if not page.locator(".tour").count():
            return
        page.locator(".tour-next").click()
        page.wait_for_timeout(150)


def tour_checks(browser, url: str, timeout: float, prefix: str) -> list[str]:
    """A browser that has seen neither tutorial: the viewer shows its own at once, not after a
    reload, and again from ?; the rule editor shows its own (a different one) once its files
    are in, then not after a reload. A phone shows the viewer's inside the screen. Saves
    ``<prefix>-viewer.png``, ``-rules.png`` and ``-phone.png``. Returns the failures."""
    bad = []
    ctx = browser.new_context(viewport={"width": 1400, "height": 860})
    page = ctx.new_page()
    page.goto(url)
    try:
        page.wait_for_selector(".tour-card", timeout=60_000)
    except Exception:  # noqa: BLE001 - reported below
        ctx.close()
        return ["the viewer showed no tutorial on a first visit"]
    n = tour_steps(page)
    page.locator(".tour-next").click()
    page.wait_for_timeout(400)
    page.screenshot(path=f"{prefix}-viewer.png")
    finish_tour(page)
    if page.locator(".tour").count():
        bad.append("the viewer's tutorial didn't close at its last step")
    page.reload()
    page.wait_for_timeout(4000)
    again = page.locator(".tour").count()
    page.locator("#show-tour").click()
    replay = page.locator(".tour-card").count()
    page.keyboard.press("Escape")
    print(f"tour: viewer {n} steps; after a reload {again} shown; ? shows it: {bool(replay)}")
    if again:
        bad.append("the viewer's tutorial showed again after a reload")
    if not replay:
        bad.append("the ? button didn't show the viewer's tutorial")

    page.goto(url + "rules.html")
    try:
        page.wait_for_selector(".tour-card", timeout=timeout * 1000)
        m = tour_steps(page)
        title = page.locator("#tour-title").inner_text()
        for _ in range(2):
            page.locator(".tour-next").click()
            page.wait_for_timeout(300)
        page.screenshot(path=f"{prefix}-rules.png")
        page.locator(".tour-skip").click()
        page.reload()
        page.wait_for_selector("#files button", timeout=timeout * 1000)
        page.wait_for_timeout(3000)
        again = page.locator(".tour").count()
        print(f"tour: rule editor {m} steps, first {title!r}; after a reload {again} shown")
        if title == "Welcome to eq_s3d":
            bad.append("the rule editor showed the viewer's tutorial")
        if again:
            bad.append("the rule editor's tutorial showed again after a reload")
    except Exception as e:  # noqa: BLE001 - reported
        bad.append(f"the rule editor showed no tutorial on a first visit ({e})")
    ctx.close()

    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(url)
    try:
        page.wait_for_selector(".tour-card", timeout=60_000)
        page.locator(".tour-next").click()
        page.wait_for_timeout(400)
        page.screenshot(path=f"{prefix}-phone.png")
        box = page.locator(".tour-card").bounding_box()
        if box["x"] < 0 or box["x"] + box["width"] > 391 or box["y"] + box["height"] > 845:
            bad.append(f"the tutorial's card runs off a phone's screen ({box})")
    except Exception as e:  # noqa: BLE001 - reported
        bad.append(f"the viewer showed no tutorial on a phone ({e})")
    ctx.close()
    return bad


# ---- An accepted art pack, asked for in the page (S-483-Req-4) ----

# The longest each of the two pack checks waits (seconds): both running out still leaves the
# deploy's 40 minutes room for the rest of the run, so it ends by saying what failed.
PACK_WAIT = 600

# In the viewer: the build's texture readout (the sidecar's Texture_Manifest as the page lists
# it, main.ts updatePanel): how many materials, and the ones the page says a pack drew.
PACK_READOUT_JS = """() => {
  const rows = [...document.querySelectorAll("#m-texture-list .row")]
    .map((r) => [...r.querySelectorAll("span")].map((s) => s.textContent));
  return { materials: rows.length, packed: rows.filter((r) => r[1] === "pack").map((r) => r[0]),
           textures: document.getElementById("m-textures")?.textContent ?? "",
           link: location.search };
}"""

# In the viewer: what the Art pack control offers (from /api/controls) and has chosen.
PACK_OFFERED_JS = """() => {
  const e = document.getElementById("pack");
  return { offered: [...e.options].map((o) => o.value).filter(Boolean), chosen: e.value };
}"""

# In the viewer: set the Textures control as a person would (its change handlers run).
TEXTURES_SET_JS = """(value) => {
  const e = document.getElementById("textures");
  e.value = value;
  e.dispatchEvent(new Event("change", { bubbles: true }));
  e.dispatchEvent(new Event("input", { bubbles: true }));
}"""


def pack_build(page, timeout: float, shot: str) -> list[str]:
    """The viewer has just drawn the first dungeon, asked for with no art pack: the Art pack
    control has the first pack it offers chosen, and the readout names materials that pack
    drew. Choose Recipe textures and press Generate (the page's own request, the same Controls
    and seed): the zone builds, and its readout names none drawn by a pack. Saves ``shot``.
    Returns the failures."""
    start = time.monotonic()
    plain = page.evaluate(PACK_READOUT_JS)
    control = page.evaluate(PACK_OFFERED_JS)
    if not control["offered"]:
        return ["the page offers no art pack (/api/controls lists none under pack)"]
    page.screenshot(path=shot)
    page.evaluate(TEXTURES_SET_JS, "recipe")
    page.evaluate("() => { document.getElementById('status').textContent = 'waiting for the recipe build'; }")
    page.locator("#generate").click()
    status = wait_built(page, timeout)
    page.wait_for_timeout(2000)
    recipe = page.evaluate(PACK_READOUT_JS)
    page.evaluate(TEXTURES_SET_JS, "")
    print(f"pack: {control['chosen']!r} chosen; with no pack asked {len(plain['packed'])} of "
          f"{plain['materials']} materials drawn from it {plain['packed']}; recipe: {status!r}, "
          f"{len(recipe['packed'])} of {recipe['materials']}, Textures says "
          f"{recipe['textures']!r}; {time.monotonic() - start:.0f} s")
    bad = []
    if control["chosen"] != control["offered"][0]:
        bad.append(f"the Art pack control has {control['chosen']!r} chosen, not the pack")
    if not plain["packed"]:
        bad.append(f"a dungeon asked for with no art pack drew no material from the default one "
                   f"({plain['materials']} materials)")
    if not BUILT.match(status):
        return [*bad, f"the dungeon with Recipe textures didn't build ({status!r})"]
    if not recipe["materials"] or recipe["packed"]:
        bad.append(f"a dungeon with Recipe textures drew {recipe['packed']} from a pack "
                   f"({recipe['materials']} materials)")
    if not bad:
        print("pack: passed (the default build draws the painted pictures; Recipe draws none)")
    return bad


# In the baseline page: the themes /api/controls lists, the rows shown, and the first row.
BASELINE_JS = """async () => {
  const themes = (await (await fetch("/api/controls")).json()).dungeon_theme.values;
  const rows = [...document.querySelectorAll("#rows tr")];
  const first = rows[0];
  return { themes, rows: rows.map((r) => r.dataset.theme ?? ""),
           count: first?.querySelector(".count")?.textContent ?? "",
           href: first?.querySelector("a.build")?.getAttribute("href") ?? "",
           status: document.getElementById("status").textContent };
}"""
BASELINE_COUNT = re.compile(r"^(\d+) of (\d+) from the pack$")


def baseline_page(browser, url: str, timeout: float, shot: str) -> list[str]:
    """The art pack baseline page (web/baseline.html): one row for each theme /api/controls
    lists, the first row with its "N of M from the pack" inside ``timeout``, and that row's
    link asks for the pack. The numbers are read, never compared with ones written here: the
    deploy counts on another system. Saves ``shot``. Returns the failures."""
    start = time.monotonic()
    ctx = quiet_context(browser, viewport={"width": 1400, "height": 860})
    page = ctx.new_page()
    bad = []
    try:
        page.goto(url + "baseline.html")
        try:
            page.wait_for_function(
                "() => document.querySelector('#rows tr')?.dataset.painted !== undefined",
                timeout=timeout * 1000)
        except Exception:  # noqa: BLE001 - reported below
            pass
        got = page.evaluate(BASELINE_JS)
        page.screenshot(path=shot)
        print(f"baseline: {len(got['rows'])} rows for {len(got['themes'])} themes; first row "
              f"{got['count']!r}, link {got['href']!r}; {got['status']!r}; "
              f"{time.monotonic() - start:.0f} s")
        if not got["themes"] or got["rows"] != got["themes"]:
            bad.append(f"the baseline page's rows {got['rows']} aren't the themes {got['themes']}")
        m = BASELINE_COUNT.match(got["count"].strip())
        if not m or not 0 <= int(m[1]) <= int(m[2]) or int(m[2]) == 0:
            bad.append(f"the baseline page's first row has no count in time ({got['count']!r}; "
                       f"{got['status']!r})")
        if "pack=" not in got["href"] or "generate=1" not in got["href"]:
            bad.append(f"the baseline page's first link doesn't ask for the pack ({got['href']!r})")
    except Exception as e:  # noqa: BLE001 - reported
        bad.append(f"the baseline page's check stopped ({e})")
    ctx.close()
    if not bad:
        print("baseline: passed (a row for every theme; the first has its count and a link with the pack)")
    return bad


RULE_FILE = "topology/classic_eq.toml"


def decorations_page(browser, url: str, timeout: float, shot: str) -> list[str]:
    """The decorations page (web/decorations.html, S-511): a card's picture is drawn, and the
    first piece opens and draws, with nothing on the console but a missing site icon."""
    ctx = quiet_context(browser, viewport={"width": 1400, "height": 860})
    page = ctx.new_page()
    errors: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error"
            and "favicon" not in f"{m.text} {m.location.get('url', '')}" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    bad: list[str] = []
    try:
        page.goto(url + "decorations.html")
        page.locator(".card img").first.wait_for(timeout=timeout * 1000)
        page.locator(".card").first.click()
        page.wait_for_function(
            "() => document.getElementById('large-size').textContent.includes('tall')",
            timeout=timeout * 1000)
        page.wait_for_timeout(1000)
        page.screenshot(path=shot)
    except Exception as e:  # a timeout: report it with the console
        bad.append(f"the decorations page drew no piece ({e})")
    ctx.close()
    bad += [f"the decorations page's console: {e}" for e in errors]
    if not bad:
        print("decorations: passed (a card drawn, a piece opened, no console error)")
    return bad


def preview_shots(browser, url: str, timeout: float, prefix: str) -> list[str]:
    """The rules page's graph preview, on a wide screen and a phone: open the classic set, wait
    for the sample graphs, open the first rule that fired, then edit its text (unsaved) and
    check the preview redraws. Saves ``<prefix>.png``, ``-rule.png`` and ``-phone.png``.
    Returns the failures."""
    bad = []
    for name, view, mobile in (("", {"width": 1600, "height": 1000}, False),
                               ("-phone", {"width": 390, "height": 844}, True)):
        ctx = quiet_context(browser, viewport=view, device_scale_factor=2 if mobile else 1,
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
            page.locator("#view-text").click()      # a rule set opens as a form; edit its text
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
    ap.add_argument("--preview-shots", dest="rules_preview_shots", default="pages-rules",
                    help="file prefix of the rules page's graph preview screenshots")
    ap.add_argument("--rules-tab-shots", default="pages-rulestab",
                    help="file prefix of the rule editor tab's screenshots")
    ap.add_argument("--tour-shots", default="pages-tour",
                    help="file prefix of the tutorials' screenshots")
    ap.add_argument("--pack-checks", action=argparse.BooleanOptionalAction, default=True,
                    help="run the two art pack checks (S-483); --no-pack-checks leaves them out")
    ap.add_argument("--pack-shot", default="pages-pack.png",
                    help="where to save the screenshot of the dungeon built with an art pack")
    ap.add_argument("--baseline-shot", default="pages-baseline.png",
                    help="where to save the screenshot of the art pack baseline page")
    ap.add_argument("--decorations-shot", default="pages-decorations.png",
                    help="where to save the screenshot of an opened piece on the decorations page")
    ap.add_argument("--print-shots", action="store_true",
                    help="also print the phone screenshots into the log as base64")
    ap.add_argument("--timeout", type=float, default=900, help="seconds to wait for the build")
    args = ap.parse_args(argv)

    from playwright.sync_api import sync_playwright

    log: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                          "--ignore-gpu-blocklist"])
        main_ctx = quiet_context(browser, viewport={"width": 1400, "height": 860})
        page = main_ctx.new_page()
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
            if BUILT.match(status) or "see console" in status or status.endswith("not built"):
                break
            time.sleep(2)
        elapsed = time.monotonic() - start
        # Let the frame settle, then keep the picture.
        page.wait_for_timeout(3000)
        page.screenshot(path=args.shot)
        # Then every enabled zone type, straight through the routes (the page's fetch goes to
        # the in-browser Python), so a failure in any generator shows here too.
        others, edit_failures, pack_failures = [], [], []
        if BUILT.match(status):
            # The same dungeon again with an art pack, from the page's own controls (S-483).
            if args.pack_checks:
                pack_failures = pack_build(page, min(args.timeout, PACK_WAIT), args.pack_shot)
            others = page.evaluate(OTHERS_JS, args.timeout * 1000)
            edit_failures = check_edits(page, args.url.rstrip("/") + "/", args.edits_shot)
            # check_edits ends on a fresh load, which builds a zone of its own first.
            wait_built(page, args.timeout)
            edit_failures += rules_tab_round_trip(page, args.timeout, args.rules_tab_shots)
        phone_failures = phone_shots(browser, args.url.rstrip("/") + "/", args.timeout,
                                     args.phone_shots) if BUILT.match(status) else []
        preview_failures = preview_shots(browser, args.url.rstrip("/") + "/", args.timeout,
                                         args.rules_preview_shots) if BUILT.match(status) else []
        save_failures = save_sign(browser, args.url.rstrip("/") + "/", args.timeout,
                                  f"{args.rules_preview_shots}-save.png") if BUILT.match(status) else []
        tour_failures = tour_checks(browser, args.url.rstrip("/") + "/", args.timeout,
                                    args.tour_shots) if BUILT.match(status) else []
        if args.pack_checks and BUILT.match(status):
            pack_failures += baseline_page(browser, args.url.rstrip("/") + "/",
                                           min(args.timeout, PACK_WAIT), args.baseline_shot)
        piece_failures = decorations_page(browser, args.url.rstrip("/") + "/",
                                          min(args.timeout, PACK_WAIT), args.decorations_shot)
        browser.close()
    if args.print_shots:
        for which in ("folded", "controls", "panel", "rules"):
            print_shot(f"{args.phone_shots}-{which}.png")
        for which in ("", "-rule", "-phone", "-save"):
            print_shot(f"{args.rules_preview_shots}{which}.png")
        for which in ("", "-built"):
            print_shot(f"{args.rules_tab_shots}{which}.png")
        for which in ("-viewer", "-rules", "-phone"):
            print_shot(f"{args.tour_shots}{which}.png")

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
    if (edit_failures or phone_failures or preview_failures or save_failures or tour_failures
            or pack_failures or piece_failures):
        print("FAILED: " + "; ".join(edit_failures + phone_failures + preview_failures + save_failures
                                     + tour_failures + pack_failures + piece_failures),
              file=sys.stderr)
        return 1
    print(f"OK: a dungeon was generated and drawn in the browser in {elapsed:.0f} s; "
          f"screenshot {args.shot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
