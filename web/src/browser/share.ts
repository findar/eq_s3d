// browser/share.ts — the rule editor inside the viewer uses the viewer's Python (Pages build).
//
// The viewer opens the rule editor in a frame (rulesdrawer.ts). boot.ts runs in that frame as
// in any page, but when the page holding it already runs the in-browser backend (its boot.ts
// set window.eqBrowserBackend), the frame starts no worker: its /api/ requests, and the
// download links that point at /api/, go to the viewer's worker. One Python then answers both,
// so a rule saved in the editor is in the files the viewer's next build reads, and the runtime
// isn't loaded a second time.

interface SharedBackend { fetch(target: string, init?: RequestInit): Promise<Response> }

/** The /api/ path and query of a request on this page's origin, or null. */
export function apiTarget(input: RequestInfo | URL): string | null {
  const raw = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  let url: URL;
  try { url = new URL(raw, location.origin); } catch { return null; }
  if (url.origin !== location.origin || !url.pathname.startsWith("/api/")) return null;
  return url.pathname + url.search;
}

function parentBackend(): SharedBackend | null {
  if (window.parent === window) return null;
  try {
    const host = window.parent as unknown as { eqBrowserBackend?: SharedBackend };
    return host.eqBrowserBackend ?? null;
  } catch {
    return null;                       // another origin: not the viewer
  }
}

/** A plain request (method, headers, body) the viewer's page can read: a Request made in this
 *  frame isn't one of its own, so it is spelled out. */
async function plainInit(input: RequestInfo | URL, init?: RequestInit): Promise<RequestInit> {
  if (!(input instanceof Request)) return init ?? {};
  const headers: Record<string, string> = {};
  input.headers.forEach((v, k) => { headers[k] = v; });
  new Headers(init?.headers).forEach((v, k) => { headers[k] = v; });
  const body = init?.body ?? (input.body ? await input.clone().arrayBuffer() : undefined);
  return { method: init?.method ?? input.method, headers, body };
}

/** In a frame of a page that runs the backend: route this page's /api/ to it; true if so. */
export function shareParentBackend(): boolean {
  const backend = parentBackend();
  if (!backend) return false;
  const host = window.parent as unknown as { eqBrowserEdits?: unknown };
  (window as unknown as { eqBrowserEdits?: unknown }).eqBrowserEdits = host.eqBrowserEdits;
  (window as unknown as { eqSharedBackend: boolean }).eqSharedBackend = true;

  const pageFetch = window.fetch.bind(window);
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit): Promise<Response> => {
    const target = apiTarget(input);
    return target ? backend.fetch(target, await plainInit(input, init)) : pageFetch(input, init);
  };

  // Links to /api/ (a build's files): fetched through the viewer, handed over as a blob.
  document.addEventListener("click", async (ev) => {
    const a = (ev.target as Element | null)?.closest?.("a[href]") as HTMLAnchorElement | null;
    if (!a || ev.defaultPrevented || ev.button !== 0) return;
    const target = apiTarget(a.getAttribute("href") ?? "");
    if (!target) return;
    ev.preventDefault();
    const res = await backend.fetch(target);
    if (!res.ok) return;
    const url = URL.createObjectURL(await res.blob());
    const tmp = document.createElement("a");
    tmp.href = url;
    tmp.download = a.getAttribute("download") || target.split("?")[0].split("/").pop() || "download";
    document.body.appendChild(tmp);
    tmp.click();
    tmp.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  }, true);
  return true;
}
