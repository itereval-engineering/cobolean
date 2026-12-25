// The list of programs.

import { $, h, icon, notice } from "./dom.js";
import { app, attempt, drop, open, survey } from "./state.js";

const SHOWN = 300;
const TITLES = { folder: () => app.folder, dropped: () => "Added files", bank: () => "A bank: CardDemo", examples: () => "Examples" };
const STATUS = { translated: ["ok", "Translated"], refused: ["no", "Refused"], error: ["no", "Analysis failed"] };

let filter = "";
let list;

export function initSide() {
  const picker = h("input", { type: "file", multiple: true, hidden: true, onchange: (event) => addFiles([...event.target.files]) });
  list = h("div", { id: "programs" });
  const search = h("input", { type: "search", id: "search", placeholder: "Find a program", "aria-label": "Find a program", oninput: (event) => { filter = event.target.value.toLowerCase(); drawSide(); } });
  $("#side").append(h("div", { class: "side-top" }, search), list, h("div", { class: "side-end" }, h("button", { onclick: () => picker.click() }, "Open files"), h("p", {}, "or drop them on the page"), picker));
  const menu = $("#menu");
  menu.append(icon("menu"));
  menu.addEventListener("click", () => toggle(!document.body.classList.contains("side-open")));
  $("#desk").addEventListener("click", () => toggle(false), true);
}

function toggle(on) {
  document.body.classList.toggle("side-open", on);
  $("#menu").setAttribute("aria-expanded", String(on));
}

function group(name) {
  const all = app.programs[name] ?? [];
  const found = filter ? all.filter((p) => p.path.toLowerCase().includes(filter)) : all;
  if (!found.length && (filter || name !== "folder" || !app.folder)) return null;
  const results = new Map((app.surveys.get(name)?.rows ?? []).map((row) => [row.id, row.status]));
  return h("section", {},
    h("header", {}, h("h2", { title: TITLES[name]() }, TITLES[name]()), all.length > 1 && h("button", { class: "quiet", title: "Say which of these programs can be translated", "aria-current": app.view === "survey" && app.collection === name ? "page" : undefined, onclick: () => { toggle(false); attempt(() => survey(name)); } }, "Check all")),
    name === "bank" && !filter && h("p", { class: "hint" }, "Published by AWS under the Apache License 2.0, unchanged. Not affiliated with AWS."),
    found.length ? h("ul", {}, found.slice(0, SHOWN).map((p) => item(p, results.get(p.id)))) : h("p", { class: "hint" }, "No COBOL program (.cbl, .cob, .cobol) in this folder."),
    found.length > SHOWN && h("p", { class: "hint" }, `${found.length - SHOWN} more. Type a name to find them.`));
}

function item(program, status) {
  const current = app.view === "program" && program.id === app.file;
  const cut = program.path.lastIndexOf("/") + 1;
  const [kind, words] = STATUS[status] ?? [];
  return h("li", {}, h("button", { title: program.path, "aria-current": current ? "page" : undefined, onclick: () => { toggle(false); attempt(() => open(program.id)); } },
    h("span", { class: "name" }, program.path.slice(cut)),
    cut > 0 && h("span", { class: "path" }, program.path.slice(0, cut - 1)),
    app.drafts.has(program.id) && h("span", { class: "tag" }, "edited"),
    kind && h("span", { class: `mark ${kind}`, title: words }, icon(kind === "ok" ? "check" : "cross"), h("span", { class: "unseen" }, words))));
}

let drawn = "";
let current = "";

export function drawSide() {
  const key = JSON.stringify([filter, app.view, app.collection, app.file, [...app.drafts.keys()], [...app.surveys].map(([n, s]) => [n, s.rows.length]), Object.entries(app.programs).map(([n, p]) => [n, p.length])]);
  if (key === drawn) return;
  drawn = key;
  const focused = document.activeElement?.closest("#programs button")?.title;
  list.replaceChildren(...["dropped", "folder", "bank", "examples"].map(group).filter(Boolean));
  if (!list.children.length) list.append(h("p", { class: "hint" }, "No program has this name."));
  if (app.file !== current) list.querySelector("[aria-current]")?.scrollIntoView({ block: "nearest" });
  current = app.file;
  if (focused) [...list.querySelectorAll("button")].find((b) => b.title === focused)?.focus({ preventScroll: true });
}

const read = (file) => new Promise((done, failed) => {
  const reader = new FileReader();
  reader.onload = () => done({ name: file.name, data: reader.result.split(",")[1] ?? "" });
  reader.onerror = () => failed(new Error(`${file.name} cannot be read.`));
  reader.readAsDataURL(file);
});

async function addFiles(files) {
  if (!files.length) return;
  if (files.reduce((sum, file) => sum + file.size, 0) > 40 * 1024 * 1024) {
    notice("These files are too large. Start Cobolean with the folder that holds them instead.");
    return;
  }
  await attempt(async () => drop(await Promise.all(files.map(read))));
}

async function inside(entry) {
  if (entry.isFile) return [await new Promise((done, failed) => entry.file(done, failed))];
  const reader = entry.createReader();
  const found = [];
  for (;;) {
    const some = await new Promise((done, failed) => reader.readEntries(done, failed));
    if (!some.length) return found;
    for (const child of some) if (!child.name.startsWith(".")) found.push(...(await inside(child)));
  }
}

export function initDrop() {
  const target = $("#drop");
  const files = (event) => event.dataTransfer?.types.includes("Files");
  window.addEventListener("dragenter", (event) => { if (files(event)) target.hidden = false; });
  window.addEventListener("dragover", (event) => { if (files(event)) event.preventDefault(); });
  target.addEventListener("dragleave", () => { target.hidden = true; });
  window.addEventListener("drop", (event) => {
    if (!files(event)) return;
    event.preventDefault();
    target.hidden = true;
    const entries = [...event.dataTransfer.items].map((i) => i.webkitGetAsEntry?.()).filter(Boolean);
    attempt(async () => addFiles((await Promise.all(entries.map(inside))).flat()));
  });
}
