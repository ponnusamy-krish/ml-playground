import { frame, el, drag, arrow, viridis, highlight, svgPoint } from "../../src/lib/plot.js";
import { renderAll, linkHover } from "../../src/lib/katex.js";
import { stepProgress, predict, quiz, teachBack, wireCopyButtons, videoCard, spotTheBug, missions } from "../../src/lib/widgets.js";

const ID = "03-calculus-gradients";
const $ = (id) => document.getElementById(id);
const progress = stepProgress(ID, $("stepnav"));
const S = progress.store;

renderAll();
wireCopyButtons();

/* ------------------------------------------------------------------ the cookie numbers */

const B = (t) => (t - 12) ** 2;                    // one knob: baking time
const dB = (t) => 2 * (t - 12);
const B2 = (t, s) => (t - 12) ** 2 + 2 * (s - 5) ** 2; // two knobs: time and sugar
const grad = (t, s) => [2 * (t - 12), 4 * (s - 5)];

/** A number for people: at most d decimals, no trailing zeros, a real minus sign. */
const num = (v, d = 2) => {
  const r = (Math.abs(v) < 0.5 * 10 ** -d ? 0 : v).toFixed(d);
  return (d ? r.replace(/\.?0+$/, "") : r).replace("-", "−");
};
const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const mission = missions(S, ["m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8"], (n) => { if (n >= 5) progress.done("see"); });

/** Draw y = fn(x) as a smooth line. */
function curve(parent, f, fn, a, b, style, n = 160) {
  const pts = Array.from({ length: n + 1 }, (_, i) => { const x = a + ((b - a) * i) / n; return `${f.sx(x).toFixed(2)},${f.sy(fn(x)).toFixed(2)}`; });
  return el("polyline", { points: pts.join(" "), style: `fill:none;stroke-linejoin:round;${style}` }, parent);
}
const place = (c, x, y) => { c.setAttribute("cx", x); c.setAttribute("cy", y); };
const setLine = (l, x1, y1, x2, y2) => { l.setAttribute("x1", x1); l.setAttribute("y1", y1); l.setAttribute("x2", x2); l.setAttribute("y2", y2); };

/* ------------------------------------------------------------------ review and 1 PREDICT */

quiz($("review"), {
  key: "review",
  questions: [
    { q: "Why do we square the misses?", options: ["To make the numbers smaller", "So that a miss of +10 and a miss of −10 can't cancel out", "Because computers prefer squares"], correct: 1,
      why: "Squaring removes the minus sign. It also makes big misses count more." },
    { q: "What does “training a model” mean?", options: ["Turning its knobs until the loss is small", "Giving it more computers", "Writing better rules by hand"], correct: 0,
      why: "Measure how wrong it is, turn the knobs a little, repeat. Today you find out how it knows which way to turn." },
    { q: "What is a vector?", options: ["A very fast computer", "A list of numbers in a fixed order", "A kind of graph"], correct: 1,
      why: "And you can draw it as an arrow. The gradient in this module is a vector too." },
    { q: "What is the dot product of (1, 4) and (5, 2)?", options: ["13", "(5, 8)", "12"], correct: 0,
      why: "1 × 5 + 4 × 2 = 5 + 8 = 13. Multiply the partners, then add." },
    { q: "Code runs without an error. What does that prove?", options: ["That the answer is right", "Only that it didn't crash"], correct: 1,
      why: "Test it with a case where you already know the answer." },
  ],
}, S);

$("batches").innerHTML = [[8, 16], [9, 9]].map(([t, b], i) => `
  <div class="batch">
    <svg viewBox="0 0 60 60" width="64" height="64" aria-hidden="true"><circle cx="30" cy="30" r="25" fill="${i ? "#e2bd83" : "#efd9b0"}"/>
      ${[[20, 22], [38, 19], [30, 34], [18, 39], [42, 38]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.6" fill="#5a3a22"/>`).join("")}</svg>
    <div><strong>${t} minutes</strong><div class="small muted">Badness <b class="c-error">${b}</b></div></div>
  </div>`).join("");

predict($("predict-box"), {
  key: "cookies",
  question: "You've tried 8 and 9 minutes. What will you do for the next batch?",
  options: ["Bake a bit longer than 9 minutes", "Go back to 8 minutes or less", "It's impossible to say without trying every possible time"],
  correct: 0,
  explain: `One extra minute made it 7 points better, so you keep going in that direction. You don't know <em>where</em> the best time is, but you know <em>which way</em> it is.
    <p style="margin:.6em 0 0">That's all a slope is, and it's the whole trick behind training AI. Everything else in this module makes that idea sharper.</p>`,
  onAnswer: () => progress.done("predict"),
}, S);

/* ------------------------------------------------------------------ 2 WATCH */

videoCard($("video-1"), "03-calculus-gradients-1", { onWatched: () => progress.done("watch") });
videoCard($("video-2"), "03-calculus-gradients-2", {});

/* ------------------------------------------------------------------ 3 SEE: the nudge */

{
  const NUDGES = [2, 1, 0.5, 0.1, 0.01], LO = 5, HI = 19;
  const svg = $("nudge-plot");
  const f = frame(svg, { width: 560, height: 340, x: [4, 20], y: [0, 50], xLabel: "baking time (minutes)", yLabel: "badness", xTicks: 8, margin: { bottom: 44 } });
  curve(f.layer("curve"), f, B, 4, 20, "stroke:var(--ink-2);stroke-width:3");
  const tangent = el("line", { style: "stroke:var(--model);stroke-width:2.5;stroke-dasharray:7 5" }, f.layer("line"));
  const run = el("line", { style: "stroke:var(--param);stroke-width:3.5" }, f.layer("tri")), rise = el("line", { style: "stroke:var(--error);stroke-width:3.5" }, f.layer("tri"));
  const top = f.layer("pts", { top: true });
  const q = el("circle", { r: 6, style: "fill:var(--error);stroke:var(--panel);stroke-width:2;pointer-events:none" }, top);
  const p = el("circle", { r: 11, class: "handle", style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, top);

  const g = frame($("slope-plot"), { width: 560, height: 230, x: [4, 20], y: [-16, 16], xLabel: "baking time (minutes)", yLabel: "slope", xTicks: 8, yTicks: 4, margin: { bottom: 44 } });
  el("line", { x1: g.sx(4), x2: g.sx(20), y1: g.sy(0), y2: g.sy(0), style: "stroke:var(--muted);stroke-width:1.2" }, g.g);
  const paintL = g.layer("paint"), now = el("circle", { r: 7, style: "fill:var(--error);stroke:var(--panel);stroke-width:2" }, g.layer("now", { top: true }));
  const painted = new Set(), CELLS = Math.round((HI - LO) / 0.2);
  const paint = (t) => {
    const k = Math.round((t - LO) / 0.2);
    if (painted.has(k) || k < 0 || k > CELLS) return;
    painted.add(k);
    const x = LO + k * 0.2;
    el("circle", { cx: g.sx(x), cy: g.sy(dB(x)), r: 3, style: "fill:var(--error);fill-opacity:.7" }, paintL);
  };

  const zoom = $("zoom-plot"), Z = { w: 300, h: 170 };
  zoom.setAttribute("viewBox", `0 0 ${Z.w} ${Z.h}`); zoom.classList.add("plot");
  el("rect", { x: 1, y: 1, width: Z.w - 2, height: Z.h - 2, rx: 10, style: "fill:var(--panel-2);stroke:var(--line)" }, zoom);
  const zCurve = el("polyline", { style: "fill:none;stroke:var(--ink-2);stroke-width:4" }, zoom);
  const zLine = el("line", { style: "stroke:var(--model);stroke-width:2.5;stroke-dasharray:7 5" }, zoom);
  const zq = el("circle", { r: 5, style: "fill:var(--error)" }, zoom), zp = el("circle", { r: 7, style: "fill:var(--model)" }, zoom);

  let t = S.get("nudge-t", 8), k = S.get("nudge-k", 0), dragged = false;
  function update() {
    const h = NUDGES[k], d = k === 4 ? 4 : 2, slope = (B(t + h) - B(t)) / h;
    S.set("nudge-t", t); S.set("nudge-k", k);
    $("nudge").value = k; $("nudge-out").textContent = `${h} min`;
    place(p, f.sx(t), f.sy(B(t))); place(q, f.sx(t + h), f.sy(B(t + h)));
    setLine(run, f.sx(t), f.sy(B(t)), f.sx(t + h), f.sy(B(t)));
    setLine(rise, f.sx(t + h), f.sy(B(t)), f.sx(t + h), f.sy(B(t + h)));
    const at = (x) => B(t) + slope * (x - t);
    setLine(tangent, f.sx(t - 3.2), f.sy(at(t - 3.2)), f.sx(t + 3.2), f.sy(at(t + 3.2)));
    $("nudge-table").innerHTML = `<tr><th></th><th>Time</th><th>Badness</th></tr>
      <tr><td><b class="c-model">Here</b></td><td>${num(t, 2)}</td><td>${num(B(t), d)}</td></tr>
      <tr><td><b class="c-error">After the nudge</b></td><td>${num(t + h, 2)}</td><td>${num(B(t + h), d)}</td></tr>
      <tr><td><b>Change</b></td><td style="color:var(--param);font-weight:600">${num(h, 2)}</td><td class="c-error">${num(B(t + h) - B(t), d)}</td></tr>`;
    $("slope-val").textContent = num(slope, 2);
    $("slope-say").innerHTML = Math.abs(slope) < 0.15 ? "<b>Flat.</b> A tiny change makes almost no difference here. You're at the bottom."
      : slope < 0 ? `<b>Minus:</b> baking longer makes it better, by about ${num(-slope, 1)} points per minute. ${slope < -6 ? "It's steep here." : "It's getting flatter."}`
      : `<b>Plus:</b> baking longer makes it worse, by about ${num(slope, 1)} points per minute. So bake shorter.`;
    // magnifying glass: a window a few nudges wide
    const half = h * 1.6, sl = dB(t), hh = Math.max(Math.abs(sl) * half, half * half) * 1.15;
    const zx = (x) => ((x - t) / half) * (Z.w / 2) + Z.w / 2, zy = (y) => Z.h / 2 - ((y - B(t)) / hh) * (Z.h / 2 - 8);
    zCurve.setAttribute("points", Array.from({ length: 61 }, (_, i) => { const x = t - half + (2 * half * i) / 60; return `${zx(x).toFixed(1)},${zy(B(x)).toFixed(1)}`; }).join(" "));
    setLine(zLine, 0, zy(at(t - half)), Z.w, zy(at(t + half)));
    place(zp, zx(t), zy(B(t))); place(zq, zx(t + h), zy(B(t + h)));
    $("zoom-say").textContent = h >= 1 ? "You can see the bend: the dashed line and the curve don't agree." : h >= 0.1 ? "Closer in, the curve looks almost straight." : "This close, the curve is a straight line. Its slope is the derivative.";
    place(now, g.sx(t), g.sy(dB(t)));
    if (dragged) paint(t);
    if (Math.abs(t - 8) < 0.051 && h <= 0.01) mission("m1");
    if (Math.abs(t - 12) < 0.051 && h <= 0.1) mission("m2");
    if (painted.size >= CELLS * 0.85) mission("m3");
  }
  drag(svg, p, (pt) => {
    const to = Math.round(clamp(f.sx.invert(pt.x), LO, HI) * 10) / 10;
    dragged = true;
    for (let x = Math.min(t, to); x <= Math.max(t, to) + 1e-9; x += 0.1) paint(x); // fill in fast drags
    t = to; update();
  });
  $("nudge").addEventListener("input", () => { k = +$("nudge").value; update(); });
  update();
}

/* ------------------------------------------------------------------ 3 SEE: walking down */

{
  const RATES = [0.01, 0.05, 0.1, 0.3, 0.5, 0.7, 0.9, 1, 1.05];
  const f = frame($("walk-plot"), { width: 560, height: 380, x: [4, 20], y: [0, 64], xLabel: "baking time (minutes)", yLabel: "badness", xTicks: 8 });
  curve(f.layer("curve"), f, B, 4, 20, "stroke:var(--ink-2);stroke-width:3");
  const trail = f.layer("trail"), dot = el("circle", { r: 10, style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, f.layer("dot", { top: true }));
  let t = 8, n = 0, timer = null;
  const rate = () => RATES[+$("lr").value];
  const show = (note) => {
    const on = t >= 4 && t <= 20;
    dot.style.display = on ? "" : "none";
    if (on) place(dot, f.sx(t), f.sy(B(t)));
    $("walk-n").textContent = n;
    $("walk-t").textContent = Math.abs(t) > 1e5 ? "huge" : num(t, 2);
    $("walk-b").textContent = B(t) > 1e6 ? "huge" : num(B(t), 2);
    $("lr-out").textContent = rate();
    const box = $("walk-note"), arrived = Math.abs(t - 12) < 0.05;
    const [cls, msg] = arrived ? ["good", `<strong>You're there</strong>, in ${n} step${n === 1 ? "" : "s"}.${n > 3 ? " Can you do it faster?" : ""}`]
      : n >= 4 && B(t) > 16.5 ? ["warn", "<strong>It's exploding.</strong> Every jump lands further away than the last. The step size is too big."]
      : n >= 4 && rate() === 1 ? ["warn", "<strong>Back and forth, forever.</strong> Each step jumps exactly to the other side."]
      : n >= 10 && B(t) > 4 ? ["", "Right direction, but very slow. This would take hundreds of steps."]
      : ["", note || "Choose a step size, then take a step."];
    box.className = `callout ${cls}`; box.innerHTML = msg;
    if (arrived && n > 0 && n <= 3) mission("m4");
    if (n >= 4 && B(t) >= 15.9 && rate() >= 1) mission("m5");
  };
  const step = () => {
    if (Math.abs(t - 12) < 0.05) return; // already there
    const s = dB(t), next = t - rate() * s;
    $("walk-sum").innerHTML = Math.abs(next) > 1e5 ? "The numbers are getting out of hand." :
      `slope at ${num(t)} is ${num(s)}<br>${num(t)} − ${rate()} × ${s < 0 ? `(${num(s)})` : num(s)} = <b>${num(next)}</b>`;
    if (Math.abs(next) < 60 && Math.abs(t) < 60) {
      arrow(trail, { color: "var(--best)", width: 2 }).set(f.sx(t), f.sy(B(t)), f.sx(next), f.sy(B(next)));
      if (t >= 4 && t <= 20) el("circle", { cx: f.sx(t), cy: f.sy(B(t)), r: 4, style: "fill:var(--best)" }, trail);
    }
    t = next; n++; show("Keep going.");
  };
  const stop = () => { clearInterval(timer); timer = null; };
  const reset = () => { stop(); t = 8; n = 0; trail.innerHTML = ""; $("walk-sum").textContent = ""; show(); };
  $("walk-step").addEventListener("click", () => { stop(); step(); });
  $("walk-ten").addEventListener("click", () => { stop(); let k = 0; timer = setInterval(() => { step(); if (++k >= 10 || Math.abs(t - 12) < 0.05 || Math.abs(t) > 1e6) stop(); }, 220); });
  $("walk-reset").addEventListener("click", reset);
  $("lr").addEventListener("input", reset);
  show();
}

/* ------------------------------------------------------------------ 3 SEE: two knobs on a map */

{
  // equal scale on both axes, so "straight across the rings" also looks that way
  const U = 27, svg = $("map-plot");
  const f = frame(svg, { width: 54 + 18 + 16 * U, height: 16 + 46 + 10 * U, x: [4, 20], y: [0, 10], xTicks: 8, yTicks: 5, xLabel: "baking time (minutes)", yLabel: "spoons of sugar" });
  const cw = 160, ch = 100, cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
  const ctx = cv.getContext("2d"), img = ctx.createImageData(cw, ch), max = Math.sqrt(B2(4, 0));
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) {
    const c = viridis(Math.sqrt(B2(4 + ((i + 0.5) / cw) * 16, 10 - ((j + 0.5) / ch) * 10)) / max);
    img.data.set([...c, 255], (j * cw + i) * 4);
  }
  ctx.putImageData(img, 0, 0);
  el("image", { href: cv.toDataURL(), x: f.sx(4), y: f.sy(10), width: 16 * U, height: 10 * U, preserveAspectRatio: "none" }, f.g);
  for (const L of [1, 4, 10, 20, 34, 52, 74]) el("ellipse", { cx: f.sx(12), cy: f.sy(5), rx: Math.sqrt(L) * U, ry: Math.sqrt(L / 2) * U, style: "fill:none;stroke:#fff;stroke-opacity:.35;stroke-width:1.2" }, f.g);
  const trail = f.layer("trail"), up = arrow(f.layer("arrows"), { color: "#ff8a4c", width: 5 }), down = arrow(f.layer("arrows"), { color: "#3fcf7c", width: 5 });
  const surf = el("rect", { x: f.sx(4), y: f.sy(10), width: 16 * U, height: 10 * U, style: "fill:transparent;cursor:crosshair" }, f.layer("surf", { top: true }));
  const dot = el("circle", { r: 9, style: "fill:var(--param);stroke:#fff;stroke-width:3;pointer-events:none" }, f.layer("dot", { top: true }));
  let [t, s] = S.get("map", [8, 8]), from = B2(t, s), walked = 0;
  function update() {
    S.set("map", [t, s]);
    const [a, b] = grad(t, s), A = 0.15;
    place(dot, f.sx(t), f.sy(s));
    up.set(f.sx(t), f.sy(s), f.sx(t + A * a), f.sy(s + A * b)); down.set(f.sx(t), f.sy(s), f.sx(t - A * a), f.sy(s - A * b));
    const word = (g, more, less) => (Math.abs(g) < 0.4 ? "about right" : g < 0 ? more : less);
    $("grad-table").innerHTML = `<tr><th>Knob</th><th>Now</th><th>Slope</th><th>So…</th></tr>
      <tr><td>Time</td><td>${num(t)}</td><td class="c-error">${num(a, 1)}</td><td>${word(a, "bake longer", "bake shorter")}</td></tr>
      <tr><td>Sugar</td><td>${num(s)}</td><td class="c-error">${num(b, 1)}</td><td>${word(b, "more sugar", "less sugar")}</td></tr>`;
    $("map-b").textContent = num(B2(t, s), 2);
    $("map-say").innerHTML = B2(t, s) < 0.2 ? "<b>A nearly perfect cookie.</b> Both slopes are close to 0, so there's nothing left to improve." : `The gradient is the list <b class="mono">(${num(a, 1)}, ${num(b, 1)})</b>. It points uphill.`;
    if (Math.abs(a) <= 0.4 && Math.abs(b) >= 3) mission("m6");
    if (walked >= 3 && from >= 25 && B2(t, s) < 0.2) mission("m7");
  }
  const go = (pt) => {
    t = Math.round(clamp(f.sx.invert(pt.x), 4, 20) * 10) / 10; s = Math.round(clamp(f.sy.invert(pt.y), 0, 10) * 10) / 10;
    from = B2(t, s); walked = 0; trail.innerHTML = ""; update();
  };
  surf.addEventListener("pointerdown", (e) => go(svgPoint(svg, e)));
  drag(svg, surf, go);
  $("map-step").addEventListener("click", () => {
    const [a, b] = grad(t, s), t2 = t - 0.1 * a, s2 = s - 0.1 * b;
    el("line", { x1: f.sx(t), y1: f.sy(s), x2: f.sx(t2), y2: f.sy(s2), style: "stroke:#fff;stroke-width:3" }, trail);
    el("circle", { cx: f.sx(t), cy: f.sy(s), r: 4, style: "fill:#fff" }, trail);
    t = t2; s = s2; walked++; update();
  });
  $("map-start").addEventListener("click", () => { t = 8; s = 8; from = 34; walked = 0; trail.innerHTML = ""; update(); });
  update();
}

/* ------------------------------------------------------------------ 3 SEE: the chain */

{
  let clicks = 0;
  const gauge = (title, unit) => `<div class="gauge"><div class="small muted">${title}</div><svg viewBox="0 0 120 74" width="130" aria-hidden="true">
      <path d="M12 66 A48 48 0 0 1 108 66" style="fill:none;stroke:var(--panel-2);stroke-width:12;stroke-linecap:round"/><line x1="60" y1="66" x2="60" y2="26" style="stroke:var(--model);stroke-width:5;stroke-linecap:round;transform-origin:60px 66px;transition:transform .5s"/><circle cx="60" cy="66" r="6" style="fill:var(--ink)"/></svg>
      <div><strong class="mono" data-v></strong><span class="small muted"> ${unit}</span></div></div>`;
  $("chain").innerHTML = `${gauge("Dial", "clicks")}<div class="link"><b class="mono" id="l1"></b><span class="small">degrees per click</span></div>${gauge("Oven", "degrees")}<div class="link"><b class="mono" id="l2"></b><span class="small">shades per degree</span></div>${gauge("Colour", "shades browner")}`;
  const gs = [...$("chain").querySelectorAll(".gauge")];
  const set = (i, text, frac) => { gs[i].querySelector("[data-v]").textContent = text; gs[i].querySelector("line").style.transform = `rotate(${clamp(frac, -1, 1) * 78}deg)`; };
  function update() {
    const a = +$("c1").value, b = Math.round(+$("c2").value * 100) / 100, total = Math.round(a * b * 100) / 100;
    $("c1-out").textContent = a; $("c2-out").textContent = num(b); $("l1").textContent = `× ${a}`; $("l2").textContent = `× ${num(b)}`;
    set(0, clicks, clicks / 5); set(1, 180 + a * clicks, (a * clicks) / 200); set(2, num(total * clicks), (total * clicks) / 100);
    $("chain-say").innerHTML = `One click changes the colour by ${a} × ${b < 0 ? `(${num(b)})` : num(b)} = <b>${num(total)} shades</b>.${b < 0 ? " A minus link turns everything around: a hotter oven now gives a lighter cookie." : b === 0 ? " One link is 0, so nothing gets through. The whole chain is dead." : ""}`;
    if (total === 10 && a !== 20) mission("m8");
  }
  $("c1").addEventListener("input", update); $("c2").addEventListener("input", update);
  $("click-dial").addEventListener("click", () => { clicks = Math.min(5, clicks + 1); update(); });
  $("reset-dial").addEventListener("click", () => { clicks = 0; update(); });
  update();
}

/* ------------------------------------------------------------------ 4 MATHS */

{
  const rows = [1, 0.1, 0.01, 0.001], d = [0, 2, 4, 6], T = $("limit-table");
  T.innerHTML = `<tr><th>Nudge</th><th>Badness after</th><th>Change</th><th>Change ÷ nudge</th></tr>` +
    rows.map((h, i) => `<tr data-i="${i}" tabindex="0" style="cursor:pointer"><td>${h}</td><td>${num(B(8 + h), d[i])}</td><td class="c-error">${num(B(8 + h) - 16, d[i])}</td><td><b>${num((B(8 + h) - 16) / h, 3)}</b></td></tr>`).join("");
  const show = (i) => {
    const h = rows[i], m = num(8 + h - 12, 3);
    T.querySelectorAll("[data-i]").forEach((r) => (r.style.background = +r.dataset.i === i ? "var(--model-soft)" : ""));
    $("limit-how").innerHTML = `<span class="mono">At ${num(8 + h, 3)} minutes: (${m}) × (${m}) = ${num(B(8 + h), d[i])}.<br>Change: ${num(B(8 + h), d[i])} − 16 = ${num(B(8 + h) - 16, d[i])}. Divided by ${h}: <b>${num((B(8 + h) - 16) / h, 3)}</b>.</span>`;
  };
  T.querySelectorAll("[data-i]").forEach((r) => {
    r.addEventListener("click", () => { show(+r.dataset.i); progress.done("derive"); });
    r.addEventListener("keydown", (e) => { if (e.key === "Enter") r.click(); });
  });
  show(0);
}
$("grad-check").addEventListener("click", () => {
  const loss = (w) => (76 - (15 + w * 8)) ** 2, h = 0.0001;
  $("grad-check-out").textContent = `loss at 2.5 is ${num(loss(2.5), 4)}, at 2.5001 it is ${num(loss(2.5 + h), 4)}. Change ÷ 0.0001 = ${num((loss(2.5 + h) - loss(2.5)) / h, 2)}. It matches.`;
});

{
  const svg = $("sym-plot"), t = 8, h = 1.6;
  const f = frame(svg, { width: 400, height: 380, x: [6, 14], y: [0, 30], xTicks: 4, xLabel: "time t", yLabel: "badness B" });
  curve(f.layer("curve"), f, B, 6, 14, "stroke:var(--ink-2);stroke-width:3");
  const X = f.sx, Y = f.sy, tag = (p, x, y, s, c, a = "start") => { el("text", { x, y, "text-anchor": a, style: `fill:${c};font-weight:700;font-size:15px` }, p).textContent = s; };
  const run = f.layer("run"), rise = f.layer("rise"), slope = f.layer("slope"), next = f.layer("next", { ghost: true });
  el("line", { x1: X(t), y1: Y(B(t)), x2: X(t + h), y2: Y(B(t)), style: "stroke:var(--param);stroke-width:4" }, run); tag(run, X(t + h / 2), Y(B(t)) - 8, "dt", "var(--param)", "middle");
  el("line", { x1: X(t + h), y1: Y(B(t)), x2: X(t + h), y2: Y(B(t + h)), style: "stroke:var(--error);stroke-width:4" }, rise); tag(rise, X(t + h) + 8, Y((B(t) + B(t + h)) / 2), "dB", "var(--error)");
  const at = (x) => B(t) + dB(t) * (x - t);
  el("line", { x1: X(6.6), y1: Y(at(6.6)), x2: X(9.8), y2: Y(at(9.8)), style: "stroke:var(--model);stroke-width:3;stroke-dasharray:7 5" }, slope); tag(slope, X(6.9) + 8, Y(at(6.9)), "slope −8", "var(--model)");
  const t2 = t + 0.8;
  el("circle", { cx: X(t2), cy: Y(B(t2)), r: 8, style: "fill:var(--best)" }, next); arrow(next, { color: "var(--best)", width: 4 }).set(X(t), Y(3), X(t2), Y(3)); tag(next, X(t2) + 8, Y(2.4), "8 → 8.8", "var(--best)");
  el("circle", { cx: X(t), cy: Y(B(t)), r: 8, style: "fill:var(--model)" }, f.layer("here"));
  linkHover($("math"), (n) => highlight(svg, n, ["here", "curve"]));
}

/* ------------------------------------------------------------------ 5 BUILD WITH AI */

predict($("ask-predict"), {
  key: "ask",
  question: "You ask Claude to write training code. Which extra sentence protects you best from a hidden mistake in the slopes?",
  options: ["“Use as many steps as possible.”", "“Before training, compare your slopes with a tiny nudge and show me both.”", "“Please be careful.”"],
  correct: 1,
  explain: "It asks for proof you can read yourself. If the calculated slope is −8 and the nudge says −7.9999, they agree. If they don't, something is wrong before you waste any time training.",
}, S);

spotTheBug($("bugs"), {
  key: "slopes",
  items: [
    { title: "Version 1", code: "slope = 2 * (time - 12)\ntime  = time + 0.1 * slope", test: "Slope at 8: −8\nStep: 8 → 7.2\nBadness: 16 → 23", ok: false,
      why: "The slope is right, but the step goes the wrong way. There's a plus where a minus should be, so it climbs the hill and the badness goes up." },
    { title: "Version 2", code: "slope = 2 * (time - 12)\ntime  = time - 0.1 * slope", test: "Slope at 8: −8\nStep: 8 → 8.8\nBadness: 16 → 10.2", ok: true,
      why: "The slope matches your nudge, the step goes towards 12, and the badness drops. Two checks, both passed." },
    { title: "Version 3", code: "slope = time - 12\ntime  = time - 0.1 * slope", test: "Slope at 8: −4\nStep: 8 → 8.4\nBadness: 16 → 13", ok: false,
      why: "This is the sneaky one. The badness goes down, so it looks fine, but the slope should be −8. The “2 ×” is missing. It still learns, only slower than you think, and you'd never notice without the nudge check." },
  ],
  onComplete: () => progress.done("build"),
}, S);

predict($("judge-predict"), {
  key: "judge",
  question: "Claude reports: “Training finished. The slope is 0, so this is the best possible model.” What do you say?",
  options: ["Great, a slope of 0 proves it's the best", "A slope of 0 only means the ground is flat here. Try a few other starting points and compare the loss", "A slope of 0 means the code is broken"],
  correct: 1,
  explain: "Flat can be the deepest valley, a small dip or even the top of a hill. For a simple straight line there's only one valley, so there it would be true. For most AI models there are many. You'll see it happen in the next step.",
}, S);

/* ------------------------------------------------------------------ 6 BREAK: a bumpy path */

{
  const F = (t) => ((t - 7) ** 2 * (t - 16) ** 2) / 25 + 0.8 * (16 - t);
  const dF = (t) => (2 * (t - 7) * (t - 16) * (2 * t - 23)) / 25 - 0.8;
  const svg = $("bump-plot");
  const f = frame(svg, { width: 560, height: 360, x: [4, 19], y: [0, 40], xLabel: "knob", yLabel: "loss", xTicks: 8 });
  curve(f.layer("curve"), f, F, 4, 19, "stroke:var(--ink-2);stroke-width:3", 300);
  const trail = f.layer("trail"), top = f.layer("pt", { top: true });
  const walker = el("circle", { r: 7, style: "fill:var(--best);stroke:var(--panel);stroke-width:2;display:none" }, top);
  const start = el("circle", { r: 11, class: "handle", style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, top);
  let t0 = 5.5, raf = 0;
  const found = new Set();
  const put = () => place(start, f.sx(t0), f.sy(F(t0)));
  const note = (cls, html) => { $("bump-note").className = `callout ${cls}`; $("bump-note").innerHTML = html; };
  drag(svg, start, (pt) => { cancelAnimationFrame(raf); walker.style.display = "none"; t0 = clamp(f.sx.invert(pt.x), 4.8, 18.2); put(); });
  $("bump-go").addEventListener("click", () => {
    cancelAnimationFrame(raf);
    let t = t0, n = 0, began = null;
    walker.style.display = "";
    const tick = (now) => { // 40 steps per second, whatever the screen's refresh rate
      began ??= now;
      const due = Math.min(n + 20, Math.floor((now - began) * 0.04) + 1);
      while (n < due) {
        t -= 0.02 * dF(t);
        if (++n % 5 === 0) el("circle", { cx: f.sx(t), cy: f.sy(F(t)), r: 3, style: "fill:var(--best);fill-opacity:.6" }, trail);
      }
      place(walker, f.sx(t), f.sy(F(t)));
      if (Math.abs(dF(t)) > 0.01 && n < 1200) { raf = requestAnimationFrame(tick); return; }
      const deep = t > 11.5;
      found.add(deep ? "deep" : "shallow");
      note(deep ? "good" : "warn", deep ? `<strong>The deepest valley.</strong> Loss ${num(Math.max(0, F(t)), 1)}. This starting point was lucky.` : `<strong>Stuck in a small dip.</strong> The slope is 0, but the loss is still ${num(F(t), 1)}. The deep valley on the right has almost 0.`);
      if (found.size === 2) progress.done("break");
    };
    raf = requestAnimationFrame(tick);
  });
  $("bump-clear").addEventListener("click", () => { cancelAnimationFrame(raf); trail.innerHTML = ""; walker.style.display = "none"; });
  put(); note("", "Drag the blue point, then press the button. Try both sides of the hill.");
}

predict($("break-predict"), {
  key: "eps",
  question: "A smaller nudge gave a better slope: −7, −7.9, −7.99. So what happens if the nudge gets unbelievably small?",
  options: ["The slope just gets closer and closer to −8", "At some point the answer suddenly gets worse"],
  correct: 1,
  explain: "In perfect maths the first answer would be right. A real computer has limits. Move the slider to the far right and see for yourself.",
}, S);

{
  const show = () => {
    const k = +$("eps").value, h = 10 ** -k, s = (B(8 + h) - B(8)) / h, err = Math.abs(s + 8);
    $("eps-out").textContent = k <= 6 ? `${h.toFixed(k)}` : `0.${"0".repeat(3)}…1 (${k} places)`;
    $("eps-val").textContent = num(s, 7);
    const n = $("eps-note"), [c, m] = err < 1e-3 ? ["good", "<strong>Very good.</strong> Small enough to be exact, big enough for the computer to notice."]
      : k <= 3 ? ["", "Close, but the nudge is still a bit big."] : s === 0 ? ["warn", "<strong>The computer didn't notice the nudge at all.</strong> It says the ground is flat, which is completely wrong."]
      : ["warn", "<strong>Now it's getting worse again.</strong> The computer is running out of digits."];
    n.className = `callout ${c}`; n.innerHTML = m;
  };
  $("eps").addEventListener("input", () => { show(); if (+$("eps").value >= 14) progress.done("break"); });
  show();
}

/* ------------------------------------------------------------------ 7 CHECK */

quiz($("quiz"), {
  key: "check",
  questions: [
    { q: "You turn a knob from 3 to 3.1, and the loss goes from 20 to 19.5. What is the slope, roughly?", options: ["−0.5", "−5", "5", "0.1"], correct: 1,
      why: "The loss changed by −0.5 for a nudge of 0.1. −0.5 ÷ 0.1 = −5. If you said −0.5, you forgot to divide." },
    { q: "The slope for a knob is +6. What should you do with the knob to lower the loss?", options: ["Turn it up", "Turn it down", "Leave it alone"], correct: 1,
      why: "Plus means that turning it up makes the loss bigger. So go the other way." },
    { q: "What is a gradient?", options: ["A list with one slope for every knob", "The lowest point of the valley", "The size of the step"], correct: 0,
      why: "One slope per knob, written as a vector. As an arrow, it points uphill." },
    { q: "Your knob is at 10, the slope is 4, and the learning rate is 0.5. Where is the knob after one step?", options: ["12", "8", "6", "9.5"], correct: 1,
      why: "10 − 0.5 × 4 = 10 − 2 = 8. Against the slope, by a part of it." },
    { q: "One extra hour of sun makes the pool 2 degrees warmer. Each degree brings 15 more visitors. How many more visitors does one hour of sun bring?", options: ["17", "30", "7.5"], correct: 1,
      why: "2 × 15 = 30. Multiply the slopes along the chain." },
    { q: "During training, the loss goes 5, 9, 40, 800, nan. What is the most likely reason?", options: ["The learning rate is too small", "The learning rate is too big", "The model is finished"], correct: 1,
      why: "Each step jumps over the valley and lands higher up. “nan” means “not a number”: the values got too big to handle. Make the learning rate smaller." },
    { q: "Claude wrote code that calculates a slope of −3.2. A tiny nudge gives −6.4. What now?", options: ["Fine, both are minus", "Something is wrong, probably a missing “2 ×”. Send it back", "The nudge is always wrong, so trust the code"], correct: 1,
      why: "They should agree almost exactly. Exactly half is a strong hint that a factor of 2 went missing." },
  ],
  onComplete: () => progress.done("check"),
}, S);

teachBack($("teachback"), {
  moduleId: "03 (Calculus & gradients)",
  prompt: "A friend says: <strong>“I heard AI needs calculus. That's way too hard for me.”</strong> Show them they already get it. Explain with the cookies what a <em>slope</em> is, and how a computer uses it to improve. If you can, add what changes when there are many knobs (the <em>gradient</em>). Then send it to Claude.",
}, S);

/* ------------------------------------------------------------------ 8 CARD */

const cardBtn = $("card-done");
if (progress.isDone("card")) cardBtn.disabled = true;
cardBtn.addEventListener("click", () => { progress.done("card"); cardBtn.disabled = true; });
