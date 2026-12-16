// autoform.ts: a form for any rule file, built from the file's own data (step: forms for every
// rule family).
//
// Every rule family that has no hand-made form opens in this one. It walks the parsed file:
// a table becomes a group of fields, a list of tables a list of cards, a list of names a row of
// chips, a string a text box that offers the known names for its key, a number a number box, a
// true/false a tick box. The family's hints (generators/rule_registry.py RuleFamily.hints)
// add labels, one-line help, closed lists, the fields a table may add and what a new entry
// starts as. A file with a new key or a new family needs no change here: it shows up as fields
// at once, and its hints only make it read better.
//
// The page sends the edited data back; the server writes each changed value into the file's
// text in place (rule_schema.apply_data), so comments stay, and the file's own loader checks it.

import type { Vocabulary } from "./rulenames";

type Json = null | boolean | number | string | Json[] | { [k: string]: Json };
type Table = { [k: string]: Json };

export interface Hint {
  label?: string;
  help?: string;
  kind?: string;
  values?: string[];
  keys?: string[];
  new?: Json;
  type?: "number" | "int" | "bool" | "text" | "names";
}

interface Ctx {
  hints: Record<string, Hint>;
  vocab: Vocabulary | null;
  family: string;
  changed: () => void;
  rerender: () => void;
  datalists: Map<string, string>;
  host: HTMLElement;
}

const open = new Set<string>();     // the sections and cards left open, by path

// ---------------------------------------------------------------------------
// Hints
// ---------------------------------------------------------------------------

/** "roles.*.by[].looks" as its parts: ["roles", "*", "by", "[]", "looks"]. */
function parts(pattern: string): string[] {
  const out: string[] = [];
  for (const seg of pattern.split(".")) {
    const m = /^(.*?)((?:\[\])*)$/.exec(seg)!;
    if (m[1]) out.push(m[1]);
    for (let i = 0; i < m[2].length / 2; i++) out.push("[]");
  }
  return out;
}

/** The hint for a value at ``path`` (keys, and "[]" for a list's element): the pattern that
 *  matches with the fewest wildcards. */
export function hintFor(hints: Record<string, Hint>, path: string[]): Hint {
  let best: Hint | null = null;
  let bestStars = Infinity;
  for (const [pattern, hint] of Object.entries(hints)) {
    const p = parts(pattern);
    if (p.length !== path.length) continue;
    let stars = 0;
    let ok = true;
    for (let i = 0; i < p.length; i++) {
      if (p[i] === path[i]) continue;
      if (p[i] === "*" && path[i] !== "[]") { stars++; continue; }
      ok = false;
      break;
    }
    if (ok && stars < bestStars) { best = hint; bestStars = stars; }
  }
  return best ?? {};
}

/** The key a value hangs from: its own, or its list's for a list's element. */
function ownKey(path: string[]): string {
  for (let i = path.length - 1; i >= 0; i--) if (path[i] !== "[]") return path[i];
  return "";
}

function kindFor(ctx: Ctx, path: string[], hint: Hint): string | undefined {
  if (hint.kind) return hint.kind;
  const key = ownKey(path);
  const v = ctx.vocab;
  return v?.family_keys[ctx.family]?.[key] ?? v?.keys[key];
}

function namesOf(ctx: Ctx, kind: string | undefined): string[] {
  return kind ? ctx.vocab?.names[kind] ?? [] : [];
}

/** A <datalist> of the names of ``kind``, made once per form. */
function datalist(ctx: Ctx, kind: string | undefined): string | null {
  const names = namesOf(ctx, kind);
  if (!kind || !names.length) return null;
  let id = ctx.datalists.get(kind);
  if (!id) {
    id = `af-names-${kind}`;
    const dl = document.createElement("datalist");
    dl.id = id;
    for (const n of names) dl.append(new Option(n, n));
    ctx.host.append(dl);
    ctx.datalists.set(kind, id);
  }
  return id;
}

// ---------------------------------------------------------------------------
// Small parts
// ---------------------------------------------------------------------------

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

function button(label: string, title: string, onClick: () => void, cls = ""): HTMLButtonElement {
  const b = el("button", cls, label);
  b.type = "button";
  b.title = title;
  b.addEventListener("click", onClick);
  return b;
}

function isTable(v: Json | undefined): v is Table {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function clone<T extends Json>(v: T): T {
  return JSON.parse(JSON.stringify(v));
}

function labelOf(key: string, hint: Hint): string {
  return hint.label ?? key.replace(/_/g, " ");
}

function helpLine(hint: Hint): HTMLElement | null {
  return hint.help ? el("div", "af-help", hint.help) : null;
}

/** What a new value starts as: the hint's, else the shape of the value it sits beside. */
function fresh(hint: Hint, like?: Json): Json {
  if (hint.new !== undefined) return clone(hint.new);
  if (hint.type === "names") return [];
  if (hint.type === "number" || hint.type === "int") return 0;
  if (hint.type === "bool") return false;
  if (like !== undefined && like !== null) return clone(like);
  return "";
}

// ---------------------------------------------------------------------------
// Values
// ---------------------------------------------------------------------------

/** The control for the value at ``holder[key]`` (``path`` ends in ``key``, or "[]"). */
function valueControl(ctx: Ctx, holder: Table | Json[], key: string | number, path: string[]): HTMLElement {
  const v = (holder as any)[key] as Json;
  const hint = hintFor(ctx.hints, path);
  const set = (x: Json) => { (holder as any)[key] = x; ctx.changed(); };

  if (isTable(v)) return tableGroup(ctx, v, path, hint);
  if (Array.isArray(v)) {
    if (v.length && v.every(isTable)) return cardList(ctx, v as Table[], path, hint);
    if (v.every((x) => typeof x === "string" || typeof x === "number")) return chips(ctx, v, path, hint);
    return rawBox(ctx, v, set);
  }
  if (typeof v === "boolean" || hint.type === "bool") {
    const c = el("input");
    c.type = "checkbox";
    c.checked = v === true;
    c.addEventListener("change", () => set(c.checked));
    return c;
  }
  if (typeof v === "number" || hint.type === "number" || hint.type === "int") {
    const i = el("input", "af-num");
    i.type = "number";
    i.step = hint.type === "int" || (typeof v === "number" && Number.isInteger(v) && hint.type !== "number") ? "1" : "any";
    i.value = typeof v === "number" ? String(v) : "";
    i.addEventListener("input", () => { if (!Number.isNaN(i.valueAsNumber)) set(i.valueAsNumber); });
    return i;
  }
  const kind = kindFor(ctx, path, hint);
  if (hint.values?.length) {
    const s = el("select");
    for (const x of hint.values) s.append(new Option(x, x));
    if (typeof v === "string" && !hint.values.includes(v)) s.append(new Option(`${v} (not on the list)`, v));
    s.value = typeof v === "string" ? v : "";
    s.addEventListener("change", () => set(s.value));
    return s;
  }
  const i = el("input", "af-text");
  i.type = "text";
  i.value = typeof v === "string" ? v : v === null ? "" : String(v);
  const dl = datalist(ctx, kind);
  if (dl) i.setAttribute("list", dl);
  if (kind && typeof v === "string" && v && namesOf(ctx, kind).length && !namesOf(ctx, kind).includes(v)) {
    i.classList.add("af-unknown");
    i.title = `Not a known ${kind.replace(/_/g, " ")}`;
  }
  i.addEventListener("input", () => set(i.value));
  return i;
}

/** A list of names or numbers as chips, with a box to add one. */
function chips(ctx: Ctx, list: Json[], path: string[], hint: Hint): HTMLElement {
  const wrap = el("div", "af-chips");
  const numbers = list.length > 0 && list.every((x) => typeof x === "number");
  list.forEach((x, k) => {
    const c = el("span", "af-chip", String(x));
    c.append(button("×", `Take ${x} out`, () => { list.splice(k, 1); ctx.changed(); ctx.rerender(); }, "af-x"));
    wrap.append(c);
  });
  const kind = kindFor(ctx, [...path, "[]"], hintFor(ctx.hints, [...path, "[]"]).kind ? hintFor(ctx.hints, [...path, "[]"]) : hint);
  const add = el("input", "af-add");
  add.type = "text";
  add.placeholder = "add…";
  const dl = datalist(ctx, kind);
  if (dl) add.setAttribute("list", dl);
  const put = () => {
    const t = add.value.trim();
    if (!t) return;
    list.push(numbers && !Number.isNaN(Number(t)) ? Number(t) : t);
    ctx.changed();
    ctx.rerender();
  };
  add.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); put(); } });
  add.addEventListener("change", () => { if (namesOf(ctx, kind).includes(add.value.trim())) put(); });
  wrap.append(add);
  return wrap;
}

/** A value no part of this form draws (a list of lists): its JSON, taken back when it parses. */
function rawBox(ctx: Ctx, v: Json, set: (x: Json) => void): HTMLElement {
  const t = el("textarea", "af-raw");
  t.value = JSON.stringify(v);
  t.rows = 1;
  t.addEventListener("change", () => {
    try { set(JSON.parse(t.value)); t.classList.remove("af-bad"); } catch { t.classList.add("af-bad"); }
  });
  return t;
}

/** Whether a table holds named entries (``looks``, ``roles``) rather than fixed fields. */
function isNamedEntries(ctx: Ctx, t: Table, path: string[], hint: Hint): boolean {
  if (hint.keys) return false;
  const star = hintFor(ctx.hints, [...path, "*"]);
  if (Object.keys(star).length) return true;
  const vals = Object.values(t);
  return vals.length > 0 && vals.every(isTable);
}

/** A table: a row for each field (or a card for each named entry), and a way to add one. */
function tableGroup(ctx: Ctx, t: Table, path: string[], hint: Hint): HTMLElement {
  const box = el("div", "af-table");
  const named = isNamedEntries(ctx, t, path, hint);
  for (const k of Object.keys(t)) {
    const sub = [...path, k];
    const h = hintFor(ctx.hints, sub);
    const remove = button("×", `Take ${k} out`, () => { delete t[k]; ctx.changed(); ctx.rerender(); }, "af-x");
    if (isTable(t[k]) && named) {
      box.append(card(ctx, labelOf(k, h), sub, h, () => valueControl(ctx, t, k, sub), remove));
    } else {
      const row = el("div", "af-row");
      const lab = el("span", "af-key", labelOf(k, h));
      if (h.help) lab.title = h.help;
      row.append(lab, valueControl(ctx, t, k, sub), remove);
      box.append(row);
    }
  }
  box.append(named ? addEntry(ctx, t, path, hint) : addField(ctx, t, path, hint));
  return box;
}

/** A collapsible card for a named entry or a list's element. */
function card(ctx: Ctx, title: string, path: string[], hint: Hint, body: () => HTMLElement,
              ...tools: HTMLElement[]): HTMLElement {
  const d = el("details", "af-card");
  const id = path.join(".");
  d.open = open.has(id);
  const sum = el("summary");
  sum.append(el("strong", "", title));
  if (hint.help) sum.append(el("span", "af-help-inline", hint.help));
  const bar = el("span", "af-tools");
  bar.append(...tools);
  bar.addEventListener("click", (e) => e.stopPropagation());
  sum.append(bar);
  d.append(sum);
  let built = false;
  const build = () => { if (!built && d.open) { d.append(body()); built = true; } };
  d.addEventListener("toggle", () => { if (d.open) open.add(id); else open.delete(id); build(); });
  build();
  return d;
}

/** A short title for a list's element: its ``name`` or ``when``, else its number. */
function cardTitle(t: Table, k: number): string {
  for (const key of ["name", "id", "title"]) if (typeof t[key] === "string") return `${k + 1}. ${t[key]}`;
  if (isTable(t.when)) {
    const w = Object.entries(t.when).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join("/") : b}`).join(", ");
    if (w) return `${k + 1}. when ${w}`;
  }
  return `${k + 1}.`;
}

/** A list of tables: a card each, in order, with up, down and remove, and Add. */
function cardList(ctx: Ctx, list: Table[], path: string[], hint: Hint): HTMLElement {
  const box = el("div", "af-list");
  const item = [...path, "[]"];
  const ih = hintFor(ctx.hints, item);
  list.forEach((t, k) => {
    const tools = [
      button("↑", "Move up", () => { if (k > 0) { [list[k - 1], list[k]] = [list[k], list[k - 1]]; ctx.changed(); ctx.rerender(); } }, "af-x"),
      button("↓", "Move down", () => { if (k < list.length - 1) { [list[k + 1], list[k]] = [list[k], list[k + 1]]; ctx.changed(); ctx.rerender(); } }, "af-x"),
      button("×", "Take this one out", () => { list.splice(k, 1); ctx.changed(); ctx.rerender(); }, "af-x"),
    ];
    box.append(card(ctx, cardTitle(t, k), [...path, String(k)], ih, () => tableGroup(ctx, t, item, ih), ...tools));
  });
  box.append(button(`Add ${ih.label ?? "one"}`, "Add an entry (it starts as a copy of the last one, or the family's own start)",
    () => {
      const like = list.length ? list[list.length - 1] : {};
      list.push(fresh(ih, like) as Table);
      open.add([...path, String(list.length - 1)].join("."));
      ctx.changed();
      ctx.rerender();
    }, "af-add-btn"));
  if (hint.help) box.prepend(helpLine(hint)!);
  return box;
}

/** Add a named entry: a name (known names offered), starting as the family's own start or a
 *  copy of the last entry. */
function addEntry(ctx: Ctx, t: Table, path: string[], hint: Hint): HTMLElement {
  const row = el("div", "af-addrow");
  const star = hintFor(ctx.hints, [...path, "*"]);
  const input = el("input", "af-text");
  input.placeholder = "new name";
  const dl = datalist(ctx, hint.kind ?? kindFor(ctx, path, {}));
  if (dl) input.setAttribute("list", dl);
  const keys = Object.keys(t);
  const like = keys.length ? t[keys[keys.length - 1]] : {};
  row.append(input, button("Add", star.new !== undefined ? "Add an entry" : `Add an entry (starts as a copy of ${keys[keys.length - 1] ?? "nothing"})`, () => {
    const name = input.value.trim();
    if (!name || name in t) return;
    t[name] = fresh(star, like);
    open.add([...path, name].join("."));
    ctx.changed();
    ctx.rerender();
  }, "af-add-btn"));
  return row;
}

/** Add a field to a table: the hinted ones it lacks, or any name. */
function addField(ctx: Ctx, t: Table, path: string[], hint: Hint): HTMLElement {
  const row = el("div", "af-addrow");
  const left = (hint.keys ?? []).filter((k) => !(k in t));
  let pick: HTMLInputElement | HTMLSelectElement;
  if (left.length) {
    const s = el("select");
    s.append(new Option("add a field…", ""), ...left.map((k) => new Option(k, k)));
    pick = s;
  } else {
    const i = el("input", "af-text");
    i.placeholder = "new field";
    pick = i;
  }
  const add = () => {
    const k = pick.value.trim();
    if (!k || k in t) return;
    t[k] = fresh(hintFor(ctx.hints, [...path, k]));
    ctx.changed();
    ctx.rerender();
  };
  if (pick instanceof HTMLSelectElement) pick.addEventListener("change", add);
  row.append(pick);
  if (pick instanceof HTMLInputElement) row.append(button("Add", "Add this field", add, "af-add-btn"));
  return row;
}

// ---------------------------------------------------------------------------
// The form
// ---------------------------------------------------------------------------

/** The whole file: a section for each top-level key. */
export function renderAuto(root: HTMLElement, data: Table, hints: Record<string, Hint>,
                           vocab: Vocabulary | null, family: string, path: string,
                           changed: () => void, rerender: () => void) {
  const ctx: Ctx = { hints, vocab, family, changed, rerender, datalists: new Map(), host: root };
  root.replaceChildren();
  const top: Table = {};
  for (const k of Object.keys(data)) {
    const h = hintFor(hints, [k]);
    const v = data[k];
    if (isTable(v) || (Array.isArray(v) && v.length && v.every(isTable))) {
      const d = el("details", "section");
      const id = `${path}#${k}`;
      d.open = open.has(id);
      d.addEventListener("toggle", () => { if (d.open) open.add(id); else open.delete(id); });
      const sum = el("summary", "", labelOf(k, h));
      d.append(sum);
      const body = el("div", "section-body");
      const help = helpLine(h);
      if (help) body.append(help);
      body.append(valueControl(ctx, data, k, [k]));
      d.append(body);
      root.append(d);
    } else {
      top[k] = v;
    }
  }
  if (Object.keys(top).length) {
    // Plain fields at the top of the file come first, in a group of their own.
    const box = el("div", "af-table af-top");
    for (const k of Object.keys(top)) {
      const h = hintFor(hints, [k]);
      const row = el("div", "af-row");
      const lab = el("span", "af-key", labelOf(k, h));
      if (h.help) lab.title = h.help;
      row.append(lab, valueControl(ctx, data, k, [k]));
      box.append(row);
    }
    root.prepend(box);
  }
  const topHint = hintFor(hints, []);
  const left = (topHint.keys ?? []).filter((k) => !(k in data));
  if (left.length) {
    const row = el("div", "af-addrow");
    const s = el("select");
    s.append(new Option("add a section…", ""), ...left.map((k) => new Option(k, k)));
    s.addEventListener("change", () => {
      if (!s.value) return;
      data[s.value] = fresh(hintFor(hints, [s.value]), {});
      open.add(`${path}#${s.value}`);
      changed();
      rerender();
    });
    row.append(s);
    root.append(row);
  }
}
