// Tiny SVG plotting helpers. No dependencies.

const NS = "http://www.w3.org/2000/svg";

export function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null) continue;
    e.setAttribute(k, v);
  }
  if (parent) parent.appendChild(e);
  return e;
}

export function scale(d0, d1, r0, r1) {
  const f = (v) => r0 + ((v - d0) / (d1 - d0)) * (r1 - r0);
  f.invert = (p) => d0 + ((p - r0) / (r1 - r0)) * (d1 - d0);
  f.domain = [d0, d1];
  f.range = [r0, r1];
  return f;
}

export function ticks(d0, d1, count = 5) {
  const span = d1 - d0;
  const raw = span / count;
  const mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= count) ?? 10 * mag;
  const out = [];
  for (let v = Math.ceil(d0 / step) * step; v <= d1 + 1e-9; v += step) out.push(+v.toFixed(10));
  return out;
}

/**
 * Create a plot frame: returns { svg, g, sx, sy, layer(name) }.
 * opts: { width, height, margin, x:[d0,d1], y:[d0,d1], xLabel, yLabel, xTicks, yTicks }
 */
export function frame(svg, o) {
  const W = o.width ?? 560, H = o.height ?? 400;
  const m = { top: 16, right: 18, bottom: 46, left: 54, ...(o.margin || {}) };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.classList.add("plot");
  svg.innerHTML = "";
  const sx = scale(o.x[0], o.x[1], m.left, W - m.right);
  const sy = scale(o.y[0], o.y[1], H - m.bottom, m.top);

  const axes = el("g", {}, svg);
  for (const t of ticks(o.x[0], o.x[1], o.xTicks ?? 6)) {
    el("line", { x1: sx(t), x2: sx(t), y1: sy.range[0], y2: sy.range[1], class: "gridline" }, axes);
    el("text", { x: sx(t), y: H - m.bottom + 18, "text-anchor": "middle" }, axes).textContent = t;
  }
  for (const t of ticks(o.y[0], o.y[1], o.yTicks ?? 5)) {
    el("line", { x1: sx.range[0], x2: sx.range[1], y1: sy(t), y2: sy(t), class: "gridline" }, axes);
    el("text", { x: m.left - 8, y: sy(t) + 4, "text-anchor": "end" }, axes).textContent = t;
  }
  el("line", { x1: sx.range[0], x2: sx.range[1], y1: sy.range[0], y2: sy.range[0], class: "axis" }, axes);
  el("line", { x1: sx.range[0], x2: sx.range[0], y1: sy.range[0], y2: sy.range[1], class: "axis" }, axes);
  if (o.xLabel) el("text", { x: (sx.range[0] + sx.range[1]) / 2, y: H - 8, "text-anchor": "middle", class: "axis-label" }, axes).textContent = o.xLabel;
  if (o.yLabel) el("text", { x: 14, y: (sy.range[0] + sy.range[1]) / 2, "text-anchor": "middle", class: "axis-label", transform: `rotate(-90 14 ${(sy.range[0] + sy.range[1]) / 2})` }, axes).textContent = o.yLabel;

  // clip so lines don't escape the plot area
  const id = "clip" + Math.random().toString(36).slice(2, 8);
  const defs = el("defs", {}, svg);
  const cp = el("clipPath", { id }, defs);
  el("rect", { x: sx.range[0], y: sy.range[1], width: sx.range[1] - sx.range[0], height: sy.range[0] - sy.range[1] }, cp);
  const g = el("g", { "clip-path": `url(#${id})` }, svg);
  const top = el("g", {}, svg); // unclipped layer for handles

  // layer(name): a <g> that dims when another layer is highlighted.
  // { top: true } puts it outside the clip; { ghost: true } hides it until highlighted.
  const layers = {};
  const layer = (name, { top: onTop = false, ghost = false } = {}) => {
    if (!layers[name]) {
      layers[name] = el("g", { class: `${ghost ? "ghost" : "layer"} layer-${name}` }, onTop ? top : g);
    }
    return layers[name];
  };
  return { svg, g, top, sx, sy, layer, W, H, m };
}

/** An arrow you can move: const a = arrow(parent, { color, width }); a.set(x1, y1, x2, y2); a.color("red"). */
export function arrow(parent, { color = "var(--ink)", width = 3 } = {}) {
  const g = el("g", {}, parent);
  const line = el("line", { "stroke-linecap": "round", "stroke-width": width }, g);
  const head = el("polygon", {}, g);
  const paint = (c) => { line.style.stroke = c; head.style.fill = c; };
  paint(color);
  return {
    g,
    color: paint,
    set(x1, y1, x2, y2) {
      const L = Math.hypot(x2 - x1, y2 - y1);
      g.style.display = L < 1 ? "none" : "";
      if (L < 1) return;
      const h = Math.min(6 + width * 2.4, L * 0.6), ux = (x2 - x1) / L, uy = (y2 - y1) / L, bx = x2 - ux * h, by = y2 - uy * h, s = h * 0.45;
      line.setAttribute("x1", x1); line.setAttribute("y1", y1); line.setAttribute("x2", bx); line.setAttribute("y2", by);
      head.setAttribute("points", `${x2},${y2} ${bx - uy * s},${by + ux * s} ${bx + uy * s},${by - ux * s}`);
    },
  };
}

/** Highlight layer `name` (null = none) and dim the rest. Layers in `keep` stay visible. Works for any layer name. */
export function highlight(svg, name, keep = []) {
  if (name) svg.dataset.hl = name; else delete svg.dataset.hl;
  svg.querySelectorAll(".layer, .ghost").forEach((g) => g.classList.toggle("lit", !!name && [name, ...keep].some((n) => g.classList.contains("layer-" + n))));
}

/** Convert a pointer event to SVG user coordinates. */
export function svgPoint(svg, evt) {
  const pt = svg.createSVGPoint();
  pt.x = evt.clientX; pt.y = evt.clientY;
  return pt.matrixTransform(svg.getScreenCTM().inverse());
}

/** Make an element draggable; onMove gets {x, y} in SVG coordinates. */
export function drag(svg, target, onMove, onEnd) {
  target.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    target.setPointerCapture(e.pointerId);
    const move = (ev) => onMove(svgPoint(svg, ev), ev);
    const up = () => {
      target.removeEventListener("pointermove", move);
      target.removeEventListener("pointerup", up);
      target.removeEventListener("pointercancel", up);
      onEnd && onEnd();
    };
    target.addEventListener("pointermove", move);
    target.addEventListener("pointerup", up);
    target.addEventListener("pointercancel", up);
  });
}

/** Read a CSS variable (for canvas drawing, which can't use var()). */
export function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/** Viridis-like colormap, t in [0,1] → [r,g,b]. */
const VIRIDIS = [
  [68, 1, 84], [72, 40, 120], [62, 74, 137], [49, 104, 142], [38, 130, 142],
  [31, 158, 137], [53, 183, 121], [109, 205, 89], [180, 222, 44], [253, 231, 37],
];
export function viridis(t) {
  t = Math.min(1, Math.max(0, t)) * (VIRIDIS.length - 1);
  const i = Math.min(VIRIDIS.length - 2, Math.floor(t));
  const f = t - i;
  const a = VIRIDIS[i], b = VIRIDIS[i + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
}
