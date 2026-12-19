// Maths rendering with hover-links to plots.
// In TeX, wrap a term as \htmlClass{hl-res}{r_i}. Hovering it calls onHover("res"),
// leaving calls onHover(null). Plots react by setting data-hl="res" on their <svg>.
import katex from "katex";
import "katex/dist/katex.min.css";

const opts = { throwOnError: false, trust: (ctx) => ctx.command === "\\htmlClass", strict: false };

export function tex(src, display = false) {
  return katex.renderToString(src, { ...opts, displayMode: display });
}

/** Render every element with data-tex (inline) or data-tex-display (block) inside root. */
export function renderAll(root = document) {
  root.querySelectorAll("[data-tex]").forEach((el) => {
    el.innerHTML = tex(el.dataset.tex, false);
  });
  root.querySelectorAll("[data-tex-display]").forEach((el) => {
    el.innerHTML = tex(el.dataset.texDisplay, true);
  });
}

/** Wire hover on every .hl-<name> element inside root. */
export function linkHover(root, onHover) {
  root.querySelectorAll('[class*="hl-"]').forEach((el) => {
    const name = [...el.classList].find((c) => c.startsWith("hl-"))?.slice(3);
    if (!name) return;
    el.addEventListener("mouseenter", () => onHover(name));
    el.addEventListener("mouseleave", () => onHover(null));
    el.addEventListener("touchstart", () => onHover(name), { passive: true });
  });
}
