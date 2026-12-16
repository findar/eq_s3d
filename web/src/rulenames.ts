// rulenames.ts: known names suggested as you type in the rule editor's text view.
//
// The server lists every name the rule families define (GET /api/rules → vocabulary: tags,
// looks, roles, room types, themes ...) and which TOML key takes which kind of name
// (generators/rule_registry.py). Inside a quoted value, the key before it picks the kind:
// `tag = "ic` offers the tags that start "ic"; `looks = ["pale_marble", "` offers looks. A
// family's own keys win in its own files (`kind` is a Feature kind in the room recipes).
// A new tag, look or family shows up here with no change to this page.
//
// Click a name, or press Tab for the first one, to put it in; Escape hides the list.

export interface Vocabulary {
  names: Record<string, string[]>;
  keys: Record<string, string>;
  family_keys: Record<string, Record<string, string>>;
}

const LABELS: Record<string, string> = {
  tag: "Tags", look: "Looks", role: "Material roles", room_type: "Room types", room_kind: "Room kinds",
  theme: "Themes", race: "Races", element: "Elements", zone_type: "Zone types", wing: "Wings",
  purpose: "District Purposes", texture_set: "Texture sets", feature_kind: "Feature kinds",
  arrangement: "Arrangements", layer: "Topology layers", rule_set: "Rule sets", wall_style: "Wall styles",
  shape: "Shapes", door_model: "Door models", site_kind: "Site kinds", decor_layer: "Decor layers",
  overlay: "Overlays", poi: "Points of interest",
};

const MAX_SHOWN = 12;

/** The key whose value the caret is in, and the partial name typed so far, or null when the
 *  caret isn't inside a quoted value. Reads back from the caret to the last `key =`. */
export function context(text: string, caret: number): { key: string; word: string; start: number } | null {
  const before = text.slice(0, caret);
  const lineStart = before.lastIndexOf("\n") + 1;
  const line = before.slice(lineStart);
  const quotes = (line.replace(/\\"/g, "").match(/"/g) ?? []).length;
  if (quotes % 2 === 0) return null;                 // not inside a string
  const wordMatch = /[A-Za-z0-9_-]*$/.exec(before)!;
  const start = caret - wordMatch[0].length;
  if (before[start - 1] !== '"') return null;        // the word must start the string
  const window = before.slice(Math.max(0, caret - 600));
  let key = "";
  for (const m of window.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\s*=/g)) key = m[1];
  if (!key) return null;
  return { key, word: wordMatch[0], start };
}

/** The names of ``kind`` that fit ``word``: those starting with it first, then those holding it. */
export function matches(names: string[], word: string): string[] {
  const w = word.toLowerCase();
  const head = names.filter((n) => n.toLowerCase().startsWith(w));
  const rest = w ? names.filter((n) => !n.toLowerCase().startsWith(w) && n.toLowerCase().includes(w)) : [];
  return [...head, ...rest].filter((n) => n !== word);
}

export function initNames(text: HTMLTextAreaElement, box: HTMLElement, onInsert: () => void) {
  let vocab: Vocabulary | null = null;
  let family = "";
  let shown: { start: number; end: number; names: string[] } | null = null;

  function hide() {
    shown = null;
    box.hidden = true;
    box.replaceChildren();
  }

  function insert(name: string) {
    if (!shown) return;
    const { start, end } = shown;
    text.setRangeText(name, start, end, "end");
    hide();
    text.focus();
    onInsert();
  }

  function update() {
    if (!vocab || text.hidden) return hide();
    const caret = text.selectionStart;
    if (caret !== text.selectionEnd) return hide();
    const ctx = context(text.value, caret);
    if (!ctx) return hide();
    const kind = vocab.family_keys[family]?.[ctx.key] ?? vocab.keys[ctx.key];
    const all = kind ? vocab.names[kind] ?? [] : [];
    const fit = matches(all, ctx.word);
    if (!fit.length) return hide();
    shown = { start: ctx.start, end: caret, names: fit };
    const head = document.createElement("span");
    head.className = "muted";
    head.textContent = `${LABELS[kind!] ?? kind}${fit.length > MAX_SHOWN ? ` (${fit.length})` : ""}:`;
    const buttons = fit.slice(0, MAX_SHOWN).map((n, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = n;
      b.title = i === 0 ? "Click, or press Tab, to use it" : "Click to use it";
      b.addEventListener("mousedown", (e) => e.preventDefault());   // keep the caret in the text
      b.addEventListener("click", () => insert(n));
      return b;
    });
    box.replaceChildren(head, ...buttons);
    box.hidden = false;
  }

  text.addEventListener("keydown", (e) => {
    if (!shown || box.hidden) return;
    if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      insert(shown.names[0]);
    } else if (e.key === "Escape") {
      e.preventDefault();
      hide();
    }
  });
  for (const ev of ["input", "click", "keyup"]) {
    text.addEventListener(ev, (e) => {
      if (ev === "keyup" && ((e as KeyboardEvent).key === "Escape" || (e as KeyboardEvent).key === "Tab")) return;
      update();
    });
  }
  text.addEventListener("blur", () => window.setTimeout(hide, 150));

  return {
    setVocabulary(v: Vocabulary | undefined) { vocab = v ?? null; },
    setFamily(f: string) { family = f; hide(); },
    hide,
  };
}
