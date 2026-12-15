// ruleslink.ts: the way from the viewer to the rule editor, and back.
//
// Rules in the bar, and "Edit rules" under the Rule set picker, open the rule editor
// (rules.html) in a tab of its own, on the picked base rule set's file. A second click goes to
// that same tab (and opens the file there) while it is open, so unsaved work in it stays.
//
// The editor's "Build in the viewer" calls back into the viewer tab that opened it
// (window.eqViewerBuild): the viewer fills its Controls from the build address and generates.
// On the GitHub Pages build each tab runs its own Python, so the viewer first reads the saved
// edits again (browser/boot.ts, eqBrowserEdits.reload); a save in the editor's tab also tells
// every open viewer at once, so the note below stays right.
//
// Whose rules a build uses: on the Pages build the saves are kept in this browser, so the note
// under the Rule set picker says whether they are the site's own or yours (and which files), a
// set you edited says so in the list, and the Rules button carries a dot. On the local server
// the rules are the server's own files, edited in place, and the note is empty.

interface Hooks {
  /** The base rule set the Controls have picked ("" for the theme's). */
  ruleSet(): string;
  /** Fill the Controls from a build address and generate. */
  build(query: string): void;
  /** The rules changed: refresh what depends on them (the lists). */
  changed(): Promise<void>;
}

interface EditsApi {
  list(): Promise<{ path: string; deleted: boolean }[]>;
  reload?(): Promise<number>;
}

/** The editor tab's hooks (rules.ts). */
interface EditorWindow extends Window { eqRulesOpen?: (path: string) => Promise<void> }

const $ = (id: string) => document.getElementById(id) as HTMLElement;
const editsApi = () => (window as unknown as { eqBrowserEdits?: EditsApi }).eqBrowserEdits;

/** The saved edits to rule files, as paths under rules/ (none off the Pages build). */
export async function editedRules(): Promise<string[] | null> {
  const api = editsApi();
  if (!api) return null;
  try {
    return (await api.list()).filter((e) => e.path.startsWith("rules/")).map((e) => e.path.slice(6)).sort();
  } catch {
    return null;
  }
}

export function initRulesLink(hooks: Hooks): { refresh(): Promise<void> } {
  const openBtn = $("open-rules") as HTMLButtonElement;
  const stateText = $("rules-state-text");
  let editor: EditorWindow | null = null;

  /** Open the rule editor in its own tab, on ``file`` (a path under rules/) when given. */
  function openEditor(file?: string) {
    try {
      if (editor && !editor.closed && editor.eqRulesOpen) {
        if (file) void editor.eqRulesOpen(file);
        editor.focus();
        return;
      }
    } catch { /* the tab went to another site */ }
    const q = new URLSearchParams();
    if (file) q.set("file", file);
    const url = "./rules.html" + (file ? "?" + q.toString() : "");
    editor = window.open(url, "eq_s3d-rules") as EditorWindow | null;
    if (!editor) location.href = url;                  // no new tab allowed: go there
  }

  openBtn.addEventListener("click", () => openEditor());
  $("edit-rule-set").addEventListener("click", () => {
    const set = hooks.ruleSet();
    openEditor(set ? `topology/${set}.toml` : undefined);
  });

  // The editor's "Build in the viewer" (rules.ts): read the saved edits again, then build.
  if (!window.name) window.name = "eq_s3d-viewer";
  Object.assign(window, {
    eqViewerBuild: async (query: string) => {
      await editsApi()?.reload?.();
      await hooks.changed();
      await refresh();
      hooks.build(query);
    },
  });

  // The saved edits changed, here or in another tab (browser/boot.ts).
  window.addEventListener("eq-browser-edits", () => {
    void hooks.changed().then(refresh);
  });

  /** The note under the Rule set picker, the list's marks and the button's dot. */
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
      openBtn.title = "Edit the rules the zones are built from (opens in a new tab)";
      return;
    }
    const n = edited.length;
    const named = n <= 2 ? edited.join(" and ") : `${edited.slice(0, 2).join(", ")} and ${n - 2} more`;
    stateText.className = n ? "edited" : "";
    stateText.textContent = n ? `Builds use your edited rules: ${named}.` : "Builds use the site's own rules.";
    openBtn.title = n ? `Edit the rules in a new tab (your edits to ${n === 1 ? "1 file" : `${n} files`} are in use)`
                      : "Edit the rules the zones are built from (opens in a new tab)";
  }

  return { refresh };
}
