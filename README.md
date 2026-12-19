# ML Playground

Learn machine learning from novice to advanced: see it, derive it, build it.
Roadmap: [PLAN.md](PLAN.md) · Where you are: [progress.md](progress.md) · Tutor rules: [CLAUDE.md](CLAUDE.md)

## Start

```powershell
npm run dev --prefix hub                  # the hub: http://localhost:5173
uv run marimo edit modules --port 2718    # notebooks: http://localhost:2718
uv run python lib/gpu_check.py            # GPU smoke test
```

First time on a new machine: `uv sync` and `npm install --prefix hub`.
