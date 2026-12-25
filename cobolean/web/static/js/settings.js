// How the source must be read. The defaults suit GnuCOBOL.

import { $, count, h, icon } from "./dom.js";
import { app, setOptions } from "./state.js";

const CHOICES = [
  ["dialect", "Dialect", [["gnucobol", "GnuCOBOL"], ["ibm-compat", "IBM Enterprise COBOL, ARITH(COMPAT)"], ["ibm-extend", "IBM Enterprise COBOL, ARITH(EXTEND)"]], "The IBM model follows IBM's documentation. It has not been validated on a mainframe."],
  ["format", "Source format", [["auto", "Find it from the file"], ["fixed", "Fixed: code in columns 7 to 72"], ["free", "Free"]], ""],
  ["quote", "The word QUOTE means", [["", "The compiler's default"], ["double", 'A double quote: "'], ["single", "A single quote: '"]], "Same as the compiler options QUOTE and APOST."],
];

function select([name, label, values, help]) {
  const id = `set-${name}`;
  return h("div", { class: "setting" }, h("label", { for: id }, label),
    h("select", { id, onchange: (event) => setOptions({ [name]: event.target.value }) }, values.map(([value, words]) => h("option", { value, selected: app.options[name] === value }, words))),
    help && h("p", { class: "hint" }, help));
}

function folders() {
  const collection = app.view === "survey" ? app.collection : app.file.split("/")[0];
  const all = Object.entries(app.copyFolders[collection] ?? {});
  if (!all.length) return h("p", { class: "hint" }, "No copybook was found next to these programs. Drop them on the page, or start Cobolean with -I and their folder.");
  const skipped = new Set(app.options.skipped_copy_folders);
  return all.map(([folder, files]) => h("label", { class: "tick" },
    h("input", { type: "checkbox", checked: !skipped.has(folder), onchange: (event) => { if (event.target.checked) skipped.delete(folder); else skipped.add(folder); setOptions({ skipped_copy_folders: [...skipped] }); } }),
    h("span", {}, folder), h("small", {}, count(files, "file"))));
}

export function initSettings() {
  const [box, opener] = [$("#settings"), $("#settings-open")];
  opener.addEventListener("click", () => {
    box.replaceChildren(
      h("header", {}, h("h2", {}, "Settings"), h("button", { class: "icon", "aria-label": "Close the settings", onclick: () => box.close() }, icon("close"))),
      ...CHOICES.map(select),
      h("fieldset", {}, h("legend", {}, "Copybook folders"), folders()));
    box.showModal();
    opener.setAttribute("aria-expanded", "true");
  });
  box.addEventListener("click", (event) => { if (event.target === box) box.close(); });
  box.addEventListener("close", () => opener.setAttribute("aria-expanded", "false"));
}

export function initTheme() {
  const button = $("#theme");
  button.append(icon("theme"));
  const dark = matchMedia("(prefers-color-scheme: dark)");
  const set = (theme) => { document.documentElement.dataset.theme = theme; window.dispatchEvent(new Event("resize")); };
  set(localStorage.getItem("cobolean-theme") ?? (dark.matches ? "dark" : "light"));
  button.addEventListener("click", () => {
    const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("cobolean-theme", theme);
    set(theme);
  });
}
