import { frame, el, drag, svgPoint, viridis } from "../../src/lib/plot.js";
import { renderAll, linkHover } from "../../src/lib/katex.js";
import { stepProgress, predict, quiz, teachBack, wireCopyButtons, lessonVideo } from "../../src/lib/widgets.js";

const ID = "01-what-is-learning";
const $ = (id) => document.getElementById(id);
const progress = stepProgress(ID, $("stepnav"));
const S = progress.store;

renderAll();
wireCopyButtons();

/* ------------------------------------------------------------------ maths */

const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
const predictY = (x, w, b) => w * x + b;
function mse(xs, ys, w, b) {
  let s = 0;
  for (let i = 0; i < xs.length; i++) s += (ys[i] - predictY(xs[i], w, b)) ** 2;
  return s / xs.length;
}
/** Least squares: the line with the lowest MSE (closed form, derived in Module 06). */
function ols(xs, ys, wts) {
  wts = wts || xs.map(() => 1);
  const W = wts.reduce((s, v) => s + v, 0);
  const mx = xs.reduce((s, x, i) => s + wts[i] * x, 0) / W;
  const my = ys.reduce((s, y, i) => s + wts[i] * y, 0) / W;
  let sxy = 0, sxx = 0;
  for (let i = 0; i < xs.length; i++) {
    sxy += wts[i] * (xs[i] - mx) * (ys[i] - my);
    sxx += wts[i] * (xs[i] - mx) ** 2;
  }
  const w = sxx > 1e-12 ? sxy / sxx : 0;
  return { w, b: my - w * mx };
}
/** Least absolute deviations via iteratively reweighted least squares. */
function l1fit(xs, ys) {
  let { w, b } = ols(xs, ys);
  for (let k = 0; k < 200; k++) {
    const wts = xs.map((x, i) => 1 / Math.max(Math.abs(ys[i] - predictY(x, w, b)), 1e-4));
    ({ w, b } = ols(xs, ys, wts));
  }
  return { w, b };
}
const fmt = (v, d = 1) => (Math.abs(v) >= 1000 ? Math.round(v).toLocaleString() : v.toFixed(d));

/* ------------------------------------------------------------------ data */

// Hours studied vs exam score: score ≈ 30 + 6.5·hours + noise
const XS = [1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9];
const NOISE = [-4, 6, -2, 5, -7, 3, -3, 8, -5, 2, -6, 4];
const YS = XS.map((x, i) => +(30 + 6.5 * x + NOISE[i]).toFixed(1));
const BEST = ols(XS, YS);
const BEST_MSE = mse(XS, YS, BEST.w, BEST.b);

const W_RANGE = [-2, 14];
const B_RANGE = [-10, 70];
const clamp = (v, [lo, hi]) => Math.min(hi, Math.max(lo, v));

/* ------------------------------------------------------------------ scatter view */

const AXES = { x: [0, 10], y: [0, 100], xLabel: "hours studied", yLabel: "exam score" };
/** Draw a square to the right of its point, or to the left if it would run off the plot. */
const sqX = (px, s, sx) => (px + s > sx.range[1] ? px - s : px);

function makeScatter(svg, { handles = false, onHandles, width = 560, height = 400 } = {}) {
  const f = frame(svg, { width, height, ...AXES });
  const { sx, sy } = f;
  // layer order = drawing order
  const L = {
    sq: f.layer("sq"), res: f.layer("res"), best: f.layer("best", { ghost: true }),
    model: f.layer("model"), yhat: f.layer("yhat"), data: f.layer("data"),
    x: f.layer("x", { ghost: true }), y: f.layer("y", { ghost: true }),
    w: f.layer("w", { ghost: true }), b: f.layer("b", { ghost: true }),
  };
  // best line never changes
  el("line", { x1: sx(0), y1: sy(BEST.b), x2: sx(10), y2: sy(predictY(10, BEST.w, BEST.b)), style: "stroke:var(--best);stroke-width:3;stroke-dasharray:7 5" }, L.best);
  el("text", { x: sx(9.6), y: sy(predictY(9.6, BEST.w, BEST.b)) - 10, "text-anchor": "end", style: "fill:var(--best);font-weight:600" }, L.best).textContent = "best line";
  // data never changes
  XS.forEach((x, i) => {
    el("circle", { cx: sx(x), cy: sy(YS[i]), r: 5.5, style: "fill:var(--data)" }, L.data);
    el("line", { x1: sx(x), y1: sy(YS[i]), x2: sx(x), y2: sy(0), style: "stroke:var(--param);stroke-dasharray:3 3;stroke-width:1.5" }, L.x);
    el("circle", { cx: sx(x), cy: sy(0), r: 4, style: "fill:var(--param)" }, L.x);
    el("line", { x1: sx(0), y1: sy(YS[i]), x2: sx(x), y2: sy(YS[i]), style: "stroke:var(--param);stroke-dasharray:3 3;stroke-width:1.5" }, L.y);
    el("circle", { cx: sx(0), cy: sy(YS[i]), r: 4, style: "fill:var(--param)" }, L.y);
  });

  let hs = [];
  if (handles) {
    hs = [1, 9].map((hx, k) => {
      const c = el("circle", { r: 10, class: "handle", style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, f.layer("handles", { top: true }));
      drag(svg, c, (pt) => {
        const yNew = Math.min(110, Math.max(-10, sy.invert(pt.y)));
        onHandles(k, yNew);
      }, () => onHandles(-1));
      return { hx, c };
    });
  }

  function update(w, b, { showSq = true, showRes = true } = {}) {
    L.sq.innerHTML = ""; L.res.innerHTML = ""; L.model.innerHTML = ""; L.yhat.innerHTML = "";
    L.w.innerHTML = ""; L.b.innerHTML = "";
    XS.forEach((x, i) => {
      const yh = predictY(x, w, b);
      const px = sx(x), py = sy(YS[i]), ph = sy(yh);
      const s = Math.abs(py - ph);
      if (showSq) el("rect", { x: sqX(px, s, sx), y: Math.min(py, ph), width: s, height: s, style: "fill:var(--error);fill-opacity:.15;stroke:var(--error);stroke-opacity:.55" }, L.sq);
      if (showRes) el("line", { x1: px, y1: py, x2: px, y2: ph, style: "stroke:var(--error);stroke-width:2.2" }, L.res);
      el("circle", { cx: px, cy: ph, r: 3.5, style: "fill:var(--panel);stroke:var(--model);stroke-width:2" }, L.yhat);
    });
    el("line", { x1: sx(-1), y1: sy(predictY(-1, w, b)), x2: sx(11), y2: sy(predictY(11, w, b)), style: "stroke:var(--model);stroke-width:3" }, L.model);
    // slope triangle: 1 hour across, w points up
    const x0 = 2, y0 = predictY(x0, w, b), y1 = predictY(x0 + 1, w, b);
    const tri = `stroke:var(--param);stroke-width:2.5;fill:none`;
    el("path", { d: `M${sx(x0)},${sy(y0)} H${sx(x0 + 1)} V${sy(y1)}`, style: tri }, L.w);
    el("text", { x: sx(x0 + 0.5), y: sy(y0) + (w >= 0 ? 16 : -8), "text-anchor": "middle", style: "fill:var(--param);font-weight:600" }, L.w).textContent = "1 hour";
    el("text", { x: sx(x0 + 1) + 6, y: (sy(y0) + sy(y1)) / 2 + 4, style: "fill:var(--param);font-weight:600" }, L.w).textContent = `w = ${w.toFixed(1)}`;
    el("circle", { cx: sx(0), cy: sy(b), r: 6, style: "fill:var(--param)" }, L.b);
    el("text", { x: sx(0) + 10, y: sy(b) - 8, style: "fill:var(--param);font-weight:600" }, L.b).textContent = `b = ${b.toFixed(1)}`;
    hs.forEach(({ hx, c }) => { c.setAttribute("cx", sx(hx)); c.setAttribute("cy", sy(predictY(hx, w, b))); });
  }
  const setHL = (name) => (name ? (svg.dataset.hl = name) : delete svg.dataset.hl);
  return { f, update, setHL };
}

/* ------------------------------------------------------------------ 1 PREDICT */

const PX = [1, 2, 2.5, 3.5, 4, 5, 6, 6.5, 7.5, 8, 8.5, 9.5];
const PN = [1, -1.5, 2, -1, 0.5, 1.5, -2, 1, -0.5, 1.2];
const PY = PX.map((x, i) => (i < 10 ? +(25 + 7 * x + PN[i]).toFixed(1) : [30, 38][i - 10]));
const lineA = ols(PX.slice(0, 10), PY.slice(0, 10));     // nails the 10 healthy students
const lineB = ols(PX, PY);                                // the true least-squares line
const lineC = { w: 0, b: mean(PY) };                      // always predict the class average
const LINES = [["A", lineA], ["B", lineB], ["C", lineC]];
const pMSE = LINES.map(([, l]) => mse(PX, PY, l.w, l.b));

{
  const svg = $("predict-plot");
  const f = frame(svg, { width: 560, height: 380, ...AXES });
  const { sx, sy } = f;
  const sqL = f.layer("sq"), linesL = f.layer("lines"), dataL = f.layer("data");
  const dashes = ["", "8 5", "2 5"];
  LINES.forEach(([name, l], k) => {
    el("line", { x1: sx(0), y1: sy(l.b), x2: sx(10), y2: sy(predictY(10, l.w, l.b)), style: `stroke:var(--ink-2);stroke-width:2.5;stroke-dasharray:${dashes[k]}` }, linesL);
    const lx = 9.85, ly = predictY(lx, l.w, l.b);
    el("rect", { x: sx(lx) - 11, y: sy(ly) - 11, width: 22, height: 22, rx: 11, style: "fill:var(--panel);stroke:var(--ink-2)" }, linesL);
    el("text", { x: sx(lx), y: sy(ly) + 4.5, "text-anchor": "middle", style: "fill:var(--ink);font-weight:700;font-size:13px" }, linesL).textContent = name;
  });
  PX.forEach((x, i) => {
    const ill = i >= 10;
    el("circle", { cx: sx(x), cy: sy(PY[i]), r: 5.5, style: ill ? "fill:var(--panel);stroke:var(--data);stroke-width:2" : "fill:var(--data)" }, dataL);
    if (ill) el("text", { x: sx(x), y: sy(PY[i]) + 20, "text-anchor": "middle", style: "font-size:11px" }, dataL).textContent = "ill";
  });

  const showSquares = (k) => {
    sqL.innerHTML = "";
    if (k === null) return;
    const l = LINES[k][1];
    PX.forEach((x, i) => {
      const py = sy(PY[i]), ph = sy(predictY(x, l.w, l.b)), s = Math.abs(py - ph);
      el("rect", { x: sqX(sx(x), s, sx), y: Math.min(py, ph), width: s, height: s, style: "fill:var(--error);fill-opacity:.15;stroke:var(--error);stroke-opacity:.6" }, sqL);
    });
  };

  predict($("predict-box"), {
    key: "lines",
    question: "Which line has the smallest mean squared error?",
    options: [
      "<b>A</b>: almost perfect for 10 of the 12 students",
      "<b>B</b>: a compromise that's a bit off for everyone",
      "<b>C</b>: flat, always predicts the class average",
    ],
    correct: 1,
    explain: () => `
      <div class="mono small" style="margin:8px 0">MSE &nbsp; A: ${fmt(pMSE[0])} &nbsp;·&nbsp; B: ${fmt(pMSE[1])} &nbsp;·&nbsp; C: ${fmt(pMSE[2])}</div>
      Line A misses the two ill students by more than 50 points each. <em>Squared</em>, that's about 2,900 each, far more than all of B's
      medium misses put together. Even lazy line C beats A. Squaring makes the loss hate big misses. See it as areas:
      <div class="row" style="margin-top:8px">${LINES.map(([n], k) => `<button data-sq="${k}">squares for ${n}</button>`).join("")}<button data-sq="">hide</button></div>`,
    onAnswer: (i, ok, silent) => {
      progress.done("predict");
      $("predict-box").querySelectorAll("[data-sq]").forEach((b) =>
        b.addEventListener("click", () => showSquares(b.dataset.sq === "" ? null : +b.dataset.sq)));
      if (!silent) showSquares(0);
    },
  }, S);
}

/* ------------------------------------------------------------------ 2 WATCH */

lessonVideo($("watch"), ID, { onWatched: () => progress.done("watch") });

/* ------------------------------------------------------------------ 3 SEE: shared state */

const state = { w: S.get("w", 2.5), b: S.get("b", 15) };
const views = [];
const history = [];
let bestSeen = Infinity;

function setState(w, b, { record = true } = {}) {
  state.w = clamp(w, W_RANGE);
  state.b = clamp(b, B_RANGE);
  S.set("w", state.w); S.set("b", state.b);
  render(record);
}

const opts = () => ({ showSq: $("tog-sq").checked, showRes: $("tog-res").checked });

// main plot with handles
let handleYs = null;
const seeView = makeScatter($("see-plot"), {
  handles: true,
  onHandles: (k, yNew) => {
    if (k === -1) { handleYs = null; return; }
    if (!handleYs) handleYs = [predictY(1, state.w, state.b), predictY(9, state.w, state.b)];
    handleYs[k] = yNew;
    const w = (handleYs[1] - handleYs[0]) / 8;
    setState(w, handleYs[0] - w);
  },
});
views.push(() => seeView.update(state.w, state.b, opts()));
$("tog-sq").addEventListener("change", () => render(false));
$("tog-res").addEventListener("change", () => render(false));

// sliders
const wIn = $("w"), bIn = $("b");
wIn.addEventListener("input", () => setState(+wIn.value, state.b));
bIn.addEventListener("input", () => setState(state.w, +bIn.value));

// loss history sparkline
const hist = $("history");
hist.setAttribute("viewBox", "0 0 320 80");
let lastPush = 0;
function drawHistory() {
  hist.innerHTML = "";
  if (history.length < 2) {
    el("text", { x: 160, y: 44, "text-anchor": "middle" }, hist).textContent = "move the line to start your curve";
    return;
  }
  const max = Math.max(...history, BEST_MSE * 2);
  const lo = Math.log(BEST_MSE * 0.8), hi = Math.log(max);
  const yv = (v) => 72 - ((Math.log(v) - lo) / (hi - lo)) * 64;
  const xv = (i) => 4 + (i / (history.length - 1)) * 312;
  el("line", { x1: 4, x2: 316, y1: yv(BEST_MSE), y2: yv(BEST_MSE), style: "stroke:var(--best);stroke-dasharray:4 4" }, hist);
  el("text", { x: 316, y: yv(BEST_MSE) - 4, "text-anchor": "end", style: "fill:var(--best);font-size:10px" }, hist).textContent = "best possible";
  el("polyline", { points: history.map((v, i) => `${xv(i)},${yv(v)}`).join(" "), style: "fill:none;stroke:var(--error);stroke-width:2;stroke-linejoin:round" }, hist);
}

const TARGET = BEST_MSE * 1.1;
$("target-text").innerHTML = `Bar = how far you are from the best possible line. Goal: get your loss under <b>${fmt(TARGET)}</b>.`;

function renderReadouts(record) {
  const m = mse(XS, YS, state.w, state.b);
  $("mse-val").textContent = fmt(m);
  $("derive-loss-val").textContent = fmt(m);
  wIn.value = state.w; bIn.value = state.b;
  $("w-out").textContent = state.w.toFixed(1);
  $("b-out").textContent = state.b.toFixed(1);
  const excess = Math.log(m / BEST_MSE) / Math.log(3000 / BEST_MSE);
  $("mse-meter").style.width = `${Math.max(1.5, Math.min(1, excess) * 100)}%`;
  if (record) {
    bestSeen = Math.min(bestSeen, m);
    const now = performance.now();
    if (now - lastPush > 60) { history.push(m); lastPush = now; if (history.length > 300) history.shift(); }
  }
  $("mse-best").textContent = isFinite(bestSeen) ? fmt(bestSeen) : "–";
  drawHistory();
  if (m <= TARGET && !$("see-win").innerHTML) {
    $("see-win").innerHTML = `<div class="callout good reveal"><strong>Nailed it.</strong> You're within 10% of the best possible line
      (MSE ${fmt(BEST_MSE)}, at w = ${BEST.w.toFixed(2)}, b = ${BEST.b.toFixed(2)}). You just trained a model by hand:
      <em>you</em> were the optimizer. Your learning curve above is what a training log looks like.</div>`;
    progress.done("see");
  }
}

/* ------------------------------------------------------------------ 2 SEE: loss landscape */

const land = (() => {
  const svg = $("landscape");
  const f = frame(svg, { width: 480, height: 400, x: W_RANGE, y: B_RANGE, xLabel: "w (slope)", yLabel: "b (intercept)", xTicks: 8, yTicks: 8 });
  const { sx, sy } = f;
  // heatmap image of log(MSE)
  const cw = 200, ch = 170;
  const cv = document.createElement("canvas");
  cv.width = cw; cv.height = ch;
  const ctx = cv.getContext("2d");
  const img = ctx.createImageData(cw, ch);
  const vals = new Float32Array(cw * ch);
  let vmax = 0;
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) {
    const w = W_RANGE[0] + ((i + 0.5) / cw) * (W_RANGE[1] - W_RANGE[0]);
    const b = B_RANGE[1] - ((j + 0.5) / ch) * (B_RANGE[1] - B_RANGE[0]);
    const v = Math.log(mse(XS, YS, w, b));
    vals[j * cw + i] = v; vmax = Math.max(vmax, v);
  }
  const vmin = Math.log(BEST_MSE);
  for (let k = 0; k < vals.length; k++) {
    const t = (vals[k] - vmin) / (vmax - vmin);
    const [r, g, b] = viridis(Math.pow(t, 0.8));
    const band = (t * 16) % 1 < 0.07 ? 0.78 : 1; // contour lines
    img.data[k * 4] = r * band; img.data[k * 4 + 1] = g * band; img.data[k * 4 + 2] = b * band; img.data[k * 4 + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const x0 = sx(W_RANGE[0]), y0 = sy(B_RANGE[1]);
  el("image", { href: cv.toDataURL(), x: x0, y: y0, width: sx(W_RANGE[1]) - x0, height: sy(B_RANGE[0]) - y0, preserveAspectRatio: "none" }, f.g);

  const tested = f.layer("tested");
  const bestL = f.layer("bestpt");
  const cur = el("circle", { r: 8, style: "fill:var(--param);stroke:#fff;stroke-width:3" }, f.layer("cur"));
  // capture surface
  const surf = el("rect", { x: x0, y: y0, width: sx(W_RANGE[1]) - x0, height: sy(B_RANGE[0]) - y0, style: "fill:transparent;cursor:crosshair" }, f.layer("surf", { top: true }));
  const setFrom = (pt) => setState(sx.invert(pt.x), sy.invert(pt.y));
  surf.addEventListener("pointerdown", (e) => setFrom(svgPoint(svg, e)));
  drag(svg, surf, setFrom);

  return {
    sx, sy, tested, bestL,
    update() { cur.setAttribute("cx", sx(state.w)); cur.setAttribute("cy", sy(state.b)); },
  };
})();
views.push(() => land.update());

const miniView = makeScatter($("mini-plot"), { width: 480, height: 400 });
views.push(() => miniView.update(state.w, state.b, { showSq: true, showRes: true }));

// grid search animation
let searching = false;
$("search-btn").addEventListener("click", () => {
  if (searching) return;
  searching = true;
  $("search-btn").disabled = true;
  land.tested.innerHTML = ""; land.bestL.innerHTML = "";
  const N = 25, cands = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    cands.push([W_RANGE[0] + (i / (N - 1)) * (W_RANGE[1] - W_RANGE[0]), B_RANGE[1] - (j / (N - 1)) * (B_RANGE[1] - B_RANGE[0])]);
  }
  let k = 0, best = null;
  const ring = el("circle", { r: 9, style: "fill:none;stroke:var(--best);stroke-width:3" }, land.bestL);
  const DURATION = 3500; // ms, independent of frame rate
  let t0 = null;
  const step = (now) => {
    t0 ??= now;
    const target = Math.min(cands.length, Math.max(k + 1, Math.ceil(((now - t0) / DURATION) * cands.length)));
    for (; k < target; k++) {
      const [w, b] = cands[k];
      const m = mse(XS, YS, w, b);
      el("circle", { cx: land.sx(w), cy: land.sy(b), r: 2.2, style: "fill:#fff;fill-opacity:.8" }, land.tested);
      if (!best || m < best.m) best = { w, b, m };
      miniView.update(w, b, { showSq: true, showRes: true });
    }
    ring.setAttribute("cx", land.sx(best.w)); ring.setAttribute("cy", land.sy(best.b));
    $("search-out").textContent = `tested ${k} / ${cands.length} lines · best loss so far ${fmt(best.m)}`;
    if (k < cands.length) requestAnimationFrame(step);
    else {
      searching = false;
      $("search-btn").disabled = false;
      $("search-btn").textContent = "Search again";
      setState(best.w, best.b, { record: false });
      $("search-out").innerHTML = `Tested all ${cands.length} lines. Best found: loss <b>${fmt(best.m)}</b>
        (true best ${fmt(BEST_MSE)}: the grid is too coarse to land on it exactly).`;
    }
  };
  requestAnimationFrame(step);
});

// knobs explosion
function sci(v) {
  if (v < 1e7) return Math.round(v).toLocaleString();
  const e = Math.floor(Math.log10(v));
  return `${(v / 10 ** e).toFixed(1)} × 10<sup>${e}</sup>`;
}
function human(sec) {
  const AGE = 13.8e9 * 3.156e7;
  if (sec < 1e-3) return "instant";
  if (sec < 60) return `${sec.toFixed(sec < 10 ? 2 : 0)} s`;
  if (sec < 3600) return `${(sec / 60).toFixed(0)} min`;
  if (sec < 86400) return `${(sec / 3600).toFixed(1)} h`;
  if (sec < 3.156e7) return `${(sec / 86400).toFixed(sec < 864000 ? 1 : 0)} days`;
  if (sec < AGE) return `${sci(sec / 3.156e7)} years`;
  return `${sci(sec / AGE)} × age of universe`;
}
function knobs() {
  const k = +$("knobs").value;
  const lines = 25 ** k;
  $("knobs-out").textContent = `${k} knob${k > 1 ? "s" : ""}`;
  $("knobs-lines").innerHTML = sci(lines);
  $("knobs-time").innerHTML = human(lines / 1e9);
}
$("knobs").addEventListener("input", knobs);
knobs();

/* ------------------------------------------------------------------ 3 DERIVE */

const deriveView = makeScatter($("derive-plot"), { width: 420, height: 360 });
views.push(() => deriveView.update(state.w, state.b, { showSq: true, showRes: true }));
const hovered = new Set();
linkHover($("math"), (name) => {
  deriveView.setHL(name === "loss" ? "sq" : name);
  $("derive-loss").classList.toggle("hl", name === "loss" || name === "sum");
  if (name) {
    hovered.add(name);
    if (hovered.size >= 4) progress.done("derive");
  }
});

/* ------------------------------------------------------------------ render all views */

function render(record = true) {
  views.forEach((v) => v());
  renderReadouts(record);
}
render(false);

/* ------------------------------------------------------------------ 4 BUILD */

const buildBtn = $("build-done");
const markBuild = () => { buildBtn.textContent = "Notebook done ✓"; buildBtn.disabled = true; };
if (progress.isDone("build")) markBuild();
buildBtn.addEventListener("click", () => { progress.done("build"); markBuild(); });

/* ------------------------------------------------------------------ 5 BREAK */

predict($("break-predict"), {
  key: "outlier",
  question: "One student studied 9 hours but slept through the exam and scored 10. Out of 12 students, how much will that one point move the best (MSE) line?",
  options: ["Barely: it's just one of 12 points", "Noticeably: the whole line tilts toward it", "The line will pass right through it"],
  correct: 1,
  explain: "A miss of ~80 points squares to ~6,400, more than every other student's squared miss combined. The line tilts to shrink that one huge square, even if it gets worse for everyone else. Drag the dots below to feel it.",
}, S);

{
  const svg = $("break-plot");
  const f = frame(svg, { width: 560, height: 400, ...AXES });
  const { sx, sy } = f;
  const maeL = f.layer("mae"), mseL = f.layer("mse"), ptsL = f.layer("pts", { top: true });
  let base, extras;
  const reset = () => { base = XS.map((x, i) => ({ x, y: YS[i] })); extras = []; };
  reset();

  const visible = () => {
    const n = +$("n-points").value;
    const idx = n === 1 ? [0] : [...new Set(Array.from({ length: n }, (_, k) => Math.round((k * 11) / (n - 1))))];
    return [...idx.map((i) => base[i]), ...extras];
  };

  let circles = [];
  function buildCircles() {
    ptsL.innerHTML = "";
    circles = [...base, ...extras].map((p) => {
      const isExtra = extras.includes(p);
      const c = el("circle", { r: 7, class: "draggable", style: isExtra ? "fill:var(--panel);stroke:var(--data);stroke-width:2.5" : "fill:var(--data)" }, ptsL);
      drag(svg, c, (pt) => {
        p.x = Math.min(9.9, Math.max(0.1, sx.invert(pt.x)));
        p.y = Math.min(100, Math.max(0, sy.invert(pt.y)));
        progress.done("break");
        update();
      });
      return { p, c };
    });
  }

  function update() {
    const vis = visible();
    circles.forEach(({ p, c }) => {
      c.setAttribute("cx", sx(p.x)); c.setAttribute("cy", sy(p.y));
      c.style.display = vis.includes(p) ? "" : "none";
    });
    const xs = vis.map((p) => p.x), ys = vis.map((p) => p.y);
    const l2 = ols(xs, ys), l1 = l1fit(xs, ys);
    mseL.innerHTML = ""; maeL.innerHTML = "";
    el("line", { x1: sx(-1), y1: sy(predictY(-1, l2.w, l2.b)), x2: sx(11), y2: sy(predictY(11, l2.w, l2.b)), style: "stroke:var(--best);stroke-width:3.5" }, mseL);
    const showMae = $("tog-mae").checked;
    if (showMae) el("line", { x1: sx(-1), y1: sy(predictY(-1, l1.w, l1.b)), x2: sx(11), y2: sy(predictY(11, l1.w, l1.b)), style: "stroke:var(--model);stroke-width:3;stroke-dasharray:9 6" }, maeL);
    $("mae-legend").style.visibility = showMae ? "" : "hidden";
    $("brk-w").textContent = l2.w.toFixed(2);
    $("brk-w1").textContent = showMae ? l1.w.toFixed(2) : "–";
    $("brk-mse").textContent = fmt(mse(xs, ys, l2.w, l2.b));
    $("n-out").textContent = $("n-points").value;
  }

  $("add-outlier").addEventListener("click", () => {
    extras.push({ x: 8.5 + Math.random() * 1.2, y: 5 + Math.random() * 10 });
    buildCircles(); update(); progress.done("break");
  });
  $("reset-points").addEventListener("click", () => { reset(); $("n-points").value = 12; buildCircles(); update(); });
  $("tog-mae").addEventListener("change", update);
  $("n-points").addEventListener("input", () => { if (+$("n-points").value <= 3) progress.done("break"); update(); });
  buildCircles();
  update();
}

/* ------------------------------------------------------------------ 6 CHECK */

quiz($("quiz"), {
  key: "check",
  questions: [
    {
      q: "In <span class='mono'>ŷ = w·x + b</span>, which values does learning adjust?",
      options: ["x and y", "w and b", "ŷ", "the number of students n"],
      correct: 1,
      why: "w and b are the parameters (knobs). x and y are data: fixed. ŷ is the output that results from the knobs.",
    },
    {
      q: "Two predictions: 70 when the truth was 80, and 75 when the truth was 95. What are their squared errors?",
      options: ["10 and 20", "100 and 200", "100 and 400", "20 and 40"],
      correct: 2,
      why: "Misses of 10 and 20 square to 100 and 400. Double the miss, four times the penalty.",
    },
    {
      q: "A single point on the loss landscape represents…",
      options: ["one student", "one complete line (one choice of w and b)", "one prediction", "the whole dataset"],
      correct: 1,
      why: "The landscape's axes are w and b. Each point is one setting of both knobs, i.e. one whole line, coloured by how wrong it is on all the data.",
    },
    {
      q: "Your model reaches a loss of exactly 0 on its training data. What do you know for sure?",
      options: ["It will be perfect on new students", "It fits these exact points; nothing is guaranteed for new data", "The data has no noise", "It has too few parameters"],
      correct: 1,
      why: "With 2 points any line hits zero loss. Zero training loss can just mean memorising. Judging a model on data it hasn't seen is Module 08.",
    },
    {
      q: "Why can't we train a big neural network by grid search?",
      options: ["Grid search finds wrong answers", "The number of combinations grows exponentially with the number of parameters", "Computers can't compute the loss fast enough for one model", "Grid search only works for straight lines"],
      correct: 1,
      why: "25 values per knob means 25^k combinations. With millions of knobs, that's beyond any computer. Instead we follow the slope downhill: gradient descent (Modules 03 and 05).",
    },
  ],
  onComplete: () => progress.done("check"),
}, S);

teachBack($("teachback"), {
  moduleId: "01 (What is learning?)",
  prompt: "Explain to a friend who has never heard of machine learning: <strong>what is a model, what is a loss, and what does “learning” mean?</strong> Use the students example. Then paste it to Claude, who will poke holes in it.",
}, S);

/* ------------------------------------------------------------------ 7 CARD */

const cardBtn = $("card-done");
const markCard = () => { cardBtn.textContent = "Module complete ✓"; cardBtn.disabled = true; };
if (progress.isDone("card")) markCard();
cardBtn.addEventListener("click", () => { progress.done("card"); markCard(); });
