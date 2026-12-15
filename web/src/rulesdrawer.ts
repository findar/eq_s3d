// rulesdrawer.ts: the rule editor inside the viewer.
//
// The Rules button in the bar, and "Edit rules" under the Rule set picker, open the rule editor
// (rules.html?embed=1) in a panel over the 3D view: beside the zone on a wide screen, the whole
// width on a phone. On the GitHub Pages build the frame runs no Python of its own: its requests
// go to this page's (browser/share.ts), so a rule saved there is in the files this page's next
// build reads, with no second minute-long load. On the local server both talk to the same server.
//
// The editor's "Build in the viewer" saves a change the loader takes, then sends the build's
// address here: the panel closes and the page fills its Controls from it and generates.
//
// Whose rules a build uses: on the Pages build the saves are kept in this browser
// (browser/boot.ts, eqBrowserEdits), so the note under the Rule set picker says whether they are
// the site's own or yours (and which files), a set you edited says so in the list, and the Rules
// button carries a dot. On the local server the rules are the server's own files, edited in place.

interface Hooks {
  /** The base rule set the Controls have picked ("" for the theme's). */
  ruleSet(): string;
  /** Fill the Controls from a build address and generate. */
  build(query: string): void;
  /** A rule file was saved: refresh what depends on the rules. */
  saved(): void;
}

interface EditsApi { list(): Promise<{ path: string; deleted: boolean }[]> }

/** The editor page's hooks (rules.ts), once its frame has loaded. */
interface EditorWindow extends Window {
  eqRulesUnsaved?: () => boolean;
  eqRulesOpen?: (path: string) => Promise<void>;
}

const $ = (id: string) => document.getElementById(id) as HTMLElement;

/** The saved edits to rule files, as paths under rules/ (none off the Pages build). */
export async function editedRules(): Promise<string[] | null> {
  const api = (window as unknown as { eqBrowserEdits?: EditsApi }).eqBrowserEdits;
  if (!api) return null;
  try {
    return (await api.list()).filter((e) => e.path.startsWith("rules/")).map((e) => e.path.slice(6)).sort();
  } catch {
    return null;
  }
}

export function initRulesDrawer(hooks: Hooks): { refresh(): Promise<void>; isOpen(): boolean } {
  const drawer = $("rules-drawer");
  const frame = $("rules-frame") as HTMLIFrameElement;
  const openBtn = $("open-rules") as HTMLButtonElement;
  const stateText = $("rules-state-text");
  const barState = $("rd-state");
  let loaded = false;

  const editor = (): EditorWindow | null => (loaded ? (frame.contentWindow as EditorWindow | null) : null);

  function show(open: boolean) {
    drawer.hidden = !open;
    openBtn.setAttribute("aria-expanded", String(open));
    for (const id of ["open-rules", "edit-rule-set"]) $(id).setAttribute("aria-expanded", String(open));
  }

  /** Open the panel, on ``file`` (a path under rules/) when given. */
  function open(file?: string) {
    if (!frame.getAttribute("src")) {
      const q = new URLSearchParams({ embed: "1" });
      if (file) q.set("file", file);
      frame.src = "./rules.html?" + q.toString();
    } else if (file) {
      const ed = editor();
      if (ed?.eqRulesOpen) void ed.eqRulesOpen(file);
    }
    show(true);
    void refresh();
  }

  function close() {
    show(false);
    openBtn.focus();
  }

  frame.addEventListener("load", () => { loaded = true; });

  openBtn.addEventListener("click", () => (drawer.hidden ? open() : close()));
  $("edit-rule-set").addEventListener("click", () => {
    const set = hooks.ruleSet();
    open(set ? `topology/${set}.toml` : undefined);
  });
  $("rd-close").addEventListener("click", close);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !drawer.hidden) close();
  });

  window.addEventListener("message", (ev: MessageEvent) => {
    if (ev.origin !== location.origin || ev.source !== frame.contentWindow) return;
    const msg = ev.data as { type?: string; query?: string };
    if (msg?.type === "eq-rules-saved") {
      hooks.saved();
      void refresh();
    } else if (msg?.type === "eq-rules-build" && typeof msg.query === "string") {
      show(false);
      hooks.build(msg.query);
    }
  });
  // The saved edits changed (a save, a reset, a zip loaded): browser/boot.ts.
  window.addEventListener("eq-browser-edits", () => void refresh());

  /** The note under the Rule set picker, the panel's bar, the list's marks and the button's dot. */
  async function refresh(): Promise<void> {
    const edited = await editedRules();
    const sel = $("rule-set") as HTMLSelectElement;
    for (const opt of Array.from(sel.options)) {
      if (!opt.value) continue;
      const mine = !!edited?.includes(`topology/${opt.value}.toml`);
      opt.textContent = (opt.textContent ?? "").replace(/ \(your edit\)$/, "") + (mine ? " (your edit)" : "");
    }
    openBtn.classList.toggle("edited", !!edited?.length);
    if (edited === null) {
      stateText.textContent = "";
      barState.textContent = "";
      openBtn.title = "Edit the rules the zones are built from";
      return;
    }
    const n = edited.length;
    const named = n <= 2 ? edited.join(" and ") : `${edited.slice(0, 2).join(", ")} and ${n - 2} more`;
    stateText.className = n ? "edited" : "";
    stateText.textContent = n ? `Builds use your edited rules: ${named}.` : "Builds use the site's own rules.";
    barState.textContent = n
      ? `Your edits: ${n === 1 ? "1 file" : `${n} files`}, kept in this browser`
      : "Saves are kept in this browser";
    openBtn.title = n ? `Edit the rules (your edits to ${n === 1 ? "1 file" : `${n} files`} are in use)`
                      : "Edit the rules the zones are built from";
  }

  return { refresh, isOpen: () => !drawer.hidden };
}
