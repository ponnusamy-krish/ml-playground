import { frame, el, drag, svgPoint, viridis } from "../../src/lib/plot.js";
import { renderAll, linkHover } from "../../src/lib/katex.js";
import { stepProgress, predict, quiz, teachBack, wireCopyButtons, lessonVideo, spotTheBug } from "../../src/lib/widgets.js";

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

/* ------------------------------------------------------------------ 1 PREDICT: guess a score */

{
  const f = frame($("guess-plot"), { width: 560, height: 380, ...AXES });
  const { sx, sy } = f;
  const hint = f.layer("hint"), dots = f.layer("data"), mine = f.layer("mine");
  XS.forEach((x, i) => el("circle", { cx: sx(x), cy: sy(YS[i]), r: 5.5, style: "fill:var(--data)" }, dots));
  el("line", { x1: sx(6), x2: sx(6), y1: sy(0), y2: sy(100), style: "stroke:var(--param);stroke-dasharray:4 4;stroke-width:1.5" }, mine);
  el("text", { x: sx(6) + 8, y: sy(4), style: "fill:var(--param);font-weight:600" }, mine).textContent = "6 hours";
  const dot = el("circle", { cx: sx(6), r: 9, style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, mine);
  const label = el("text", { x: sx(6) + 16, style: "fill:var(--model);font-weight:700;font-size:14px" }, mine);
  const input = $("guess"), lock = $("guess-lock");
  const draw = () => {
    dot.setAttribute("cy", sy(+input.value)); label.setAttribute("y", sy(+input.value) + 5);
    label.textContent = `your guess: ${input.value}`;
    $("guess-val").textContent = input.value;
  };
  const reveal = () => {
    const g = +input.value, line = predictY(6, BEST.w, BEST.b);
    input.disabled = lock.disabled = true;
    $("guess-hint").style.display = "none";
    el("line", { x1: sx(0), y1: sy(BEST.b), x2: sx(10), y2: sy(predictY(10, BEST.w, BEST.b)), style: "stroke:var(--best);stroke-width:3;stroke-dasharray:7 5" }, hint);
    const off = Math.abs(g - line);
    $("guess-reveal").innerHTML = `<div class="reveal callout good"><strong>${off <= 9 ? "That fits the pattern well." : "Good, you committed to a guess."}</strong>
      The dots suggest about ${line.toFixed(0)}. You said ${g}.
      <p style="margin:.6em 0 0">Think about how you decided. You looked at past examples, spotted that more hours usually means a higher score, and used that on
      someone new. <strong>That is machine learning.</strong> The rest of this page shows how a computer does it.</p></div>`;
  };
  input.addEventListener("input", draw);
  lock.addEventListener("click", () => { S.set("guess6", +input.value); progress.done("predict"); reveal(); });
  if (S.get("guess6") !== undefined) { input.value = S.get("guess6"); draw(); reveal(); } else draw();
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

/** Tick off a mission and remember it. */
function mission(id) {
  $(id).classList.add("done");
  if (!S.get(id)) S.set(id, true);
}
["m1", "m2", "m3"].forEach((id) => { if (S.get(id)) mission(id); });
const touched = new Set();
const touch = (k) => { touched.add(k); if (touched.has("w") && touched.has("b")) mission("m1"); };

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
wIn.addEventListener("input", () => touch("w"));
bIn.addEventListener("input", () => touch("b"));
wIn.addEventListener("input", () => setState(+wIn.value, state.b));
bIn.addEventListener("input", () => setState(state.w, +bIn.value));

// loss history sparkline
const hist = $("history");
hist.setAttribute("viewBox", "0 0 320 80");
let lastPush = 0;
function drawHistory() {
  hist.innerHTML = "";
  if (history.length < 2) {
    el("text", { x: 160, y: 44, "text-anchor": "middle" }, hist).textContent = "move the line to start";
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
$("target-num").textContent = Math.round(TARGET);

function renderReadouts(record) {
  const m = mse(XS, YS, state.w, state.b);
  $("mse-val").textContent = fmt(m);
  $("derive-loss-val").textContent = fmt(m);
  wIn.value = state.w; bIn.value = state.b;
  $("w-out").textContent = state.w.toFixed(1);
  $("b-out").textContent = state.b.toFixed(1);
  $("say-b").textContent = `${state.b.toFixed(0)} points`;
  $("say-w").textContent = `${state.w.toFixed(1)} points`;
  renderWorked();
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
    $("see-win").innerHTML = `<div class="callout good reveal"><strong>You did it.</strong> The best possible line has a loss of about ${BEST_MSE.toFixed(0)}:
      it starts at ${BEST.b.toFixed(0)} and adds ${BEST.w.toFixed(1)} points per hour. You looked at how wrong you were, turned a knob, and looked again.
      When people say an AI is “training”, that is what it's doing.</div>`;
    mission("m2");
    progress.done("see");
  }
}

/** The 3-student sum in the Maths section, always using the learner's current line. */
const WORKED = [2, 6, 10]; // students at 2, 5 and 8 hours
function renderWorked() {
  const n = (v) => (Math.abs(v) < 0.05 ? "0" : v.toFixed(1).replace(/\.0$/, "")).replace("-", "−");
  const n2 = (v) => v.toFixed(2).replace(/\.?0+$/, ""); // squares need 2 decimals to match a calculator
  let sum = 0;
  $("worked").innerHTML = WORKED.map((i) => {
    const g = predictY(XS[i], state.w, state.b), miss = YS[i] - g;
    sum += miss * miss;
    return `<tr><td>${XS[i]}</td><td>${n(state.b)} + ${n(state.w)} × ${XS[i]} = <b class="c-model">${n(g)}</b></td><td>${n(YS[i])}</td>
      <td class="c-error">${n(miss)}</td><td class="c-error">${n2(miss * miss)}</td></tr>`;
  }).join("");
  $("worked-avg").innerHTML = `<b class="c-error">${n2(sum / WORKED.length)}</b>`;
}
$("easy-line").addEventListener("click", () => setState(6, 30, { record: false }));
$("bad-line").addEventListener("click", () => setState(2.5, 15, { record: false }));

/* ------------------------------------------------------------------ 3 SEE: loss landscape */

const land = (() => {
  const svg = $("landscape");
  const f = frame(svg, { width: 480, height: 400, x: W_RANGE, y: B_RANGE, xLabel: "steepness", yLabel: "starting point", xTicks: 8, yTicks: 8 });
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
  surf.addEventListener("pointerdown", (e) => { setFrom(svgPoint(svg, e)); mission("m3"); });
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
    $("search-out").textContent = `tried ${k} of ${cands.length} lines · best so far ${fmt(best.m)}`;
    if (k < cands.length) requestAnimationFrame(step);
    else {
      searching = false;
      $("search-btn").disabled = false;
      $("search-btn").textContent = "Try again";
      setState(best.w, best.b, { record: false });
      $("search-out").innerHTML = `Tried all ${cands.length}. The best had a loss of <b>${fmt(best.m)}</b>.`;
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

/* ------------------------------------------------------------------ 4 MATHS */

const deriveView = makeScatter($("derive-plot"), { width: 420, height: 360 });
views.push(() => deriveView.update(state.w, state.b, { showSq: true, showRes: true }));
$("worked").addEventListener("mouseenter", () => progress.done("derive"));
const hovered = new Set();
linkHover($("math"), (name) => {
  deriveView.setHL(name === "loss" ? "sq" : name);
  $("derive-loss").classList.toggle("hl", name === "loss" || name === "sum");
  if (name) {
    hovered.add(name);
    if (hovered.size >= 3) progress.done("derive");
  }
});

/* ------------------------------------------------------------------ render all views */

function render(record = true) {
  views.forEach((v) => v());
  renderReadouts(record);
}
render(false);

/* ------------------------------------------------------------------ 5 BUILD WITH AI */

predict($("ask-predict"), {
  key: "ask",
  question: "You want a program that guesses exam scores. Which request is more likely to get you something you can trust?",
  options: [
    "“Make me an AI that predicts exam scores.”",
    "“Here are 12 students. Find the straight line that best guesses score from hours, measured by the average squared miss. Show me the line, its loss, and explain it.”",
  ],
  correct: 1,
  explain: `The first one leaves every decision to the AI, and you'd have no way to tell if it chose badly. The second says <b>what data</b>,
    <b>what kind of rule</b>, <b>what counts as wrong</b> and <b>what to show you</b>. You can only ask like that because you know what those things are.
    That's why learning the ideas still matters.`,
}, S);

spotTheBug($("bugs"), {
  key: "loss",
  items: [
    { title: "Version 1", code: "miss = real_score - guess\nloss = average(miss)", test: "Test result: 0", ok: false,
      why: "It says 0, but both guesses were wrong. It forgot to square, so +10 and −10 cancelled out. This code runs perfectly and never shows an error." },
    { title: "Version 2", code: "miss = real_score - guess\nloss = average(miss * miss)", test: "Test result: 100", ok: true,
      why: "It matches the answer you worked out by hand. One good test isn't proof of everything, but it's real evidence." },
    { title: "Version 3", code: "miss = real_score - guess\nloss = add_up(miss * miss)", test: "Test result: 200", ok: false,
      why: "It adds the squares but never takes the average. A class twice as big would look twice as wrong, even with equally good guesses." },
  ],
  onComplete: () => progress.done("build"),
}, S);

{
  const far = $("far");
  const update = () => {
    const h = +far.value, y = predictY(h, BEST.w, BEST.b), note = $("far-note");
    $("far-out").textContent = `${h} h`;
    $("far-score").textContent = y.toFixed(0);
    $("far-score").style.color = y > 100 ? "var(--error)" : "";
    const [cls, msg] = y > 100
      ? ["warn", "<strong>The exam only goes up to 100.</strong> The computer doesn't know that. It keeps following its line. Only you can notice."]
      : h > 9 || h < 1
        ? ["warn", "<strong>Careful.</strong> No example looked like this student, so the model is guessing outside what it has seen."]
        : ["good", "This is similar to the examples it learned from, so the guess is reasonable."];
    note.className = `callout ${cls}`; note.innerHTML = msg;
  };
  far.addEventListener("input", update);
  update();
}

/* ------------------------------------------------------------------ 6 BREAK */

predict($("break-predict"), {
  key: "outlier",
  question: "One student studied for 9 hours, but was ill on the day and scored only 10. Will this one student change the best line much?",
  options: ["Hardly at all, it's one person out of 13", "Yes, the whole line will tilt towards them", "The line will go exactly through them"],
  correct: 1,
  explain: "The line would have guessed about 89, so it misses by about 79. Squared, that's more than 6,000, far bigger than all the other squares together. So the line tilts to shrink that one square, even though it gets worse for everyone else.",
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

/* ------------------------------------------------------------------ 7 CHECK */

quiz($("quiz"), {
  key: "check2",
  questions: [
    {
      q: "What does “training” a model mean?",
      options: ["Writing all the rules for it by hand", "Turning its knobs until its guesses are less wrong", "Showing it the answer to every possible question", "Making the computer faster"],
      correct: 1,
      why: "The computer checks how wrong it is, turns the knobs a little, and checks again. That's all training is.",
    },
    {
      q: "One guess is 5 too high and another is 5 too low. Why don't we just add up +5 and −5?",
      options: ["Computers can't add negative numbers", "They cancel to 0, which hides two mistakes", "The answer would be too big", "It would take too long"],
      correct: 1,
      why: "0 looks perfect, but both guesses were wrong. Squaring turns both into 25, so nothing is hidden.",
    },
    {
      q: "Which guess is punished more: one miss of 4, or four misses of 1?",
      options: ["The same, both add up to 4", "Four misses of 1", "One miss of 4"],
      correct: 2,
      why: "4 × 4 = 16, but 1 + 1 + 1 + 1 = 4. Squaring makes one big mistake cost more than several small ones.",
    },
    {
      q: "Claude gives you a program. It runs without errors and says the loss is 0. What should you do?",
      options: ["Celebrate, it's perfect", "Be suspicious, and test it on a case where you know the answer", "Ask for a longer program", "Run it again to be sure"],
      correct: 1,
      why: "Zero can mean the misses cancelled out, or that there were too few examples. “It ran” only means there was no crash. A known answer tells you if it's right.",
    },
    {
      q: "A model learned from students who studied 1 to 9 hours. When should you trust it least?",
      options: ["For a student who studied 3 hours", "For a student who studied 6 hours", "For a student who studied 20 hours"],
      correct: 2,
      why: "It never saw anyone like that. It would predict about 160 out of 100 and not notice the problem.",
    },
  ],
  onComplete: () => progress.done("check"),
}, S);

teachBack($("teachback"), {
  moduleId: "01 (What is learning?)",
  prompt: "Imagine a friend asks, <strong>“What does it mean when people say an AI is learning?”</strong> Answer in a few sentences, using the students and the line. Try to use the words <em>model</em> and <em>loss</em>. Then send it to Claude, who will ask you a few friendly questions.",
}, S);

/* ------------------------------------------------------------------ 8 CARD */

const cardBtn = $("card-done");
const markCard = () => { cardBtn.textContent = "Module complete ✓"; cardBtn.disabled = true; };
if (progress.isDone("card")) markCard();
cardBtn.addEventListener("click", () => { progress.done("card"); markCard(); });
