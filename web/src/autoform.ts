// autoform.ts: the form for any rule file, built from the file's own data (rule editor:
// forms for every family, then the form rework of Dec 16).
//
// It reads like an inspector (Unity, Godot) or VS Code's settings editor:
//   - every field a table can take is shown, set or not: the fields its siblings use (every
//     [tags.*] shares one list) and its family's hints. A field not set is a faint row whose
//     control sets it; a set field has a button that takes it out again.
//   - a name is picked from a list of the names it can take (room types, tags, looks...),
//     never typed; a name nobody defines is kept and marked.
//   - each field has a "?" with what it does: its family's hint, else the file's own comment
//     above it or after it, else the file's field list ("#   about   what the tag means").
//   - the loader's errors show at the field they name, as well as at the foot.
//   - a filter box finds a field or an entry by name or by what it does.
//   - a changed field is marked until the file is saved.
// The page sends the edited data back; the server writes each change into the file's text in
// place (rule_schema.apply_data), so comments stay, and the file's own loader checks it.

import type { Vocabulary } from "./rulenames";

type Json = null | boolean | number | string | Json[] | { [k: string]: Json };
type Table = { [k: string]: Json };
type Seg = string | number;

export interface Hint {
  label?: string;
  help?: string;
  kind?: string;
  values?: string[];
  keys?: string[];
  new?: Json;
  /** text, int, number, bool, range, names, table, map or list; "int|range" takes either. */
  type?: string;
  min?: number;
  max?: number;
  step?: number;
  /** What a number counts in: H, u, box, deg, x, weight, chance, share, count or scale. */
  unit?: string;
  /** What values mean, low to high: [value, "what it does"]. */
  marks?: [number, string][];
}

/** Each unit's short sign beside the box, and the sentence that explains it. */
const UNITS: Record<string, { sign: string; about: string }> = {
  H: { sign: "H", about: "H is the race's body height: 6 world units for a human, more for an ogre, less for a gnome, so rooms fit whoever lives in them." },
  u: { sign: "units", about: "World units are the game's own distance: a human stands 6 units tall." },
  box: { sign: "of Box", about: "Box units are a room shape's own space: -1 to 1 across the room's Box, so 0 is its middle and 1 its edge." },
  deg: { sign: "°", about: "" },
  x: { sign: "×", about: "A multiplier: 1 leaves it as it is, 2 doubles it, and 0 takes it away." },
  weight: { sign: "", about: "A weight counts against the other weights beside it. The percent beside the box is how often this one is picked." },
  chance: { sign: "", about: "A chance from 0 (never) to 1 (always)." },
  share: { sign: "", about: "A share from 0 (none) to 1 (all)." },
  count: { sign: "", about: "" },
  scale: { sign: "of 10", about: "A Scale value: 0 is the lowest setting and 10 the highest." },
};

/** "0: straight walls · 1.3: a natural cave · 5: walls wander a lot". */
function marksText(hint: Hint): string {
  return (hint.marks ?? []).map(([v, t]) => `${v}${UNITS[hint.unit ?? ""]?.sign === "°" ? "°" : ""}: ${t}`).join(" · ");
}

/** The mark nearest a value, as "≈ what it does" (no ≈ when it is exactly a mark). */
function nearestMark(hint: Hint, v: number): string {
  const marks = hint.marks ?? [];
  if (marks.length < 2) return "";
  let best = marks[0];
  for (const m of marks) if (Math.abs(m[0] - v) < Math.abs(best[0] - v)) best = m;
  return best[0] === v ? best[1] : `≈ ${best[1]}`;
}

/** 0.45 as "45%". */
function pct(x: number): string {
  const p = x * 100;
  return `${p >= 10 || p === 0 ? Math.round(p) : p.toFixed(1)}%`;
}

export interface FieldError { path: Seg[]; message: string }

export interface FormInfo {
  hints: Record<string, Hint>;
  notes: Record<string, string>;
  glossary: Record<string, string>;
  /** What each `when` condition key tests, for every file. */
  whenHelp?: Record<string, string>;
  vocab: Vocabulary | null;
  family: string;
  original: Table | null;
  fields: FieldError[];
  /** Where each name a rule file defines lives (kind -> name -> files), for a field's link. */
  defs?: Record<string, Record<string, string[]>>;
  /** Entries whose ``when`` no build can meet (rule_refs.never_match). */
  never?: FieldError[];
  /** The open file, and how to open another at an entry: the page's own. */
  path?: string;
  openRef?: (file: string, name: string) => void;
}

/** A value's place: ``c`` its concrete path (names and list indices), ``h`` the same with each
 *  list index as "[]" (how hints and notes name it), ``s`` its shape (each named entry as "*"),
 *  which siblings share. */
interface P { c: Seg[]; h: string[]; s: string[] }

interface Shape { keys: string[]; samples: Map<string, Json> }

interface Ctx extends FormInfo {
  /** The whole file, for pick lists drawn from it (a rule's node ids, the file's rule names). */
  data: Table;
  changed: () => void;
  rerender: () => void;
  shapes: Map<string, Shape>;
  builders: Map<HTMLElement, () => void>;
}

const open = new Set<string>();          // sections and cards left open, by file and path
let filterText = "";

// ---------------------------------------------------------------------------
// Paths, hints, descriptions
// ---------------------------------------------------------------------------

function child(p: P, k: string, named: boolean): P {
  return { c: [...p.c, k], h: [...p.h, k], s: [...p.s, named ? "*" : k] };
}

function element(p: P, i: number): P {
  return { c: [...p.c, i], h: [...p.h, "[]"], s: [...p.s, "[]"] };
}

/** "roles.*.by[].looks" as its parts: ["roles", "*", "by", "[]", "looks"]. */
function parts(pattern: string): string[] {
  const out: string[] = [];
  if (!pattern) return out;
  for (const seg of pattern.split(".")) {
    const m = /^(.*?)((?:\[\])*)$/.exec(seg)!;
    if (m[1]) out.push(m[1]);
    for (let i = 0; i < m[2].length / 2; i++) out.push("[]");
  }
  return out;
}

/** The hint for a value at ``h``: the pattern that matches with the fewest wildcards. */
export function hintFor(hints: Record<string, Hint>, h: string[]): Hint {
  // Every pattern that matches adds to the hint, the most specific last so it wins:
  // a family can give one help line for many paths and still set a field's own values.
  const found: [number, Hint][] = [];
  for (const [pattern, hint] of Object.entries(hints)) {
    const p = parts(pattern);
    if (p.length !== h.length) continue;
    let stars = 0;
    let ok = true;
    for (let i = 0; i < p.length; i++) {
      if (p[i] === h[i]) continue;
      if (p[i] === "*" && h[i] !== "[]") { stars++; continue; }
      ok = false;
      break;
    }
    if (ok) found.push([stars, hint]);
  }
  found.sort((a, b) => b[0] - a[0]);
  return Object.assign({}, ...found.map(([, hint]) => hint));
}

/** A path as the server's notes name it: keys joined by dots, an element as "[]". */
function noteKey(h: string[]): string {
  let out = "";
  for (const k of h) out += k === "[]" ? "[]" : (out ? "." : "") + k;
  return out;
}

/** The key a value hangs from: its own, or its list's for a list's element. */
function ownKey(h: string[]): string {
  for (let i = h.length - 1; i >= 0; i--) if (h[i] !== "[]") return h[i];
  return "";
}

/** What a field does: its hint, the file's comment on it (or on the same field of a sibling
 *  entry), else the file's field list. */
function describe(ctx: Ctx, p: P, hint: Hint): string {
  const base = describeBase(ctx, p, hint);
  const extra = [marksText(hint), UNITS[hint.unit ?? ""]?.about ?? ""].filter((x) => x);
  return [base, ...extra].filter((x) => x).join("\n\n");
}

function describeBase(ctx: Ctx, p: P, hint: Hint): string {
  if (hint.help) return hint.help;
  const own = ctx.notes[noteKey(p.h)];
  if (own) return own;
  const key = ownKey(p.h);
  if (p.s.includes("*")) {
    const want = parts(noteKey(p.s.map((x, i) => (x === "*" ? "*" : p.h[i]))));
    for (const [k, v] of Object.entries(ctx.notes)) {
      const a = parts(k);
      if (a.length !== want.length || a[a.length - 1] !== key) continue;
      if (a.every((x, i) => want[i] === "*" || x === want[i])) return v;
    }
  }
  if (p.h.length >= 2 && p.h[p.h.length - 2] === "when" && ctx.whenHelp?.[key]) return ctx.whenHelp[key];
  return ctx.glossary[key] ?? "";
}

function kindFor(ctx: Ctx, p: P, hint: Hint): string | undefined {
  if (hint.kind) return hint.kind;
  const key = ownKey(p.h);
  const v = ctx.vocab;
  return v?.family_keys[ctx.family]?.[key] ?? v?.keys[key];
}

/** Pick lists a file draws from itself: ``match_node``, ``replace_node`` and ``start_node`` are
 *  the ids of the nearest enclosing rule's (or set's) nodes; ``file_rule`` the file's rule names. */
const LOCAL_KINDS: Record<string, string> = { match_node: "match", replace_node: "replace", start_node: "start_nodes" };

function namesOf(ctx: Ctx, kind: string | undefined, p?: P): string[] {
  if (!kind) return [];
  if (kind === "file_rule") return isTable(ctx.data.rules) ? Object.keys(ctx.data.rules) : [];
  if (kind === "graph_kind") {
    // A graph node's kind: a placeholder Area, a room kind, or one the file adds in its kinds list.
    const own = [ctx.data.set, ctx.data.layer].flatMap((t) =>
      isTable(t) && Array.isArray(t.kinds) ? (t.kinds as Json[]).filter((x): x is string => typeof x === "string") : []);
    return ["Area", ...(ctx.vocab?.names.room_kind ?? []), ...own];
  }
  const list = LOCAL_KINDS[kind];
  if (list && p) {
    for (let n = p.c.length; n >= 0; n--) {
      const t = at(ctx.data, p.c.slice(0, n));
      if (isTable(t) && Array.isArray(t[list])) {
        return (t[list] as Json[]).map((x) => (isTable(x) && typeof x.id === "string" ? x.id : "")).filter((x) => x);
      }
    }
    return [];
  }
  return ctx.vocab?.names[kind] ?? [];
}

function kindLabel(kind: string): string {
  return kind.replace(/_/g, " ");
}

function labelOf(key: string, hint: Hint): string {
  if (hint.label) return hint.label;
  const s = key.replace(/_/g, " ");
  return s.charAt(0).toUpperCase() + s.slice(1);
}

// ---------------------------------------------------------------------------
// Data helpers
// ---------------------------------------------------------------------------

function isTable(v: Json | undefined): v is Table {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function isTableList(v: Json | undefined): v is Table[] {
  return Array.isArray(v) && v.length > 0 && v.every(isTable);
}

function clone<T extends Json>(v: T): T {
  return JSON.parse(JSON.stringify(v));
}

function at(root: Json | null, c: Seg[]): Json | undefined {
  let v: any = root;
  for (const k of c) {
    if (v === null || v === undefined || typeof v !== "object") return undefined;
    v = v[k as any];
  }
  return v;
}

function sameJson(a: Json | undefined, b: Json | undefined): boolean {
  return JSON.stringify(a) === JSON.stringify(b);
}

/** Whether a table holds named entries (``looks``, ``roles``) rather than fixed fields. */
function isNamed(ctx: Ctx, t: Table, p: P, hint: Hint): boolean {
  if (hint.type === "map") return true;
  if (hint.keys?.length || hint.type === "table") return false;
  if (Object.keys(hintFor(ctx.hints, [...p.h, "*"])).length) return true;
  const vals = Object.values(t);
  return vals.length > 0 && vals.every((v) => isTable(v));
}

/** Every table's shape: the fields it and its siblings use, in order, with a sample value each,
 *  so a field one entry lacks shows (not set) with the control its siblings use. */
function learnShapes(ctx: Ctx, v: Json, p: P) {
  if (isTable(v)) {
    const hint = hintFor(ctx.hints, p.h);
    const named = isNamed(ctx, v, p, hint);
    if (!named) {
      const key = p.s.join("\u0001");
      let sh = ctx.shapes.get(key);
      if (!sh) ctx.shapes.set(key, sh = { keys: [], samples: new Map() });
      for (const [k, x] of Object.entries(v)) {
        if (!sh.keys.includes(k)) sh.keys.push(k);
        if (!sh.samples.has(k)) sh.samples.set(k, x);
      }
    }
    for (const [k, x] of Object.entries(v)) learnShapes(ctx, x, child(p, k, named));
  } else if (isTableList(v)) {
    v.forEach((x, i) => learnShapes(ctx, x, element(p, i)));
  }
}

function fieldsOf(ctx: Ctx, t: Table, p: P, hint: Hint): string[] {
  const out = Object.keys(t);
  const more = [...(hint.keys ?? []), ...(ctx.shapes.get(p.s.join("\u0001"))?.keys ?? [])];
  for (const k of more) if (!out.includes(k)) out.push(k);
  return out;
}

/** The type a field takes when it has no value yet: the first of "int|range". */
function firstType(hint: Hint): string {
  return (hint.type ?? "").split("|")[0];
}

/** What a new value starts as: the hint's, else the shape of a sibling's. */
function fresh(hint: Hint, like?: Json): Json {
  if (hint.new !== undefined) return clone(hint.new);
  const ty = firstType(hint);
  if (ty === "names" || ty === "list") return [];
  if (ty === "table" || ty === "map") return {};
  if (ty === "range") return [hint.min ?? 0, hint.max ?? hint.min ?? 0];
  if (ty === "number" || ty === "int") return hint.min ?? 0;
  if (ty === "bool") return false;
  if (like === undefined || like === null) return "";
  if (Array.isArray(like)) return [];
  if (isTable(like)) {
    const out: Table = {};
    for (const [k, v] of Object.entries(like)) {
      out[k] = typeof v === "number" || typeof v === "boolean" ? v : Array.isArray(v) ? [] :
        isTable(v) ? fresh({}, v) : "";
    }
    return out;
  }
  return typeof like === "number" ? like : typeof like === "boolean" ? false : "";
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

function button(label: string, title: string, onClick: () => void, cls = "af-icon"): HTMLButtonElement {
  const b = el("button", cls, label);
  b.type = "button";
  b.title = title;
  b.setAttribute("aria-label", title);
  b.addEventListener("click", (e) => { e.preventDefault(); e.stopPropagation(); onClick(); });
  return b;
}

// One tooltip for the page: hover or focus shows it, a tap toggles it, Escape hides it.
let tip: HTMLDivElement | null = null;
let tipFor: HTMLElement | null = null;
let tipSince = 0;

function showTip(anchor: HTMLElement, text: string) {
  if (!tip) {
    tip = el("div", "af-tip");
    tip.id = "af-tip";
    tip.setAttribute("role", "tooltip");
    document.body.append(tip);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") hideTip(); });
    document.addEventListener("scroll", () => hideTip(), true);
    document.addEventListener("click", (e) => { if (tipFor && e.target !== tipFor) hideTip(); });
  }
  tip.textContent = text;
  tip.hidden = false;
  if (tipFor !== anchor) tipSince = Date.now();
  tipFor = anchor;
  const r = anchor.getBoundingClientRect();
  const w = Math.min(380, window.innerWidth - 16);
  tip.style.maxWidth = `${w}px`;
  const left = Math.max(8, Math.min(r.left, window.innerWidth - w - 8));
  tip.style.left = `${left + window.scrollX}px`;
  tip.style.top = `${r.bottom + 6 + window.scrollY}px`;
  anchor.setAttribute("aria-describedby", "af-tip");
}

function hideTip() {
  if (tip) tip.hidden = true;
  tipFor?.removeAttribute("aria-describedby");
  tipFor = null;
}

export function info(text: string): HTMLElement {
  if (!text) return el("span", "af-info-none");
  const b = el("button", "af-info", "?");
  b.type = "button";
  b.setAttribute("aria-label", "What this does");
  b.addEventListener("mouseenter", () => showTip(b, text));
  b.addEventListener("mouseleave", hideTip);
  b.addEventListener("focus", () => showTip(b, text));
  b.addEventListener("blur", hideTip);
  b.addEventListener("click", (e) => {
    e.preventDefault();
    e.stopPropagation();
    // A tap or click also hovers first: hide only when the tip was already up before it.
    if (tipFor === b && Date.now() - tipSince > 400) hideTip(); else showTip(b, text);
  });
  return b;
}

/** A pick list of names, "(not set)" first; a value no list holds is kept and marked. */
function namePicker(names: string[], value: string | null, kind: string | undefined,
                    onPick: (v: string | null) => void): HTMLSelectElement {
  const s = el("select", "af-select");
  s.append(new Option("(not set)", ""));
  for (const n of names) s.append(new Option(n, n));
  if (value !== null && value !== "" && !names.includes(value)) {
    s.append(new Option(`${value} (not a known ${kind ? kindLabel(kind) : "value"})`, value));
    s.classList.add("af-unknown");
  }
  s.value = value ?? "";
  s.addEventListener("change", () => onPick(s.value === "" ? null : s.value));
  return s;
}

/** Where a name of ``kind`` is defined, as a small link that opens that file at its entry
 *  (the filter set to the name); none for a name built into the code or defined nowhere. */
function refLink(ctx: Ctx, kind: string | undefined, name: string): HTMLElement | null {
  const files = kind && name ? ctx.defs?.[kind]?.[name] ?? [] : [];
  if (!files.length || !ctx.openRef) return null;
  const file = files[0];
  const here = file === ctx.path;
  const b = button("↗", here ? `Find ${name} in this file` : `Open ${file} at ${name}`, () => ctx.openRef!(file, name), "af-ref");
  b.dataset.file = file;
  return b;
}

/** A name picker with its link to where the picked name is defined. */
function nameField(ctx: Ctx, names: string[], value: string | null, kind: string | undefined,
                   onPick: (v: string | null) => void): HTMLElement {
  const wrap = el("span", "af-name");
  let link: HTMLElement | null = null;
  const relink = (v: string | null) => {
    link?.remove();
    link = v ? refLink(ctx, kind, v) : null;
    if (link) wrap.append(link);
  };
  const s = namePicker(names, value, kind, (v) => { relink(v); onPick(v); });
  wrap.append(s);
  relink(value);
  return wrap;
}

// ---------------------------------------------------------------------------
// Rows: one field
// ---------------------------------------------------------------------------

/** The row for field ``k`` of table ``t``, set or not. */
function fieldRow(ctx: Ctx, t: Table, k: string, p: P, named = false): HTMLElement {
  const sub = child(p, k, named);
  const hint = hintFor(ctx.hints, sub.h);
  const set = k in t;
  const help = describe(ctx, sub, hint);
  // An unset field takes its control from a sibling entry, else from the new entry its parent's
  // hint starts with, so a list stays a list in an entry that has none yet.
  const parentNew = hintFor(ctx.hints, p.h).new;
  const sample = set ? t[k] : ctx.shapes.get(p.s.join("\u0001"))?.samples.get(k)
    ?? (isTable(parentNew) ? parentNew[k] : undefined);

  const row = el("div", "af-row");
  row.dataset.path = JSON.stringify(sub.c);
  row.dataset.search = `${k} ${labelOf(k, hint)} ${help}`.toLowerCase();
  const lab = el("div", "af-key");
  lab.append(el("span", "af-key-name", labelOf(k, hint)), info(help));
  const box = el("div", "af-value");
  const tools = el("div", "af-tools");

  const mark = () => {
    row.classList.toggle("af-unset", !(k in t));
    row.classList.toggle("af-modified", !!ctx.original && !sameJson(at(ctx.original, sub.c), t[k]));
  };
  const put = (v: Json | undefined, redraw = false) => {
    if (v === undefined) delete t[k]; else t[k] = v;
    ctx.changed();
    if (redraw) ctx.rerender(); else { mark(); refreshNotes(row); }
  };

  box.append(control(ctx, t, k, sub, hint, sample, put));
  // A list of entries or a nested table takes the row's whole width under its label: squeezed
  // into the value column, a node card's own fields were left a few pixels wide.
  if (box.firstElementChild?.matches(".af-list, .af-table")) row.classList.add("af-wide");
  if (set) tools.append(button("×", `Take ${labelOf(k, hint).toLowerCase()} out`, () => put(undefined, true)));
  row.append(lab, box, tools);
  mark();
  return row;
}

/** The control for field ``k`` (set or not): ``put`` sets it, or with undefined takes it out. */
function control(ctx: Ctx, t: Table, k: string, p: P, hint: Hint, sample: Json | undefined,
                 put: (v: Json | undefined, redraw?: boolean) => void): HTMLElement {
  const v = t[k];
  const set = k in t;
  const like = set ? v : sample;
  const what = labelOf(k, hint).toLowerCase();
  // A value picks its own control; a field with none yet goes by its template's type.
  const ty = like === undefined ? firstType(hint) : "";

  if (isTable(like) || (like === undefined && (hint.keys || ty === "table" || ty === "map"))) {
    if (!set) return button(`+ Set ${what}`, "Set this field", () => put(fresh(hint, like), true), "af-add-btn");
    return tableBody(ctx, v as Table, p, hint);
  }
  if (isTableList(like) || ty === "list") {
    const ih = hintFor(ctx.hints, [...p.h, "[]"]);
    if (!set) return button(`+ Set ${what}`, "Set this field", () => put([fresh(ih, isTableList(like) ? like[0] : {}) as Table], true), "af-add-btn");
    return cardList(ctx, v as Table[], p, hint);
  }
  if (isPair(like) || ty === "range") {
    return rangePair(isPair(v) ? v : null, hint, (x) => put(x, !set),
      (a, b) => {
        if (hint.unit === "chance" || hint.unit === "share") return `${pct(a)} to ${pct(b)}`;
        const lo = nearestMark(hint, a).replace(/^≈ /, ""), hi = nearestMark(hint, b).replace(/^≈ /, "");
        return !lo ? "" : lo === hi ? `≈ ${lo}` : `≈ ${lo} to ${hi}`;
      });
  }
  // A lone name or number where the template takes a list (``layers = "crypt"``, typed in the
  // text view or left by an older edit): the loader refuses it, and a plain pick list gave no
  // way to fix it. Show it as the list's one chip, and offer to make it the list it should be.
  const declared = firstType(hint);
  if (set && (declared === "names" || declared === "numbers") && (typeof v === "string" || typeof v === "number")) {
    const one: Json[] = v === "" ? [] : [v];
    const wrap = el("div", "af-lone");
    // Adding or taking out a chip writes the whole list, so the field becomes one either way.
    wrap.append(chips(ctx, one, p, hint, () => put(one, true)));
    wrap.append(button(`Make it a list: ${JSON.stringify(one)}`,
      "The loader takes a list here; this puts the one value in a list", () => put(v === "" ? [] : [v], true),
      "af-add-btn af-fix-btn"));
    return wrap;
  }
  if (Array.isArray(like) || ty === "names" || ty === "numbers" || ty === "pair") {
    const list: Json[] = set && Array.isArray(v) ? v : [];
    if (list.some((x) => typeof x === "object" && x !== null)) return rawBox(v, (x) => put(x));
    return chips(ctx, list, p, hint, () => { if (!set) put(list, true); else { ctx.changed(); ctx.rerender(); } });
  }
  if (typeof like === "boolean" || ty === "bool") {
    const s = el("select", "af-select af-bool");
    s.append(new Option("(not set)", ""), new Option("yes", "true"), new Option("no", "false"));
    s.value = typeof v === "boolean" ? String(v) : "";
    s.addEventListener("change", () => put(s.value === "" ? undefined : s.value === "true", s.value === "" || !set));
    return s;
  }
  if (typeof like === "number" || ty === "number" || ty === "int") {
    return numberBox(v, hint, like, (x) => put(x), (x) => numberNote(t, k, hint, x));
  }
  // A string: a name from a list when the key takes names, else text.
  const kind = kindFor(ctx, p, hint);
  const names = hint.values ?? namesOf(ctx, kind, p);
  if (names.length) {
    return nameField(ctx, names, typeof v === "string" ? v : null, kind,
      (x) => put(x === null ? undefined : x, x === null || !set));
  }
  const long = (typeof v === "string" && v.length > 60) || ["about", "description", "help"].includes(k);
  const i = long ? el("textarea", "af-text af-long") : el("input", "af-text");
  if (i instanceof HTMLInputElement) i.type = "text";
  if (i instanceof HTMLTextAreaElement) i.rows = 2;
  i.value = typeof v === "string" ? v : v === null || v === undefined ? "" : String(v);
  i.placeholder = set ? "" : "not set";
  i.addEventListener("input", () => put(i.value === "" && !set ? undefined : i.value));
  return i;
}

/** The line beside a number saying what it does now: a weight's percent of picks, a
 *  chance's percent, or the nearest mark's meaning. */
function numberNote(t: Table, k: string, hint: Hint, v: number | undefined): string {
  if (v === undefined) return "";
  if (hint.unit === "weight") {
    const sum = Object.values(t).reduce<number>((a, x) => a + (typeof x === "number" && x > 0 ? x : 0), 0);
    const others = Object.entries(t).filter(([kk, x]) => kk !== k && typeof x === "number").length;
    if (v <= 0) return "never picked";
    return others ? `${pct(v / sum)} of picks` : "100% of picks (the only one)";
  }
  if (hint.unit === "chance") return v <= 0 ? "never" : v >= 1 ? "always" : `${pct(v)} of the time`;
  if (hint.unit === "share") return pct(v);
  return nearestMark(hint, v);
}

/** Each live note and how to redraw it, so a weight's siblings update as it changes. */
const noteFns = new WeakMap<Element, () => void>();

/** Redraw every live note among a row's siblings. */
function refreshNotes(row: HTMLElement) {
  for (const n of Array.from(row.parentElement?.querySelectorAll(".af-note") ?? [])) noteFns.get(n)?.();
}

function numberBox(v: Json | undefined, hint: Hint, like: Json | undefined,
                   put: (x: Json | undefined) => void,
                   note: (x: number | undefined) => string = () => ""): HTMLElement {
  const wrap = el("div", "af-number");
  const i = el("input", "af-num");
  i.type = "number";
  const whole = (hint.type ?? "").split("|").includes("int") || (!(hint.type ?? "").split("|").includes("number") && hint.step === undefined
    && typeof like === "number" && Number.isInteger(like) && !(hint.max !== undefined && hint.max <= 1));
  i.step = hint.step !== undefined ? String(hint.step) : whole ? "1" : "any";
  if (hint.min !== undefined) i.min = String(hint.min);
  if (hint.max !== undefined) i.max = String(hint.max);
  i.value = typeof v === "number" ? String(v) : "";
  i.placeholder = typeof v === "number" ? "" : "not set";
  let range: HTMLInputElement | null = null;
  if (hint.min !== undefined && hint.max !== undefined) {
    const col = el("div", "af-slider");
    const r = range = el("input", "af-range");
    r.type = "range";
    r.min = String(hint.min);
    r.max = String(hint.max);
    r.step = i.step === "any" ? String((hint.max - hint.min) / 100) : i.step;
    r.value = typeof v === "number" ? String(v) : String(hint.min);
    r.addEventListener("input", () => { i.value = r.value; put(Number(r.value)); show(); });
    col.append(r);
    // What the two ends mean, under the slider's ends.
    const marks = hint.marks ?? [];
    if (marks.length >= 2) {
      const ends = el("div", "af-ends");
      const lo = marks[0], hi = marks[marks.length - 1];
      if (lo[0] === hint.min && hi[0] === hint.max) {
        ends.append(el("span", "", lo[1]), el("span", "", hi[1]));
        col.append(ends);
      }
    }
    wrap.append(col);
  }
  const sign = UNITS[hint.unit ?? ""]?.sign;
  const out = el("span", "af-note");
  const show = () => { out.textContent = note(i.value === "" ? undefined : Number(i.value)); };
  noteFns.set(out, show);
  i.addEventListener("input", () => {
    if (i.value === "") put(undefined);
    else if (!Number.isNaN(i.valueAsNumber)) { put(i.valueAsNumber); if (range) range.value = i.value; }
    show();
  });
  wrap.append(i);
  if (sign) wrap.append(el("span", "af-unit", sign));
  wrap.append(out);
  show();
  return wrap;
}

/** Whether a value is a [low, high] pair of numbers. */
function isPair(v: Json | undefined): v is [number, number] {
  return Array.isArray(v) && v.length === 2 && v.every((x) => typeof x === "number");
}

/** A [low, high] pair: two number boxes, low first. Clearing either takes the field out. */
function rangePair(v: [number, number] | null, hint: Hint, put: (x: Json | undefined) => void,
                   note: (a: number, b: number) => string = () => ""): HTMLElement {
  const wrap = el("div", "af-pair");
  const boxes = ["low", "high"].map((label, k) => {
    const i = el("input", "af-num");
    i.type = "number";
    i.step = hint.step !== undefined ? String(hint.step) : "any";
    if (hint.min !== undefined) i.min = String(hint.min);
    if (hint.max !== undefined) i.max = String(hint.max);
    i.value = v ? String(v[k]) : "";
    i.placeholder = label;
    i.setAttribute("aria-label", label);
    return i;
  });
  const send = () => {
    const [a, b] = boxes.map((i) => i.valueAsNumber);
    if (boxes.every((i) => i.value === "")) put(undefined);
    else if (!Number.isNaN(a) && !Number.isNaN(b)) put([a, b]);
  };
  const out = el("span", "af-note");
  const show = () => {
    const [a, b] = boxes.map((i) => i.valueAsNumber);
    out.textContent = Number.isNaN(a) || Number.isNaN(b) ? "" : note(a, b);
  };
  for (const i of boxes) { i.addEventListener("change", send); i.addEventListener("input", show); }
  wrap.append(boxes[0], el("span", "af-pair-to", "to"), boxes[1]);
  const sign = UNITS[hint.unit ?? ""]?.sign;
  if (sign) wrap.append(el("span", "af-unit", sign));
  wrap.append(out);
  show();
  return wrap;
}

/** A list of names or numbers as chips, with a pick list (or a box) to add one. */
function chips(ctx: Ctx, list: Json[], p: P, hint: Hint, changed: () => void): HTMLElement {
  const wrap = el("div", "af-chips");
  const numbers = list.length > 0 && list.every((x) => typeof x === "number");
  const ih = hintFor(ctx.hints, [...p.h, "[]"]);
  const kind = ih.kind ?? kindFor(ctx, p, hint);
  const names = ih.values ?? hint.values ?? namesOf(ctx, kind, p);
  list.forEach((x, k) => {
    const known = !names.length || typeof x !== "string" || names.includes(x);
    const c = el("span", known ? "af-chip" : "af-chip af-unknown", String(x));
    if (!known) c.title = `Not a known ${kind ? kindLabel(kind) : "value"}`;
    const link = typeof x === "string" ? refLink(ctx, kind, x) : null;
    if (link) c.append(link);
    c.append(button("×", `Take ${x} out`, () => { list.splice(k, 1); changed(); }));
    wrap.append(c);
  });
  if (names.length) {
    const left = names.filter((n) => !list.includes(n));
    const s = el("select", "af-select af-add");
    s.append(new Option(`+ add ${kind ? kindLabel(kind) : ""}…`, ""), ...left.map((n) => new Option(n, n)));
    s.addEventListener("change", () => { if (s.value) { list.push(s.value); changed(); } });
    wrap.append(s);
  } else {
    const add = el("input", "af-text af-add");
    add.type = "text";
    add.placeholder = "+ add, then Enter";
    add.addEventListener("keydown", (e) => {
      if (e.key !== "Enter") return;
      e.preventDefault();
      const t = add.value.trim();
      if (!t) return;
      list.push(numbers && !Number.isNaN(Number(t)) ? Number(t) : t);
      changed();
    });
    wrap.append(add);
  }
  return wrap;
}

/** A value no part of this form draws (a list of lists): its JSON, taken back when it parses. */
function rawBox(v: Json | undefined, put: (x: Json) => void): HTMLElement {
  const t = el("textarea", "af-raw");
  t.value = JSON.stringify(v);
  t.rows = 1;
  t.addEventListener("change", () => {
    try { put(JSON.parse(t.value)); t.classList.remove("af-bad"); } catch { t.classList.add("af-bad"); }
  });
  return t;
}

// ---------------------------------------------------------------------------
// Tables, entries, lists
// ---------------------------------------------------------------------------

/** A table: a row for every field it can take, or a card for each named entry. */
function tableBody(ctx: Ctx, t: Table, p: P, hint: Hint): HTMLElement {
  const box = el("div", "af-table");
  if (isNamed(ctx, t, p, hint)) {
    // A named entry that is a plain value (a weight, a name) is a row; a table is a card.
    for (const k of Object.keys(t)) {
      box.append(isTable(t[k]) || isTableList(t[k]) ? entryCard(ctx, t, k, p) : fieldRow(ctx, t, k, p, true));
    }
    box.append(addEntry(ctx, t, p, hint));
    return box;
  }
  for (const k of fieldsOf(ctx, t, p, hint)) box.append(fieldRow(ctx, t, k, p));
  return box;
}

/** A short line on what a table holds, for its card's closed face. */
function summary(t: Table): string {
  for (const key of ["about", "description", "title"]) if (typeof t[key] === "string") return t[key] as string;
  const bits: string[] = [];
  if (isTable(t.when)) {
    const w = Object.entries(t.when).map(([a, b]) => `${a} ${Array.isArray(b) ? b.join(" or ") : b}`);
    if (w.length) bits.push("when " + w.join(", "));
  }
  for (const [k, v] of Object.entries(t)) {
    if (k === "when") continue;
    if (typeof v === "string" || typeof v === "number" || typeof v === "boolean") bits.push(`${k} ${v}`);
    else if (Array.isArray(v) && v.length && v.every((x) => typeof x !== "object")) bits.push(`${k} ${v.join(", ")}`);
    if (bits.join(" · ").length > 90) break;
  }
  const s = bits.join(" · ");
  return s.length > 110 ? s.slice(0, 107) + "…" : s;
}

/** A collapsible card; its body is built when it first opens (or a filter needs it). */
function card(ctx: Ctx, title: string, sub: string, help: string, p: P,
              body: () => HTMLElement, tools: HTMLElement[]): HTMLDetailsElement {
  const d = el("details", "af-card");
  const id = `${ctx.family}:${JSON.stringify(p.c)}`;
  d.dataset.path = JSON.stringify(p.c);
  d.dataset.search = `${title} ${sub}`.toLowerCase();
  d.open = open.has(id);
  const sum = el("summary");
  const head = el("span", "af-card-head");
  head.append(el("strong", "", title), info(help));
  const bar = el("span", "af-tools");
  bar.append(...tools);
  sum.append(head, el("span", "af-card-sub", sub), bar);
  d.append(sum);
  let built = false;
  const build = () => { if (!built) { d.append(body()); built = true; } };
  ctx.builders.set(d, build);
  d.addEventListener("toggle", () => { if (d.open) { open.add(id); build(); } else open.delete(id); });
  if (d.open) build();
  if (ctx.original && !sameJson(at(ctx.original, p.c), at(null, []))) { /* set by the caller */ }
  return d;
}

function entryCard(ctx: Ctx, t: Table, k: string, p: P): HTMLElement {
  const sub = child(p, k, true);
  const hint = hintFor(ctx.hints, sub.h);
  const v = t[k] as Table;
  const c = card(ctx, k, summary(v), describe(ctx, sub, hint), sub,
    () => tableBody(ctx, v, sub, hint),
    [button("⧉", `Copy ${k} as a new entry`, () => {
      const name = prompt(`A name for the copy of ${k}:`, `${k}_copy`)?.trim();
      if (!name || name in t) return;
      t[name] = clone(v);
      open.add(`${ctx.family}:${JSON.stringify([...p.c, name])}`);
      ctx.changed();
      ctx.rerender();
    }),
     button("×", `Delete ${k}`, () => {
       if (!confirm(`Delete ${k}?`)) return;
       delete t[k];
       ctx.changed();
       ctx.rerender();
     })]);
  if (ctx.original && !sameJson(at(ctx.original, sub.c), v)) c.classList.add("af-modified");
  return c;
}

/** Add a named entry: its name, starting as the family's own start or a sibling's shape. */
function addEntry(ctx: Ctx, t: Table, p: P, hint: Hint): HTMLElement {
  const row = el("div", "af-addrow");
  const star = hintFor(ctx.hints, [...p.h, "*"]);
  const kind = hint.kind;
  const names = namesOf(ctx, kind, p).filter((n) => !(n in t));
  const keys = Object.keys(t);
  const like = keys.length ? t[keys[keys.length - 1]] : {};
  const add = (name: string) => {
    if (!name || name in t) return;
    t[name] = fresh(star, like);
    open.add(`${ctx.family}:${JSON.stringify([...p.c, name])}`);
    ctx.changed();
    ctx.rerender();
  };
  const input = el("input", "af-text");
  input.placeholder = `new ${kind ? kindLabel(kind) : "entry"} name`;
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); add(input.value.trim()); } });
  row.append(input, button("+ Add", "Add an entry by this name", () => add(input.value.trim()), "af-add-btn"));
  if (names.length) {
    const s = el("select", "af-select");
    s.append(new Option(`or pick a ${kindLabel(kind!)} not listed yet…`, ""), ...names.map((n) => new Option(n, n)));
    s.addEventListener("change", () => add(s.value));
    row.append(s);
  }
  return row;
}

/** A list of tables: a card each, in order, with move, copy and delete, and Add. */
function cardList(ctx: Ctx, list: Table[], p: P, hint: Hint): HTMLElement {
  const box = el("div", "af-list");
  const ih = hintFor(ctx.hints, [...p.h, "[]"]);
  const what = (ih.label ?? hint.label ?? ownKey(p.h)).toLowerCase();
  list.forEach((t, k) => {
    const sub = element(p, k);
    const move = (to: number) => {
      if (to < 0 || to >= list.length) return;
      [list[to], list[k]] = [list[k], list[to]];
      ctx.changed();
      ctx.rerender();
    };
    const c = card(ctx, `${k + 1}`, summary(t), describe(ctx, sub, ih), sub,
      () => tableBody(ctx, t, sub, ih),
      [button("↑", "Move up", () => move(k - 1)),
       button("↓", "Move down", () => move(k + 1)),
       button("⧉", "Copy", () => { list.splice(k + 1, 0, clone(t)); ctx.changed(); ctx.rerender(); }),
       button("×", "Delete", () => { list.splice(k, 1); ctx.changed(); ctx.rerender(); })]);
    if (ctx.original && !sameJson(at(ctx.original, sub.c), t)) c.classList.add("af-modified");
    box.append(c);
  });
  box.append(button(`+ Add ${what}`, "Add an entry at the end", () => {
    list.push(fresh(ih, list[list.length - 1]) as Table);
    open.add(`${ctx.family}:${JSON.stringify([...p.c, list.length - 1])}`);
    ctx.changed();
    ctx.rerender();
  }, "af-add-btn"));
  return box;
}

// ---------------------------------------------------------------------------
// Filter and errors
// ---------------------------------------------------------------------------

/** Show what matches the filter: a field by its name or what it does, an entry by its name or
 *  its face, with every section and card that holds a match opened. */
function applyFilter(ctx: Ctx, root: HTMLElement) {
  const q = filterText.trim().toLowerCase();
  if (q) for (const build of ctx.builders.values()) build();
  const items = Array.from(root.querySelectorAll<HTMLElement>(".af-row, .af-card, details.section"));
  if (!q) { for (const e of items) e.hidden = false; return; }
  for (const e of items) e.hidden = true;
  for (const e of items) {
    if (!e.dataset.search?.includes(q)) continue;
    // A match shows with all it holds and every section and card it sits in, opened.
    e.hidden = false;
    for (const x of Array.from(e.querySelectorAll<HTMLElement>(".af-row, .af-card"))) x.hidden = false;
    for (let a = e.parentElement; a && a !== root; a = a.parentElement) {
      if (a.matches(".af-row, .af-card, details.section")) a.hidden = false;
      if (a instanceof HTMLDetailsElement) a.open = true;
    }
  }
}

/** The loader's errors at the fields they name (the nearest one shown, when the named field is
 *  inside a card not built yet or a table's own). */
export function markErrors(root: HTMLElement, fields: FieldError[]) {
  for (const x of Array.from(root.querySelectorAll(".af-error-msg"))) x.remove();
  for (const x of Array.from(root.querySelectorAll(".af-has-error"))) x.classList.remove("af-has-error");
  const byPath = new Map<string, HTMLElement>();
  for (const e of Array.from(root.querySelectorAll<HTMLElement>("[data-path]"))) byPath.set(e.dataset.path!, e);
  for (const f of fields) {
    const path = [...f.path];
    let target: HTMLElement | undefined;
    while (path.length && !target) {
      target = byPath.get(JSON.stringify(path));
      if (!target) path.pop();
    }
    if (!target) continue;
    target.classList.add("af-has-error");
    const msg = el("div", "af-error-msg", f.message);
    if (target instanceof HTMLDetailsElement) target.querySelector("summary")!.after(msg);
    else target.append(msg);
    for (let e: HTMLElement | null = target; e && e !== root; e = e.parentElement) {
      if (e instanceof HTMLDetailsElement && !e.open) e.open = true;
    }
  }
}

/** Entries no build can meet: a note on the nearest card or row, left closed. */
export function markNever(root: HTMLElement, never: FieldError[]) {
  for (const x of Array.from(root.querySelectorAll(".af-never-msg"))) x.remove();
  for (const x of Array.from(root.querySelectorAll(".af-never"))) x.classList.remove("af-never");
  const byPath = new Map<string, HTMLElement>();
  for (const e of Array.from(root.querySelectorAll<HTMLElement>("[data-path]"))) byPath.set(e.dataset.path!, e);
  for (const f of never) {
    const path = [...f.path];
    let target: HTMLElement | undefined;
    while (path.length && !target) {
      target = byPath.get(JSON.stringify(path));
      if (!target) path.pop();
    }
    if (!target) continue;
    target.classList.add("af-never");
    const msg = el("div", "af-never-msg", f.message.replace(/^.*? never applies: /, "Never applies: "));
    if (target instanceof HTMLDetailsElement) target.querySelector("summary")!.after(msg);
    else target.append(msg);
  }
}

/** Set the filter box's text, for the next render (a link to an entry in another file). */
export function setFilter(text: string) {
  filterText = text;
}

// ---------------------------------------------------------------------------
// The form
// ---------------------------------------------------------------------------

/** The whole file: a filter box, its plain fields, then a section for each table or list. */
export function renderAuto(root: HTMLElement, data: Table, form: FormInfo, path: string,
                           changed: () => void, rerender: () => void) {
  const ctx: Ctx = { ...form, data, changed, rerender, shapes: new Map(), builders: new Map() };
  const p0: P = { c: [], h: [], s: [] };
  learnShapes(ctx, data, p0);
  hideTip();
  root.replaceChildren();

  const bar = el("div", "af-filter");
  const q = el("input", "af-text");
  q.type = "search";
  q.placeholder = "Filter fields and entries";
  q.setAttribute("aria-label", "Filter fields and entries");
  q.value = filterText;
  q.addEventListener("input", () => { filterText = q.value; applyFilter(ctx, root); });
  bar.append(q);
  root.append(bar);

  const topHint = hintFor(ctx.hints, []);
  const keys = fieldsOf(ctx, data, p0, topHint);
  const isSection = (k: string) => isTable(data[k]) || isTableList(data[k]);
  const plain = keys.filter((k) => k in data && !isSection(k));
  if (plain.length) {
    const box = el("div", "af-table af-top");
    for (const k of plain) box.append(fieldRow(ctx, data, k, p0));
    root.append(box);
  }
  keys.filter(isSection).forEach((k, n) => {
    const sub = child(p0, k, false);
    const h = hintFor(ctx.hints, sub.h);
    const d = el("details", "section");
    const id = `${path}#${k}`;
    if (!open.has(`${path}#seen`) && n === 0) open.add(id);
    d.open = open.has(id);
    d.dataset.path = JSON.stringify(sub.c);
    const help = describe(ctx, sub, h);
    d.dataset.search = `${k} ${labelOf(k, h)}`.toLowerCase();
    d.addEventListener("toggle", () => { if (d.open) open.add(id); else open.delete(id); });
    const sum = el("summary");
    const v = data[k];
    const count = isTable(v) ? Object.keys(v).length : (v as Json[]).length;
    sum.append(el("span", "", labelOf(k, h)), el("span", "af-count", String(count)), info(help));
    d.append(sum);
    const body = el("div", "section-body");
    if (help) body.append(el("div", "af-help", help));
    body.append(isTable(v) ? tableBody(ctx, v, sub, h) : cardList(ctx, v as Table[], sub, h));
    d.append(body);
    if (ctx.original && !sameJson(at(ctx.original, sub.c), v)) d.classList.add("af-modified");
    root.append(d);
  });
  open.add(`${path}#seen`);

  // Sections the file can take but doesn't have yet.
  const missing = (topHint.keys ?? []).filter((k) => !(k in data));
  if (missing.length) {
    const row = el("div", "af-addrow");
    const s = el("select", "af-select");
    s.append(new Option("+ add a section…", ""),
             ...missing.map((k) => new Option(labelOf(k, hintFor(ctx.hints, [k])), k)));
    s.addEventListener("change", () => {
      if (!s.value) return;
      data[s.value] = fresh(hintFor(ctx.hints, [s.value]), {});
      open.add(`${path}#${s.value}`);
      changed();
      rerender();
    });
    row.append(s);
    root.append(row);
  }
  markErrors(root, ctx.fields);
  markNever(root, ctx.never ?? []);
  if (filterText) applyFilter(ctx, root);
}
