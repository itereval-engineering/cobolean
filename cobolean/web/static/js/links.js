// Which COBOL lines and translated lines go together, and the ribbons that show it.

import { LINE } from "./view.js";

const FILE_STEP = 10_000_000;
const ends = (line) => /\.\s*$/.test(line.slice(0, 72)) || !line.trim() || /^.{6}[*/]/.test(line);

/** Longest list of pairs that only goes down on both sides: the panes scroll along it. */
function anchors(pairs) {
  const tails = [];
  const before = new Array(pairs.length).fill(-1);
  pairs.forEach(([, target], i) => {
    let low = 0;
    let high = tails.length;
    while (low < high) {
      const middle = (low + high) >> 1;
      if (pairs[tails[middle]][1] < target) low = middle + 1;
      else high = middle;
    }
    if (low) before[i] = tails[low - 1];
    tails[low] = i;
  });
  const kept = [];
  for (let i = tails.at(-1) ?? -1; i >= 0; i = before[i]) kept.push(pairs[i]);
  return kept.reverse();
}

export class Links {
  /** `map`: for each translated line, its COBOL line, or 0. */
  constructor(map, source, targetLength) {
    this.map = map.map((line) => (line < FILE_STEP ? line : 0));
    this.source = source;
    this.targets = new Map();
    this.blocks = [];
    this.map.forEach((line, i) => {
      if (!line) return;
      if (!this.targets.has(line)) this.targets.set(line, []);
      this.targets.get(line).push(i + 1);
      const last = this.blocks.at(-1);
      if (last && last.line === line && last.to === i) last.to = i + 1;
      else this.blocks.push({ line, from: i + 1, to: i + 1 });
    });
    const pairs = [...this.targets].map(([line, targets]) => [line, targets[0]]).sort((a, b) => a[0] - b[0]);
    this.anchors = [[1, 1], ...anchors(pairs).filter(([s, t]) => s > 1 && t > 1), [source.length + 1, targetLength + 1]];
  }

  /** The mapped COBOL line that a line belongs to: a statement can take several lines. */
  statement(line) {
    for (let i = line; i > 0; i -= 1) {
      if (this.targets.has(i)) return i;
      if (i < line ? ends(this.source[i - 1]) : !this.source[i - 1]?.trim()) return 0;
      if (i > 1 && ends(this.source[i - 2]) && !this.targets.has(i)) return 0;
    }
    return 0;
  }

  /** The last COBOL line of the statement that starts at `line`. */
  end(line) {
    let i = line;
    while (i < this.source.length && !ends(this.source[i - 1]) && !this.targets.has(i + 1) && this.source[i].trim()) i += 1;
    return i;
  }

  /** Position in one pane -> position in the other, in lines. `from`: 0 for COBOL, 1 for the translation. */
  across(position, from) {
    const list = this.anchors;
    let low = 0;
    let high = list.length - 1;
    while (high - low > 1) {
      const middle = (low + high) >> 1;
      if (list[middle][from] <= position) low = middle;
      else high = middle;
    }
    const [a, b] = [list[low], list[high]];
    const part = b[from] === a[from] ? 0 : (position - a[from]) / (b[from] - a[from]);
    return a[1 - from] + part * (b[1 - from] - a[1 - from]);
  }
}

/** Draw the ribbons between the panes. */
export function drawRibbons(canvas, links, left, right, active, offsets) {
  const { clientWidth: width, clientHeight: height } = canvas;
  const scale = window.devicePixelRatio || 1;
  canvas.width = width * scale;
  canvas.height = height * scale;
  if (!links || !width) return;
  const style = getComputedStyle(canvas);
  const pen = canvas.getContext("2d");
  pen.scale(scale, scale);
  pen.rect(0, Math.min(...offsets), width, height);
  pen.clip();
  const strong = [];
  for (const block of links.blocks) {
    const a = [left.y(block.line) + offsets[0], left.y(links.end(block.line) + 1) + offsets[0]];
    const b = [right.y(block.from) + offsets[1], right.y(block.to + 1) + offsets[1]];
    const seen = ([from, to]) => to > 0 && from < height;
    if (block.line === active) strong.push([a, b]);
    else if (seen(a) && seen(b)) ribbon(pen, a, b, width, style.getPropertyValue("--ribbon"));
  }
  for (const [a, b] of strong) ribbon(pen, a, b, width, style.getPropertyValue("--ribbon-active"));
}

function ribbon(pen, [a0, a1], [b0, b1], width, colour) {
  const half = width / 2;
  const inset = LINE / 10;
  pen.fillStyle = colour;
  pen.beginPath();
  pen.moveTo(0, a0 + inset);
  pen.bezierCurveTo(half, a0 + inset, half, b0 + inset, width, b0 + inset);
  pen.lineTo(width, b1 - inset);
  pen.bezierCurveTo(half, b1 - inset, half, a1 - inset, 0, a1 - inset);
  pen.fill();
}
