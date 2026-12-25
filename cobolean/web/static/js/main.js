// Joins the state to the panes.

import { $, h, save } from "./dom.js";
import { looksFixed } from "./highlight.js";
import { drawRibbons, Links } from "./links.js";
import { drawDrawer } from "./drawer.js";
import { drawRefused, refusedMarks } from "./refused.js";
import { initSettings, initTheme } from "./settings.js";
import { drawSide, initDrop, initSide } from "./side.js";
import { app, attempt, changed, choose, current, edit, edited, fileName, onchange, proof, prove, reread, start } from "./state.js";
import { drawSurvey } from "./survey.js";
import { drawVerdict } from "./verdict.js";
import { LINE, View } from "./view.js";

const source = new View($("#source-view"), { language: "cobol", label: "COBOL source" });
const target = new View($("#target-view"), { language: "python", label: "Translation", readOnly: true });
let links = null;
let result = null;
let cursor = 0;
let hover = 0;

const active = () => hover || cursor;

function ribbons() {
  const canvas = $("#ribbons");
  const top = canvas.getBoundingClientRect().top;
  drawRibbons(canvas, links, source, target, active(), [source, target].map((view) => view.area.getBoundingClientRect().top - top));
}

function marks() {
  const inSource = refusedMarks();
  const inTarget = new Map();
  if (links && active()) {
    const last = links.end(active());
    for (let line = active(); line <= last; line += 1) inSource.set(line, { class: "active" });
    for (const line of links.targets.get(active()) ?? []) inTarget.set(line, { class: "active" });
  }
  source.mark(inSource);
  target.mark(inTarget);
  ribbons();
}

/** Point at a COBOL line, or at the COBOL line of a translated one. */
const fromSource = (line) => (links && line ? links.statement(line) : 0);
const fromTarget = (line) => (links && line ? links.map[line - 1] : 0);

function sync(from, to, side) {
  if (!links) return;
  // The point that both panes share goes from the top of the pane to its bottom, so both start and end together.
  const shared = from.progress * from.height;
  const position = 1 + (from.top + shared) / LINE;
  to.follow((links.across(position, side) - 1) * LINE - shared);
}

function wire(view, other, side, read) {
  view.onscroll = (own) => { if (own) sync(view, other, side); ribbons(); };
  view.onhover = (line) => { const found = read(line); if (found !== hover) { hover = found; marks(); } };
  view.oncursor = (line) => {
    const found = read(line);
    if (found === cursor) return;
    cursor = found;
    if (found) other.show(side === 0 ? links.targets.get(found)[0] : found);
    marks();
  };
}

let headed = "";

function heads() {
  const key = JSON.stringify([app.file, app.target, app.result?.name, edited()]);
  if (key === headed) return;
  headed = key;
  const tab = document.activeElement?.closest(".languages button")?.id;
  const changes = edited() ? [h("span", { class: "tag" }, "Edited, not saved"), h("button", { class: "quiet", onclick: () => save(fileName(), app.text) }, "Save a copy"), h("button", { class: "quiet", onclick: () => { source.set(app.original); edit(app.original); } }, "Undo changes")] : [];
  $("#source-head").replaceChildren(h("h2", {}, fileName() || "COBOL"), ...changes);
  const tabs = app.languages.map((l) => h("button", { role: "tab", id: `in-${l.id}`, "aria-controls": "target", "aria-selected": String(l.id === app.target), onclick: () => choose(l.id) }, l.label, l.experimental && h("small", {}, "experimental")));
  $("#target-head").replaceChildren(h("div", { role: "tablist", "aria-label": "Language", class: "languages" }, tabs), h("span", { class: "file-name" }, app.result?.name ?? ""));
  if (tab) document.getElementById(tab)?.focus();
}

function drawPanes() {
  $("#panes").hidden = app.view !== "program";
  $("#panes").classList.toggle("stale", app.busy);
  if (source.area.value !== app.text) { source.set(app.text); cursor = 0; hover = 0; }
  const fixed = app.options.format === "fixed" || (app.options.format === "auto" && looksFixed(source.lines));
  if (fixed !== source.fixed) { source.fixed = fixed; source.draw(); }
  $("#ruler").classList.toggle("free", !fixed);
  if (app.result !== result) {
    result = app.result;
    const ok = result?.status === "translated";
    target.set(ok ? result.text : "", app.target);
    links = ok && result.lines.length ? new Links(result.lines, source.lines, target.lines.length) : null;
    cursor = fromSource(source.cursor());
    hover = 0;
    $("#target-view").hidden = !ok;
    drawRefused((line) => { side("source"); source.reveal(line); });
    marks();
    if (links) sync(source, target, 0);
  }
  if (app.reveal && result) { source.reveal(app.reveal, false); app.reveal = 0; sync(source, target, 0); }
}

function side(name) {
  $("#panes").dataset.side = name;
  for (const tab of $("#narrow-tabs").children) tab.setAttribute("aria-selected", String(tab.dataset.side === name));
  source.draw();
  target.draw();
}

function keys(event) {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter" && event.target.id !== "typed" && app.result?.status === "translated" && current() && proof()?.state !== "running") {
    event.preventDefault();
    attempt(prove);
  } else if (event.key === "/" && !/^(TEXTAREA|INPUT|SELECT)$/.test(event.target.tagName)) {
    event.preventDefault();
    $("#search").focus();
  } else if (event.key === "Escape" && app.drawer && !$("#settings").open) {
    app.drawer = "";
    changed();
  }
}

function begin() {
  initTheme();
  initSide();
  initDrop();
  initSettings();
  wire(source, target, 0, fromSource);
  wire(target, source, 1, fromTarget);
  source.oninput = () => { links = null; ribbons(); edit(source.area.value); };
  source.onshift = (left) => $("#ruler").style.setProperty("--shift", `${-left}px`);
  $("#narrow-tabs").append(...[["source", "COBOL"], ["target", "Translation"]].map(([name, words]) => h("button", { role: "tab", "aria-controls": name, "data-side": name, onclick: () => side(name) }, words)));
  side("source");
  onchange(() => { drawSide(); drawVerdict(); heads(); drawPanes(); drawSurvey(); drawDrawer(); });
  document.addEventListener("keydown", keys);
  window.addEventListener("resize", ribbons);
  window.addEventListener("beforeunload", (event) => { if (app.drafts.size) event.preventDefault(); });
  window.addEventListener("focus", () => reread().catch(() => {}));
  document.fonts.ready.then(() => { source.draw(); target.draw(); ribbons(); });
  start().catch((error) => { app.result = { status: "error", title: "This page cannot be opened", reason: error.message }; app.file ||= " "; changed(); });
}

begin();
