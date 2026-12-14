// browser/boot.ts — run the app with no server (GitHub Pages build only).
//
// The Pages build injects this script ahead of the page's own (vite.config.ts,
// mode "pages"). It starts worker.ts, which runs the repository's Python under
// Pyodide, and routes every /api/ request the page makes (fetch, and the
// download links that point at /api/) to it. The rest of the page is unchanged:
// it talks to the same routes, answered by the same server/app.py.

interface WorkerResponse { type: "response"; id: number; status: number; headers: [string, string][]; body: ArrayBuffer }

const worker = new Worker(new URL("./worker.ts", import.meta.url), { type: "module" });
const pending = new Map<number, (r: Response) => void>();
let nextId = 1;
let failed: string | null = null;

// ---- The note at the top of the page: loading, then what this build is ----

const note = document.createElement("div");
note.id = "browser-backend-note";
note.setAttribute("role", "status");
note.style.cssText = [
  "position:fixed", "top:8px", "left:50%", "transform:translateX(-50%)", "z-index:10000",
  "background:rgba(20,22,28,0.92)", "color:#e8e8e8", "font:13px/1.4 system-ui,sans-serif",
  "padding:6px 12px", "border-radius:6px", "box-shadow:0 2px 8px rgba(0,0,0,0.4)",
  "max-width:90vw", "pointer-events:none",
].join(";");
const showNote = (text: string, error = false) => {
  note.textContent = text;
  note.style.background = error ? "rgba(120,20,20,0.95)" : "rgba(20,22,28,0.92)";
  if (!note.isConnected) document.body?.appendChild(note);
};
if (document.body) showNote("Starting…");
else document.addEventListener("DOMContentLoaded", () => showNote(note.textContent || "Starting…"));

worker.onmessage = (ev: MessageEvent) => {
  const msg = ev.data;
  if (msg.type === "progress") {
    showNote(`Running in your browser: ${msg.text} (first load takes a minute)`);
  } else if (msg.type === "ready") {
    showNote("Running entirely in your browser. Builds are slower than the local server.");
    setTimeout(() => note.remove(), 6000);
  } else if (msg.type === "failed") {
    failed = msg.text;
    showNote(`The in-browser Python didn't start: ${msg.text}`, true);
    for (const [id, resolve] of pending) {
      pending.delete(id);
      resolve(errorResponse(msg.text));
    }
  } else if (msg.type === "response") {
    const r = msg as WorkerResponse;
    const resolve = pending.get(r.id);
    if (!resolve) return;
    pending.delete(r.id);
    // A 204/304 can't carry a body in a Response.
    const body = r.status === 204 || r.status === 304 ? null : r.body;
    resolve(new Response(body, { status: r.status, headers: r.headers }));
  }
};
worker.postMessage({ type: "start", base: new URL(import.meta.env.BASE_URL, location.href).href });

function errorResponse(text: string): Response {
  return new Response(JSON.stringify({ detail: `in-browser backend failed: ${text}` }),
                      { status: 503, headers: { "content-type": "application/json" } });
}

// ---- fetch: /api/ goes to the worker ----

/** The /api/ path and query of a request on this page's origin, or null. */
function apiTarget(input: RequestInfo | URL): string | null {
  const raw = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  let url: URL;
  try { url = new URL(raw, location.origin); } catch { return null; }
  if (url.origin !== location.origin || !url.pathname.startsWith("/api/")) return null;
  return url.pathname + url.search;
}

async function bodyBytes(input: RequestInfo | URL, init?: RequestInit): Promise<ArrayBuffer | null> {
  if (init?.body != null) return new Response(init.body as BodyInit).arrayBuffer();
  if (input instanceof Request && input.body) return input.clone().arrayBuffer();
  return null;
}

function headerPairs(input: RequestInfo | URL, init?: RequestInit): [string, string][] {
  const h = new Headers(input instanceof Request ? input.headers : undefined);
  new Headers(init?.headers).forEach((v, k) => h.set(k, v));
  if (init?.body != null && typeof init.body === "string" && !h.has("content-type")) {
    h.set("content-type", "text/plain;charset=UTF-8");
  }
  const out: [string, string][] = [];
  h.forEach((v, k) => out.push([k, v]));
  return out;
}

async function apiFetch(target: string, input: RequestInfo | URL, init?: RequestInit): Promise<Response> {
  if (failed) return errorResponse(failed);
  const method = (init?.method ?? (input instanceof Request ? input.method : "GET")).toUpperCase();
  const body = await bodyBytes(input, init);
  const id = nextId++;
  return new Promise<Response>((resolve) => {
    pending.set(id, resolve);
    worker.postMessage({ type: "request", id, method, url: target, headers: headerPairs(input, init), body },
                       body ? [body] : []);
  });
}

const pageFetch = window.fetch.bind(window);
window.fetch = (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
  const target = apiTarget(input);
  return target ? apiFetch(target, input, init) : pageFetch(input, init);
};

// ---- Links to /api/ (the build's files): fetched here, handed over as a blob ----

document.addEventListener("click", async (ev) => {
  const a = (ev.target as Element | null)?.closest?.("a[href]") as HTMLAnchorElement | null;
  if (!a || ev.defaultPrevented || ev.button !== 0) return;
  const target = apiTarget(a.getAttribute("href") ?? "");
  if (!target) return;
  ev.preventDefault();
  const res = await apiFetch(target, target);
  if (!res.ok) {
    showNote(`Couldn't get that file (HTTP ${res.status}).`, true);
    return;
  }
  const blobUrl = URL.createObjectURL(await res.blob());
  const name = a.getAttribute("download") || target.split("?")[0].split("/").pop() || "download";
  if (a.hasAttribute("download") || a.target !== "_blank") {
    const tmp = document.createElement("a");
    tmp.href = blobUrl;
    tmp.download = name;
    document.body.appendChild(tmp);
    tmp.click();
    tmp.remove();
  } else {
    window.open(blobUrl, "_blank", "noopener");
  }
  setTimeout(() => URL.revokeObjectURL(blobUrl), 60_000);
}, true);
