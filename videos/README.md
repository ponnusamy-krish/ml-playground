# Lesson videos

Narrated, animated explainers (Manim + Chatterbox), one per module, under 6 minutes.
Design rules: [docs/how-we-teach.md](../docs/how-we-teach.md).

```
videos/
├── kit.py                  shared Manim toolkit: palette, NarratedScene (sentence-level sync), countdown
├── build.py                voice → render → mix → mux → hub/public/videos/<id>.{mp4,vtt,jpg,chapters.json}
├── tts/                    separate uv env (Python 3.14 + CUDA torch) for Chatterbox
│   └── narrate.py          script.md → audio, with Whisper check + retakes and pace control
└── <module-id>/
    ├── script.md           narration: "## id: Chapter title" blocks, one sentence per line, [pause N]
    └── scene.py            class Lesson(NarratedScene): animation, synced with self.until(k)
```

## Make or update a video

```powershell
uv run python videos/build.py 01-what-is-learning --preview   # quick 480p check
uv run python videos/build.py 01-what-is-learning             # final 1080p30
```

First run on a machine: `uv sync --project videos/tts` (downloads Chatterbox and Whisper models).

- Edit a sentence in `script.md` → only that sentence is re-voiced (cached by content).
- Animation only → add `--skip-voice`.
- `narrate.py` transcribes every take with Whisper; clipped or garbled takes are redone with a new seed,
  anything that still fails is listed under "CHECK BY EAR".
- Pace is evened out to about 12.5 letters/s (a calm teaching pace) with ffmpeg `atempo`.

## Voice settings

`videos/tts/narrate.py`: Chatterbox built-in voice, `exaggeration=0.4` (neutral), `cfg_weight=0.3`
(slower, steadier), `temperature=0.7`. To use a different voice, pass `audio_prompt_path=` a ~10 s
clean WAV of the voice you want (only a voice you have the right to use).
