// Why a program is refused: one card for each cause, with the lines and what can be tried.

import { $, baseName, count, h } from "./dom.js";
import { app, setOptions } from "./state.js";

const LINES = 12;

function places(cause, reveal) {
  const shown = cause.places.slice(0, LINES);
  const more = cause.places.length - shown.length;
  if (!shown.length) return null;
  return h("p", { class: "places" }, shown.map(({ file, line }) => (file
    ? h("span", {}, `${baseName(app.result.sources[file] ?? "a called program")}, line ${line}`)
    : h("button", { onclick: () => reveal(line) }, `Line ${line}`))), more > 0 && h("span", {}, `and ${count(more, "other line")}`));
}

/** `reveal`: show a line of the COBOL pane. */
export function drawRefused(reveal) {
  const box = $("#refused");
  const { result } = app;
  box.hidden = !["refused", "error"].includes(result?.status);
  if (box.hidden) return;
  if (result.status === "error") {
    box.replaceChildren(h("section", { class: "cause" }, h("h3", {}, "What happened"), h("pre", {}, result.reason)));
    return;
  }
  const cards = result.causes.map((cause) => h("section", { class: "cause" },
    h("h3", {}, cause.title),
    places(cause, reveal),
    cause.advice && h("p", {}, cause.advice),
    cause.actions.length > 0 && h("p", { class: "try" }, cause.actions.map((action) => h("button", { onclick: () => setOptions(action.set) }, action.label)))));
  const others = result.others > 0 && h("p", { class: "hint" }, `${count(result.others, "more message")} should go away once this is fixed`, result.other_lines.length > 0 && `: ${result.other_lines.length > 1 ? "lines" : "line"} ${result.other_lines.slice(0, LINES).join(", ")}${result.other_lines.length > LINES ? "…" : ""}`, ".");
  const same = Object.values(result.same_name).map((files) => h("p", { class: "hint" }, `Several copybooks have the same name, and the first one is used: ${files.join(", ")}. You can leave folders out in the settings.`));
  box.replaceChildren(...cards, ...[others, ...same].filter(Boolean));
}

/** Marks for the COBOL pane: the exact lines, with the reason at the end of the first ones. */
export function refusedMarks() {
  const marks = new Map();
  if (app.result?.status !== "refused") return marks;
  for (const line of app.result.other_lines) marks.set(line, { class: "follows" });
  for (const cause of app.result.causes) {
    for (const { file, line } of cause.places) if (!file) marks.set(line, { class: "wrong", note: cause.title });
  }
  return marks;
}
