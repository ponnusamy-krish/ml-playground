import { frame, el, drag, arrow } from "../../src/lib/plot.js";
import { renderAll, linkHover } from "../../src/lib/katex.js";
import { stepProgress, predict, quiz, teachBack, wireCopyButtons, videoCard, spotTheBug, missions } from "../../src/lib/widgets.js";

const ID = "02-vectors-matrices";
const $ = (id) => document.getElementById(id);
const progress = stepProgress(ID, $("stepnav"));
const S = progress.store;

renderAll();
wireCopyButtons();

/* ------------------------------------------------------------------ data and small maths */

// (action, romance), used in the videos, the notebook and here
const MOVIES = [
  { name: "Rocket Chase", v: [9, 1] },
  { name: "Paris in June", v: [1, 6] },
  { name: "Everything at Once", v: [10, 7] },
  { name: "Slow Tuesday", v: [2, 1] },
];
const PEOPLE = [{ name: "You", v: [2, 8] }, { name: "Sam", v: [9, 1] }, { name: "Ana", v: [5, 5] }];

const dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);
const len = (a) => Math.sqrt(dot(a, a));
const cos = (a, b) => (len(a) && len(b) ? dot(a, b) / (len(a) * len(b)) : 0);
const num = (v, d = 1) => (Math.abs(v) < 1e-9 ? 0 : v).toFixed(d).replace(/\.0+$/, "").replace("-", "−");
const pair = (v) => `(${v.map((x) => num(x)).join(", ")})`;
const inBrackets = (x) => (x < 0 ? `(${num(x)})` : num(x));

const mission = missions(S, ["m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8"], (count) => { if (count >= 5) progress.done("see"); });

/** Grid lines through zero, for plots that also show negative numbers. */
function cross(f) {
  el("line", { x1: f.sx(0), x2: f.sx(0), y1: f.sy.range[0], y2: f.sy.range[1], style: "stroke:var(--muted);stroke-width:1.2" }, f.g);
  el("line", { x1: f.sx.range[0], x2: f.sx.range[1], y1: f.sy(0), y2: f.sy(0), style: "stroke:var(--muted);stroke-width:1.2" }, f.g);
}
const clampTo = (v, lo, hi, step) => Math.min(hi, Math.max(lo, Math.round(v / step) * step));

/* ------------------------------------------------------------------ warm-up and 1 PREDICT */

quiz($("warmup"), {
  key: "warmup",
  questions: [
    { q: "What does the loss tell you?", options: ["How many examples there are", "How wrong the model is, as one number", "How fast the computer is"], correct: 1,
      why: "One number for how wrong it is, so that “better” simply means “smaller”." },
    { q: "What are parameters?", options: ["The examples", "The mistakes", "The knobs that get turned during training"], correct: 2,
      why: "The knobs. In this module you'll see how AI stores billions of them: in grids of numbers." },
  ],
}, S);

const bars = (v) => `<span class="feat"><i>action</i><u style="width:${v[0] * 9}px"></u>${v[0]}</span><span class="feat"><i>romance</i><u style="width:${v[1] * 9}px"></u>${v[1]}</span>`;
predict($("predict-box"), {
  key: "movie",
  question: "Which movie would you suggest?",
  options: MOVIES.slice(0, 3).map((m) => `<b>${m.name}</b> ${bars(m.v)}`),
  correct: 1,
  explain: `Mostly romance, very little action: that's your friend's taste exactly. You compared two short lists of numbers and noticed that they have the same <em>shape</em>.
    <p style="margin:.6em 0 0">“Everything at Once” is a tempting answer because it has even more romance. But it comes with a lot of action your friend doesn't want.
    Keep that one in mind. It's going to fool the computer later.</p>`,
  onAnswer: () => progress.done("predict"),
}, S);

/* ------------------------------------------------------------------ 2 WATCH */

videoCard($("video-1"), "02-vectors-matrices-1", { onWatched: () => progress.done("watch") });
videoCard($("video-2"), "02-vectors-matrices-2", {});

/* ------------------------------------------------------------------ 3 SEE: recommendation engine */

{
  const svg = $("match-plot");
  const f = frame(svg, { width: 470, height: 460, x: [-10, 10], y: [-10, 10], xTicks: 5, yTicks: 5, xLabel: "dislikes ←  action  → likes", yLabel: "dislikes ←  romance  → likes" });
  cross(f);
  const moviesL = f.layer("movies"), youL = f.layer("you");
  const you = S.get("you", [2, 8]);
  let mode = "dot";
  const labelAt = { "Rocket Chase": [-8, -10, "end"], "Paris in June": [-8, -4, "end"], "Everything at Once": [-4, -12, "end"], "Slow Tuesday": [2, 38, "start"] };
  const arrows = MOVIES.map((m) => {
    const a = arrow(moviesL, { color: "var(--ink-2)", width: 2.5 });
    a.set(f.sx(0), f.sy(0), f.sx(m.v[0]), f.sy(m.v[1]));
    const [dx, dy, anchor] = labelAt[m.name];
    el("text", { x: f.sx(m.v[0]) + dx, y: f.sy(m.v[1]) + dy, "text-anchor": anchor, style: "fill:var(--ink-2);font-size:12px" }, moviesL).textContent = m.name;
    return a;
  });
  const youArrow = arrow(youL, { color: "var(--model)", width: 5 });
  const handle = el("circle", { r: 11, class: "handle", style: "fill:var(--model);stroke:var(--panel);stroke-width:3" }, f.layer("handles", { top: true }));
  drag(svg, handle, (pt) => {
    you[0] = clampTo(f.sx.invert(pt.x), -10, 10, 1);
    you[1] = clampTo(f.sy.invert(pt.y), -10, 10, 1);
    update();
  });

  function update() {
    S.set("you", you);
    youArrow.set(f.sx(0), f.sy(0), f.sx(you[0]), f.sy(you[1]));
    handle.setAttribute("cx", f.sx(you[0])); handle.setAttribute("cy", f.sy(you[1]));
    $("you-val").textContent = pair(you);
    const byDot = MOVIES.map((m) => ({ ...m, s: dot(you, m.v) })), byCos = MOVIES.map((m) => ({ ...m, s: cos(you, m.v) }));
    const list = (mode === "dot" ? byDot : byCos).map((m, i) => ({ ...m, i })).sort((a, b) => b.s - a.s);
    const top = Math.max(...list.map((m) => Math.abs(m.s)), 1e-9);
    const scaleMax = mode === "dot" ? Math.max(top, 40) : 1;
    $("ranking").innerHTML = list.map((m, k) => `
      <div class="rank ${k === 0 && m.s > 0 ? "first" : ""}">
        <div class="row" style="justify-content:space-between;flex-wrap:nowrap"><strong>${m.name}</strong><span class="mono">${mode === "dot" ? num(m.s) : m.s.toFixed(2).replace("-", "−")}</span></div>
        <div class="track"><div style="width:${(Math.abs(m.s) / scaleMax) * 100}%;background:${m.s < 0 ? "var(--error)" : k === 0 ? "var(--best)" : "var(--model)"}"></div></div>
        <div class="small muted mono">${mode === "dot"
          ? `${inBrackets(you[0])} × ${m.v[0]} + ${inBrackets(you[1])} × ${m.v[1]}`
          : `${num(dot(you, m.v))} ÷ (${len(you).toFixed(2)} × ${len(m.v).toFixed(2)})`}</div>
      </div>`).join("");
    arrows.forEach((a, i) => a.color(i === list[0].i && list[0].s > 0 ? "var(--best)" : "var(--ink-2)"));
    if (list[0].name === "Rocket Chase" && list[0].s > list[1].s + 1e-9 && list[0].s > 0) mission("m1");
    if (dot(you, MOVIES[1].v) === 0 && len(you) >= 2) mission("m2");
    const bestOf = (l) => l.reduce((a, b) => (b.s > a.s ? b : a)).name;
    if (mode === "cos" && bestOf(byDot) !== bestOf(byCos)) mission("m3");
  }
  $("mode").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    mode = b.dataset.mode;
    $("mode").querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b));
    update();
  }));
  $("you-reset").addEventListener("click", () => { you[0] = 2; you[1] = 8; update(); });
  update();
}

/* ------------------------------------------------------------------ 3 SEE: adding arrows */

{
  const svg = $("add-plot");
  const f = frame(svg, { width: 470, height: 460, x: [0, 10], y: [0, 10], xTicks: 5, yTicks: 5, xLabel: "action", yLabel: "romance" });
  const a = [4, 1], b = [1, 3], L = f.layer("arrows"), H = f.layer("handles", { top: true });
  const star = Array.from({ length: 10 }, (_, i) => {
    const r = i % 2 ? 5 : 12, t = (i * Math.PI) / 5 - Math.PI / 2;
    return `${f.sx(7) + r * Math.cos(t)},${f.sy(6) + r * Math.sin(t)}`;
  }).join(" ");
  el("polygon", { points: star, style: "fill:var(--best)" }, L);
  const sumA = arrow(L, { color: "var(--best)", width: 5 });
  const aA = arrow(L, { color: "var(--model)", width: 4 }), bA = arrow(L, { color: "var(--param)", width: 4 });
  const mk = (color) => el("circle", { r: 10, class: "handle", style: `fill:${color};stroke:var(--panel);stroke-width:3` }, H);
  const ha = mk("var(--model)"), hb = mk("var(--param)");
  const put = (c, x, y) => { c.setAttribute("cx", f.sx(x)); c.setAttribute("cy", f.sy(y)); };
  drag(svg, ha, (pt) => { a[0] = clampTo(f.sx.invert(pt.x), 0, 10, 1); a[1] = clampTo(f.sy.invert(pt.y), 0, 10, 1); fit(); update(); });
  drag(svg, hb, (pt) => { b[0] = clampTo(f.sx.invert(pt.x) - a[0], 0, 10, 1); b[1] = clampTo(f.sy.invert(pt.y) - a[1], 0, 10, 1); fit(); update(); });
  const fit = () => { b[0] = Math.min(b[0], 10 - a[0]); b[1] = Math.min(b[1], 10 - a[1]); }; // keep the sum on the map
  function update() {
    const s = [a[0] + b[0], a[1] + b[1]];
    aA.set(f.sx(0), f.sy(0), f.sx(a[0]), f.sy(a[1]));
    bA.set(f.sx(a[0]), f.sy(a[1]), f.sx(s[0]), f.sy(s[1]));
    sumA.set(f.sx(0), f.sy(0), f.sx(s[0]), f.sy(s[1]));
    put(ha, ...a); put(hb, ...s);
    $("add-table").innerHTML = `<tr><th></th><th>action</th><th>romance</th></tr>
      <tr><td><b class="c-model">First friend</b></td><td>${a[0]}</td><td>${a[1]}</td></tr>
      <tr><td><b style="color:var(--param)">Second friend</b></td><td>${b[0]}</td><td>${b[1]}</td></tr>
      <tr><td><b style="color:var(--best)">Added together</b></td><td><b>${s[0]}</b></td><td><b>${s[1]}</b></td></tr>`;
    if (s[0] === 7 && s[1] === 6) mission("m4");
  }
  update();
}

/* ------------------------------------------------------------------ 3 SEE: pixel pad */

{
  const shape = (rows) => rows.join("").split("").map((c) => (c === "#" ? 1 : 0));
  const SHAPES = [
    { name: "a cross", v: shape(["#...#", ".#.#.", "..#..", ".#.#.", "#...#"]) },
    { name: "a circle", v: shape([".###.", "#...#", "#...#", "#...#", ".###."]) },
    { name: "the letter T", v: shape(["#####", "..#..", "..#..", "..#..", "..#.."]) },
  ];
  const mini = (v) => `<span class="mini">${v.map((x) => `<i class="${x ? "on" : ""}"></i>`).join("")}</span>`;
  const px = S.get("pad", Array(25).fill(0));
  const pad = $("pad");
  const cells = px.map((_, i) => {
    const b = document.createElement("button");
    b.setAttribute("aria-label", `row ${Math.floor(i / 5) + 1}, column ${(i % 5) + 1}`);
    pad.appendChild(b);
    return b;
  });
  let paint = null; // the value being painted while the pointer is held down
  let drawn = false; // only the learner's own drawing counts for the mission
  const setCell = (i, v) => { if (px[i] !== v) { px[i] = v; drawn = true; update(); } };
  cells.forEach((c, i) => {
    c.addEventListener("pointerdown", (e) => { e.preventDefault(); c.focus(); paint = px[i] ? 0 : 1; setCell(i, paint); });
    c.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setCell(i, px[i] ? 0 : 1); } });
  });
  pad.addEventListener("pointermove", (e) => {
    if (paint === null) return;
    const i = cells.indexOf(document.elementFromPoint(e.clientX, e.clientY));
    if (i >= 0) setCell(i, paint);
  });
  window.addEventListener("pointerup", () => (paint = null));
  $("pad-clear").addEventListener("click", () => { px.fill(0); update(); });
  $("pad-example").addEventListener("click", () => {
    const s = SHAPES[Math.floor(Math.random() * SHAPES.length)].v;
    s.forEach((v, i) => (px[i] = v));
    for (const i of [...Array(25).keys()].sort(() => Math.random() - 0.5).slice(0, 3)) px[i] = 1 - px[i];
    drawn = false;
    update();
  });
  function update() {
    S.set("pad", px);
    cells.forEach((c, i) => { c.classList.toggle("on", !!px[i]); c.setAttribute("aria-pressed", px[i] ? "true" : "false"); });
    $("pad-list").textContent = `(${px.join(", ")})`;
    const res = SHAPES.map((s) => ({ ...s, s: cos(px, s.v) })), order = [...res].sort((a, b) => b.s - a.s);
    $("pad-scores").innerHTML = res.map((r) => `<div class="rank ${r === order[0] && r.s > 0 ? "first" : ""}"><div class="row" style="flex-wrap:nowrap">${mini(r.v)}
      <div style="flex:1"><div class="row" style="justify-content:space-between"><strong>${r.name}</strong><span class="mono">${r.s.toFixed(2)}</span></div>
      <div class="track"><div style="width:${r.s * 100}%;background:${r === order[0] ? "var(--best)" : "var(--model)"}"></div></div></div></div></div>`).join("");
    const v = $("pad-verdict"), clear = order[0].s >= 0.75 && order[0].s - order[1].s > 0.12;
    v.className = `callout ${clear ? "good" : ""}`;
    v.innerHTML = !px.some(Boolean) ? "Draw something: click a square, or hold and drag."
      : clear ? `<strong>That's ${order[0].name}.</strong> It isn't perfect, but it points in nearly the same direction as the shape I know.`
      : "<strong>Not sure.</strong> No shape is clearly ahead. Keep drawing.";
    const exact = order[0].s > 0.999;
    if (clear && drawn && !exact) mission("m5");
  }
  update();
}

/* ------------------------------------------------------------------ 3 SEE: the matrix machine */

const HOUSE = [
  { pts: [[1.5, 1.9], [1.5, 2.6], [1.8, 2.6], [1.8, 1.6]], style: "fill:var(--best);fill-opacity:.55" },
  { pts: [[0, 0], [2, 0], [2, 1.5], [1, 2.4], [0, 1.5]], style: "fill:var(--best);fill-opacity:.3;stroke:var(--best);stroke-width:2.5" },
  { pts: [[0.3, 0], [0.8, 0], [0.8, 0.95], [0.3, 0.95]], style: "fill:var(--best)" },
];
const apply = (M, [x, y]) => [M[0] * x + M[1] * y, M[2] * x + M[3] * y]; // M = [a, b, c, d], rows first
const times = (A, B) => [A[0] * B[0] + A[1] * B[2], A[0] * B[1] + A[1] * B[3], A[2] * B[0] + A[3] * B[2], A[2] * B[1] + A[3] * B[3]];
const MACHINES = {
  "Do nothing": [1, 0, 0, 1], Wider: [2, 0, 0, 1], "Turn left": [0, -1, 1, 0], Lean: [1, 1, 0, 1], Mirror: [-1, 0, 0, 1], Squash: [1, 1, 0.5, 0.5],
};

/** A square map with a grid and a house; set(M) moves both. */
function space(svg, R, size) {
  const f = frame(svg, { width: size, height: size, x: [-R, R], y: [-R, R], margin: { top: 6, right: 6, bottom: 6, left: 6 } });
  svg.querySelectorAll("text").forEach((t) => t.remove());
  cross(f);
  const gridL = f.layer("grid"), ghost = f.layer("before"), houseL = f.layer("house");
  const P = (p) => `${f.sx(p[0]).toFixed(1)},${f.sy(p[1]).toFixed(1)}`;
  el("polygon", { points: HOUSE[1].pts.map(P).join(" "), style: "fill:none;stroke:var(--muted);stroke-dasharray:4 4;stroke-width:1.5" }, ghost);
  const lines = [];
  for (let k = -8; k <= 8; k++) {
    lines.push([[k, -8], [k, 8]], [[-8, k], [8, k]]);
  }
  const ls = lines.map(() => el("line", { style: "stroke:var(--model);stroke-opacity:.28;stroke-width:1" }, gridL));
  const hs = HOUSE.map((h) => el("polygon", { style: h.style }, houseL));
  return {
    f,
    set(M) {
      lines.forEach(([p, q], i) => {
        const a = apply(M, p), b = apply(M, q);
        ls[i].setAttribute("x1", f.sx(a[0])); ls[i].setAttribute("y1", f.sy(a[1])); ls[i].setAttribute("x2", f.sx(b[0])); ls[i].setAttribute("y2", f.sy(b[1]));
      });
      hs.forEach((h, i) => h.setAttribute("points", HOUSE[i].pts.map((p) => P(apply(M, p))).join(" ")));
    },
  };
}

{
  const svg = $("machine");
  const sp = space(svg, 4, 460), { f } = sp;
  let M = S.get("machine", [1, 0, 0, 1]), raf = 0;
  const arrowsL = f.layer("arrows"), H = f.layer("handles", { top: true });
  const r = arrow(arrowsL, { color: "var(--model)", width: 5 }), u = arrow(arrowsL, { color: "var(--param)", width: 5 });
  const mk = (color, name) => el("circle", { r: 11, class: "handle", style: `fill:${color};stroke:var(--panel);stroke-width:3`, "aria-label": name }, H);
  const hr = mk("var(--model)", "right arrow"), hu = mk("var(--param)", "up arrow");
  const move = (i) => (pt) => {
    cancelAnimationFrame(raf);
    M = [...M];
    M[i] = clampTo(f.sx.invert(pt.x), -3.5, 3.5, 0.25);
    M[i + 2] = clampTo(f.sy.invert(pt.y), -3.5, 3.5, 0.25);
    update();
  };
  drag(svg, hr, move(0)); drag(svg, hu, move(1));

  function draw(m) {
    sp.set(m);
    r.set(f.sx(0), f.sy(0), f.sx(m[0]), f.sy(m[2])); u.set(f.sx(0), f.sy(0), f.sx(m[1]), f.sy(m[3]));
    hr.setAttribute("cx", f.sx(m[0])); hr.setAttribute("cy", f.sy(m[2])); hu.setAttribute("cx", f.sx(m[1])); hu.setAttribute("cy", f.sy(m[3]));
  }
  function update() {
    S.set("machine", M);
    draw(M);
    ["a", "b", "c", "d"].forEach((k, i) => ($("mx-" + k).textContent = num(M[i], 2).replace(/(\.\d)0$/, "$1")));
    const det = M[0] * M[3] - M[1] * M[2], flat = Math.abs(det) < 1e-9;
    $("mx-area").textContent = flat ? "0 (flat!)" : `${num(Math.abs(det), 2)} ×`;
    $("mx-note").innerHTML = flat
      ? "<strong>Squashed flat.</strong> Different points now sit on the same spot, so there's no way back. The information is lost."
      : det < 0 ? "The house has been <strong>flipped over</strong>, like in a mirror." : Math.abs(det - 1) < 1e-9 ? "Same size as before." : det > 1 ? "Everything takes up more room." : "Everything has shrunk.";
    if (flat && M.some((x) => x !== 0)) mission("m7");
    if (M[3] <= -0.75 && Math.abs(M[1]) <= 0.5 && Math.abs(M[0]) >= 0.5 && Math.abs(M[2]) <= 0.5) mission("m6");
  }
  $("presets").innerHTML = Object.keys(MACHINES).map((k) => `<button data-m="${k}">${k}</button>`).join("");
  $("presets").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    const from = [...M], to = MACHINES[b.dataset.m], t0 = performance.now();
    cancelAnimationFrame(raf);
    M = [...to];
    update();
    const step = (now) => { // glide from the old machine to the new one
      const t = Math.min(1, (now - t0) / 700), e = t * t * (3 - 2 * t);
      draw(from.map((x, i) => x + (to[i] - x) * e));
      if (t < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }));
  update();
}

/* ------------------------------------------------------------------ 3 SEE: order */

{
  const names = ["Turn left", "Wider", "Lean", "Mirror"];
  const A = $("ord-a"), B = $("ord-b");
  [A, B].forEach((s) => (s.innerHTML = names.map((n) => `<option>${n}</option>`).join("")));
  B.value = "Wider";
  const s1 = space($("ord-1"), 5, 360), s2 = space($("ord-2"), 5, 360);
  const update = () => {
    const a = MACHINES[A.value], b = MACHINES[B.value], ab = times(b, a), ba = times(a, b); // the machine used first is written on the right
    s1.set(ab); s2.set(ba);
    $("ord-l1").textContent = `${A.value}, then ${B.value}`;
    $("ord-l2").textContent = `${B.value}, then ${A.value}`;
    const same = ab.every((x, i) => Math.abs(x - ba[i]) < 1e-9);
    $("ord-verdict").textContent = same ? "The same house" : "Not the same";
    $("ord-verdict").style.color = same ? "var(--best)" : "var(--error)";
    if (same && A.value !== B.value) mission("m8");
  };
  A.addEventListener("change", update); B.addEventListener("change", update);
  update();
}

/* ------------------------------------------------------------------ 4 MATHS */

{
  const t = $("mult");
  t.innerHTML = `<tr><th></th><th></th><th></th>${MOVIES.map((m, j) => `<th data-c="${j}">${m.name}<div class="mono">${m.v[0]}<br>${m.v[1]}</div></th>`).join("")}</tr>
    <tr class="sub"><td></td><td>action</td><td>romance</td>${MOVIES.map(() => "<td></td>").join("")}</tr>` +
    PEOPLE.map((p, i) => `<tr><th data-r="${i}">${p.name}</th><td class="mono" data-r="${i}">${p.v[0]}</td><td class="mono" data-r="${i}">${p.v[1]}</td>
      ${MOVIES.map((m, j) => `<td><button data-i="${i}" data-j="${j}">${dot(p.v, m.v)}</button></td>`).join("")}</tr>`).join("");
  const show = (i, j) => {
    const p = PEOPLE[i], m = MOVIES[j];
    t.querySelectorAll("[data-r]").forEach((c) => c.classList.toggle("hot", +c.dataset.r === i));
    t.querySelectorAll("[data-c]").forEach((c) => c.classList.toggle("hot", +c.dataset.c === j));
    t.querySelectorAll("button").forEach((b) => b.classList.toggle("hot", +b.dataset.i === i && +b.dataset.j === j));
    $("mult-how").innerHTML = `<strong>${p.name} and ${m.name}:</strong> <span class="mono">${p.v[0]} × ${m.v[0]} + ${p.v[1]} × ${m.v[1]} = ${p.v[0] * m.v[0]} + ${p.v[1] * m.v[1]} = <b>${dot(p.v, m.v)}</b></span>`;
  };
  t.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { show(+b.dataset.i, +b.dataset.j); progress.done("derive"); }));
  show(0, 1);
}
$("cos-show").addEventListener("click", () => {
  $("cos-answer").textContent = `76 ÷ (8.25 × 12.21) = 76 ÷ 100.73 ≈ ${cos([2, 8], [10, 7]).toFixed(2)}. Clearly less than 1.`;
});

{
  const sh = { r1: 3, c1: 2, r2: 2, c2: 4 };
  const box = $("shapes");
  const stepper = (k) => `<span class="stepper"><button data-k="${k}" data-d="-1" aria-label="less">−</button><b class="mono" id="sh-${k}"></b><button data-k="${k}" data-d="1" aria-label="more">+</button></span>`;
  box.innerHTML = `<div class="shape">${stepper("r1")}<span>by</span>${stepper("c1")}</div><div class="big">times</div><div class="shape">${stepper("r2")}<span>by</span>${stepper("c2")}</div>`;
  const update = () => {
    for (const k in sh) $("sh-" + k).textContent = sh[k];
    const ok = sh.c1 === sh.r2, n = $("shape-note");
    ["c1", "r2"].forEach((k) => ($("sh-" + k).style.color = ok ? "var(--best)" : "var(--error)"));
    n.className = `callout ${ok ? "good" : "warn"}`;
    n.innerHTML = ok
      ? `<strong>It fits.</strong> The middle numbers are both ${sh.c1}. The outside numbers give the answer's shape: <b>${sh.r1} by ${sh.c2}</b>.`
      : `<strong>It doesn't fit.</strong> Each row on the left has ${sh.c1} number${sh.c1 > 1 ? "s" : ""}, but each column on the right has ${sh.r2}. Some numbers have no partner. In Python this gives an error with the word <em>shape</em> or <em>mismatch</em> in it.`;
  };
  box.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { sh[b.dataset.k] = Math.min(9, Math.max(1, sh[b.dataset.k] + +b.dataset.d)); update(); }));
  update();
}

{
  const svg = $("sym-plot");
  const f = frame(svg, { width: 400, height: 390, x: [0, 8], y: [0, 8], xTicks: 4, yTicks: 4, xLabel: "action", yLabel: "romance" });
  const a = arrow(f.layer("va"), { color: "var(--model)", width: 5 }), b = arrow(f.layer("vb"), { color: "var(--ink)", width: 4 });
  a.set(f.sx(0), f.sy(0), f.sx(2), f.sy(8)); b.set(f.sx(0), f.sy(0), f.sx(1), f.sy(6));
  el("text", { x: f.sx(2) + 8, y: f.sy(7.4), style: "fill:var(--model);font-weight:700;font-size:15px" }, f.layer("va")).textContent = "a (you)";
  el("text", { x: f.sx(1) - 8, y: f.sy(6) - 6, "text-anchor": "end", style: "fill:var(--ink);font-weight:700;font-size:15px" }, f.layer("vb")).textContent = "b";
  const lenL = f.layer("len", { ghost: true });
  el("line", { x1: f.sx(0) + 12, y1: f.sy(0) - 3, x2: f.sx(2) + 12, y2: f.sy(8) - 3, style: "stroke:var(--best);stroke-width:3;stroke-dasharray:5 4" }, lenL);
  el("text", { x: f.sx(1) + 24, y: f.sy(3.6), style: "fill:var(--best);font-weight:700;font-size:15px" }, lenL).textContent = "8.25 long";
  const angL = f.layer("ang", { ghost: true }), R = 150, dir = (v) => { const l = len(v); return [f.sx(0) + (R * v[0]) / l, f.sy(0) - (R * v[1]) / l]; };
  const p = dir([2, 8]), q = dir([1, 6]);
  el("path", { d: `M${f.sx(0)},${f.sy(0)} L${p} A${R},${R} 0 0 0 ${q} Z`, style: "fill:var(--best);fill-opacity:.6;stroke:var(--best);stroke-width:2" }, angL);
  el("text", { x: p[0] + 12, y: p[1] + 4, style: "fill:var(--best);font-weight:700;font-size:15px" }, angL).textContent = "a tiny angle";
  linkHover($("math"), (n) => (n ? (svg.dataset.hl = n) : delete svg.dataset.hl));
}

/* ------------------------------------------------------------------ 5 BUILD WITH AI */

predict($("ask-predict"), {
  key: "ask",
  question: "You're about to ask Claude for a recommender. Which sentence prevents the sneakiest mistake?",
  options: ["“Make the code short and fast.”", "“Every list is in this order: action, romance.”", "“Use the newest version of Python.”"],
  correct: 1,
  explain: "A list like (1, 6) means nothing until you know the order. If the people are stored as (action, romance) and the movies as (romance, action), every sum still works, no error appears, and every recommendation is wrong. You're about to catch exactly that.",
}, S);

spotTheBug($("bugs"), {
  key: "scores",
  items: [
    { title: "Version 1", code: "movie  = (1, 6)\nscores = people * movie", test: "Result: a 3 by 2 grid\n 2  48\n 9   6\n 5  30", ok: false,
      why: "The shape gives it away: you expected 3 answers and got 6 numbers. The plain * multiplies the partners but never adds them up. It needed @." },
    { title: "Version 2", code: "movie  = (6, 1)\nscores = people @ movie", test: "Result: 3 numbers\n20  55  35", ok: false,
      why: "The shape is right, so a shape check alone isn't enough. But you should get 50, not 20. The movie's numbers are in the wrong order. Ana's 35 is right only by luck, because she likes both equally." },
    { title: "Version 3", code: "movie  = (1, 6)\nscores = people @ movie", test: "Result: 3 numbers\n50  15  35", ok: true,
      why: "Three numbers for three people, and they match the ones you worked out. Shape checked, one number checked by hand: that's a good reason to approve." },
  ],
  onComplete: () => progress.done("build"),
}, S);

predict($("judge-predict"), {
  key: "judge",
  question: "The code is correct. For you (2, 8), it puts “Everything at Once” first with 76, ahead of “Paris in June” with 50. What do you do?",
  options: ["Accept it. The code is correct, so the answer is right.", "Reject it. The code must have a bug.", "Ask what we really want. The sum is right, but it may be answering the wrong question."],
  correct: 2,
  explain: "Nothing is broken. The dot product rewards movies that have a lot of everything. If you want “my kind of movie”, ask for cosine similarity instead. Choosing how to measure a match is a decision about people, not about code, and that's why it stays with you.",
}, S);

/* ------------------------------------------------------------------ 6 BREAK */

predict($("break-predict"), {
  key: "minutes",
  question: "“Letters from Rome” is almost the same kind of movie as “Paris in June”, but 15 minutes longer. After adding minutes, will it still be the closest?",
  options: ["Yes, more information can only help", "No, the minutes will drown out everything else", "It depends on the computer"],
  correct: 1,
  explain: "Try it with the buttons below, and watch the last column.",
}, S);

{
  const F = [["Letters from Rome", 2, 7, 110], ["Slow Tuesday", 2, 1, 93], ["Rocket Chase", 9, 1, 97], ["Everything at Once", 10, 7, 150]];
  const T = [1, 6, 95], squeeze = (m) => ((m - 90) / 60) * 10; // 90 to 150 minutes becomes 0 to 10
  const show = (mode) => {
    $("feat-mode").querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.f === mode));
    const mins = (m) => (mode === "scaled" ? squeeze(m) : m);
    const rows = F.map(([n, a, r, m]) => {
      const d = [a - T[0], r - T[1], ...(mode === "two" ? [] : [mins(m) - mins(T[2])])];
      return { n, a, r, m, dist: len(d) };
    }).sort((x, y) => x.dist - y.dist);
    const cell = (m) => (mode === "two" ? "" : `<td>${num(mins(m))}</td>`);
    $("feat-table").innerHTML = `<tr><th>Movie</th><th>Action</th><th>Romance</th>${mode === "two" ? "" : `<th>${mode === "raw" ? "Minutes" : "Minutes, 0–10"}</th>`}<th>Distance</th></tr>
      <tr><td><b>Paris in June</b></td><td>${T[0]}</td><td>${T[1]}</td>${cell(T[2])}<td>–</td></tr>` +
      rows.map((x, i) => `<tr${i ? "" : ' style="background:var(--best-soft)"'}><td>${i ? x.n : `<b>${x.n}</b> ← closest`}</td><td>${x.a}</td><td>${x.r}</td>${cell(x.m)}<td>${x.dist.toFixed(1)}</td></tr>`).join("");
    const n = $("feat-note");
    n.className = `callout ${mode === "raw" ? "warn" : "good"}`;
    n.innerHTML = {
      two: "<strong>Sensible.</strong> Letters from Rome is the closest: little action, lots of romance.",
      raw: "<strong>Now it suggests Slow Tuesday</strong>, a movie with hardly any romance, only because it's about as long. The code is fine. The numbers we fed it are not.",
      scaled: "<strong>Fixed.</strong> The minutes still count, but no more than the other two. Letters from Rome is back in first place.",
    }[mode];
  };
  $("feat-mode").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { show(b.dataset.f); if (b.dataset.f !== "two") progress.done("break"); }));
  show("two");
}

/* ------------------------------------------------------------------ 7 CHECK */

quiz($("quiz"), {
  key: "check",
  questions: [
    { q: "Why do we turn movies, words and pictures into lists of numbers?", options: ["To save space on the disk", "Because a computer can only do arithmetic, so it needs numbers to compare things", "Because numbers are more exact than words"], correct: 1,
      why: "Comparing, matching and learning are all done with sums. Without numbers there's nothing to calculate." },
    { q: "What is the dot product of (3, 2) and (4, 5)?", options: ["14", "22", "(12, 10)", "60"], correct: 1,
      why: "3 × 4 = 12, and 2 × 5 = 10. Then add: 22. If you stopped at (12, 10), you forgot to add up, just like Version 1 in the code review." },
    { q: "Two arrows make a square corner. What is their dot product?", options: ["1", "0", "−1", "It depends on their lengths"], correct: 1,
      why: "Exactly 0, whatever their lengths. They have nothing in common." },
    { q: "You search a library for books about the same topic. Some are 50 pages, some 900. Which comparison should you use?", options: ["Dot product, so long books score higher", "Cosine similarity, so only the topic counts"], correct: 1,
      why: "A long book has more of every word, so it would win with the dot product. You care about the topic, which is the direction." },
    { q: "A 5 by 3 matrix is multiplied by a 3 by 2 matrix. What is the shape of the answer?", options: ["3 by 3", "5 by 2", "It doesn't work", "2 by 5"], correct: 1,
      why: "The middle numbers match (3 and 3), so it works. The outside numbers give the shape: 5 by 2." },
    { q: "The first column of a matrix is (0, 1) and the second is (−1, 0). What does it do?", options: ["Makes things wider", "Turns everything a quarter turn to the left", "Squashes everything flat"], correct: 1,
      why: "“Right” lands on “up”, and “up” lands on “left”. Every arrow turns a quarter turn to the left." },
    { q: "Claude gives you code that scores 200 people with 50 movies. What's a good first check?", options: ["That it ran without an error", "That the answer has the shape 200 by 50, and that one number matches your own sum", "That the code is short"], correct: 1,
      why: "The shape catches many mistakes, and one number by hand catches the rest, like features in the wrong order. Running without an error proves very little." },
  ],
  onComplete: () => progress.done("check"),
}, S);

teachBack($("teachback"), {
  moduleId: "02 (Vectors & matrices)",
  prompt: "A friend asks: <strong>“How does a streaming app know what I'd like, when it has never met me?”</strong> Explain it in a few sentences. Try to use the words <em>vector</em> and <em>dot product</em>. If you can, add why it needs a <em>matrix</em>. Then send it to Claude.",
}, S);

/* ------------------------------------------------------------------ 8 CARD */

const cardBtn = $("card-done");
const markCard = () => { cardBtn.disabled = true; };
if (progress.isDone("card")) markCard();
cardBtn.addEventListener("click", () => { progress.done("card"); markCard(); });
