"""Module 01 video: How does a machine learn?  Narration: script.md.
Build: uv run python videos/build.py 01-what-is-learning"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from matplotlib import colormaps
from manim import *

from kit import PALETTE as C, NarratedScene, T

# Same 12 students as the hub and the notebook: score ≈ 30 + 6.5·hours + luck
XS = np.array([1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9])
YS = np.array([32.5, 45.8, 41.0, 54.5, 45.8, 59.0, 59.5, 73.8, 64.0, 77.5, 76.0, 92.5])
W_BEST, B_BEST = np.polyfit(XS, YS, 1)
W_RANGE, B_RANGE = (-2, 14), (-10, 70)
PANEL = RIGHT * 4.3  # centre of the right-hand panel


def mse(w, b):
    return float(np.mean((YS - (w * XS + b)) ** 2))


def clip_line(w, b, x0=0, x1=10, y0=0, y1=100):
    """The part of the line that stays inside the plot box."""
    if abs(w) < 1e-9:
        return ((x0, b), (x1, b)) if y0 <= b <= y1 else None
    xa, xb = (y0 - b) / w, (y1 - b) / w
    lo, hi = max(x0, min(xa, xb)), min(x1, max(xa, xb))
    return None if lo >= hi else ((lo, w * lo + b), (hi, w * hi + b))


def heatmap_pixels(width=320, height=260):
    ws, bs = np.linspace(*W_RANGE, width), np.linspace(B_RANGE[1], B_RANGE[0], height)
    Wg, Bg = np.meshgrid(ws, bs)
    L = ((YS - (Wg[..., None] * XS + Bg[..., None])) ** 2).mean(-1)
    lo = np.log(mse(W_BEST, B_BEST))
    t = (np.log(L) - lo) / (np.log(L.max()) - lo)
    rgb = colormaps["viridis"](np.clip(t, 0, 1) ** 0.8)[..., :3]
    rgb[(t * 16) % 1 < 0.07] *= 0.78
    return (rgb * 255).astype(np.uint8)


# ---- little drawings --------------------------------------------------------

def cloud(color="#6f7480", s=1.0):
    parts = VGroup(Circle(0.42).shift(LEFT * 0.55), Circle(0.6).shift(UP * 0.18), Circle(0.45).shift(RIGHT * 0.6),
                   RoundedRectangle(corner_radius=0.25, width=1.9, height=0.55).shift(DOWN * 0.2))
    return parts.set_fill(color, 1).set_stroke(width=0).scale(s)


def rain(s=1.0):
    return VGroup(*[Line(ORIGIN, DOWN * 0.3 + LEFT * 0.08, color=C["model"], stroke_width=4).shift(RIGHT * x + DOWN * y)
                    for x, y in [(-0.6, 0), (-0.2, 0.15), (0.2, 0), (0.6, 0.15)]]).scale(s)


def umbrella(s=1.0):
    top = Sector(radius=1, angle=PI, start_angle=0).set_fill(C["param"], 1).set_stroke(width=0)
    pole = Line(ORIGIN, DOWN * 0.95, color=C["ink"], stroke_width=5)
    hook = Arc(radius=0.14, start_angle=0, angle=-PI, color=C["ink"], stroke_width=5).shift(DOWN * 0.95 + LEFT * 0.14)
    return VGroup(pole, hook, top).scale(s)


def animal(color, snout):
    """A cat (or, with a pointed snout, a fox)."""
    ears = VGroup(Polygon([-0.85, 0.35, 0], [-0.7, 1.25, 0], [-0.1, 0.8, 0]), Polygon([0.85, 0.35, 0], [0.7, 1.25, 0], [0.1, 0.8, 0]))
    face = Polygon([-0.95, 0.4, 0], [0, 0.95, 0], [0.95, 0.4, 0], [0, -1.05, 0]).round_corners(0.18) if snout else Circle(0.9)
    head = VGroup(ears, face).set_fill(color, 1).set_stroke(width=0)
    eyes = VGroup(Dot([-0.32, 0.15, 0], 0.09), Dot([0.32, 0.15, 0], 0.09)).set_color(C["bg"])
    nose = Dot([0, -0.85 if snout else -0.18, 0], 0.09, color=C["bg"])
    g = VGroup(head, eyes, nose)
    if not snout:
        g.add(*[Line([sx * 0.25, -0.28 + dy, 0], [sx * 0.95, -0.28 + 2 * dy, 0], color=C["bg"], stroke_width=3) for sx in (-1, 1) for dy in (-0.07, 0.07)])
    return g


def box(text, sub=None, color=None, width=3.3, height=1.5):
    color = color or C["muted"]
    r = RoundedRectangle(corner_radius=0.2, width=width, height=height, stroke_color=color, stroke_width=3).set_fill(C["bg"], 1)
    t = T(text, 30, color if color != C["muted"] else C["ink"], weight=BOLD)
    inner = VGroup(t, T(sub, 21, C["muted"])).arrange(DOWN, buff=0.15) if sub else t
    if inner.width > width - 0.3:
        inner.scale_to_fit_width(width - 0.3)
    return VGroup(r, inner.move_to(r))


def arrow_between(a, b):
    return Arrow(a.get_right(), b.get_left(), buff=0.12, color=C["muted"], stroke_width=5, max_tip_length_to_length_ratio=0.3)


class Lesson(NarratedScene):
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

    # Rendered at the same time by build.py, then joined. Each group ends where the next begins.
    PARTS = [["opening", "why_ml"], ["students"], ["model"], ["measuring"], ["squaring"], ["learning"], ["finding_the_bottom"], ["your_job"]]

    def pulse(self, mob, t=1.2, **kw):
        """Highlight a temporary copy, then take it away again (Indicate alone leaves it on screen)."""
        self.play(Indicate(mob, **kw), run_time=t)
        self.remove(mob)

    def prepare(self):
        self.setup_plot()

    # ================================================================= opening
    def opening(self):
        with self.segment("hook"):
            sky = cloud(s=1.7).move_to(UP * 1.3)
            self.play(FadeIn(sky, shift=RIGHT * 0.6), run_time=1.2)
            self.until(1)
            umb = umbrella(1.0).move_to(DOWN * 1.3)
            self.play(FadeIn(umb, shift=UP * 0.4), run_time=0.9)
            self.until(2)
            formula = T("no formula", 30, C["muted"]).move_to(RIGHT * 3.6 + DOWN * 1.2)
            cross = Line(formula.get_left(), formula.get_right(), color=C["error"], stroke_width=5)
            self.play(FadeIn(formula), run_time=0.5)
            self.play(Create(cross), run_time=0.5)
            self.until(3)
            now = VGroup(sky, umb)
            self.play(FadeOut(formula), FadeOut(cross), now.animate.scale(0.6).move_to(RIGHT * 4.6), run_time=0.8)
            days = VGroup()
            for d in ("last week", "last month", "last year"):
                c = cloud(s=0.8)
                r = rain(0.9).next_to(c, DOWN, buff=0.12)
                days.add(VGroup(c, r, T(d, 22, C["muted"]).next_to(r, DOWN, buff=0.25)))
            days.arrange(RIGHT, buff=0.9).move_to(LEFT * 2.6)
            self.play(LaggedStart(*[FadeIn(d) for d in days], lag_ratio=0.5), run_time=2.0)
            self.until(4)
            brace = Brace(days, DOWN, color=C["best"])
            ex = T("examples", 32, C["best"], weight=BOLD).next_to(brace, DOWN, buff=0.15)
            arr = Arrow(days.get_right(), now.get_left(), buff=0.25, color=C["best"], stroke_width=6)
            self.play(GrowFromCenter(brace), FadeIn(ex), GrowArrow(arr), run_time=1.0)
            self.until(5)
            self.clear_all(0.5)
            title = T("How does a machine learn?", 64, weight=BOLD).move_to(UP * 0.4)
            self.play(Write(title), run_time=1.5)
            self.until(7)
            need = VGroup(T("all you need:", 28, C["muted"]), T("+", 54, C["best"], weight=BOLD), T("and", 28, C["muted"]),
                          T("×", 54, C["best"], weight=BOLD)).arrange(RIGHT, buff=0.35).next_to(title, DOWN, buff=0.8)
            self.play(FadeIn(need, shift=UP * 0.2), run_time=0.8)
        self.clear_all()

    def why_ml(self):
        with self.segment("whyml"):
            why = T("Why do we need machine learning?", 44, weight=BOLD)
            self.play(FadeIn(why), run_time=0.7)
            self.until(1)
            self.play(why.animate.scale(0.6).to_edge(UP, buff=0.4).set_color(C["muted"]), run_time=0.6)
            rules, comp, ans = box("Rules", "written by a person", C["model"]), box("Computer"), box("Answers")
            row = VGroup(rules, comp, ans).arrange(RIGHT, buff=1.2).move_to(UP * 1.4)
            a1, a2 = arrow_between(rules, comp), arrow_between(comp, ans)
            self.play(FadeIn(rules), run_time=0.6)
            self.play(GrowArrow(a1), FadeIn(comp), run_time=0.6)
            self.play(GrowArrow(a2), FadeIn(ans), run_time=0.6)
            self.until(3)
            cat = animal("#c9a37a", False).scale(0.95).move_to(LEFT * 2.6 + DOWN * 1.75)
            cat_l = T("cat", 28, C["ink"]).next_to(cat, DOWN, buff=0.2)
            self.play(FadeIn(cat, scale=0.8), FadeIn(cat_l), run_time=0.8)
            self.until(4)
            rule = T("rule: “has pointy ears”", 28, C["model"]).move_to(RIGHT * 0.1 + DOWN * 0.1)
            self.play(FadeIn(rule), Indicate(cat[0][0], color=C["model"], scale_factor=1.15), run_time=1.1)
            fox = animal("#e0702a", True).scale(0.95).move_to(RIGHT * 2.8 + DOWN * 1.75)
            fox_l = T("fox, also pointy ears", 28, C["error"]).next_to(fox, DOWN, buff=0.2)
            self.play(FadeIn(fox, scale=0.8), FadeIn(fox_l), run_time=0.8)
            self.until(5)
            strike = Line(rule.get_left(), rule.get_right(), color=C["error"], stroke_width=5)
            self.play(Create(strike), run_time=0.6)
            self.until(6)
            old = VGroup(rules, comp, ans, a1, a2)
            self.play(FadeOut(VGroup(cat, cat_l, fox, fox_l, rule, strike)), old.animate.fade(0.7), run_time=0.7)
            exs, comp2, rule2 = box("Examples", "with their answers", C["best"]), box("Computer"), box("The rule", "found by itself", C["model"])
            row2 = VGroup(exs, comp2, rule2).arrange(RIGHT, buff=1.2).move_to(DOWN * 1.5)
            new_l = T("machine learning", 28, C["best"], weight=BOLD).next_to(row2, UP, buff=0.3).align_to(row2, LEFT)
            self.play(FadeIn(new_l), run_time=0.5)
            self.until(7)
            b1, b2 = arrow_between(exs, comp2), arrow_between(comp2, rule2)
            self.play(FadeIn(exs), run_time=0.7)
            self.play(GrowArrow(b1), FadeIn(comp2), run_time=0.7)
            self.play(GrowArrow(b2), FadeIn(rule2), run_time=0.8)
        self.clear_all()

    # ================================================================= the plot everything uses
    def setup_plot(self):
        self.w, self.b = ValueTracker(6.5), ValueTracker(30.0)
        ax = Axes(x_range=[0, 10, 2], y_range=[0, 100, 20], x_length=6.4, y_length=4.7, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 26})
        ax.move_to(LEFT * 2.75 + DOWN * 0.15)
        self.ax = ax
        self.xlab = T("hours studied", 26, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.45)
        self.ylab = T("exam score", 26, C["muted"]).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.5)
        self.dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=C["data"]) for x, y in zip(XS, YS)])
        self.line = always_redraw(lambda: self.line_for(self.W, self.B))

    @property
    def W(self):
        return self.w.get_value()

    @property
    def B(self):
        return self.b.get_value()

    def line_for(self, w, b, color=None, width=6):
        seg = clip_line(w, b)
        if seg is None:
            return VMobject()
        return Line(self.ax.c2p(*seg[0]), self.ax.c2p(*seg[1]), color=color or C["model"], stroke_width=width)

    def square_for(self, i, opacity=0.18):
        p, q = self.ax.c2p(XS[i], YS[i]), self.ax.c2p(XS[i], self.W * XS[i] + self.B)
        s = max(abs(p[1] - q[1]), 1e-3)
        left = p[0] if p[0] + s <= self.ax.c2p(10, 0)[0] else p[0] - s
        return Square(s).set_fill(C["error"], opacity).set_stroke(C["error"], 2, opacity=0.8).move_to([left + s / 2, min(p[1], q[1]) + s / 2, 0])

    def miss_for(self, i, width=4):
        return Line(self.ax.c2p(XS[i], YS[i]), self.ax.c2p(XS[i], self.W * XS[i] + self.B), color=C["error"], stroke_width=width)

    def knob_slider(self, tracker, lo, hi, name, y):
        track = Line(LEFT * 1.35, RIGHT * 1.35, stroke_width=7, color=C["grid"]).move_to(PANEL + UP * y + LEFT * 0.35)
        label = T(name, 26, C["param"], weight=BOLD).next_to(track, UP, buff=0.22).align_to(track, LEFT)
        val = DecimalNumber(tracker.get_value(), num_decimal_places=1, font_size=38, color=C["ink"]).next_to(track, RIGHT, buff=0.35)
        val.add_updater(lambda m: m.set_value(tracker.get_value()))
        knob = always_redraw(lambda: Dot(track.point_from_proportion(float(np.clip((tracker.get_value() - lo) / (hi - lo), 0, 1))),
                                         radius=0.16, color=C["param"]))
        return VGroup(track, label, val, knob)

    def turn(self, w=None, b=None, t=1.0, **kw):
        anims = []
        if w is not None:
            anims.append(self.w.animate.set_value(w))
        if b is not None:
            anims.append(self.b.animate.set_value(b))
        self.play(*anims, run_time=t, **kw)

    # ================================================================= data and first guess
    def students(self):
        ax, dots = self.ax, self.dots
        with self.segment("data"):
            self.play(Create(ax), run_time=1.3)
            self.until(1)
            card = VGroup(T("one student", 26, C["muted"]), T("studied 2 hours", 32), T("scored 41", 32)).arrange(DOWN, buff=0.2).move_to(PANEL + UP * 0.8)
            self.play(FadeIn(card, shift=LEFT * 0.2), run_time=0.7)
            self.until(2)
            first = dots[2]
            gx = DashedLine(ax.c2p(2, 0), ax.c2p(2, 41), color=C["param"])
            gy = DashedLine(ax.c2p(0, 41), ax.c2p(2, 41), color=C["param"])
            self.play(Create(gx), Create(gy), run_time=0.8)
            self.play(GrowFromCenter(first), Flash(first, color=C["ink"]), run_time=0.6)
            self.until(3)
            right = Arrow(ax.c2p(3, 8), ax.c2p(9, 8), buff=0, color=C["param"], stroke_width=6)
            self.play(FadeIn(self.xlab), GrowArrow(right), run_time=1.0)
            self.until(4)
            up = Arrow(ax.c2p(0.7, 48), ax.c2p(0.7, 95), buff=0, color=C["param"], stroke_width=6)
            self.play(FadeOut(right), FadeIn(self.ylab), GrowArrow(up), run_time=1.0)
            self.until(5)
            self.play(FadeOut(VGroup(up, gx, gy, card)), run_time=0.4)
            self.play(LaggedStart(*[GrowFromCenter(d) for i, d in enumerate(dots) if i != 2], lag_ratio=0.15), run_time=1.8)
            self.until(6)
            tag = T("the data", 40, C["ink"], weight=BOLD).move_to(PANEL)
            self.play(FadeIn(tag), run_time=0.6)
        with self.segment("guess"):
            self.fade(tag, t=0.3)
            self.until(1)
            guide = DashedLine(ax.c2p(6, 0), ax.c2p(6, 100), color=C["param"])
            six = T("6 hours", 26, C["param"], weight=BOLD).next_to(ax.c2p(6, 100), UP, buff=0.1)
            q = T("score = ?", 46, C["model"], weight=BOLD).move_to(PANEL + UP * 0.9)
            self.play(Create(guide), FadeIn(six), FadeIn(q), run_time=0.9)
            self.until_pause(0)
            self.countdown(4, position=PANEL + DOWN * 0.8)
            self.until(3)
            band = Rectangle(width=0.5, height=abs(ax.c2p(0, 75)[1] - ax.c2p(0, 60)[1])).set_fill(C["best"], 0.4).set_stroke(C["best"], 3).move_to(ax.c2p(6, 67.5))
            ans = T("60 to 75", 46, C["best"], weight=BOLD).move_to(PANEL + UP * 1.4)
            self.play(FadeIn(band), ReplacementTransform(q, ans), run_time=0.8)
            self.until(5)
            steps = VGroup(T("past examples", 30, C["ink"]), T("↓", 30, C["muted"]), T("a pattern", 30, C["best"], weight=BOLD), T("↓", 30, C["muted"]),
                           T("someone new", 30, C["model"], weight=BOLD)).arrange(DOWN, buff=0.18).move_to(PANEL + DOWN * 0.8)
            self.play(LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.6), run_time=min(3.5, self.dur(5)))
            self.until(6)
            self.play(Circumscribe(steps, color=C["best"], buff=0.2), run_time=1.3)
        self.fade(ans, steps, band)
        self.guide, self.six = guide, six

    # ================================================================= the model and its knobs
    def model(self):
        ax = self.ax
        with self.segment("line"):
            self.until(2)
            self.play(Create(self.line), run_time=1.8)
            self.until(3)
            up = Line(ax.c2p(6, 0), ax.c2p(6, 69), color=C["best"], stroke_width=6)
            across = Line(ax.c2p(6, 69), ax.c2p(0, 69), color=C["best"], stroke_width=6)
            self.play(Flash(ax.c2p(6, 0), color=C["best"]), run_time=0.7)
            self.until(3, 2.0)
            self.play(Create(up), run_time=1.1)
            self.play(Create(across), run_time=1.1)
            self.until(4)
            ans = T("about 69", 46, C["best"], weight=BOLD).move_to(PANEL + UP * 1.2)
            self.play(FadeIn(ans), run_time=0.6)
            self.until(5)
            m = VGroup(T("a model", 44, C["model"], weight=BOLD), T("= a rule for guessing", 28)).arrange(DOWN, buff=0.15).move_to(PANEL + DOWN * 0.3)
            self.play(FadeIn(m, shift=UP * 0.2), run_time=0.6)
            self.pulse(self.line_for(6.5, 30), 1.0, color=C["model"], scale_factor=1.03)
            self.until(6)
            self.play(FadeOut(VGroup(up, across, ans, self.guide, self.six)), run_time=0.5)
            curve = ax.plot(lambda t: 30 + 6.5 * t + 9 * np.sin(2.1 * t), x_range=[0.2, 9.4], color=C["muted"], stroke_width=4)
            self.play(Create(curve), run_time=1.2)
            self.until(7)
            self.play(FadeOut(curve), run_time=0.6)
        self.fade(m, t=0.4)

        s_b = self.knob_slider(self.b, *B_RANGE, "starting point", 1.9)
        s_w = self.knob_slider(self.w, *W_RANGE, "steepness", 0.6)
        with self.segment("knobs"):
            self.until(2)
            at0 = always_redraw(lambda: Dot(ax.c2p(0, self.B), radius=0.14, color=C["param"]))
            self.play(FadeIn(s_b), GrowFromCenter(at0), run_time=0.9)
            self.until(3)
            self.turn(b=50, t=1.0)
            self.turn(b=10, t=1.2)
            self.turn(b=30, t=0.8)
            self.until(4)
            self.fade(at0, t=0.2)
            tri = always_redraw(lambda: VGroup(
                Line(ax.c2p(4, 4 * self.W + self.B), ax.c2p(5, 4 * self.W + self.B), color=C["param"], stroke_width=5),
                Line(ax.c2p(5, 4 * self.W + self.B), ax.c2p(5, 5 * self.W + self.B), color=C["param"], stroke_width=5)))
            tl = T("1 more hour", 24, C["param"]).next_to(ax.c2p(4.6, 54), DOWN, buff=0.2).shift(RIGHT * 0.9)
            self.play(FadeIn(s_w), FadeIn(tri), FadeIn(tl), run_time=0.9)
            self.until(5)
            self.play(FadeOut(tl), run_time=0.2)
            self.turn(w=9.5, t=0.7)
            self.turn(w=2, t=0.8)
            self.turn(w=6.5, t=0.6)
            self.until(6)
            self.fade(tri, t=0.3)
            sums = VGroup(T("30", 40, C["param"], weight=BOLD), T("+", 36), T("6.5", 40, C["param"], weight=BOLD), T("× 6 hours", 36)).arrange(RIGHT, buff=0.18).move_to(PANEL + DOWN * 0.7)
            self.play(FadeIn(sums[0]), run_time=0.5)
            self.until(6, 3.0)
            self.play(FadeIn(sums[1:]), run_time=0.6)
            self.until(7)
            s2 = T("= 30 + 39", 36).next_to(sums, DOWN, buff=0.3)
            s3 = T("= 69", 44, C["best"], weight=BOLD).next_to(s2, DOWN, buff=0.3)
            self.play(FadeIn(s2), run_time=0.6)
            self.until(7, 2.2)
            self.play(FadeIn(s3), run_time=0.5)
            self.until(8)
            self.play(FadeOut(VGroup(sums, s2, s3)), run_time=0.4)
            par = T("parameters", 44, C["param"], weight=BOLD).move_to(PANEL + DOWN * 0.7)
            self.play(FadeIn(par), Indicate(s_b[1], color=C["ink"]), Indicate(s_w[1], color=C["ink"]), run_time=1.0)
            self.until(9)
            tiny = VGroup(*[Dot(radius=0.035, color=C["param"]) for _ in range(330)]).arrange_in_grid(11, 30, buff=0.075).move_to(PANEL + DOWN * 2.2)
            self.play(LaggedStart(*[FadeIn(d) for d in tiny], lag_ratio=0.01), run_time=2.0)
        self.fade(par, tiny, s_b, s_w)

    # ================================================================= how wrong is a line?
    def measuring(self):
        ax, dots = self.ax, self.dots
        bad = self.line_for(-3, 80, C["muted"])
        with self.segment("whynumber"):
            self.play(Create(bad), run_time=0.9)
            self.until(1)
            self.pulse(self.line_for(6.5, 30), color=C["model"], scale_factor=1.03)
            self.until(2)
            eye = VGroup(ArcBetweenPoints(LEFT * 0.9, RIGHT * 0.9, angle=-1.6), ArcBetweenPoints(LEFT * 0.9, RIGHT * 0.9, angle=1.6), Circle(0.28)).set_stroke(C["ink"], 5)
            eye.move_to(PANEL + UP * 1.4)
            comp = T("computer", 28, C["muted"]).next_to(eye, UP, buff=0.35)
            strike = Line(eye.get_corner(DL), eye.get_corner(UR), color=C["error"], stroke_width=8)
            self.play(FadeIn(eye), FadeIn(comp), run_time=0.6)
            self.play(Create(strike), run_time=0.5)
            self.until(3)
            num = T("how wrong?", 36, C["error"], weight=BOLD).move_to(PANEL + DOWN * 0.3)
            self.play(FadeIn(num), run_time=0.6)
            self.until(4)
            cmp_ = VGroup(T("small", 34, C["model"], weight=BOLD), T("is better than", 26, C["muted"]), T("big", 52, C["ink"], weight=BOLD)).arrange(RIGHT, buff=0.2).move_to(PANEL + DOWN * 1.3)
            self.play(FadeIn(cmp_), run_time=0.7)
        self.fade(eye, comp, strike, num, cmp_, bad, t=0.5)
        self.turn(w=2.5, b=15, t=0.8)

        k = 10  # the student at 8 hours, score 76; this line guesses 35
        others = VGroup(*[d for i, d in enumerate(dots) if i != k])
        with self.segment("miss"):
            ring = Circle(0.22, color=C["ink"], stroke_width=4).move_to(dots[k])
            self.play(others.animate.set_opacity(0.2), Create(ring), run_time=0.8)
            self.until(1)
            real = T("real score  76", 34, C["ink"], weight=BOLD).move_to(PANEL + UP * 1.4)
            self.play(FadeIn(real), run_time=0.6)
            self.until(2)
            pred = Dot(ax.c2p(8, 35), radius=0.12, color=C["model"])
            gl = T("guess  35", 34, C["model"], weight=BOLD).next_to(real, DOWN, buff=0.35).align_to(real, RIGHT)
            self.play(GrowFromCenter(pred), FadeIn(gl), run_time=0.7)
            self.until(3)
            gap = self.miss_for(k, 9)
            rule = Line(LEFT * 1.4, RIGHT * 1.4, color=C["muted"], stroke_width=2).next_to(gl, DOWN, buff=0.2).align_to(real, RIGHT)
            ml = T("miss  41", 38, C["error"], weight=BOLD).next_to(rule, DOWN, buff=0.2).align_to(real, RIGHT)
            self.play(Create(gap), run_time=0.8)
            self.play(Create(rule), FadeIn(ml), run_time=0.6)
        self.fade(real, gl, rule, ml, gap, pred, ring, t=0.4)

    def squaring(self):
        ax, dots = self.ax, self.dots
        with self.segment("cancel"):
            misses = VGroup(*[self.miss_for(i, 5) for i in range(12)])
            self.play(dots.animate.set_opacity(1), LaggedStart(*[Create(m) for m in misses], lag_ratio=0.06), run_time=1.4)
            self.until(1)
            q = T("add them up?", 38, C["ink"], weight=BOLD).move_to(PANEL + UP * 1.6)
            self.play(FadeIn(q), run_time=0.5)
            self.until(2)
            self.play(*[FadeOut(m) for m in (misses, self.line, ax, self.xlab, self.ylab, dots)], run_time=0.5)
            flat = Line(LEFT * 5.6, LEFT * 0.2, color=C["model"], stroke_width=6)
            fl = T("the guesses", 24, C["model"]).next_to(flat, UP, buff=0.12).align_to(flat, RIGHT)
            hi, lo = Dot(LEFT * 4.1 + UP * 1.4, 0.13, color=C["data"]), Dot(LEFT * 1.9 + DOWN * 1.4, 0.13, color=C["data"])
            l1 = Line(LEFT * 4.1, hi.get_center(), color=C["error"], stroke_width=8)
            l2 = Line(LEFT * 1.9, lo.get_center(), color=C["error"], stroke_width=8)
            self.play(Create(flat), FadeIn(fl), FadeIn(hi), FadeIn(lo), run_time=0.7)
            self.until(3)
            t1 = VGroup(T("+10", 40, C["error"], weight=BOLD), T("guess too low", 22, C["muted"])).arrange(DOWN, buff=0.08).next_to(l1, LEFT, buff=0.25)
            t2 = VGroup(T("−10", 40, C["error"], weight=BOLD), T("guess too high", 22, C["muted"])).arrange(DOWN, buff=0.08).next_to(l2, LEFT, buff=0.25).shift(DOWN * 0.1)
            self.play(Create(l1), FadeIn(t1), run_time=0.9)
            self.until(3, 2.6)
            self.play(Create(l2), FadeIn(t2), run_time=0.9)
            self.until(4)
            s = VGroup(T("+10", 42, C["error"]), T("−10", 42, C["error"]), T("=", 42), T("0", 64, C["best"], weight=BOLD)).arrange(RIGHT, buff=0.25).move_to(PANEL + UP * 0.4)
            self.play(FadeIn(s[:3]), run_time=0.8)
            self.play(FadeIn(s[3], scale=1.5), run_time=0.6)
            self.until(5)
            perfect = T("looks perfect", 32, C["best"], weight=BOLD).next_to(s, DOWN, buff=0.4)
            self.play(FadeIn(perfect), run_time=0.5)
            self.until(5, 1.6)
            wrong = T("both were wrong", 32, C["error"], weight=BOLD).next_to(perfect, DOWN, buff=0.25)
            self.play(FadeIn(wrong), Indicate(VGroup(l1, l2), color=C["error"]), run_time=0.9)

        with self.segment("square"):
            self.fade(q, s, perfect, wrong, t=0.4)
            self.until(1)
            f = T("miss × miss", 44, C["error"], weight=BOLD).move_to(PANEL + UP * 1.7)
            self.play(FadeIn(f), run_time=0.7)
            self.until(2)
            e = VGroup(T("−10 × −10 = +100", 34), T("+10 × +10 = +100", 34)).arrange(DOWN, buff=0.3).move_to(PANEL + UP * 0.4)
            self.play(FadeIn(e[0]), run_time=0.6)
            self.until(2, 2.0)
            self.play(FadeIn(e[1]), run_time=0.6)
            self.until(3)
            sq1 = Square(1.4).set_fill(C["error"], 0.25).set_stroke(C["error"], 4).next_to(l1, RIGHT, buff=0)
            sq2 = Square(1.4).set_fill(C["error"], 0.25).set_stroke(C["error"], 4).next_to(l2, RIGHT, buff=0)
            self.play(FadeOut(fl), FadeIn(sq1), FadeIn(sq2), run_time=1.2)
            self.until(4)
            self.play(FadeOut(VGroup(flat, hi, lo, l1, l2, t1, t2, sq1, sq2, f, e)), run_time=0.5)
            u, groups = 0.72, VGroup()
            for n in (1, 2, 3):
                groups.add(VGroup(*[Square(u).set_fill(C["error"], 0.3).set_stroke(C["error"], 3).move_to([u * (i % n), u * (i // n), 0]) for i in range(n * n)]))
            groups.arrange(RIGHT, buff=1.9, aligned_edge=DOWN).move_to(UP * 0.3)
            for j, n in enumerate((1, 2, 3)):
                self.until(4 + n)
                lab = VGroup(T(f"miss {n}", 30), T(f"area {n * n}", 34, C["error"], weight=BOLD)).arrange(DOWN, buff=0.12).next_to(groups[j], DOWN, buff=0.3)
                self.play(LaggedStart(*[GrowFromCenter(t) for t in groups[j]], lag_ratio=0.12), FadeIn(lab), run_time=1.2)
            self.until(8)
            self.play(groups[0].animate.set_opacity(0.15), groups[1].animate.set_opacity(0.15), Circumscribe(groups[2], color=C["error"]), run_time=1.3)
        self.clear_all()

        self.squares = always_redraw(lambda: VGroup(*[self.square_for(i) for i in range(12)]))
        self.misses = always_redraw(lambda: VGroup(*[self.miss_for(i, 3) for i in range(12)]))
        with self.segment("loss"):
            self.play(*[FadeIn(m) for m in (ax, self.xlab, self.ylab, dots, self.line)], run_time=0.6)
            tmp = VGroup(*[self.square_for(i) for i in range(12)])
            self.play(LaggedStart(*[FadeIn(s) for s in tmp], lag_ratio=0.15), run_time=1.5)
            self.remove(tmp, *tmp)
            self.add(self.misses, self.squares, dots)
            self.until(1)
            avg = VGroup(T("the average square", 28, C["muted"]), Square(1.75).set_fill(C["error"], 0.3).set_stroke(C["error"], 4)).arrange(DOWN, buff=0.25).move_to(PANEL + UP * 0.9)
            self.play(FadeIn(avg[0]), ReplacementTransform(tmp.copy(), VGroup(avg[1])), run_time=1.6)
            self.until(3)
            tot = VGroup(T("12 students: small total", 26), T("1000 students: huge total", 26, C["error"])).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(PANEL + DOWN * 1.3)
            self.play(LaggedStart(*[FadeIn(t) for t in tot], lag_ratio=0.8), run_time=1.6)
            self.until(4)
            fair = T("the average is fair", 30, C["best"], weight=BOLD).next_to(tot, DOWN, buff=0.3)
            self.play(FadeIn(fair), run_time=0.6)
            self.until(5)
            self.play(*[FadeOut(m) for m in (tot, fair, avg[0], avg[1])], run_time=0.4)
            self.loss_name = T("loss", 44, C["error"], weight=BOLD).move_to(PANEL + UP * 1.75)
            self.loss_num = DecimalNumber(mse(self.W, self.B), num_decimal_places=0, group_with_commas=False, font_size=92, color=C["error"]).move_to(PANEL + UP * 0.85)
            self.loss_num.add_updater(lambda m: m.set_value(mse(self.W, self.B)).move_to(PANEL + UP * 0.85))
            self.play(FadeIn(self.loss_name), FadeIn(self.loss_num), run_time=0.7)
            self.until(6)
            words = VGroup(*[VGroup(T(a, 32, C["error"], weight=BOLD), T("= " + m, 26, C["ink"])).arrange(RIGHT, buff=0.3) for a, m in
                             (("mean", "the average"), ("squared", "times itself"), ("error", "the miss"))]).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(PANEL + DOWN * 1.1)
            self.play(LaggedStart(*[FadeIn(row[0]) for row in words], lag_ratio=0.4), run_time=1.3)
            self.until(7)
            self.play(FadeIn(words[2][1]), run_time=0.6)
            self.until(7, 1.8)
            self.play(FadeIn(words[1][1]), run_time=0.6)
            self.until(7, 3.8)
            self.play(FadeIn(words[0][1]), run_time=0.6)
        self.fade(words, t=0.4)

    # ================================================================= learning
    def learning(self):
        ax, dots = self.ax, self.dots
        with self.segment("checkpoint"):
            self.until(1)
            self.play(Indicate(dots, color=C["ink"], scale_factor=1.15), run_time=1.2)
            self.until(2)
            self.pulse(self.line_for(self.W, self.B), 1.3, color=C["model"], scale_factor=1.08)
            self.until(3)
            self.play(Circumscribe(VGroup(self.loss_name, self.loss_num), color=C["error"]), run_time=1.4)
        with self.segment("predict"):
            self.until(2)
            q = VGroup(T("steeper line:", 34, weight=BOLD), T("loss up or down?", 34)).arrange(DOWN, buff=0.12).move_to(PANEL + DOWN * 0.7)
            turn_arrow = CurvedArrow(ax.c2p(9.6, 41), ax.c2p(8.9, 74), angle=PI / 5, color=C["param"], stroke_width=7)
            self.play(FadeIn(q), Create(turn_arrow), run_time=0.9)
            self.until_pause(0)
            self.countdown(4, position=PANEL + DOWN * 2.1, radius=0.38)
            self.until(4)
            self.play(FadeOut(q), FadeOut(turn_arrow), run_time=0.4)
        best_w_b15 = float(np.sum((YS - 15) * XS) / np.sum(XS * XS))
        with self.segment("tune"):
            self.turn(w=best_w_b15, t=2.8)
            self.until(1)
            better = T("getting better", 32, C["best"], weight=BOLD).move_to(PANEL + DOWN * 0.3)
            self.play(FadeIn(better), run_time=0.4)
            self.until(2)
            self.play(FadeOut(better), run_time=0.2)
            self.turn(w=12.5, t=3.0)
            self.until(3)
            self.turn(w=best_w_b15, t=1.6)
            self.until(4)
            self.turn(w=W_BEST, b=B_BEST, t=2.4)
            self.until(5)
            self.play(LaggedStart(*[Flash(d, color=C["error"], line_length=0.12, flash_radius=0.18) for d in dots], lag_ratio=0.1), run_time=2.0)
            self.until(6)
            learn = T("this is learning", 40, C["best"], weight=BOLD).move_to(PANEL + DOWN * 0.4)
            self.play(FadeIn(learn, scale=1.2), run_time=0.7)
            self.until(7)
            loop = VGroup(T("how wrong am I?", 28, C["error"]), T("↓", 28, C["muted"]), T("turn the knobs", 28, C["param"]), T("↓", 28, C["muted"]), T("again", 28, C["ink"])).arrange(DOWN, buff=0.12).move_to(PANEL + DOWN * 1.9)
            self.play(LaggedStart(*[FadeIn(x) for x in loop], lag_ratio=0.5), run_time=2.2)
        self.fade(learn, loop, self.loss_name, self.loss_num)

    # ================================================================= the map, searching, walking downhill
    def finding_the_bottom(self):
        mp = Axes(x_range=[-2, 14, 4], y_range=[-10, 70, 20], x_length=5.0, y_length=4.2, tips=False,
                  axis_config={"stroke_opacity": 0, "include_ticks": False}).move_to(RIGHT * 3.9 + UP * 0.1)
        border = Rectangle(width=5.0, height=4.2, stroke_color=C["muted"], stroke_width=3).move_to(mp.c2p(6, 30))
        img = ImageMobject(heatmap_pixels())
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.stretch_to_fit_width(5.0).stretch_to_fit_height(4.2).move_to(border)
        lx = T("steepness  →", 26, C["param"]).next_to(border, DOWN, buff=0.2)
        ly = T("starting point  →", 26, C["param"]).rotate(PI / 2).next_to(border, LEFT, buff=0.2)
        pin = always_redraw(lambda: Dot(mp.c2p(np.clip(self.W, *W_RANGE), np.clip(self.B, *B_RANGE)), radius=0.14, color=C["param"]).set_stroke(WHITE, 4))
        plot = VGroup(self.ax, self.xlab, self.ylab, self.dots)
        with self.segment("map"):
            self.until(1)
            self.play(plot.animate.scale(0.76).to_edge(LEFT, buff=0.4), run_time=1.2)
            self.until(2)
            self.play(Create(border), FadeIn(lx), run_time=1.2)
            self.play(FadeIn(ly), run_time=0.6)
            self.until(3)
            self.play(GrowFromCenter(pin), run_time=0.6)
            self.until(4)
            for tw, tb, t in ((11, 10, 1.1), (1.5, 58, 1.2), (0.5, 8, 1.0)):
                self.turn(w=tw, b=tb, t=t)
            self.until(5)
            self.play(FadeIn(img), run_time=0.01)
            self.bring_to_front(border, pin)
            self.until(6)
            bright = T("very wrong", 24, C["bg"], weight=BOLD).move_to(mp.c2p(10.6, 61))
            dark = T("nearly right", 24, WHITE, weight=BOLD).move_to(mp.c2p(W_BEST, B_BEST) + DOWN * 0.45)
            self.play(FadeIn(bright), run_time=0.6)
            self.until(6, 1.8)
            self.play(FadeIn(dark), run_time=0.6)
            self.until(7)
            self.turn(w=W_BEST, b=B_BEST, t=2.2)
            goal = Circle(0.27, color=C["best"], stroke_width=6).move_to(mp.c2p(W_BEST, B_BEST))
            self.play(Create(goal), run_time=0.6)
        self.fade(bright, dark, goal, t=0.4)

        with self.segment("search"):
            self.until(1)
            grid = VGroup(*[VGroup(*[Dot(mp.c2p(x, y), radius=0.03, color=WHITE) for x in np.linspace(*W_RANGE, 25)]) for y in np.linspace(*B_RANGE, 25)[::-1]])
            count = ValueTracker(0)
            counter = always_redraw(lambda: T(f"{int(round(count.get_value()))} lines tried", 28, weight=BOLD).next_to(border, UP, buff=0.2))
            self.add(counter)
            self.play(LaggedStart(*[FadeIn(r) for r in grid], lag_ratio=0.15), count.animate.set_value(625), run_time=self.dur(1) + 1.4, rate_func=linear)
            self.until(3)
            self.fade(plot, self.line, self.squares, self.misses, t=0.6)
            rows = [("2 knobs", "instant", C["ink"]), ("10 knobs", "a whole day", C["ink"]), ("20 knobs", "longer than the", C["error"]), ("billions", "impossible", C["error"])]
            tab = VGroup()
            for (kn, tm, col), y in zip(rows, [1.5, 0.4, -0.7, -2.0]):
                a = T(kn, 32, C["param"], weight=BOLD).move_to([-6.5, y, 0], aligned_edge=LEFT)
                t = T(tm, 30, col).move_to([-3.6, y, 0], aligned_edge=LEFT)
                if kn == "20 knobs":
                    t = VGroup(t, T("age of the universe", 30, col).next_to(t, DOWN, buff=0.1, aligned_edge=LEFT))
                tab.add(VGroup(a, t))
            head = T("time to try everything", 28, C["muted"]).move_to([-6.5, 2.4, 0], aligned_edge=LEFT)
            self.play(FadeIn(head), FadeIn(tab[0]), run_time=0.7)
            self.until(4)
            by25 = T("each new knob: 25 times more work", 24, C["muted"]).move_to([-6.5, -3.0, 0], aligned_edge=LEFT)
            self.play(FadeIn(by25), run_time=0.6)
            for j, k in ((1, 5), (2, 6), (3, 7)):
                self.until(k)
                self.play(FadeIn(tab[j], shift=RIGHT * 0.2), run_time=0.7)
        self.clear_all()

        # a hill in fog: only the ground near the walker is visible
        hill = lambda x: 0.125 * (x - 1.6) ** 2 - 2.0
        pos = ValueTracker(-4.6)
        P = pos.get_value
        near = always_redraw(lambda: FunctionGraph(hill, x_range=[P() - 0.75, P() + 0.75], color=C["best"], stroke_width=8))
        walker = always_redraw(lambda: Dot([P(), hill(P()) + 0.2, 0], radius=0.2, color=C["param"]).set_stroke(WHITE, 4))

        def tangent():
            """An arrow above the walker, pointing the way the ground slopes down."""
            d = np.array([1, 0.25 * (P() - 1.6), 0])
            d = d / np.linalg.norm(d)
            c = np.array([P(), hill(P()) + 0.75, 0])
            return Arrow(c, c + 1.5 * d, buff=0, color=WHITE, stroke_width=7)

        with self.segment("downhill"):
            self.until(1)
            fog = VGroup(*[Ellipse(width=5.5, height=1.5).set_fill("#8b8f99", 0.17).set_stroke(width=0).move_to([x, y, 0])
                           for x, y in ((-3.5, -1.2), (0, 0.4), (3.8, -0.9), (1.2, -2.0), (4.8, 1.3), (-1, 2.2))])
            fl = T("thick fog", 28, C["muted"]).move_to([3.8, 1.4, 0])
            self.play(FadeIn(fog), FadeIn(near), FadeIn(walker), FadeIn(fl), run_time=1.3)
            self.until(2, 1.8)
            arr = tangent()
            down = T("downhill is this way", 26).next_to(arr, RIGHT, buff=0.25)
            self.play(GrowArrow(arr), FadeIn(down), run_time=0.8)
            self.until(3)
            self.play(FadeOut(arr), FadeOut(down), run_time=0.3)
            self.play(pos.animate.set_value(-3.1), run_time=1.0)
            self.until(4)
            arr = tangent()
            self.play(GrowArrow(arr), run_time=0.8)
            self.until(4, 1.8)
            self.play(FadeOut(arr), pos.animate.set_value(-1.7), run_time=1.0)
            self.until(5)
            for x in (-0.6, 0.3, 1.0, 1.6):
                self.play(pos.animate.set_value(x), run_time=0.6)
            whole = FunctionGraph(hill, x_range=[-5.6, 6.6], color=C["muted"], stroke_width=5)
            self.play(Create(whole), FadeOut(fog), FadeOut(fl), run_time=1.0)
            self.bring_to_front(near, walker)
            self.until(6)
            gd = T("gradient descent", 52, C["param"], weight=BOLD).move_to(UP * 2.9)
            means = T("feel the slope, step downhill, repeat", 30, C["ink"]).next_to(gd, DOWN, buff=0.25)
            self.play(FadeIn(gd), run_time=0.7)
            self.play(FadeIn(means), run_time=0.7)
        self.clear_all()

    # ================================================================= limits, your role, recap
    def your_job(self):
        ax = Axes(x_range=[0, 24, 4], y_range=[0, 180, 20], x_length=7.6, y_length=5.2, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 24}).move_to(LEFT * 2.2)
        dots = VGroup(*[Dot(ax.c2p(x, y), 0.07, color=C["data"]) for x, y in zip(XS, YS)])
        with self.segment("careful"):
            xl = T("hours studied", 24, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.35)
            edge = 30 + 6.5 * 9.5
            known = Line(ax.c2p(0, 30), ax.c2p(9.5, edge), color=C["model"], stroke_width=6)
            self.play(FadeIn(ax), FadeIn(xl), FadeIn(dots), Create(known), run_time=1.2)
            self.until(1)
            g = DashedLine(ax.c2p(20, 0), ax.c2p(20, 160), color=C["param"])
            gl = T("20 hours", 26, C["param"], weight=BOLD).next_to(ax.c2p(20, 12), RIGHT, buff=0.2)
            self.play(Create(g), FadeIn(gl), run_time=0.8)
            self.until(2)
            ext = DashedLine(ax.c2p(9.5, edge), ax.c2p(20, 160), color=C["model"], stroke_width=6)
            self.play(Create(ext), run_time=1.2)
            hit = Dot(ax.c2p(20, 160), 0.14, color=C["error"])
            hl = T("160", 56, C["error"], weight=BOLD).next_to(hit, RIGHT, buff=0.3)
            self.play(GrowFromCenter(hit), FadeIn(hl), run_time=0.5)
            top = DashedLine(ax.c2p(0, 100), ax.c2p(24, 100), color=C["best"])
            tl = T("exam maximum: 100", 26, C["best"], weight=BOLD).next_to(top, RIGHT, buff=0.2)
            self.play(Create(top), FadeIn(tl), run_time=0.8)
            self.until(4)
            fr = SurroundingRectangle(dots, color=C["ink"], buff=0.15, corner_radius=0.1)
            fl = T("all it has ever seen", 24).next_to(fr, UP, buff=0.3).align_to(fr, LEFT)
            self.play(Create(fr), FadeIn(fl), run_time=0.9)
        self.clear_all()

        with self.segment("role"):
            ai, you = box("AI", None, C["model"], 5.4, 4.2), box("You", None, C["best"], 5.4, 4.2)
            pair = VGroup(ai, you).arrange(RIGHT, buff=0.7).move_to(DOWN * 0.1)
            for bx in pair:
                bx[1].scale(1.3).move_to(bx[0].get_top() + DOWN * 0.55)
            self.until(1)
            self.play(FadeIn(ai), run_time=0.5)
            code = VGroup(*[RoundedRectangle(corner_radius=0.06, width=w_, height=0.16).set_fill(c_, 0.9).set_stroke(width=0) for w_, c_ in
                            ((2.6, C["muted"]), (3.6, C["model"]), (3.0, C["muted"]), (2.2, C["model"]), (3.3, C["muted"]))]).arrange(DOWN, buff=0.17, aligned_edge=LEFT)
            code.move_to(ai[0]).shift(DOWN * 0.1)
            wl = T("writes the code", 28).next_to(code, DOWN, buff=0.4)
            self.play(LaggedStart(*[GrowFromEdge(c_, LEFT) for c_ in code], lag_ratio=0.35), FadeIn(wl), run_time=1.6)
            self.until(2)
            self.play(FadeIn(you), run_time=0.5)
            jobs = VGroup(*[T(j, 25) for j in ("What is worth predicting?", "Are the examples fair?", "Does the answer make sense?")]).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(you[0]).shift(DOWN * 0.3)
            self.play(FadeIn(jobs[0]), run_time=0.6)
            self.until(2, 3.0)
            self.play(FadeIn(jobs[1]), run_time=0.6)
            self.until(3)
            self.play(FadeIn(jobs[2]), run_time=0.6)
            self.until(4)
            self.play(Circumscribe(you[0], color=C["best"], buff=0.08), run_time=1.4)
        self.clear_all()

        with self.segment("recap"):
            cards = VGroup(box("Examples", "the data", C["ink"], 2.9, 1.9), box("Model", "a rule with knobs", C["model"], 2.9, 1.9),
                           box("Loss", "how wrong it is", C["error"], 2.9, 1.9), box("Turn knobs", "make loss smaller", C["param"], 2.9, 1.9)).arrange(RIGHT, buff=0.55).move_to(UP * 0.7)
            arrows = [arrow_between(cards[i], cards[i + 1]) for i in range(3)]
            for i in range(4):
                self.until(i + 1)
                self.play(FadeIn(cards[i], shift=UP * 0.2), *([GrowArrow(arrows[i - 1])] if i else []), run_time=0.8)
            back = CurvedArrow(cards[3].get_bottom() + DOWN * 0.1, cards[1].get_bottom() + DOWN * 0.1, angle=-PI / 3, color=C["param"], stroke_width=6)
            rep = T("again and again", 28, C["param"], weight=BOLD).next_to(back, DOWN, buff=0.12)
            self.play(Create(back), FadeIn(rep), run_time=1.0)
            self.until(5)
            same = T("2 knobs or billions: the same recipe", 34, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(FadeIn(same), run_time=0.8)
        self.clear_all()

        with self.segment("outro"):
            yt = T("Your turn", 76, weight=BOLD).move_to(UP * 0.4)
            self.play(FadeIn(yt, scale=0.9), run_time=0.8)
            self.until(1)
            go = T("scroll down and grab the line  ↓", 34, C["model"]).next_to(yt, DOWN, buff=0.6)
            self.play(FadeIn(go, shift=DOWN * 0.2), run_time=0.8)
        self.wait(1.0)
