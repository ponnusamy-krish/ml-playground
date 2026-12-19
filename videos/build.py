"""Build a narrated lesson video end to end.

    uv run python videos/build.py 01-what-is-learning            # voice + render 1080p + mux
    uv run python videos/build.py 01-what-is-learning --preview  # 480p, fast, for checking layout
    uv run python videos/build.py 01-what-is-learning --skip-voice

Steps:
 1. narrate  : script.md → build/audio/*.wav + narration.json   (Chatterbox, separate env videos/tts)
 2. render   : scene.py (class Lesson) → silent video + build/timeline.json (when each segment started)
 3. mix      : place each segment's audio at its start time → one narration track, loudness-normalised
 4. mux      : video + narration → hub/public/videos/<id>.mp4, plus <id>.vtt captions and <id>.jpg poster
"""

import argparse
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"
OUT = ROOT / "hub" / "public" / "videos"


def run(cmd, **kw):
    print(">>", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT, **kw)


def read_wav(path):
    with wave.open(str(path)) as w:
        sr, n, width = w.getframerate(), w.getnframes(), w.getsampwidth()
        raw = w.readframes(n)
    if width == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    else:  # soundfile writes float WAVs as 32-bit PCM by default
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2**31
    return data, sr


def write_wav(path, data, sr):
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def vtt_time(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id")
    ap.add_argument("--preview", action="store_true", help="low quality, quick render")
    ap.add_argument("--skip-voice", action="store_true")
    args = ap.parse_args()

    vdir = VIDEOS / args.video_id
    build = vdir / "build"
    build.mkdir(parents=True, exist_ok=True)

    # 1. narration (separate Python env: see videos/tts/pyproject.toml)
    if not args.skip_voice:
        run(["uv", "run", "--project", VIDEOS / "tts", "python", VIDEOS / "tts" / "narrate.py", vdir])

    # 2. render
    quality = ["-ql"] if args.preview else ["-r", "1920,1080", "--fps", "30"]
    media = build / "media"
    run([sys.executable, "-m", "manim", "render", *quality, "--disable_caching",
         "--media_dir", media, "-o", "lesson", vdir / "scene.py", "Lesson"],
        env={**__import__("os").environ, "PYTHONPATH": str(VIDEOS)})
    silent = next(media.rglob("lesson.mp4"))

    # 3. mix narration at the times the scene recorded
    nar = json.loads((build / "narration.json").read_text(encoding="utf-8"))
    tl = json.loads((build / "timeline.json").read_text(encoding="utf-8"))
    sr = nar["sample_rate"]
    track = np.zeros(int((tl["end"] + 1) * sr), dtype=np.float32)
    for entry in tl["timeline"]:
        clip, csr = read_wav(build / "audio" / f"{entry['id']}.wav")
        assert csr == sr
        a = int(entry["start"] * sr)
        track[a:a + len(clip)] += clip[: len(track) - a]
    write_wav(build / "narration_full.wav", track, sr)

    # 4. mux (+ loudness normalisation to a podcast-like -16 LUFS)
    OUT.mkdir(parents=True, exist_ok=True)
    suffix = "-preview" if args.preview else ""
    final = OUT / f"{args.video_id}{suffix}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", build / "narration_full.wav",
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", final])

    # captions: one cue per sentence
    cues = ["WEBVTT", ""]
    for entry in tl["timeline"]:
        for s in nar["segments"][entry["id"]]["sentences"]:
            if s.get("pause") or not s["text"]:
                continue
            a, b = entry["start"] + s["start"], entry["start"] + s["end"]
            cues += [f"{vtt_time(a)} --> {vtt_time(b)}", s["text"], ""]
    (OUT / f"{args.video_id}{suffix}.vtt").write_text("\n".join(cues), encoding="utf-8")

    # chapters: "## id: Title" headings in script.md, at the times the scene recorded
    titles = {}
    for line in (vdir / "script.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            sid, _, title = line[3:].partition(":")
            titles[sid.strip()] = title.strip() or sid.strip()
    chapters = [{"id": e["id"], "title": titles.get(e["id"], e["id"]), "start": e["start"]} for e in tl["timeline"]]
    (OUT / f"{args.video_id}{suffix}.chapters.json").write_text(json.dumps(chapters, indent=1), encoding="utf-8")

    # poster frame: the title card
    run(["ffmpeg", "-y", "-v", "error", "-ss", "2.5", "-i", final, "-frames:v", "1", "-q:v", "3",
         OUT / f"{args.video_id}{suffix}.jpg"])

    mins = tl["end"] / 60
    print(f"\nDone: {final.relative_to(ROOT)}  ({mins:.1f} min)"
          + ("   NOTE: timings were estimated, narration missing" if tl.get("estimated") else ""))


if __name__ == "__main__":
    main()
