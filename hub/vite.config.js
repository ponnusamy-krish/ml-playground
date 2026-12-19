import { defineConfig } from "vite";
import { readdirSync, existsSync } from "node:fs";
import { resolve } from "node:path";

// Every hub/modules/<id>/index.html becomes its own page.
const modulesDir = resolve(import.meta.dirname, "modules");
const pages = { main: resolve(import.meta.dirname, "index.html") };
if (existsSync(modulesDir)) {
  for (const id of readdirSync(modulesDir)) {
    const html = resolve(modulesDir, id, "index.html");
    if (existsSync(html)) pages[id] = html;
  }
}

export default defineConfig({
  build: { rollupOptions: { input: pages } },
  server: { port: 5173 },
});
