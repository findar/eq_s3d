// textures.ts — the texture gallery page (web/textures.html): every texture the generator
// paints, grouped as a rule writer looks them up, from textures/manifest.json
// (scripts/texture_gallery.py writes it beside the pictures in assets/textures/generated/).

interface TextureItem {
  name: string; file: string; uses: string; detail: string;
  frames: number; ms: number; alpha: boolean;
}
interface TextureGroup { id: string; title: string; about: string; items: TextureItem[] }
interface TextureManifest { about: string; size: number; groups: TextureGroup[] }

export {};

const BASE = "textures/";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""):
  HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

/** One texture's card: the picture (tiled 2 x 2 when asked, over a checker so a see-through
 *  liquid shows), its name, what uses it and how it is drawn; the name opens the file. */
function card(item: TextureItem): HTMLElement {
  const fig = el("figure");
  fig.dataset.search = `${item.name} ${item.uses} ${item.detail}`.toLowerCase();
  const swatch = el("a", "swatch");
  swatch.href = BASE + item.file;
  swatch.target = "_blank";
  swatch.rel = "noopener";
  const pic = el("div", "pic");
  pic.style.backgroundImage = `url("${BASE}${item.file}")`;
  pic.setAttribute("role", "img");
  pic.setAttribute("aria-label", item.name);
  swatch.append(pic);
  const cap = el("figcaption");
  cap.append(el("code", "", item.name), el("div", "uses", item.uses), el("div", "detail", item.detail));
  fig.append(swatch, cap);
  return fig;
}

function render(m: TextureManifest): void {
  const main = document.getElementById("gallery")!;
  const nav = document.getElementById("groups")!;
  main.replaceChildren();
  nav.replaceChildren();
  for (const g of m.groups) {
    if (!g.items.length) continue;
    const sec = el("section");
    sec.id = g.id;
    const grid = el("div", "grid");
    grid.append(...g.items.map(card));
    sec.append(el("h2", "", g.title), el("p", "", g.about), grid);
    main.append(sec);
    const link = el("a", "", g.title);
    link.href = `#${g.id}`;
    const count = el("span", "count", ` ${g.items.length}`);
    const item = el("span");
    item.append(link, count);
    nav.append(item);
  }
}

function applyFilter(text: string): void {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  for (const sec of document.querySelectorAll<HTMLElement>("#gallery section")) {
    let shown = 0;
    for (const fig of sec.querySelectorAll<HTMLElement>("figure")) {
      const hit = words.every((w) => (fig.dataset.search ?? "").includes(w));
      fig.hidden = !hit;
      if (hit) shown++;
    }
    sec.hidden = shown === 0;
  }
}

async function main(): Promise<void> {
  const filter = document.getElementById("filter") as HTMLInputElement;
  const tiled = document.getElementById("tiled") as HTMLInputElement;
  tiled.addEventListener("change", () => document.body.classList.toggle("tiled", tiled.checked));
  try {
    const res = await fetch(BASE + "manifest.json");
    if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
    render(await res.json() as TextureManifest);
  } catch (e) {
    document.getElementById("gallery")!.replaceChildren(
      el("p", "muted", `The texture list didn't load (${e}). Run scripts/texture_gallery.py.`));
    return;
  }
  filter.addEventListener("input", () => applyFilter(filter.value));
  const q = new URLSearchParams(location.search).get("q");
  if (q) { filter.value = q; applyFilter(q); }
}

void main();
