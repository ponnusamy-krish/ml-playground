"""Module 03, part 1: Slopes.  Narration: script.md.
Build: uv run python videos/build.py 03-calculus-gradients-1"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import *

from kit import PALETTE as C, LessonScene, T, box

PANEL = RIGHT * 4.35
W = dict(weight=BOLD)


def B(t):
    return (t - 12) ** 2


def slope(t):
    return 2 * (t - 12)


def fmt(v, d=2):
    s = f"{v:.{d}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s).replace("-", "\u2212")


def cookie(minutes, s=1.0):
    """A cookie whose colour shows how long it was baked: pale at 8, golden at 12, dark at 16."""
    stops = [(6, "#f3e3c3"), (8, "#ecd3a4"), (12, "#cf9a55"), (16, "#6b4428"), (20, "#2e2019")]
    for (a, ca), (b, cb) in zip(stops[:-1], stops[1:]):
        if minutes <= b:
            col = interpolate_color(ManimColor(ca), ManimColor(cb), float(np.clip((minutes - a) / (b - a), 0, 1)))
            break
    base = Circle(0.62).set_fill(col, 1).set_stroke(width=0)
    chips = VGroup(*[Dot([x, y, 0], 0.085, color="#4a2d1a" if minutes < 15 else "#120c09") for x, y in ((-0.28, 0.2), (0.2, 0.3), (0.02, -0.06), (-0.3, -0.24), (0.32, -0.2))])
    return VGroup(base, chips).scale(s)


class Lesson(LessonScene):
    PARTS = [["hook", "why"], ["badness", "nudge"], ["slope_", "guess"], ["sign", "tiny"], ["zoom"], ["pattern"], ["walk"], ["step", "flat"], ["recap"]]

    # ---- the valley ------------------------------------------------------------
    def valley(self, center=LEFT * 2.2 + DOWN * 0.05):
        ax = Axes(x_range=[4, 20, 2], y_range=[0, 50, 10], x_length=7.0, y_length=5.0, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 24}).move_to(center)
        xl = T("baking time in minutes", 25, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.4)
        yl = T("badness", 25, C["muted"]).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.42)
        curve = ax.plot(B, x_range=[4.95, 19.05], color=C["ink"], stroke_width=5)
        return ax, xl, yl, curve

    def here(self, ax, t, color=None, r=0.13):
        return Dot(ax.c2p(t, B(t)), r, color=color or C["model"])

    def touch(self, ax, t, reach=2.4, color=None):
        """The straight line that just touches the curve at t."""
        f = lambda x: B(t) + slope(t) * (x - t)
        return Line(ax.c2p(t - reach, f(t - reach)), ax.c2p(t + reach, f(t + reach)), color=color or C["model"], stroke_width=6)

    # ================================================================= opening
    def hook(self):
        with self.segment("hook"):
            def batch(m, x, word, col):
                g = VGroup(*[cookie(m, 0.8) for _ in range(4)]).arrange_in_grid(2, 2, buff=0.2).move_to([x, 0.9, 0])
                return VGroup(g, T(f"{m} minutes", 32, **W).next_to(g, DOWN, buff=0.35), T(word, 30, col).next_to(g, DOWN, buff=0.95))
            a = batch(8, -4.4, "pale and raw", C["error"])
            self.show(a, t=0.9)
            self.until(1)
            b = batch(12, 0, "just right", C["best"])
            r1 = Arrow([-2.9, 0.9, 0], [-1.5, 0.9, 0], buff=0, color=C["best"], stroke_width=8)
            l1 = T("longer", 27, C["best"]).next_to(r1, UP, buff=0.12)
            self.play(GrowArrow(r1), FadeIn(l1), run_time=0.8)
            self.until(2)
            c = batch(16, 4.4, "burnt", C["error"])
            self.show(c, t=0.7)
            r2 = Arrow([2.9, 0.9, 0], [1.5, 0.9, 0], buff=0, color=C["best"], stroke_width=8)
            l2 = T("shorter", 27, C["best"]).next_to(r2, UP, buff=0.12)
            self.until(2, 2.0)
            self.play(GrowArrow(r2), FadeIn(l2), run_time=0.8)
            self.show(b, t=0.6)
            self.until(4)
            loop = VGroup(*[T(s, 32, col, **W) for s, col in (("taste", C["ink"]), ("→", C["muted"]), ("which way is better?", C["param"]), ("→", C["muted"]), ("move a bit", C["best"]))]).arrange(RIGHT, buff=0.3).to_edge(DOWN, buff=0.6)
            self.play(LaggedStart(*[FadeIn(x) for x in loop], lag_ratio=0.5), run_time=2.6)
            self.until(5)
            self.play(Circumscribe(loop, color=C["best"], buff=0.18), run_time=1.5)
            self.until(6)
            self.clear_all(0.4)
            t = T("Slopes", 88, **W).move_to(UP * 0.4)
            s = T("how a machine finds the right direction", 34, C["muted"]).next_to(t, DOWN, buff=0.4)
            self.play(Write(t), run_time=1.0)
            self.show(s, t=0.6)
        self.clear_all()

    def why(self):
        hill = lambda x: 0.125 * (x - 1.6) ** 2 - 1.6
        with self.segment("why"):
            x0 = -3.4
            near = FunctionGraph(hill, x_range=[x0 - 0.8, x0 + 0.8], color=C["best"], stroke_width=8)
            walker = Dot([x0, hill(x0) + 0.2, 0], 0.2, color=C["param"]).set_stroke(WHITE, 4)
            fog = VGroup(*[Ellipse(width=5.5, height=1.4).set_fill("#8b8f99", 0.17).set_stroke(width=0).move_to([x, y, 0]) for x, y in ((-3.5, -1.4), (0, 0.2), (3.8, -1.1), (1.2, -2.3), (4.8, 1.0))])
            self.show(fog, near, walker, t=1.0)
            self.until(1)
            q = T("where is the lowest point?", 34, C["muted"]).move_to([2.6, 2.4, 0])
            self.show(q)
            self.until(2)
            d = np.array([1, 0.25 * (x0 - 1.6), 0])
            d = d / np.linalg.norm(d)
            c = np.array([x0, hill(x0) + 0.8, 0])
            a = Arrow(c, c + 1.7 * d, buff=0, color=WHITE, stroke_width=8)
            self.play(GrowArrow(a), run_time=0.8)
            self.until(3)
            how = T("but how?", 44, C["error"], **W).move_to([2.6, 1.6, 0])
            self.show(how, t=0.5)
            self.until(4)
            self.clear_all(0.4)
            w = T("calculus", 76, C["muted"], **W).move_to(UP * 1.6)
            self.show(w, t=0.7)
            self.until(5)
            self.play(w.animate.scale(0.5).to_edge(UP, buff=0.7), run_time=0.8)
            self.until(6)
            l1 = T("If I change this a tiny bit,", 50, C["param"], **W).move_to(UP * 0.4)
            l2 = T("what happens to that?", 50, C["error"], **W).next_to(l1, DOWN, buff=0.35)
            self.show(l1, t=0.7)
            self.until(6, 1.9)
            self.show(l2, t=0.7)
        self.clear_all()

    # ================================================================= badness, and the first nudge
    def badness(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("badness"):
            self.show(ax, xl, yl, t=0.8)
            self.until(1)
            good = DashedLine(ax.c2p(12, 0), ax.c2p(12, 48), color=C["best"], stroke_width=4)
            gl = T("perfect: 12", 28, C["best"], **W).next_to(ax.c2p(12, 48), UP, buff=0.08)
            self.play(Create(good), FadeIn(gl), run_time=0.8)
            self.until(2)
            rule = VGroup(T("badness =", 32, **W), T("distance from 12", 32, C["param"]), T("× itself", 32)).arrange(DOWN, buff=0.14).move_to(PANEL + UP * 1.9)
            self.show(rule, t=0.8)
            pts = VGroup()
            for k, (t, off) in enumerate(((8, UR), (10, UR), (12, UR))):
                self.until(3 + k)
                seg = Line(ax.c2p(t, 1.2), ax.c2p(12, 1.2), color=C["param"], stroke_width=7) if t != 12 else VMobject()
                e = T(f"{12 - t} × {12 - t} = {B(t)}", 42, C["error"], **W).move_to(PANEL + DOWN * 0.1)
                d = self.here(ax, t, C["error"])
                self.play(FadeIn(e), *( [Create(seg)] if t != 12 else []), run_time=0.7)
                self.play(GrowFromCenter(d), run_time=0.5)
                pts.add(d)
                self.until(3 + k, 2.9 if t != 12 else 1.6)
                self.play(FadeOut(e), FadeOut(seg), run_time=0.3)
            more = VGroup(*[self.here(ax, t, C["error"]) for t in (14, 16, 18)])
            self.play(LaggedStart(*[GrowFromCenter(d) for d in more], lag_ratio=0.4), run_time=1.2)
            self.until(6)
            self.play(Create(curve), run_time=1.6)
            v = T("a valley", 40, C["ink"], **W).move_to(PANEL + DOWN * 0.1)
            self.show(v, t=0.5)
            self.until(7)
            ls = T("= the loss", 40, C["error"], **W).next_to(v, DOWN, buff=0.25)
            self.show(ls, t=0.6)
        self.clear_all()

    def nudge(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("nudge"):
            self.show(ax, xl, yl, t=0.7)
            fog = VGroup(*[Ellipse(width=3.4, height=1.6).set_fill("#8b8f99", 0.2).set_stroke(width=0).move_to(ax.c2p(x, y)) for x, y in ((12, 8), (16, 14), (13, 28), (17.5, 34), (8.5, 38))])
            self.show(fog, t=0.6)
            self.until(1)
            p = self.here(ax, 8)
            pl = T("8 min: 16", 32, C["model"], **W).move_to(PANEL + UP * 1.9)
            self.play(GrowFromCenter(p), FadeIn(pl), run_time=0.7)
            self.until(2)
            al = Arrow(p.get_center() + LEFT * 0.2, p.get_center() + LEFT * 1.3, buff=0, color=C["muted"], stroke_width=7)
            ar = Arrow(p.get_center() + RIGHT * 0.2, p.get_center() + RIGHT * 1.3, buff=0, color=C["muted"], stroke_width=7)
            self.play(GrowArrow(al), GrowArrow(ar), run_time=0.7)
            self.until(3)
            self.play(FadeOut(al), ar.animate.set_color(C["param"]), run_time=0.5)
            self.until(4)
            q = self.here(ax, 9, C["error"])
            ql = T("9 min: 9", 32, C["error"], **W).next_to(pl, DOWN, buff=0.3)
            self.play(FadeOut(ar), GrowFromCenter(q), FadeIn(ql), run_time=0.7)
            self.until(5)
            ch = T("7 points better", 36, C["best"], **W).next_to(ql, DOWN, buff=0.45)
            self.show(ch, t=0.6)
            self.until(6)
            big = Arrow(ax.c2p(9.3, 9), ax.c2p(12.3, 9), buff=0, color=C["best"], stroke_width=10)
            lo = T("longer is better", 32, C["best"], **W).next_to(ch, DOWN, buff=0.3)
            self.play(GrowArrow(big), FadeIn(lo), run_time=0.8)
            self.until(7)
            n = T("a nudge", 52, C["param"], **W).move_to(PANEL + DOWN * 1.9)
            self.show(n, t=0.6, scale=1.2)
        self.clear_all()

    # ================================================================= the slope
    def slope_(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("slope"):
            p, q = self.here(ax, 8), self.here(ax, 9, C["error"])
            self.show(ax, xl, yl, curve, p, q, t=0.8)
            self.until(1)
            run = Line(ax.c2p(8, 16), ax.c2p(9, 16), color=C["param"], stroke_width=8)
            rise = Line(ax.c2p(9, 16), ax.c2p(9, 9), color=C["error"], stroke_width=8)
            top = T("change in badness", 31, C["error"], **W)
            bar = Line(LEFT * 2.0, RIGHT * 2.0, color=C["ink"], stroke_width=4)
            bot = T("change in time", 31, C["param"], **W)
            fr = VGroup(top, bar, bot).arrange(DOWN, buff=0.18).move_to(PANEL + UP * 1.7)
            self.play(Create(rise), FadeIn(top), run_time=0.9)
            self.until(1, 2.0)
            self.play(Create(run), FadeIn(bar), FadeIn(bot), run_time=0.9)
            self.until(2)
            e = VGroup(T("\u22127", 46, C["error"], **W), T("÷", 40), T("1", 46, C["param"], **W), T("=", 40), T("\u22127", 56, C["model"], **W)).arrange(RIGHT, buff=0.24).move_to(PANEL + DOWN * 0.1)
            self.play(LaggedStart(*[FadeIn(x) for x in e], lag_ratio=0.35), run_time=2.2)
            self.until(3)
            n = T("the slope", 50, C["model"], **W).move_to(PANEL + DOWN * 1.25)
            f = lambda x: 16 - 7 * (x - 8)
            sec = Line(ax.c2p(5.6, f(5.6)), ax.c2p(10.2, f(10.2)), color=C["model"], stroke_width=5)
            self.play(FadeIn(n, scale=1.2), Create(sec), run_time=0.8)
            self.bring_to_front(p, q)
            self.until(4)
            self.clear_all(0.4)
            dial = Arc(radius=1.7, start_angle=PI, angle=-PI, color=C["muted"], stroke_width=10).move_to(LEFT * 3.2 + UP * 0.4)
            o = dial.get_bottom()
            ticks = VGroup(*[Line(o + 1.45 * d, o + 1.7 * d, color=C["muted"], stroke_width=5) for d in (np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(PI, 0, 9))])
            needle = Line(o, o + 1.35 * np.array([np.cos(2.45), np.sin(2.45), 0]), color=C["error"], stroke_width=9)
            sp = T("50 kilometres per hour", 34, **W).next_to(o, DOWN, buff=0.45)
            self.play(FadeIn(dial), FadeIn(ticks), FadeIn(needle), FadeIn(sp), run_time=0.8)
            mt = VGroup(T("\u22127 points per minute", 34, C["model"], **W), T("the same kind of number", 28, C["muted"])).arrange(DOWN, buff=0.25).move_to(RIGHT * 3.4 + UP * 0.2)
            self.play(Rotate(needle, -0.9, about_point=o), FadeIn(mt), run_time=1.6)
            self.until(6)
            self.clear_all(0.4)
            g = VGroup()
            for x, h, word, col in ((-4.4, 0.35, "gentle", C["best"]), (0, 1.2, "steeper", C["model"]), (4.4, 2.6, "very steep", C["error"])):
                tri = Polygon([x - 1.4, -0.8, 0], [x + 1.4, -0.8, 0], [x + 1.4, -0.8 + h, 0]).set_fill(col, 0.3).set_stroke(col, 5)
                g.add(VGroup(tri, T(word, 32, col, **W).move_to([x, -1.5, 0])))
            self.play(LaggedStart(*[FadeIn(x) for x in g], lag_ratio=0.35), run_time=1.6)
        self.clear_all()

    def guess(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("guess"):
            self.show(ax, xl, yl, curve, t=0.8)
            self.until(1)
            p = self.here(ax, 14)
            ck = cookie(14, 1.1).move_to(PANEL + UP * 2.0)
            self.play(GrowFromCenter(p), Flash(p, color=C["model"]), FadeIn(ck), run_time=0.9)
            self.until(2)
            q = VGroup(T("a bit longer:", 34, **W), T("up or down?", 34)).arrange(DOWN, buff=0.12).move_to(PANEL + UP * 0.3)
            ar = Arrow(p.get_center() + DOWN * 0.35, p.get_center() + DOWN * 0.35 + RIGHT * 1.1, buff=0, color=C["param"], stroke_width=8)
            self.play(FadeIn(q), GrowArrow(ar), run_time=0.8)
            self.until_pause(0)
            self.countdown(4, position=PANEL + DOWN * 1.4, radius=0.42)
            self.until(3)
            tan = self.touch(ax, 14, 2.6, C["error"])
            ans = T("up: a plus slope", 36, C["error"], **W).move_to(PANEL + DOWN * 1.3)
            self.play(FadeOut(ar), Create(tan), FadeIn(ans), run_time=0.9)
            self.bring_to_front(p)
        self.clear_all()

    # ================================================================= reading it, and making it exact
    def sign(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("sign"):
            t = ValueTracker(7.5)
            col = lambda: C["best"] if abs(slope(t.get_value())) < 0.15 else (C["model"] if t.get_value() < 12 else C["error"])
            tan = always_redraw(lambda: self.touch(ax, t.get_value(), 2.2 if abs(slope(t.get_value())) < 5 else 1.7, col()))
            p = always_redraw(lambda: self.here(ax, t.get_value(), col()))
            self.show(ax, xl, yl, curve, t=0.7)
            self.play(FadeIn(tan), FadeIn(p), run_time=0.5)
            rows = [("\u2212", "turn it up", C["model"]), ("+", "turn it down", C["error"]), ("0", "flat", C["best"])]
            pan = VGroup(*[VGroup(T(a, 64, c, **W).move_to(PANEL + LEFT * 1.6 + UP * (1.7 - 1.5 * k)), T(b, 36, c, **W).move_to(PANEL + LEFT * 0.9 + UP * (1.7 - 1.5 * k), aligned_edge=LEFT)) for k, (a, b, c) in enumerate(rows)])
            self.until(1)
            self.show(pan[0], t=0.6)
            self.until(2)
            self.play(t.animate.set_value(15.5), run_time=1.4)
            self.show(pan[1], t=0.6)
            self.until(3)
            self.play(t.animate.set_value(12), run_time=1.6)
            self.show(pan[2], t=0.6)
            self.until(4)
            self.play(Flash(ax.c2p(12, 0), color=C["best"], line_length=0.3, flash_radius=0.35), run_time=1.0)
        self.clear_all()

    def tiny(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("tiny"):
            p = self.here(ax, 8)
            self.show(ax, xl, yl, curve, p, t=0.8)
            self.until(1)
            def chord(a, b, c):
                return Line(ax.c2p(a, B(a)), ax.c2p(b, B(b)), color=c, stroke_width=9)
            c1, c2 = chord(8, 9, C["model"]), chord(9, 10, C["param"])
            t1 = T("8 to 9:   \u22127", 38, C["model"], **W).move_to(PANEL + UP * 2.0)
            t2 = T("9 to 10:   \u22125", 38, C["param"], **W).next_to(t1, DOWN, buff=0.25)
            self.play(Create(c1), FadeIn(t1), run_time=0.8)
            self.until(1, 2.6)
            self.play(Create(c2), FadeIn(t2), run_time=0.8)
            self.until(2)
            fl = T("it gets flatter", 32, C["muted"]).next_to(t2, DOWN, buff=0.35)
            self.show(fl, t=0.6)
            self.until(3)
            self.fade(c1, c2, t1, t2, fl, t=0.4)
            ring = Circle(0.32, color=C["ink"], stroke_width=5).move_to(p)
            only = T("exactly at 8", 36, **W).move_to(PANEL + UP * 2.2)
            self.play(Create(ring), FadeIn(only), run_time=0.7)
            self.until(4)
            h = ValueTracker(3.0)
            sec = always_redraw(lambda: Line(ax.c2p(6.2, 16 + (B(8 + h.get_value()) - 16) / h.get_value() * -1.8), ax.c2p(9.9, 16 + (B(8 + h.get_value()) - 16) / h.get_value() * 1.9), color=C["model"], stroke_width=5))
            q = always_redraw(lambda: self.here(ax, 8 + h.get_value(), C["error"], 0.11))
            self.play(FadeOut(ring), FadeIn(sec), FadeIn(q), run_time=0.4)
            self.play(h.animate.set_value(1.0), run_time=1.0)
            rows = VGroup()
            for k, (a, b) in enumerate((("nudge 1", "\u22127"), ("nudge 0.1", "\u22127.9"), ("nudge 0.01", "\u22127.99"))):
                y = 1.2 - 0.75 * k
                rows.add(VGroup(T(a, 32, C["param"]).move_to(PANEL + LEFT * 2.0 + UP * y, aligned_edge=LEFT), T(b, 40, C["model"], **W).move_to(PANEL + RIGHT * 0.75 + UP * y, aligned_edge=LEFT)))
            self.show(rows[0], t=0.4)
            self.until(5)
            self.play(h.animate.set_value(0.1), FadeIn(rows[1]), run_time=1.3)
            self.until(6)
            self.play(h.animate.set_value(0.01), FadeIn(rows[2]), run_time=1.0)
            self.until(7)
            end = T("\u22128", 84, C["best"], **W).move_to(PANEL + DOWN * 1.75)
            self.until(7, 1.6)
            self.show(end, t=0.7, scale=1.4)
        self.clear_all()

    def zoom(self):
        ax, xl, yl, curve = self.valley()
        ux, uy = 7.0 / 16, 5.0 / 50  # screen units per minute and per point
        with self.segment("zoom"):
            p = self.here(ax, 8)
            self.show(ax, xl, yl, curve, p, t=0.8)
            R, o = 2.05, PANEL + UP * 0.35
            z = ValueTracker(1.6)
            def look():
                k = z.get_value()
                xs = np.linspace(8 - R / (ux * k), 8 + R / (ux * k), 241)
                pts = np.stack([(xs - 8) * ux * k, (B(xs) - 16) * uy * k, 0 * xs], 1)
                pts = pts[np.linalg.norm(pts, axis=1) < R]
                return VMobject(color=C["ink"], stroke_width=9).set_points_as_corners(o + pts)
            lens = Circle(R, color=C["ink"], stroke_width=9).set_fill("#1b1b1f", 1).move_to(o)
            hand = Line(o + R * np.array([0.72, -0.72, 0]), o + (R + 1.0) * np.array([0.72, -0.72, 0]), color=C["ink"], stroke_width=20)
            inside = always_redraw(look)
            mid = Dot(o, 0.16, color=C["model"])
            tag = always_redraw(lambda: T(f"{z.get_value():.0f} times bigger", 30, C["muted"]).next_to(lens, UP, buff=0.18))
            src = Circle(0.4, color=C["ink"], stroke_width=4).move_to(p)
            self.until(1)
            self.play(FadeIn(hand), FadeIn(lens), FadeIn(inside), FadeIn(mid), FadeIn(tag), Create(src), run_time=0.9)
            self.play(z.animate.set_value(3), run_time=1.0)
            self.until(2)
            self.play(z.animate.set_value(12), src.animate.scale(0.6), run_time=1.6)
            self.until(3)
            self.play(z.animate.set_value(80), src.animate.scale(0.5), run_time=2.6, rate_func=linear)
            self.until(4)
            st = T("a straight line", 38, C["model"], **W).move_to(PANEL + DOWN * 2.6 + LEFT * 0.5)
            d = np.array([ux, slope(8) * uy, 0])
            d = d / np.linalg.norm(d)
            over = DashedLine(o - 1.95 * d, o + 1.95 * d, color=C["model"], stroke_width=6)
            self.play(Create(over), FadeIn(st), run_time=1.0)
            self.until(5)
            name = T("the derivative", 46, C["best"], **W).move_to(st)
            tan = self.touch(ax, 8, 2.0)
            self.play(ReplacementTransform(st, name), Create(tan), run_time=0.9)
            self.bring_to_front(p)
            self.until(6)
            self.play(Circumscribe(name, color=C["best"]), run_time=1.4)
        self.clear_all()

    # ================================================================= the shortcut
    def pattern(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("pattern"):
            self.show(ax, xl, yl, curve, t=0.8)
            heads = VGroup(*[T(s, 27, C["muted"]).move_to(PANEL + RIGHT * x + UP * 2.8) for s, x in (("time", -1.9), ("distance", -0.1), ("slope", 1.8))])
            self.until(1)
            self.show(heads, t=0.6)
            ys = dict(zip((8, 10, 12, 14), (2.05, 1.3, 0.55, -0.2)))
            tans, rows = {}, {}
            def row(t):
                y = ys[t]
                rows[t] = VGroup(T(str(t), 38, **W).move_to(PANEL + LEFT * 1.9 + UP * y), T(fmt(t - 12), 38, C["param"], **W).move_to(PANEL + LEFT * 0.1 + UP * y), T(fmt(slope(t)), 42, C["error"], **W).move_to(PANEL + RIGHT * 1.8 + UP * y))
                tans[t] = VGroup(self.touch(ax, t, 1.0 if t in (10, 14) else 1.5, C["error"]), self.here(ax, t))
                self.play(FadeIn(rows[t]), FadeIn(tans[t]), run_time=0.7)
            self.until(2)
            row(8)
            self.until(3)
            row(10)
            self.until(3, 2.3)
            row(12)
            self.until(4)
            row(14)
            self.until(6)
            two = VGroup(*[T("× 2", 30, C["best"], **W).move_to(PANEL + RIGHT * 0.82 + UP * ys[t]) for t in ys])
            self.play(LaggedStart(*[FadeIn(x) for x in two], lag_ratio=0.3), run_time=1.3)
            self.until(7)
            r = VGroup(T("slope of", 32), T("something²", 40, C["model"], **W), T("= 2 × something", 40, C["best"], **W)).arrange(DOWN, buff=0.14).move_to(PANEL + DOWN * 1.9)
            self.show(r, t=0.8)
            self.until(8)
            self.clear_all(0.4)
            sh = VGroup(*[VGroup(box(a, None, C["model"], 3.4, 1.2, 34), T("→", 40, C["muted"]), box(b, None, C["best"], 3.4, 1.2, 34)).arrange(RIGHT, buff=0.35) for a, b in (("t²", "2t"), ("5t", "5"), ("t³", "3t²"))]).arrange(DOWN, buff=0.35).move_to(LEFT * 2.6)
            cap = T("shortcuts", 40, C["best"], **W).next_to(sh, UP, buff=0.4)
            self.play(FadeIn(cap), LaggedStart(*[FadeIn(x) for x in sh], lag_ratio=0.35), run_time=2.0)
            self.until(9)
            sw = box("PyTorch", "knows all of them", C["param"], 4.8, 2.0, 42).move_to(RIGHT * 4.2)
            self.show(sw, t=0.8)
        self.clear_all()

    # ================================================================= walking down
    def walk(self):
        ax, xl, yl, curve = self.valley()
        with self.segment("walk"):
            self.show(ax, xl, yl, curve, t=0.7)
            self.until(1)
            p = self.here(ax, 8, C["param"], 0.17).set_stroke(WHITE, 3)
            s = VGroup(T("slope", 32, C["muted"]), T("\u22128", 54, C["error"], **W)).arrange(RIGHT, buff=0.3).move_to(PANEL + UP * 2.3)
            self.play(GrowFromCenter(p), FadeIn(s), run_time=0.8)
            self.until(2)
            tan = self.touch(ax, 8, 1.5, C["error"])
            upd = np.array(ax.c2p(7, 24)) - np.array(ax.c2p(8, 16))
            upd = upd / np.linalg.norm(upd)
            ua = Arrow(p.get_center() + RIGHT * 0.35 + UP * 0.1, p.get_center() + RIGHT * 0.35 + UP * 0.1 + 1.5 * upd, buff=0, color=C["error"], stroke_width=8)
            da = Arrow(p.get_center() + LEFT * 0.35 + DOWN * 0.05, p.get_center() + LEFT * 0.35 + DOWN * 0.05 - 1.3 * upd, buff=0, color=C["best"], stroke_width=8)
            self.play(Create(tan), GrowArrow(ua), run_time=0.8)
            self.until(2, 2.6)
            self.play(GrowArrow(da), run_time=0.8)
            self.until(3)
            self.fade(tan, ua, da, t=0.4)
            self.until(4)
            e1 = T("one tenth of 8 = 0.8", 34, C["param"], **W).move_to(PANEL + UP * 1.3)
            self.show(e1, t=0.6)
            self.until(5)
            e2 = VGroup(T("8 + 0.8 =", 40), T("8.8", 50, C["best"], **W)).arrange(RIGHT, buff=0.25).move_to(PANEL + UP * 0.45)
            self.show(e2, t=0.5)
            t, trail = 8.0, VGroup()
            def go(rt):
                nonlocal t
                n = t - 0.1 * slope(t)
                mark = self.here(ax, t, C["best"], 0.08)
                self.add(mark)
                trail.add(mark)
                self.play(p.animate.move_to(ax.c2p(n, B(n))), run_time=rt)
                t = n
            go(0.9)
            self.until(6)
            s2 = T("\u22126.4", 54, C["error"], **W).move_to(s[1], aligned_edge=LEFT)
            e3 = VGroup(T("8.8 + 0.64 =", 40), T("9.44", 50, C["best"], **W)).arrange(RIGHT, buff=0.25).move_to(PANEL + DOWN * 0.45)
            self.play(FadeOut(s[1]), FadeIn(s2), run_time=0.5)
            self.until(6, 2.2)
            self.show(e3, t=0.5)
            go(0.8)
            self.until(7)
            for _ in range(12):
                go(0.3)
            self.until(8)
            g = T("gradient descent", 42, C["best"], **W).move_to(PANEL + DOWN * 1.8)
            self.show(g, t=0.7, scale=1.2)
        self.clear_all()

    def step(self):
        ax, xl, yl, curve = self.valley()
        def path(rate, n, t=8.0):
            out = [t]
            for _ in range(n):
                t = t - rate * slope(t)
                out.append(t)
            return out
        def hops(ts, color, w=6):
            g = VGroup()
            for a, b in zip(ts[:-1], ts[1:]):
                A, D = ax.c2p(a, B(a)), ax.c2p(b, B(b))
                g.add(VGroup(Line(A, D, color=color, stroke_width=w), Dot(D, 0.1, color=color)))
            return g
        with self.segment("step"):
            name = T("learning rate", 44, C["param"], **W).move_to(PANEL + UP * 2.3)
            p0 = self.here(ax, 8, C["param"], 0.17).set_stroke(WHITE, 3)
            self.show(ax, xl, yl, curve, p0, t=0.8)
            self.until(0, 2.8)
            self.show(name, t=0.6)
            self.until(1)
            a = hops(path(0.01, 9), C["model"], 5)
            ta = VGroup(T("too small", 36, C["model"], **W), T("it takes forever", 28)).arrange(DOWN, buff=0.12).move_to(PANEL + UP * 1.0)
            self.play(FadeIn(ta), LaggedStart(*[FadeIn(x) for x in a], lag_ratio=0.6), run_time=2.8)
            self.until(2)
            self.fade(a, t=0.3)
            tb = VGroup(T("too big", 36, C["error"], **W), T("it jumps over the valley", 28)).arrange(DOWN, buff=0.12).move_to(PANEL + DOWN * 0.3)
            b = hops(path(0.85, 1), C["error"])
            self.play(FadeIn(tb), Create(b[0][0]), run_time=0.9)
            self.play(FadeIn(b[0][1]), run_time=0.3)
            self.until(3)
            self.fade(b, t=0.3)
            c = hops(path(1.0, 1), C["error"])
            self.play(Create(c[0][0]), FadeIn(c[0][1]), run_time=0.7)
            w = Dot(ax.c2p(16, 16), 0.16, color=C["error"])
            self.add(w)
            for k in range(4):
                self.play(w.animate.move_to(ax.c2p(8 if k % 2 == 0 else 16, 16)), run_time=0.55)
            self.until(4)
            self.fade(c, w, t=0.3)
            d = hops(path(1.09, 4), C["error"])
            for x in d:
                self.play(Create(x[0]), FadeIn(x[1]), run_time=0.55)
            boom = T("it explodes", 40, C["error"], **W).move_to(PANEL + DOWN * 1.6)
            self.show(boom, t=0.5, scale=1.3)
        self.clear_all()

    def flat(self):
        F = lambda t: ((t - 7) ** 2 * (t - 16) ** 2) / 25 + 0.8 * (16 - t)
        with self.segment("flat"):
            ax = Axes(x_range=[4, 19, 1], y_range=[-2, 36, 10], x_length=11.5, y_length=5.0, axis_config={"stroke_opacity": 0, "include_ticks": False}, tips=False).move_to(DOWN * 0.3)
            curve = ax.plot(F, x_range=[4.75, 18.65], color=C["ink"], stroke_width=6)
            self.play(Create(curve), run_time=1.2)
            self.until(1)
            fl = lambda t, c: Line(ax.c2p(t - 1, F(t)), ax.c2p(t + 1, F(t)), color=c, stroke_width=7)
            z = T("slope 0", 32, C["muted"], **W).to_edge(UP, buff=0.5)
            f1, f2, f3 = fl(7.13, C["error"]), fl(11.25, C["error"]), fl(16.12, C["best"])
            self.play(FadeIn(z), Create(f1), Create(f2), Create(f3), run_time=1.0)
            self.until(2)
            w = Dot(ax.c2p(5.2, F(5.2)), 0.2, color=C["param"]).set_stroke(WHITE, 4)
            self.show(w, t=0.3)
            self.play(MoveAlongPath(w, ax.plot(F, x_range=[5.2, 7.13])), run_time=1.2)
            d1 = T("a small dip", 32, C["error"], **W).next_to(ax.c2p(7.13, F(7.13)), DOWN, buff=0.4)
            self.show(d1, t=0.4)
            self.until(2, 3.6)
            d3 = T("much deeper", 32, C["best"], **W).next_to(ax.c2p(16.12, F(16.12)), DOWN, buff=0.35)
            self.show(d3, t=0.5)
            self.until(3)
            d2 = T("the top of a hill", 32, C["error"], **W).next_to(ax.c2p(11.25, F(11.25)), UP, buff=0.35)
            self.play(w.animate.move_to(ax.c2p(11.25, F(11.25))), FadeIn(d2), run_time=0.9)
            self.until(4)
            fog = VGroup(*[Ellipse(width=5.0, height=2.2).set_fill("#8b8f99", 0.3).set_stroke(width=0).move_to(ax.c2p(x, y)) for x, y in ((6, 18), (8, 6), (15, 22), (16.5, 6), (13.5, 10), (18, 16))])
            self.play(FadeIn(fog), run_time=1.2)
        self.clear_all()

    def recap(self):
        with self.segment("recap"):
            cards = VGroup(box("Slope", "what one tiny nudge does", C["model"], 4.2, 2.1, 38), box("Sign and size", "which way, and how steep", C["error"], 4.2, 2.1, 38),
                           box("Step", "a little, against the slope", C["best"], 4.2, 2.1, 38)).arrange(RIGHT, buff=0.35).move_to(UP * 0.6)
            for k in range(3):
                self.until(k + 1)
                self.show(cards[k], t=0.8, shift=UP * 0.2)
            self.until(3, 2.0)
            self.show(T("new time = old time \u2212 learning rate × slope", 38, C["param"], **W).to_edge(DOWN, buff=0.9), t=0.8)
        self.clear_all()
        with self.segment("outro"):
            yt = T("Your turn", 76, **W).move_to(UP * 0.4)
            self.show(yt, t=0.8, scale=0.9)
            self.until(1)
            self.show(T("scroll down and move the point  ↓", 34, C["model"]).next_to(yt, DOWN, buff=0.6), t=0.8)
        self.wait(1.0)
