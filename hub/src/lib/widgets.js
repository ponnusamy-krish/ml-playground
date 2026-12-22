// Shared learning widgets: step progress, predict box, quiz, teach-back.
// Everything is saved in localStorage under "mlp:<moduleId>".

export const STEPS = [
  ["predict", "Predict"],
  ["watch", "Watch"],
  ["see", "See"],
  ["derive", "Maths"],
  ["build", "Build with AI"],
  ["break", "Break"],
  ["check", "Check"],
  ["card", "Card"],
];

export function store(moduleId) {
  const key = "mlp:" + moduleId;
  const read = () => {
    try { return JSON.parse(localStorage.getItem(key)) || {}; } catch { return {}; }
  };
  return {
    get: (k, d) => read()[k] ?? d,
    set: (k, v) => {
      const s = read(); s[k] = v;
      localStorage.setItem(key, JSON.stringify(s));
    },
    all: read,
  };
}

/** Step navigation pills in the top bar. Marks steps done and tracks the active section. */
export function stepProgress(moduleId, navEl) {
  const s = store(moduleId);
  const listeners = [];
  const render = () => {
    const done = s.get("steps", {});
    navEl.innerHTML = STEPS.map(([id, label], i) =>
      `<a href="#${id}" data-step="${id}" class="${done[id] ? "done" : ""}"><span class="dot"></span>${i + 1} ${label}</a>`
    ).join("");
  };
  render();

  const obs = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      navEl.querySelectorAll("a").forEach((a) => a.classList.toggle("active", a.dataset.step === e.target.id));
    }
  }, { rootMargin: "-40% 0px -55% 0px" });
  STEPS.forEach(([id]) => { const sec = document.getElementById(id); if (sec) obs.observe(sec); });

  return {
    done(step) {
      const d = s.get("steps", {});
      if (d[step]) return;
      d[step] = true;
      s.set("steps", d);
      render();
      listeners.forEach((f) => f(step));
    },
    isDone: (step) => !!s.get("steps", {})[step],
    onDone: (f) => listeners.push(f),
    store: s,
  };
}

/**
 * Predict box: the learner commits to an answer before seeing the explanation.
 * cfg: { key, question, options: [html], correct, explain: html | (picked) => html, onAnswer }
 */
export function predict(el, cfg, s) {
  el.classList.add("predict");
  el.innerHTML = `<div class="q">${cfg.question}</div><div class="choices"></div><div class="reveal-slot"></div>`;
  const choices = el.querySelector(".choices");
  const slot = el.querySelector(".reveal-slot");
  const buttons = cfg.options.map((opt, i) => {
    const b = document.createElement("button");
    b.className = "choice";
    b.innerHTML = opt;
    b.addEventListener("click", () => answer(i));
    choices.appendChild(b);
    return b;
  });
  function answer(i, silent = false) {
    buttons.forEach((b, j) => {
      b.disabled = true;
      b.classList.toggle("picked", j === i);
      if (j === cfg.correct) b.classList.add("right");
      else if (j === i) b.classList.add("wrong");
    });
    const ok = i === cfg.correct;
    const body = typeof cfg.explain === "function" ? cfg.explain(i) : cfg.explain;
    slot.innerHTML = `<div class="reveal callout ${ok ? "good" : "warn"}"><strong>${ok ? "Right." : "Not quite, and that's the point of guessing first."}</strong> ${body}</div>`;
    if (s) s.set("predict:" + cfg.key, i);
    cfg.onAnswer && cfg.onAnswer(i, ok, silent);
  }
  const prev = s?.get("predict:" + cfg.key);
  if (prev !== undefined) answer(prev, true);
}

/**
 * Quiz: several multiple-choice questions, each revealing a "why" after answering.
 * cfg: { key, questions: [{ q, options, correct, why }], onComplete(score, total) }
 */
export function quiz(el, cfg, s) {
  el.classList.add("quiz");
  const saved = s?.get("quiz:" + cfg.key, {}) || {};
  const answers = { ...saved };
  const scoreEl = document.createElement("div");
  scoreEl.className = "score";

  cfg.questions.forEach((item, qi) => {
    const box = document.createElement("div");
    box.className = "quiz-item";
    box.innerHTML = `<div class="q">${qi + 1}. ${item.q}</div><div class="choices"></div><div class="reveal-slot"></div>`;
    const ch = box.querySelector(".choices");
    const slot = box.querySelector(".reveal-slot");
    const btns = item.options.map((opt, i) => {
      const b = document.createElement("button");
      b.className = "choice";
      b.innerHTML = opt;
      b.addEventListener("click", () => pick(i));
      ch.appendChild(b);
      return b;
    });
    function pick(i) {
      answers[qi] = i;
      btns.forEach((b, j) => {
        b.disabled = true;
        if (j === item.correct) b.classList.add("right");
        else if (j === i) b.classList.add("wrong");
      });
      const ok = i === item.correct;
      slot.innerHTML = `<div class="reveal callout ${ok ? "good" : "warn"}">${item.why}</div>`;
      s?.set("quiz:" + cfg.key, answers);
      update();
    }
    el.appendChild(box);
    if (answers[qi] !== undefined) pick(answers[qi]);
  });

  const foot = document.createElement("div");
  foot.style.marginTop = "18px";
  foot.className = "row";
  const reset = document.createElement("button");
  reset.textContent = "Reset quiz";
  reset.addEventListener("click", () => { s?.set("quiz:" + cfg.key, {}); location.reload(); });
  foot.append(scoreEl, reset);
  scoreEl.style.marginRight = "auto";
  el.appendChild(foot);

  function update() {
    const n = Object.keys(answers).length;
    const right = Object.entries(answers).filter(([qi, a]) => cfg.questions[qi].correct === a).length;
    scoreEl.textContent = n < cfg.questions.length
      ? `${n} / ${cfg.questions.length} answered`
      : `Score: ${right} / ${cfg.questions.length}`;
    if (n === cfg.questions.length) {
      s?.set("score", { right, total: cfg.questions.length });
      cfg.onComplete && cfg.onComplete(right, cfg.questions.length);
    }
  }
  update();
}

/** Teach-back box: learner writes an explanation, copies a ready prompt for Claude. */
export function teachBack(el, cfg, s) {
  el.classList.add("teachback");
  const saved = s?.get("teachback", "") || "";
  el.innerHTML = `
    <p>${cfg.prompt}</p>
    <textarea placeholder="Write it in your own words. Rough is fine.">${saved.replace(/</g, "&lt;")}</textarea>
    <div class="row" style="margin-top:10px">
      <button class="primary">Copy for Claude</button>
      <span class="hint">Then paste it into your Claude Code chat. Claude will ask a few questions to find anything that is still unclear.</span>
    </div>`;
  const ta = el.querySelector("textarea");
  const btn = el.querySelector("button");
  ta.addEventListener("input", () => s?.set("teachback", ta.value));
  btn.addEventListener("click", async () => {
    const text = `Teach-back for module ${cfg.moduleId}. Here is my explanation:\n\n${ta.value.trim()}\n\nAsk me one simple question at a time to find what I haven't understood yet, then update progress.md.`;
    try { await navigator.clipboard.writeText(text); btn.textContent = "Copied ✓"; }
    catch { ta.select(); btn.textContent = "Select + Ctrl+C"; }
    setTimeout(() => (btn.textContent = "Copy for Claude"), 2000);
    cfg.onCopy && cfg.onCopy();
  });
}

/**
 * Lesson video: speed buttons, captions toggle, chapter list, "watched" detection.
 * Expects the markup from a module page's Watch section, and /videos/<videoId>.chapters.json.
 */
export async function lessonVideo(section, videoId, { onWatched } = {}) {
  const video = section.querySelector("video");
  const track = video.textTracks[0];
  if (track) track.mode = "hidden";
  section.querySelectorAll("[data-speed]").forEach((b) =>
    b.addEventListener("click", () => {
      video.playbackRate = +b.dataset.speed;
      section.querySelectorAll("[data-speed]").forEach((x) => x.classList.toggle("on", x === b));
    }));
  const cc = section.querySelector("#cc, [data-cc]");
  cc?.addEventListener("change", () => { if (video.textTracks[0]) video.textTracks[0].mode = cc.checked ? "showing" : "hidden"; });

  let fired = false;
  video.addEventListener("timeupdate", () => {
    if (!fired && video.duration && video.currentTime / video.duration > 0.9) { fired = true; onWatched && onWatched(); }
  });

  const box = section.querySelector(".chapters");
  try {
    const chapters = await (await fetch(`/videos/${videoId}.chapters.json`)).json();
    const fmt = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
    box.innerHTML = chapters.map((c, i) => `<button data-i="${i}"><span class="t">${fmt(c.start)}</span>${c.title}</button>`).join("");
    const btns = [...box.querySelectorAll("button")];
    btns.forEach((b) => b.addEventListener("click", () => { video.currentTime = chapters[+b.dataset.i].start + 0.05; video.play(); }));
    video.addEventListener("timeupdate", () => {
      let cur = 0;
      chapters.forEach((c, i) => { if (video.currentTime >= c.start) cur = i; });
      btns.forEach((b, i) => b.classList.toggle("now", i === cur));
    });
  } catch { box.remove(); }
}

/**
 * Code review: the learner approves or sends back each AI-written version, then sees why.
 * cfg: { key, items: [{ title, code, test, ok, why }], onComplete(right, total) }
 */
export function spotTheBug(el, cfg, s) {
  const key = "review:" + cfg.key;
  const answers = { ...(s?.get(key, {}) || {}) };
  el.className = "bugs";
  el.innerHTML = cfg.items.map((it, i) => `
    <div class="card bug" data-i="${i}">
      <strong>${it.title}</strong>
      <pre class="mono small"></pre>
      <div class="test mono small"></div>
      <div class="row"><button data-a="1">Approve</button><button data-a="0">Send it back</button></div>
      <div class="slot"></div>
    </div>`).join("");
  const boxes = [...el.querySelectorAll(".bug")];
  const show = (i) => {
    const it = cfg.items[i], box = boxes[i], right = answers[i] === it.ok;
    box.querySelectorAll("button").forEach((b) => {
      b.disabled = true;
      b.classList.toggle("picked", (b.dataset.a === "1") === answers[i]);
    });
    box.querySelector(".slot").innerHTML = `<div class="reveal callout ${right ? "good" : "warn"}"><strong>${right ? "Good call." : it.ok ? "This one was fine." : "This one has a mistake."}</strong> ${it.why}</div>`;
  };
  const finish = () => {
    if (Object.keys(answers).length < cfg.items.length) return;
    cfg.onComplete && cfg.onComplete(cfg.items.filter((it, i) => answers[i] === it.ok).length, cfg.items.length);
  };
  boxes.forEach((box, i) => {
    box.querySelector("pre").textContent = cfg.items[i].code;
    box.querySelector(".test").textContent = cfg.items[i].test;
    box.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      answers[i] = b.dataset.a === "1";
      s?.set(key, answers);
      show(i); finish();
    }));
    if (answers[i] !== undefined) show(i);
  });
  finish();
}

/** Build a complete video player (speed, captions, chapters) inside el. Files come from /videos/<videoId>.* */
export function videoCard(el, videoId, opts = {}) {
  el.className = "card video-card";
  el.innerHTML = `
    <video controls preload="metadata" playsinline poster="/videos/${videoId}.jpg">
      <source src="/videos/${videoId}.mp4" type="video/mp4">
      <track kind="captions" src="/videos/${videoId}.vtt" srclang="en" label="English">
    </video>
    <div class="row video-tools">
      <span class="small muted">Speed</span>
      <button data-speed="0.75">0.75×</button><button data-speed="1" class="on">1×</button><button data-speed="1.25">1.25×</button>
      <label class="toggle small" style="margin-left:12px"><input type="checkbox" data-cc> captions</label>
    </div>
    <div class="chapters"></div>`;
  return lessonVideo(el, videoId, opts);
}

/**
 * Missions: small goals that tick themselves off. Returns done(id).
 * onChange(count) runs with the number of finished missions, also on page load.
 */
export function missions(s, ids, onChange) {
  const finished = new Set(ids.filter((id) => s.get(id)));
  const paint = (id) => document.getElementById(id).classList.add("done");
  finished.forEach(paint);
  if (finished.size) onChange?.(finished.size);
  return (id) => {
    if (finished.has(id)) return;
    finished.add(id); s.set(id, true); paint(id);
    onChange?.(finished.size);
  };
}

/** Copy-to-clipboard for any button with data-copy="text", or data-copy-from="element id". */
export function wireCopyButtons(root = document) {
  root.querySelectorAll("[data-copy], [data-copy-from]").forEach((b) => {
    b.addEventListener("click", async () => {
      const old = b.textContent;
      try { await navigator.clipboard.writeText(b.dataset.copy ?? document.getElementById(b.dataset.copyFrom).textContent); b.textContent = "Copied ✓"; }
      catch { b.textContent = "Copy failed"; }
      setTimeout(() => (b.textContent = old), 1600);
    });
  });
}
