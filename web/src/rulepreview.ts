// rulepreview.ts: the rule editor's graph preview (POST /api/rules/preview).
//
// For a topology rule set or layer, what the file being edited grows, unsaved: sample graphs
// for the whole set (one per seed), then a card per rule with its before and after diagram and
// the graphs it can make: a graph from one of the sample grows just before the rule fired,
// ringed where the rule matches, then the graphs it makes at those places, the grow's own pick
// first. Nodes stay abstract (kind and size, no room geometry). The drawings are the server's
// (generators/topology/draw.py), so the page and `scripts/topology_rules.py draw` agree.
//
// It redraws a moment after each edit the loader takes; an edit it refuses leaves the last
// good preview up, dimmed. The card of the rule the text cursor is in opens and is marked.

const PREVIEW_FAMILIES = new Set(["topology"]);
const REDRAW_MS = 450;

interface Measures { rooms: number; dead_end_share: number; loops: number; deep_end_distance: number | null }
interface Sample {
  seed: number; rooms: number; ok: boolean; error: string | null; svg: string | null;
  fired: Record<string, number>; measures: Measures | null;
}
interface After { picked: boolean; matched: string[]; svg: string }
interface Group { sample: number; seed: number; stage: string; step: number; places: number; before: string; afters: After[] }
interface RuleCard {
  name: string; description: string; source: string; stages: string[]; when: string; holds: boolean;
  diagram: string; notes: string[]; fired_in: number; fired: number;
  permutations: Group[]; never_picked: boolean; why_not: string | null;
}
interface Preview {
  set: string; description: string; layers: string[]; rooms: number; seed: number;
  context: { theme: string | null; race: string | null; race_scale: number | null };
  style: string; legend: string; start: string; samples: Sample[]; rules: RuleCard[];
}
interface Answer {
  path: string; family: string; kind: string | null; errors: string[]; themes: string[];
  theme: string | null; race: string | null; message: string; preview: Preview | null; detail?: string;
}

export interface PreviewHost {
  /** The edit as the check and save routes take it: the path and the text (or a form's data). */
  editBody(): object;
}

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

/** An element holding one of the server's SVG drawings (its text is escaped server-side). */
function drawing(svg: string, cls = "pv-svg"): HTMLElement {
  const d = el("div", cls);
  d.innerHTML = svg;
  return d;
}

function figure(svg: string, caption: string, cls = ""): HTMLElement {
  const f = el("figure", cls);
  f.append(drawing(svg), el("figcaption", "", caption));
  return f;
}

function plural(n: number, one: string, many = one + "s"): string {
  return `${n} ${n === 1 ? one : many}`;
}

export function initPreview(host: PreviewHost) {
  let active = false;
  let timer = 0;
  let seq = 0;
  let theme = "";
  let focus: string | null = null;
  const openCards = new Set<string>();
  const body = $("pv-body");
  const status = $("pv-status");

  const setStatus = (text: string, bad = false) => {
    status.textContent = text;
    status.classList.toggle("bad", bad);
  };

  function schedule(ms: number) {
    if (!active) return;
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void run(), ms);
  }

  async function run() {
    const mine = ++seq;
    setStatus("Growing graphs…");
    body.classList.add("busy");
    const rooms = Number($<HTMLInputElement>("pv-rooms").value) || 12;
    const seed = Number($<HTMLInputElement>("pv-seed").value) || 0;
    const race = $<HTMLSelectElement>("pv-race").value;
    const req = { ...host.editBody(), rooms: Math.round(rooms), seed: Math.round(seed),
                  race: race || null, theme: theme || null };
    let res: Response;
    let ans: Answer;
    try {
      res = await fetch("/api/rules/preview", { method: "POST", headers: { "Content-Type": "application/json" },
                                                body: JSON.stringify(req) });
      ans = await res.json();
    } catch (err) {
      if (mine !== seq) return;
      body.classList.remove("busy");
      setStatus(`The preview didn't load: ${(err as Error).message}`, true);
      return;
    }
    if (mine !== seq) return;
    body.classList.remove("busy");
    if (!res.ok) {
      setStatus(`The preview didn't load: ${typeof ans.detail === "string" ? ans.detail : res.status}`, true);
      return;
    }
    if (ans.kind === null) {
      show(false);
      return;
    }
    fillThemes(ans);
    if (ans.errors.length || !ans.preview) {
      body.classList.add("stale");
      setStatus(ans.errors.length
        ? "The loader refuses this edit, so the preview shows the last version it took."
        : ans.message, !!ans.errors.length);
      return;
    }
    body.classList.remove("stale");
    render(ans.preview, ans.message);
  }

  function fillThemes(ans: Answer) {
    const wrap = $("pv-theme-wrap");
    const sel = $<HTMLSelectElement>("pv-theme");
    wrap.hidden = ans.themes.length === 0;
    const isThemes = ans.path.endsWith("themes.toml");
    const isLayer = ans.path.includes("/layers/");
    const opts = [...(isThemes || isLayer ? [] : [new Option("(the set alone)", "")]),
                  ...ans.themes.map((t) => new Option(t, t))];
    sel.replaceChildren(...opts);
    sel.value = ans.theme ?? "";
    theme = sel.value;
  }

  function injectStyle(css: string) {
    let s = document.getElementById("pv-style");
    if (!s) {
      s = document.createElement("style");
      s.id = "pv-style";
      document.head.append(s);
    }
    if (s.textContent !== css) s.textContent = css;
  }

  function render(p: Preview, message: string) {
    injectStyle(p.style);
    const ok = p.samples.filter((s) => s.ok).length;
    const race = p.context.race ? `race ${p.context.race}` : "no race (race scale 1)";
    setStatus(`${plural(p.samples.length, "graph")} of ${p.rooms} rooms, seeds ${p.seed} to ` +
              `${p.seed + p.samples.length - 1}, ${race}` +
              (p.context.theme ? `, theme ${p.context.theme}` : "") +
              (ok < p.samples.length ? `. ${p.samples.length - ok} failed to grow.` : "."));
    const scroll = body.scrollTop;
    body.replaceChildren();

    const head = el("p", "pv-head");
    head.append(el("strong", "", p.set), " ", p.description);
    if (p.layers.length) head.append(el("span", "muted", ` (with ${p.layers.join(", ")})`));
    if (message) head.append(el("span", "muted", ` ${message}`));
    body.append(head);

    body.append(el("h3", "", "What the whole set grows"));
    const grid = el("div", "pv-grid");
    for (const s of p.samples) {
      if (!s.ok || !s.svg) {
        const f = el("figure", "pv-failed");
        f.append(el("div", "pv-error", s.error ?? "failed"), el("figcaption", "", `Seed ${s.seed}: didn't grow`));
        grid.append(f);
        continue;
      }
      const m = s.measures!;
      const f = figure(s.svg, `Seed ${s.seed}: ${plural(m.loops, "loop")}, ` +
                       `${Math.round(m.dead_end_share * 100)}% dead ends`);
      f.title = "Rules fired: " + Object.entries(s.fired).sort((a, b) => b[1] - a[1])
        .map(([r, n]) => (n > 1 ? `${r} x${n}` : r)).join(", ");
      grid.append(f);
    }
    body.append(grid);

    const key = el("details", "pv-key");
    key.append(el("summary", "", "Key and start graph"));
    key.append(drawing(p.legend), figure(p.start, "The start graph"));
    body.append(key);

    if (p.rules.length) {
      body.append(el("h3", "", `Rules (${p.rules.length})`));
      body.append(el("p", "muted", "Open a rule to see what it can make. A ringed node on a " +
                                   "before graph is a place the rule matches; on an after " +
                                   "graph, a node the rule made or kept."));
      for (const r of p.rules) body.append(card(r, p.samples.length));
    }
    body.scrollTop = scroll;
    markFocus(false);
  }

  function card(r: RuleCard, samples: number): HTMLElement {
    const d = el("details", "pv-rule");
    d.dataset.rule = r.name;
    d.open = openCards.has(r.name) || r.name === focus;
    d.addEventListener("toggle", () => { if (d.open) openCards.add(r.name); else openCards.delete(r.name); });
    const sum = el("summary");
    sum.append(el("span", "pv-name", r.name));
    const badge = !r.holds ? el("span", "pv-badge off", "off for this build")
      : r.fired_in ? el("span", "pv-badge", `fired in ${r.fired_in} of ${samples}`)
      : el("span", "pv-badge none", "never fired");
    sum.append(badge);
    if (r.stages.length) sum.append(el("span", "muted", r.stages.join(", ")));
    else sum.append(el("span", "muted", "in no stage"));
    d.append(sum);

    const inner = el("div", "pv-rule-body");
    inner.append(el("p", "", r.description));
    inner.append(drawing(r.diagram, "pv-svg pv-diagram"));
    const notes = el("ul", "pv-notes");
    for (const n of r.notes) notes.append(el("li", "", n));
    inner.append(notes);

    if (r.permutations.length) {
      inner.append(el("h4", "", r.never_picked
        ? "The grows never picked it, but here it could go"
        : "What it can make"));
      for (const g of r.permutations) {
        inner.append(el("p", "muted",
          `Seed ${g.seed}, stage “${g.stage}”, step ${g.step}: ` +
          `${plural(g.places, "place")} it can go` +
          (g.afters.length < g.places ? `, ${g.afters.length} shown.` : ".")));
        const row = el("div", "pv-row");
        row.append(figure(g.before, "Before"));
        row.append(el("span", "pv-arrow", "→"));
        for (const a of g.afters) {
          row.append(figure(a.svg, a.picked ? "The grow's pick" : "Another place", a.picked ? "picked" : ""));
        }
        inner.append(row);
      }
    } else if (r.why_not) {
      inner.append(el("p", "pv-why", r.why_not));
    }
    d.append(inner);
    return d;
  }

  function markFocus(scroll: boolean) {
    for (const d of body.querySelectorAll<HTMLDetailsElement>("details.pv-rule")) {
      const on = d.dataset.rule === focus;
      d.classList.toggle("editing", on);
      if (on && !d.open) d.open = true;
      if (on && scroll) d.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }

  function show(on: boolean) {
    $("preview").hidden = !on;
    $("work").classList.toggle("split", on);
  }

  for (const id of ["pv-rooms", "pv-seed", "pv-race"]) {
    $(id).addEventListener("change", () => schedule(0));
  }
  $("pv-theme").addEventListener("change", () => {
    theme = $<HTMLSelectElement>("pv-theme").value;
    schedule(0);
  });
  $("pv-next").addEventListener("click", () => {
    const i = $<HTMLInputElement>("pv-seed");
    i.value = String((Number(i.value) || 0) + 6);
    schedule(0);
  });

  return {
    /** Whether files of this family have a preview. */
    has(family: string | null): boolean {
      return !!family && PREVIEW_FAMILIES.has(family);
    },
    /** A file was opened: show the panel for a family with a preview, and draw it. */
    open(family: string | null) {
      active = !!family && PREVIEW_FAMILIES.has(family);
      seq++;
      window.clearTimeout(timer);
      theme = "";
      focus = null;
      openCards.clear();
      body.replaceChildren();
      body.classList.remove("stale");
      setStatus("");
      show(active);
      if (active) schedule(0);
    },
    /** The loader checked an edit: redraw when it took it, else dim the last preview. */
    edited(ok: boolean) {
      if (!active) return;
      if (ok) schedule(REDRAW_MS);
      else {
        body.classList.add("stale");
        setStatus("The loader refuses this edit, so the preview shows the last version it took.", true);
      }
    },
    /** The text cursor moved: open and mark the card of the rule it is in. */
    caret(text: string, pos: number) {
      if (!active) return;
      const before = text.slice(0, pos);
      const heads = [...before.matchAll(/^\s*\[rules\.([A-Za-z0-9_-]+)\]/gm)];
      const next = heads.length ? heads[heads.length - 1][1] : null;
      // A later table header (the recipe, another table) ends the rule.
      const lastHead = [...before.matchAll(/^\s*\[\[?([^\]]+)\]\]?/gm)].pop();
      const name = lastHead && lastHead[1].startsWith("rules.") ? next : null;
      if (name === focus) return;
      focus = name;
      if (name) openCards.add(name);
      markFocus(true);
    },
  };
}
