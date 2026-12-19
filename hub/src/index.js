import { STAGES, MODULES } from "./modules.js";
import { STEPS, store } from "./lib/widgets.js";

const root = document.getElementById("stages");

function stepFraction(id) {
  const done = store(id).get("steps", {});
  return STEPS.filter(([s]) => done[s]).length / STEPS.length;
}

for (const stage of STAGES) {
  const mods = MODULES.filter((m) => m.stage === stage.id);
  const sec = document.createElement("section");
  sec.className = "stage";
  sec.innerHTML = `<div class="stage-head"><h2>Stage ${stage.id} · ${stage.title}</h2><span class="muted small">${stage.blurb}</span></div><div class="modules"></div>`;
  const grid = sec.querySelector(".modules");
  for (const m of mods) {
    const built = m.status !== "planned";
    const frac = built ? stepFraction(m.id) : 0;
    const badge = m.status === "done" ? "done" : built ? (frac > 0 ? `${Math.round(frac * 100)}%` : "ready") : "build on request";
    const a = document.createElement(built ? "a" : "div");
    a.className = `mod ${built ? m.status : "locked"}`;
    if (built) a.href = `/modules/${m.id}/`;
    a.innerHTML = `
      <span class="badge">${badge}</span>
      <div class="num">${String(m.num).padStart(2, "0")}</div>
      <div class="title">${m.title}</div>
      <div class="blurb">${m.blurb}</div>
      ${built ? `<div class="bar"><div style="width:${frac * 100}%"></div></div>` : ""}`;
    grid.appendChild(a);
  }
  root.appendChild(sec);
}

const next = MODULES.find((m) => m.status === "ready") || MODULES.find((m) => m.status === "planned");
document.getElementById("next-title").textContent = `Next up: ${String(next.num).padStart(2, "0")} · ${next.title}`;
document.getElementById("next-sub").textContent = next.blurb;
const link = document.getElementById("next-link");
if (next.status === "ready") link.href = `/modules/${next.id}/`;
else { link.textContent = "Ask Claude to build it"; link.removeAttribute("href"); }
