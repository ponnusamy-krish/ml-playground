"""Turn a video's script.md into narration audio with Chatterbox.

Usage (from the playground root):
    uv run --project videos/tts python videos/tts/narrate.py videos/01-what-is-learning

script.md format:
    # Title                      (ignored)
    ## segment-id                (starts a segment; the scene refers to it by this id)
    Narration text. One or more sentences.
    [pause 3]                    (silence, in seconds: for "pause and predict" moments)
    > note for the animator      (ignored)

Writes, inside <video dir>/build/:
    audio/<segment-id>.wav       one file per segment
    narration.json               durations and per-sentence timings (the scene syncs to these)
Sentences are cached by content, so editing one line only re-voices that line.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

# A calm, neutral delivery. exaggeration < 0.5 = less dramatic; lower temperature = steadier.
VOICE = {"exaggeration": 0.4, "cfg_weight": 0.3, "temperature": 0.7}
GAP_SENTENCE = 0.45   # seconds of silence between sentences
SEED = 1234
# Pace: letters spoken per second. ~12.5 is a calm teaching pace (about 145 words/min).
# Faster takes are slowed with ffmpeg's pitch-preserving atempo filter, never by more than MIN_TEMPO.
TARGET_LPS = 12.5
MIN_TEMPO = 0.78


def spoken_letters(text):
    """Rough length of what is said: letters, plus ~4 per digit (625 = 'six two five'-ish)."""
    return len(re.findall(r"[A-Za-z]", text)) + 4 * len(re.findall(r"\d", text))


def slow_down(wav, sr, tempo):
    """Time-stretch with ffmpeg atempo (keeps pitch)."""
    import subprocess

    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
         "-filter:a", f"atempo={tempo:.4f}", "-f", "f32le", "pipe:1"],
        input=wav.astype(np.float32).tobytes(), capture_output=True, check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def parse_script(path: Path):
    segments, cur = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            cur = {"id": line[3:].split(":")[0].strip(), "items": []}
            segments.append(cur)
        elif not line or line.startswith("# ") or line.startswith(">") or cur is None:
            continue
        elif m := re.fullmatch(r"\[pause\s+([\d.]+)\]", line):
            cur["items"].append(("pause", float(m.group(1))))
        else:
            for s in re.split(r"(?<=[.!?])\s+", line):
                if s.strip():
                    cur["items"].append(("say", s.strip()))
    return segments


def trim(wav: np.ndarray, sr: int, thresh=0.01, pad=0.04):
    """Cut leading/trailing near-silence, keeping a small pad."""
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    a = max(0, idx[0] - int(pad * sr))
    b = min(len(wav), idx[-1] + int(pad * sr))
    return wav[a:b]


_NUM = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
        "eight": "8", "nine": "9", "ten": "10", "twelve": "12", "twenty": "20", "hundred": "100"}


def _words(s):
    ws = re.findall(r"[a-z0-9]+", s.lower())
    return [_NUM.get(w, w) for w in ws]


class Checker:
    """Transcribes a take with Whisper and scores it against the intended text."""

    def __init__(self):
        import torch
        from transformers import pipeline

        self.asr = pipeline("automatic-speech-recognition", model="openai/whisper-small.en",
                            device=0 if torch.cuda.is_available() else -1)

    def score(self, wav, sr, text):
        import difflib

        heard = self.asr({"raw": wav, "sampling_rate": sr})["text"]
        a, b = _words(text), _words(heard)
        sim = difflib.SequenceMatcher(None, a, b).ratio()
        lps = spoken_letters(text) / max(0.1, len(wav) / sr)
        ok = sim >= 0.8 and 6 <= lps <= 22   # outside this range = clipped, stalled or garbled
        return ok, sim, lps, heard


def main(video_dir: Path):
    script = video_dir / "script.md"
    build = video_dir / "build"
    cache = build / "tts_cache"
    (build / "audio").mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    segments = parse_script(script)

    model = None
    checker = None
    flagged = []
    sr = 24000
    out = {"segments": {}}
    for seg in segments:
        pieces, sentences, t = [], [], 0.0
        for kind, val in seg["items"]:
            if kind == "pause":
                n = int(val * sr)
                pieces.append(np.zeros(n, dtype=np.float32))
                sentences.append({"text": "", "start": round(t, 3), "end": round(t + val, 3), "pause": True})
                t += val
                continue
            key = hashlib.sha1(json.dumps([val, VOICE, SEED, TARGET_LPS]).encode()).hexdigest()[:16]
            f = cache / f"{key}.wav"
            if not f.exists():
                if model is None:
                    import torch
                    from chatterbox.tts import ChatterboxTTS

                    dev = "cuda" if torch.cuda.is_available() else "cpu"
                    print(f"Loading Chatterbox on {dev}...", flush=True)
                    model = ChatterboxTTS.from_pretrained(device=dev)
                    sr = model.sr
                import torch

                if checker is None:
                    checker = Checker()
                print(f"  voicing: {val[:70]}", flush=True)
                best = None
                for attempt in range(4):  # retry clipped / garbled / rushed takes with new seeds
                    torch.manual_seed(SEED + attempt)
                    wav = model.generate(val, **VOICE).squeeze(0).cpu().numpy().astype(np.float32)
                    wav = trim(wav, model.sr)
                    ok, sim, lps, heard = checker.score(wav, model.sr, val)
                    if ok or best is None or sim > best[1]:
                        best = (wav, sim, lps)
                    if ok:
                        break
                    print(f"    retake {attempt + 1}: match {sim:.2f}, {lps:.1f} letters/s, heard: {heard.strip()[:70]}", flush=True)
                else:
                    flagged.append(val)
                wav, _, lps = best
                tempo = max(MIN_TEMPO, min(1.0, TARGET_LPS / lps))
                if tempo < 0.98:
                    wav = slow_down(wav, model.sr, tempo)
                sf.write(f, wav, model.sr)
            wav, sr = sf.read(f, dtype="float32")
            if pieces and not sentences[-1].get("pause"):
                pieces.append(np.zeros(int(GAP_SENTENCE * sr), dtype=np.float32))
                t += GAP_SENTENCE
            dur = len(wav) / sr
            sentences.append({"text": val, "start": round(t, 3), "end": round(t + dur, 3)})
            pieces.append(wav)
            t += dur
        audio = np.concatenate(pieces) if pieces else np.zeros(1, dtype=np.float32)
        sf.write(build / "audio" / f"{seg['id']}.wav", audio, sr)
        out["segments"][seg["id"]] = {"duration": round(len(audio) / sr, 3), "sentences": sentences}
        print(f"[{seg['id']}] {len(audio) / sr:5.1f} s, {len([s for s in sentences if not s.get('pause')])} sentences", flush=True)

    out["sample_rate"] = sr
    out["order"] = [s["id"] for s in segments]
    (build / "narration.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    total = sum(s["duration"] for s in out["segments"].values())
    print(f"Narration total: {total / 60:.1f} min of speech and pauses")
    if flagged:
        print("CHECK BY EAR (no take passed the automatic check):")
        for s in flagged:
            print("  -", s)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
