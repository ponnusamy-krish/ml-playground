# ML Playground

Learn machine learning from complete beginner to advanced: see it, understand why, then direct AI to build it.
No coding or maths background needed.
Roadmap: [PLAN.md](PLAN.md) · Where you are: [progress.md](progress.md) · Tutor rules: [CLAUDE.md](CLAUDE.md)

## Start

```powershell
npm run dev --prefix hub                  # the hub: http://localhost:5173
uv run marimo edit modules --port 2718 --watch    # notebooks: http://localhost:2718
uv run python lib/gpu_check.py            # GPU smoke test
```

First time on a new machine: `uv sync` and `npm install --prefix hub`.
