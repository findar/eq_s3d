// baseline.ts — the art pack baseline page (web/baseline.html, S-483-Req-7): one row a
// dungeon theme, saying how many of its pinned zone's surfaces an accepted art pack paints.
//
// The page names no theme and counts nothing: GET /api/pack_baseline?pack=<name> lists the
// themes, and ...&theme=<theme> answers one row (generators/pack_baseline.py). On the
// GitHub Pages site each answer is the page's own Python, so the rows are asked for one at
// a time and each is shown as it arrives; a row that fails says so and the rest go on.
//
// A row's link opens the viewer on that zone. Its keys are the row's own: the Controls by
// their /api/generate names (which the viewer's address reads, address.ts), then the
// request's top-level `seed` and `pack`, and `generate=1`.

export {};

interface Listing { pack: string; rooms: number; themes: string[] }
interface Row {
  theme: string; controls: Record<string, string | number>; seed: number; pack: string;
  painted: string[]; not_painted: string[];
}
interface Controls { pack?: { values: string[] }; words?: Record<string, string> }

const $ = (id: string) => document.getElementById(id)!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""):
  HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text) e.textContent = text;
  return e;
}

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try { detail = String((await res.json()).detail ?? detail); } catch { /* not JSON */ }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

const status = (text: string, error = false) => {
  const s = $("status");
  s.textContent = text;
  s.classList.toggle("error", error);
};

/** The viewer's address for a row's zone, built with the pack. */
function zoneLink(row: Row): string {
  const q = new URLSearchParams();
  for (const [key, value] of Object.entries(row.controls)) q.set(key, String(value));
  q.set("seed", String(row.seed));
  if (row.pack) q.set("pack", row.pack);
  q.set("generate", "1");
  return `./?${q.toString()}`;
}

const countText = (n: number, m: number) => `${n} of ${m} from the pack`;

function fill(tr: HTMLTableRowElement, row: Row): void {
  const [, count, rest, zone] = Array.from(tr.children) as HTMLElement[];
  const n = row.painted.length, m = n + row.not_painted.length;
  tr.className = n === m ? "done all" : "done";
  tr.dataset.painted = String(n);
  tr.dataset.surfaces = String(m);
  count.textContent = countText(n, m);
  rest.replaceChildren(...(row.not_painted.length
    ? row.not_painted.map((name) => el("code", "", name))
    : [el("span", "muted", "Nothing: the pack paints them all.")]));
  const a = el("a", "build", `Build it (seed ${row.seed})`);
  a.href = zoneLink(row);
  a.target = "eq_s3d-viewer";
  zone.replaceChildren(a);
}

async function main(): Promise<void> {
  const asked = new URLSearchParams(location.search).get("pack") ?? "";
  let controls: Controls;
  try {
    controls = await getJson<Controls>("/api/controls");
  } catch (err) {
    status(`Couldn't ask for the art packs: ${(err as Error).message}`, true);
    return;
  }
  const offered = controls.pack?.values ?? [];
  const pack = asked || offered[0] || "";
  const select = $("pack") as HTMLSelectElement;
  for (const name of offered.includes(pack) || !pack ? offered : [pack, ...offered]) {
    select.append(new Option(name, name, false, name === pack));
  }
  select.addEventListener("change", () => {
    location.search = `?${new URLSearchParams({ pack: select.value }).toString()}`;
  });
  if (!pack) {
    status("No art pack is offered: there is nothing to count.", true);
    return;
  }

  let listing: Listing;
  try {
    listing = await getJson<Listing>(`/api/pack_baseline?${new URLSearchParams({ pack })}`);
  } catch (err) {
    status(`Couldn't count the art pack ${JSON.stringify(pack)}: ${(err as Error).message}`, true);
    return;
  }
  const words = controls.words ?? {};
  const body = $("rows");
  const rows = new Map<string, HTMLTableRowElement>();
  for (const theme of listing.themes) {
    const tr = el("tr", "waiting");
    tr.dataset.theme = theme;
    tr.append(el("th", "", words[theme] || theme), el("td", "count", "Waiting"),
              el("td", "rest"), el("td", "zone"));
    tr.firstElementChild!.setAttribute("scope", "row");
    body.append(tr);
    rows.set(theme, tr);
  }
  $("baseline").hidden = false;

  let painted = 0, surfaces = 0, done = 0, failed = 0;
  const total = $("total");
  const sum = () => {
    total.querySelector(".count")!.textContent = done ? countText(painted, surfaces) : "";
    total.querySelector(".rest")!.textContent = [
      done < listing.themes.length - failed ? `${done} of ${listing.themes.length} themes counted so far` : "",
      failed ? `${failed} ${failed === 1 ? "theme" : "themes"} couldn't be counted` : "",
    ].filter(Boolean).join("; ");
  };
  for (const theme of listing.themes) {
    const tr = rows.get(theme)!;
    const name = words[theme] || theme;
    tr.className = "counting";
    tr.querySelector(".count")!.textContent = "Counting…";
    status(`Counting ${name} (${done + failed + 1} of ${listing.themes.length}): ` +
           `a zone of ${listing.rooms} rooms with ${pack}…`);
    try {
      const row = await getJson<Row>(`/api/pack_baseline?${new URLSearchParams({ pack, theme })}`);
      fill(tr, row);
      painted += row.painted.length;
      surfaces += row.painted.length + row.not_painted.length;
      done += 1;
    } catch (err) {
      tr.className = "failed";
      tr.querySelector(".count")!.textContent = "Couldn't count";
      tr.querySelector(".rest")!.textContent = (err as Error).message;
      failed += 1;
    }
    sum();
  }
  total.dataset.done = "1";
  status(failed
    ? `Counted ${done} of ${listing.themes.length} themes with ${pack}; ${failed} failed.`
    : `Counted every theme with ${pack}.`, failed > 0);
}

void main();
