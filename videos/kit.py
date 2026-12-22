"""Shared Manim toolkit for playground videos.

- PALETTE: the same colour code as the hub (blue model, orange error, green best, purple knobs).
- NarratedScene: syncs animations to Chatterbox narration, sentence by sentence.

In a scene:

    class Lesson(NarratedScene):
        def construct(self):
            with self.segment("hook"):           # a "## hook" block in script.md
                self.play(Write(title))          # starts with the first sentence
                self.until(1)                    # wait for sentence 1 (0-based, pauses not counted)
                self.play(FadeIn(thing), run_time=self.dur(1))
            # leaving the block waits until the narration for "hook" is finished

Run without narration (no build/narration.json) and durations are estimated from word counts,
so you can preview the animation before voicing it.
"""

import inspect
import json
import os
import re
from contextlib import contextmanager
from pathlib import Path

from manim import (
    BOLD, DOWN, LEFT, ORIGIN, RIGHT, TAU, UP, Arc, Arrow, Circle, Create, FadeIn, FadeOut, Indicate, Line,
    RoundedRectangle, Scene, Text, ValueTracker, VGroup, always_redraw, config, linear,
)

# Hub dark-theme colours, so videos and the playground speak the same visual language.
PALETTE = {
    "bg": "#131315",
    "ink": "#ececef",
    "muted": "#7d7d86",
    "grid": "#2f2f35",
    "model": "#6b9bff",
    "error": "#ff8a4c",
    "best": "#3fcf7c",
    "param": "#a98bff",
    "data": "#ececef",
}
FONT = "Segoe UI"
SEGMENT_GAP = 0.5  # seconds of breathing room after each segment

config.background_color = PALETTE["bg"]


def T(text, size=32, color=None, weight="NORMAL", **kw):
    """Text in the house font."""
    return Text(text, font=FONT, font_size=size, color=color or PALETTE["ink"], weight=weight, **kw)


def _estimate(script_path: Path):
    """Rough timings from word counts (2.6 words/s) for previewing without audio."""
    segs, cur = {}, None
    for raw in script_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## "):
            cur = line[3:].split(":")[0].strip()
            segs[cur] = {"sentences": [], "t": 0.0}
        elif not line or line.startswith(("# ", ">")) or cur is None:
            continue
        elif m := re.fullmatch(r"\[pause\s+([\d.]+)\]", line):
            s = segs[cur]
            s["sentences"].append({"text": "", "start": s["t"], "end": s["t"] + float(m.group(1)), "pause": True})
            s["t"] += float(m.group(1))
        else:
            for sent in re.split(r"(?<=[.!?])\s+", line):
                s = segs[cur]
                d = max(1.0, len(sent.split()) / 2.6)
                s["sentences"].append({"text": sent, "start": s["t"], "end": s["t"] + d})
                s["t"] += d + 0.35
    return {k: {"duration": v["t"], "sentences": v["sentences"]} for k, v in segs.items()}


class NarratedScene(Scene):
    # Optional: groups of method names, in order. Lets build.py render the groups at the same time.
    PARTS = None

    def prepare(self):
        """Set up shared objects (no animation). Runs before any part."""

    def construct(self):
        """Run every part, or only VIDEO_PART: earlier parts are fast-forwarded to reach the right state."""
        self.prepare()
        only = os.environ.get("VIDEO_PART")
        for i, group in enumerate(self.PARTS):
            active = only is None or int(only) == i
            if only is not None:
                if i > int(only):
                    break
                self.next_section(skip_animations=not active)
                if active:
                    self.t0, self.timeline = self.now, []
            self.active = active
            for name in group:
                getattr(self, name)()

    def setup(self):
        self.video_dir = Path(inspect.getfile(type(self))).resolve().parent
        self.build_dir = self.video_dir / "build"
        nar = self.build_dir / "narration.json"
        if nar.exists():
            self.narration = json.loads(nar.read_text(encoding="utf-8"))["segments"]
            self.estimated = False
        else:
            self.narration = _estimate(self.video_dir / "script.md")
            self.estimated = True
        self.timeline = []
        self.t0 = 0.0        # clock time at which this render's first frame happens
        self.active = True   # False while fast-forwarding
        self._seg = None

    # ---- timing ---------------------------------------------------------------
    @property
    def now(self):
        return self.renderer.time

    @contextmanager
    def segment(self, seg_id):
        info = self.narration[seg_id]
        start = self.now
        self.timeline.append({"id": seg_id, "start": round(start - self.t0, 3)})
        spoken = [s for s in info["sentences"] if not s.get("pause")]
        pauses = [s for s in info["sentences"] if s.get("pause")]
        self._seg = {"id": seg_id, "start": start, "info": info, "spoken": spoken, "pauses": pauses}
        yield
        self._check_late("segment end", start + info["duration"] + SEGMENT_GAP)
        self.wait_until(start + info["duration"] + SEGMENT_GAP)
        self._seg = None

    def wait_until(self, t):
        if t - self.now > 1 / config.frame_rate:
            self.wait(t - self.now)

    def _check_late(self, what, t):
        """Report when the picture has fallen behind the voice (animations too long)."""
        if self.active and self.now - t > 0.25:
            print(f"LATE {self.now - t:.1f}s: [{self._seg['id']}] {what}", flush=True)

    def until(self, k, offset=0.0):
        """Wait until spoken sentence k (0-based) of the current segment starts."""
        s = self._seg["spoken"][k]
        self._check_late(f"sentence {k}", self._seg["start"] + s["start"] + offset)
        self.wait_until(self._seg["start"] + s["start"] + offset)

    def until_pause(self, j=0):
        self.wait_until(self._seg["start"] + self._seg["pauses"][j]["start"])

    def dur(self, k, min_time=0.3):
        """Duration of spoken sentence k: use as run_time to animate 'while it is said'."""
        s = self._seg["spoken"][k]
        return max(min_time, s["end"] - s["start"])

    def left(self):
        """Seconds of narration left in the current segment."""
        return max(0.3, self._seg["start"] + self._seg["info"]["duration"] - self.now)

    # ---- pause-and-predict ------------------------------------------------------
    def countdown(self, seconds, position=ORIGIN, radius=0.5):
        """A ring that empties over `seconds` (play it during a [pause N])."""
        t = ValueTracker(1.0)
        ring_bg = Circle(radius=radius, stroke_color=PALETTE["grid"], stroke_width=8).move_to(position)
        ring = always_redraw(lambda: Arc(radius=radius, start_angle=TAU / 4, angle=TAU * max(t.get_value(), 1e-3),
                                         stroke_color=PALETTE["param"], stroke_width=8).move_arc_center_to(position))
        label = T("pause & think", 20, PALETTE["muted"]).next_to(ring_bg, DOWN, buff=0.25)
        self.play(FadeIn(ring_bg), FadeIn(ring), FadeIn(label), run_time=0.3)
        self.play(t.animate.set_value(0), run_time=max(0.5, seconds - 0.6), rate_func=linear)
        self.play(FadeOut(VGroup(ring_bg, label)), FadeOut(ring), run_time=0.3)

    def tear_down(self):
        self.build_dir.mkdir(parents=True, exist_ok=True)
        part = os.environ.get("VIDEO_PART")
        name = "timeline.json" if part is None else f"timeline.{part}.json"
        (self.build_dir / name).write_text(
            json.dumps({"timeline": self.timeline, "end": round(self.now - self.t0, 3), "estimated": self.estimated}, indent=1),
            encoding="utf-8",
        )
        super().tear_down()


# ---- pieces shared by the lesson scenes (Module 02 onwards) ----------------------------

def box(text, sub=None, color=None, width=3.3, height=1.5, size=30):
    """A labelled rounded box."""
    color = color or PALETTE["muted"]
    r = RoundedRectangle(corner_radius=0.2, width=width, height=height, stroke_color=color, stroke_width=3).set_fill(PALETTE["bg"], 1)
    t = T(text, size, color if color != PALETTE["muted"] else PALETTE["ink"], weight=BOLD)
    inner = VGroup(t, T(sub, 21, PALETTE["muted"])).arrange(DOWN, buff=0.15) if sub else t
    if inner.width > width - 0.3:
        inner.scale_to_fit_width(width - 0.3)
    return VGroup(r, inner.move_to(r))


def arrow_between(a, b):
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=PALETTE["muted"], stroke_width=5, max_tip_length_to_length_ratio=0.3)


def person(color, s=1.0):
    head = Circle(0.26).shift(UP * 0.42)
    body = Arc(radius=0.48, start_angle=0, angle=TAU / 2).shift(DOWN * 0.42)
    body.add_line_to(body.get_start())
    return VGroup(head, body).set_fill(color, 1).set_stroke(width=0).scale(s)


class NumGrid(VGroup):
    """A grid of numbers in brackets. g.cell[r][c] is a number, g.row(r) and g.col(c) are groups."""

    def __init__(self, rows, size=40, dx=0.95, dy=0.72, color=None, bold=False, **kw):
        super().__init__(**kw)
        self.cell = [[T(str(v).replace("-", "\u2212"), size, color, weight=BOLD if bold else "NORMAL").move_to([c * dx, -r * dy, 0])
                      for c, v in enumerate(row)] for r, row in enumerate(rows)]
        self.nums = VGroup(*[m for row in self.cell for m in row])
        w, h = (len(rows[0]) - 1) * dx, (len(rows) - 1) * dy
        x0, x1, y0, y1 = -0.55, w + 0.55, 0.42, -h - 0.42
        def bracket(x, d):
            return VGroup(Line([x + d, y0, 0], [x, y0, 0]), Line([x, y0, 0], [x, y1, 0]), Line([x, y1, 0], [x + d, y1, 0])).set_stroke(PALETTE["muted"], 4)
        self.brackets = VGroup(bracket(x0, 0.15), bracket(x1, -0.15))
        self.add(self.brackets, self.nums)
        self.move_to(ORIGIN)

    def row(self, r):
        return VGroup(*self.cell[r])

    def col(self, c):
        return VGroup(*[row[c] for row in self.cell])


class LessonScene(NarratedScene):
    """NarratedScene with the small helpers every lesson needs."""

    def clear_all(self, t=0.5):
        mobs = list(self.mobjects)
        for m in mobs:
            m.clear_updaters()
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=t)

    def fade(self, *mobs, t=0.5):
        for m in mobs:
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in mobs], run_time=t)

    def show(self, *mobs, t=0.6, **kw):
        self.play(*[FadeIn(m, **kw) for m in mobs], run_time=t)

    def pulse(self, mob, t=1.2, **kw):
        """Highlight a temporary copy, then take it away again (Indicate alone leaves it on screen)."""
        self.play(Indicate(mob, **kw), run_time=t)
        self.remove(mob)
