// A pane of code: a real text area for typing, selecting and searching, over coloured lines.
// Only the visible lines exist in the page, so that very long programs stay fast.

import { h } from "./dom.js";
import { pieces } from "./highlight.js";

export const LINE = 20;
export const TOP = 8;

export class View {
  constructor(host, { language, label, readOnly = false }) {
    this.language = language;
    this.fixed = false;
    this.lines = [""];
    this.marks = new Map(); // line -> { class, note }
    this.numbers = h("div", { class: "numbers", "aria-hidden": "true" });
    this.bands = h("div", { class: "bands" });
    this.layer = h("div", { class: "layer" });
    this.area = h("textarea", { "aria-label": label, wrap: "off", spellcheck: "false", autocomplete: "off", autocapitalize: "off", readOnly });
    this.paper = h("div", { class: "paper" }, this.bands, this.layer, this.area);
    host.append(h("div", { class: "gutter" }, this.numbers), this.paper);
    this.area.addEventListener("scroll", () => this.scrolled());
    this.area.addEventListener("input", () => { this.lines = this.area.value.split("\n"); this.draw(); this.oninput?.(); });
    for (const event of ["click", "keyup", "focus"]) this.area.addEventListener(event, () => this.oncursor?.(this.cursor()));
    this.area.addEventListener("mousemove", (event) => this.pointed(event));
    this.area.addEventListener("mouseleave", () => { this.over = 0; this.onhover?.(0); });
    new ResizeObserver(() => { this.draw(); this.onscroll?.(); }).observe(this.paper);
  }

  set(text, language = this.language) {
    this.language = language;
    this.lines = text.split("\n");
    if (this.area.value !== text) this.area.value = text;
    this.draw();
  }

  get top() { return this.area.scrollTop; }

  get height() { return this.area.clientHeight; }

  /** 0 at the start of the text, 1 at its end. */
  get progress() { return this.top / Math.max(1, this.area.scrollHeight - this.height); }

  /** Top of a line (counted from 1), from the top of the pane. */
  y(line) { return TOP + (line - 1) * LINE - this.top; }

  cursor() {
    const before = this.area.value.slice(0, this.area.selectionStart);
    let line = 1;
    for (let at = before.indexOf("\n"); at >= 0; at = before.indexOf("\n", at + 1)) line += 1;
    return line;
  }

  pointed(event) {
    const line = Math.floor((event.offsetY + (event.target === this.area ? this.top : 0) - TOP) / LINE) + 1;
    if (line === this.over) return;
    this.over = line;
    this.onhover?.(line >= 1 && line <= this.lines.length ? line : 0);
  }

  /** Scroll without telling the other pane, which asked for it. */
  follow(top) {
    const wanted = Math.round(Math.max(0, Math.min(top, this.area.scrollHeight - this.height)));
    if (Math.abs(wanted - this.top) < 1) return;
    this.expected = wanted;
    this.area.scrollTop = wanted;
  }

  /** Scroll only if the line is out of sight. */
  show(line) {
    if (this.y(line) < 0 || this.y(line) > this.height - 2 * LINE) this.follow((line - 1) * LINE - this.height / 3);
  }

  scrolled() {
    this.draw();
    const asked = this.expected !== undefined && Math.abs(this.expected - this.top) < 2;
    this.expected = undefined;
    this.onscroll?.(!asked);
  }

  /** Show a line, and put the cursor on it. */
  reveal(line, focus = true) {
    const start = this.lines.slice(0, line - 1).reduce((sum, text) => sum + text.length + 1, 0);
    this.area.setSelectionRange(start, start);
    if (focus) this.area.focus({ preventScroll: true });
    this.area.scrollTop = (line - 1) * LINE - this.height / 3;
    this.area.scrollLeft = 0;
    this.oncursor?.(line);
  }

  mark(marks) {
    this.marks = marks;
    this.draw();
  }

  draw() {
    const first = Math.max(0, Math.floor((this.top - TOP) / LINE) - 4);
    const last = Math.min(this.lines.length, first + Math.ceil(this.height / LINE) + 9);
    const [numbers, bands, lines] = [[], [], []];
    for (let i = first; i < last; i += 1) {
      const mark = this.marks.get(i + 1);
      const extra = mark ? ` ${mark.class}` : "";
      numbers.push(h("div", { class: `number${extra}` }, String(i + 1)));
      bands.push(h("div", { class: `band${Math.floor(i / 3) % 2 ? " shaded" : ""}${extra}` }));
      const parts = pieces(this.lines[i], this.language, this.fixed).map(([kind, text]) => (kind ? h("span", { class: `c-${kind}` }, text) : text));
      lines.push(h("div", { class: "line" }, parts, mark?.note && h("span", { class: "inline-note" }, mark.note)));
    }
    const shift = first * LINE + TOP - this.top;
    this.numbers.replaceChildren(...numbers);
    this.bands.replaceChildren(...bands);
    this.layer.replaceChildren(...lines);
    this.numbers.style.transform = this.bands.style.transform = `translateY(${shift}px)`;
    this.layer.style.transform = `translate(${-this.area.scrollLeft}px, ${shift}px)`;
    this.onshift?.(this.area.scrollLeft);
  }
}
