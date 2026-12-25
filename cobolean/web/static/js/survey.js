// All the programs of a folder: which ones can be translated, and what blocks the others.

import { $, count, h, icon, save } from "./dom.js";
import { app, attempt, cancel, language, open, proveAll, stopProving } from "./state.js";

const SHOWN = 500;
const TOP_CAUSES = 10;
const RESULTS = { translated: ["ok", "Translated"], refused: ["no", "Refused"], error: ["no", "Failed"] };

let cause = "";
let order = "path";

const path = (row) => row.id.slice(row.id.indexOf("/") + 1);
const titles = (row) => (row.causes ?? []).map((c) => c.title);
const families = (row) => (row.causes ?? []).map((c) => c.family);

/** [class, icon, words] for the proof of a program */
function proved(job) {
  if (!job) return null;
  if (job.state === "running") return ["", "", "Checking…"];
  const status = job.result?.status;
  if (status === "proved") return ["ok", "check", "Proved"];
  if (status === "rejected") return ["no", "cross", "Rejected"];
  if (status === "refused") return ["no", "cross", "Refused in this language"];
  return ["", "dash", job.error === "Stopped." ? "Stopped" : "Not finished"];
}

const label = (record) => app.languages.find((l) => l.id === record.target)?.label ?? "";

function proofLine(record) {
  const jobs = [...record.proofs.values()];
  const with_ = (status) => jobs.filter((job) => job.result?.status === status).length;
  const total = record.rows.filter((row) => row.status === "translated").length;
  const rejected = with_("rejected");
  return `Lean proved ${with_("proved")} of the ${count(total, `${label(record)} translation`)}${rejected ? ` and rejected ${rejected}` : ""}${record.proving ? `. ${jobs.length - 1} done, the first one takes longer` : ""}.`;
}

function proveButton(record, ok) {
  if (record.proving) return h("button", { onclick: () => attempt(() => stopProving(record)) }, "Stop the proofs");
  const missing = language().proof_missing;
  return h("button", { class: "main", disabled: Boolean(missing) || !ok, title: missing || undefined, onclick: () => attempt(() => proveAll(app.collection)) }, `Prove all in ${language().label}`);
}

/** [title, programs that have it, programs that have only it] */
function ranking(rows) {
  const found = new Map();
  for (const row of rows) {
    const own = [...new Set(families(row))];
    for (const title of own) {
      const entry = found.get(title) ?? [title, 0, 0];
      entry[1] += 1;
      if (own.length === 1) entry[2] += 1;
      found.set(title, entry);
    }
  }
  return [...found.values()].sort((a, b) => b[1] - a[1]);
}

function summary(record, total, running) {
  const { rows, job } = record;
  const ok = rows.filter((row) => row.status === "translated").length;
  const percent = rows.length ? Math.round((100 * ok) / rows.length) : 0;
  const meter = h("div", { class: "meter", role: "img", "aria-label": `${percent} percent can be translated` }, h("i", { class: "ok" }), h("i", { class: "no" }));
  meter.children[0].style.width = `${total ? (100 * ok) / total : 0}%`;
  meter.children[1].style.width = `${total ? (100 * (rows.length - ok)) / total : 0}%`;
  return h("header", {},
    h("h1", {}, `${ok.toLocaleString("en")} of ${count(rows.length, "program")} can be translated`),
    h("div", { class: "actions" }, running ? h("button", { onclick: () => cancel(job) }, "Stop") : [proveButton(record, ok), h("button", { onclick: () => csv(record) }, "Save as CSV")]),
    meter,
    h("p", { class: "hint" }, running ? `${count(total - rows.length, "program")} left to check.` : record.proofs ? proofLine(record) : "Translated does not mean proved: Lean can check each translation."));
}

function csv({ rows, proofs }) {
  const cell = (value) => `"${String(value).replaceAll('"', '""').replace(/^(?=[=+\-@])/, "'")}"`;
  const lines = rows.map((row) => [path(row), row.status, row.statements, titles(row).join("; "), row.causes?.[0]?.line || "", proved(proofs?.get(row.id))?.[2] ?? ""]);
  save("cobolean-survey.csv", [["program", "result", "statements", "causes", "first line", "proof"], ...lines].map((line) => line.map(cell).join(",")).join("\r\n"));
}

function causes(rows) {
  const list = ranking(rows);
  if (!list.length) return null;
  const most = list[0][1];
  return h("section", { class: "causes" }, h("h2", {}, "What blocks the others"), h("ul", {}, list.slice(0, TOP_CAUSES).map(([title, all, alone]) => {
    const bar = h("i", {});
    bar.style.width = `${(100 * all) / most}%`;
    return h("li", {}, h("button", { "aria-pressed": String(cause === title), onclick: () => { cause = cause === title ? "" : title; drawn = ""; drawSurvey(); } },
      h("span", {}, title), h("small", {}, `${count(all, "program")}${alone ? `, ${alone === all ? "" : `${alone} `}blocked only by this` : ""}`), bar));
  })));
}

function line(row, proofs) {
  const proof = proved(proofs?.get(row.id));
  const [kind, words] = RESULTS[row.status];
  const first = row.causes?.[0];
  const more = (row.causes?.length ?? 0) - 1;
  return h("tr", {},
    h("td", {}, h("button", { class: "link", onclick: () => attempt(() => open(row.id, first?.line)) }, path(row))),
    h("td", { class: kind }, h("span", { class: `mark ${kind}` }, icon(kind === "ok" ? "check" : "cross")), words),
    h("td", {}, first ? [first.title, first.line > 0 && `, line ${first.line}`, more > 0 && h("small", {}, ` and ${count(more, "other reason")}`)] : row.outside?.length ? `Experimental: needs ${row.outside.join(" and ")} to run` : ""),
    proofs && h("td", { class: proof?.[0] }, proof && [proof[1] && h("span", { class: `mark ${proof[0]}` }, icon(proof[1])), proof[2]]),
    h("td", { class: "right" }, row.statements ? row.statements.toLocaleString("en") : ""));
}

const ORDERS = {
  path: (a, b) => (path(a) < path(b) ? -1 : 1),
  status: (a, b) => (a.status === b.status ? ORDERS.path(a, b) : a.status < b.status ? 1 : -1),
  statements: (a, b) => b.statements - a.statements,
};

function table(record) {
  const { rows, proofs } = record;
  const shown = rows.filter((row) => !cause || families(row).includes(cause)).sort(ORDERS[order]);
  const head = (name, words, props = {}) => h("th", { ...props, "aria-sort": order === name ? "ascending" : undefined }, h("button", { onclick: () => { order = name; drawn = ""; drawSurvey(); } }, words));
  return h("div", { class: "table" }, h("table", {},
    h("thead", {}, h("tr", {}, head("path", "Program"), head("status", "Result"), h("th", {}, "Why"), proofs && h("th", {}, `Proof in ${label(record)}`), head("statements", "Statements", { class: "right" }))),
    h("tbody", {}, shown.slice(0, SHOWN).map((row) => line(row, proofs)))),
  shown.length > SHOWN && h("p", { class: "hint" }, `${shown.length - SHOWN} more programs. Save the list as CSV to see all of them.`));
}

let drawn = "";

export function drawSurvey() {
  const box = $("#survey");
  box.hidden = app.view !== "survey";
  if (box.hidden) return;
  const record = app.surveys.get(app.collection) ?? { rows: [] };
  const { rows, job, proofs, proving } = record;
  const running = !job || job.state === "running";
  const key = [app.collection, rows.length, running, cause, order, app.target, proving, [...(proofs?.values() ?? [])].map((p) => p.state + p.result?.status)].join();
  if (key === drawn) return;
  drawn = key;
  if (!rows.some((row) => families(row).includes(cause))) cause = "";
  const total = app.programs[app.collection]?.length ?? 0;
  const top = box.scrollTop;
  const focused = document.activeElement?.closest("#survey button")?.textContent;
  box.replaceChildren(...[summary(record, total, running), job?.error && h("p", { class: "ending warn" }, job.error), causes(rows), table(record)].filter(Boolean));
  if (focused) [...box.querySelectorAll("button")].find((b) => b.textContent === focused)?.focus({ preventScroll: true });
  box.scrollTop = top;
}
