"""Module 03, part 2: Gradients and the chain rule.  Narration: script.md.
Build: uv run python videos/build.py 03-calculus-gradients-2"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from matplotlib import colormaps
from manim import *

from kit import PALETTE as C, LessonScene, T, arrow_between, box

PANEL = RIGHT * 4.4
W = dict(weight=BOLD)
M = "\u2212"


def bad(t, s):
    return (t - 12) ** 2 + 2 * (s - 5) ** 2


def grad(t, s):
    return np.array([2 * (t - 12), 4 * (s - 5)])


def fmt(v, d=1):
    s = f"{v:.{d}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s).replace("-", M)


def cookie(minutes, sugar, s=1.0):
    """Colour shows the baking time, white crumbs show the sugar."""
    a, b, k = ("#ecd3a4", "#cf9a55", (minutes - 8) / 4) if minutes <= 12 else ("#cf9a55", "#6b4428", (minutes - 12) / 4)
    base = Circle(0.7).set_fill(interpolate_color(ManimColor(a), ManimColor(b), float(np.clip(k, 0, 1))), 1).set_stroke(width=0)
    chips = VGroup(*[Dot([x, y, 0], 0.085, color="#4a2d1a") for x, y in ((-0.3, 0.22), (0.2, 0.32), (0.02, -0.06), (-0.32, -0.26), (0.34, -0.2))])
    rng = np.random.default_rng(4)
    crumbs = VGroup()
    for _ in range(int(sugar * 6)):
        r, th = 0.6 * np.sqrt(rng.random()), TAU * rng.random()
        crumbs.add(Square(0.045).set_fill(WHITE, 1).set_stroke(width=0).move_to([r * np.cos(th), r * np.sin(th), 0]))
    return VGroup(base, chips, crumbs).scale(s)


class Lesson(LessonScene):
    PARTS = [["hook", "two"], ["one"], ["gradient", "map_"], ["guess", "walk"], ["billion", "chain"], ["student"], ["backward"], ["check", "recap"]]

    # ---- the map from above ------------------------------------------------------
    U = 0.44  # screen units per minute and per spoon: equal, so right angles look right

    def ground(self, center=LEFT * 2.3 + UP * 0.1):
        w, h = 16 * self.U, 10 * self.U
        ax = Axes(x_range=[4, 20, 4], y_range=[0, 10, 2], x_length=w, y_length=h, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 24}).move_to(center)
        X, Y = np.meshgrid(np.linspace(4, 20, 320), np.linspace(10, 0, 200))
        z = np.sqrt(bad(X, Y)) / np.sqrt(bad(4, 0))
        img = ImageMobject((colormaps["viridis"](z)[..., :3] * 235).astype(np.uint8)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.stretch_to_fit_width(w).stretch_to_fit_height(h).move_to(ax.c2p(12, 5))
        rings = VGroup(*[Ellipse(width=2 * np.sqrt(L) * self.U, height=2 * np.sqrt(L / 2) * self.U).move_to(ax.c2p(12, 5)) for L in (1, 4, 10, 20, 34)]).set_stroke(WHITE, 2, opacity=0.45)
        xl = T("minutes", 25, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.4)
        yl = T("spoons of sugar", 25, C["muted"]).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.42)
        return ax, img, rings, xl, yl

    @staticmethod
    def pin(ax, t, s):
        return Dot(ax.c2p(t, s), 0.16, color=C["param"]).set_stroke(WHITE, 4)

    @staticmethod
    def ray(ax, t, s, v, color, k=0.15):
        return Arrow(ax.c2p(t, s), ax.c2p(t + k * v[0], s + k * v[1]), buff=0, color=color, stroke_width=10, max_tip_length_to_length_ratio=0.25, max_stroke_width_to_length_ratio=12)

    def knob(self, name, value, x, y, color=None, s=1.0):
        c = Circle(0.62, stroke_color=color or C["param"], stroke_width=7).set_fill(C["bg"], 1)
        p = Line(ORIGIN, UP * 0.45, color=color or C["param"], stroke_width=8)
        g = VGroup(c, p).scale(s).move_to([x, y, 0])
        return VGroup(g, T(name, 28, C["muted"]).next_to(g, UP, buff=0.2), T(value, 34, **W).next_to(g, DOWN, buff=0.22))

    # ================================================================= opening
    def hook(self):
        with self.segment("hook"):
            k = self.knob("baking time", "8", 0, 0.3, s=1.5)
            self.show(k, t=0.8)
            self.until(1)
            self.fade(k, t=0.3)
            names = ("baking time", "sugar", "butter", "oven heat")
            ks = VGroup(*[self.knob(n, "?", x, 0.4) for n, x in zip(names, (-4.8, -1.6, 1.6, 4.8))])
            self.show(ks[0], t=0.4)
            self.until(2)
            self.play(LaggedStart(*[FadeIn(x) for x in ks[1:]], lag_ratio=0.55), run_time=2.0)
            self.until(3)
            self.fade(ks, t=0.3)
            many = VGroup(*[VGroup(Circle(0.13, stroke_color=C["param"], stroke_width=2.5), Line(ORIGIN, UP * 0.1, color=C["param"], stroke_width=2.5).rotate(a, about_point=ORIGIN)) for a in np.random.default_rng(1).uniform(-2.4, 2.4, 420)]).arrange_in_grid(14, 30, buff=0.12)
            self.play(LaggedStart(*[FadeIn(x) for x in many], lag_ratio=0.003), run_time=1.5)
            self.until(4)
            self.play(many.animate.set_stroke(opacity=0.22), run_time=0.5)
            q = VGroup(T("which one?", 50, C["model"], **W), T("which way?", 50, C["error"], **W), T("how far?", 50, C["best"], **W)).arrange(DOWN, buff=0.4)
            self.play(LaggedStart(*[FadeIn(x) for x in q], lag_ratio=0.6), run_time=2.2)
        self.clear_all()

    def two(self):
        with self.segment("two"):
            a, b = self.knob("minutes", "12", -4.6, 1.2, C["best"]), self.knob("spoons of sugar", "5", -1.6, 1.2, C["best"])
            self.show(a, b, t=0.8)
            self.until(1)
            good = cookie(12, 5, 1.5).move_to([-3.1, -1.6, 0])
            gl = T("perfect", 30, C["best"], **W).next_to(good, DOWN, buff=0.25)
            self.show(good, gl, t=0.7)
            self.until(2)
            a2, b2 = self.knob("minutes", "8", 2.2, 1.2, C["error"]), self.knob("spoons of sugar", "8", 5.2, 1.2, C["error"])
            a2[0][1].rotate(0.9, about_point=a2[0][0].get_center())
            b2[0][1].rotate(-0.9, about_point=b2[0][0].get_center())
            ours = cookie(8, 8, 1.5).move_to([3.7, -1.6, 0])
            ol = T("too raw, too sweet", 30, C["error"], **W).next_to(ours, DOWN, buff=0.25)
            self.show(a2, b2, t=0.7)
            self.show(ours, ol, t=0.7)
            self.until(3)
            n = VGroup(T("badness", 28, C["muted"]), T("34", 60, C["error"], **W)).arrange(DOWN, buff=0.05).move_to([5.9, -1.6, 0])
            self.show(n, t=0.6, scale=1.2)
            self.until(4)
            self.play(Circumscribe(n, color=C["error"]), run_time=1.3)
        self.clear_all()

    # ================================================================= one knob at a time
    def one(self):
        with self.segment("one"):
            a, b = self.knob("minutes", "8", -4.4, 1.0, s=1.3), self.knob("spoons of sugar", "8", 4.4, 1.0, s=1.3)
            n = VGroup(T("badness", 30, C["muted"]), T("34", 72, C["error"], **W)).arrange(DOWN, buff=0.1).move_to(UP * 1.0)
            self.show(a, b, n, t=0.8)
            def lock(k):
                body = RoundedRectangle(corner_radius=0.06, width=0.62, height=0.46).set_fill(C["muted"], 1).set_stroke(width=0)
                sh = Arc(radius=0.19, start_angle=0, angle=PI, color=C["muted"], stroke_width=8).next_to(body, UP, buff=-0.02)
                return VGroup(body, sh).next_to(k[0], RIGHT if k is a else LEFT, buff=0.2)
            self.until(0, 1.5)
            lb = lock(b)
            self.play(FadeIn(lb), b.animate.set_opacity(0.3), run_time=0.6)
            self.until(1)
            self.play(Rotate(a[0][1], -0.35, about_point=a[0][0].get_center()), run_time=0.9)
            self.until(2)
            sa = T(f"slope {M}8", 44, C["best"], **W).move_to([-4.4, -1.6, 0])
            ha = T("longer helps", 30, C["best"]).next_to(sa, DOWN, buff=0.15)
            self.show(sa, t=0.5)
            self.until(2, 1.7)
            self.show(ha, t=0.5)
            self.until(3)
            la = lock(a)
            self.play(Rotate(a[0][1], 0.35, about_point=a[0][0].get_center()), FadeOut(lb), b.animate.set_opacity(1), run_time=0.8)
            b[0][0].set_fill(C["bg"], 1)
            self.play(FadeIn(la), a.animate.set_opacity(0.3), run_time=0.4)
            self.play(Rotate(b[0][1], -0.35, about_point=b[0][0].get_center()), run_time=0.8)
            self.until(4)
            sb = T("slope +12", 44, C["error"], **W).move_to([4.4, -1.6, 0])
            hb = T("more sugar hurts", 30, C["error"]).next_to(sb, DOWN, buff=0.15)
            self.show(sb, t=0.5)
            self.until(4, 1.9)
            self.show(hb, t=0.5)
            self.until(5)
            self.play(FadeOut(la), a.animate.set_opacity(1), run_time=0.4)
            q = T("both at once?", 34, **W).move_to(DOWN * 0.9)
            self.show(q, t=0.5)
            self.until(6)
            who = T("which one did it?", 34, C["error"], **W).move_to(DOWN * 1.5)
            self.show(who, t=0.5)
            self.until(7)
            self.fade(q, who, t=0.3)
            self.show(T("partial derivative = one knob's slope, the others stay still", 34, C["param"], **W).to_edge(DOWN, buff=0.45), t=0.8)
        self.clear_all()

    def gradient(self):
        with self.segment("gradient"):
            a = VGroup(T("time", 32, C["muted"]), T(f"{M}8", 80, C["best"], **W)).arrange(DOWN, buff=0.15).move_to(LEFT * 2.6 + UP * 0.8)
            b = VGroup(T("sugar", 32, C["muted"]), T("12", 80, C["error"], **W)).arrange(DOWN, buff=0.15).move_to(RIGHT * 2.6 + UP * 0.8)
            self.show(a, t=0.6)
            self.until(0, 3.0)
            self.show(b, t=0.6)
            self.until(1)
            lp, cm, rp = T("(", 92, **W), T(",", 92, **W), T(")", 92, **W)
            n1, n2 = a[1].copy(), b[1].copy()
            row = VGroup(lp, n1, cm, n2, rp).arrange(RIGHT, buff=0.22).move_to(UP * 0.5)
            cm.shift(DOWN * 0.35)
            t1, t2 = n1.copy(), n2.copy()
            self.play(FadeOut(a[0]), FadeOut(b[0]), a[1].animate.move_to(t1), b[1].animate.move_to(t2), FadeIn(lp), FadeIn(cm), FadeIn(rp), run_time=1.2)
            self.until(2)
            v = T("a vector", 40, C["model"], **W).next_to(row, UP, buff=0.5)
            self.show(v, t=0.6)
            self.until(3)
            g = T("the gradient", 60, C["best"], **W).next_to(row, DOWN, buff=0.55)
            self.show(g, t=0.7, scale=1.2)
            self.until(4)
            self.show(T("one slope for every knob", 38).next_to(g, DOWN, buff=0.3), t=0.7)
        self.clear_all()

    def map_(self):
        ax, img, rings, xl, yl = self.ground()
        with self.segment("map"):
            g = T(f"({M}8, 12)", 46, C["error"], **W).move_to(PANEL + UP * 2.5)
            self.show(g, t=0.6)
            self.until(1)
            self.play(FadeIn(img), FadeIn(ax), FadeIn(xl), FadeIn(yl), run_time=1.0)
            self.until(2)
            self.play(LaggedStart(*[Create(r) for r in rings], lag_ratio=0.25), run_time=1.8)
            low = Dot(ax.c2p(12, 5), 0.1, color=C["best"])
            ll = T("lowest", 25, WHITE, **W).next_to(low, DOWN, buff=0.12)
            self.until(2, 3.2)
            self.show(low, ll, t=0.5)
            self.until(3)
            p = self.pin(ax, 8, 8)
            pl = T("we are here", 25, WHITE, **W).next_to(p, LEFT, buff=0.15)
            self.play(GrowFromCenter(p), FadeIn(pl), run_time=0.7)
            self.until(4)
            up = self.ray(ax, 8, 8, grad(8, 8), C["error"])
            self.play(FadeOut(pl), GrowArrow(up), run_time=0.8)
            self.bring_to_front(p)
            self.until(5)
            u = VGroup(T("the gradient", 36, C["error"], **W), T("points straight uphill", 28)).arrange(DOWN, buff=0.12).move_to(PANEL + UP * 1.2)
            self.show(u, t=0.7)
            self.until(6)
            dn = self.ray(ax, 8, 8, -grad(8, 8), C["best"])
            d = VGroup(T("so walk", 36, C["best"], **W), T("the opposite way", 36, C["best"], **W)).arrange(DOWN, buff=0.08).move_to(PANEL + DOWN * 0.6)
            self.play(GrowArrow(dn), FadeIn(d), run_time=0.9)
            self.bring_to_front(p)
        self.clear_all()

    # ================================================================= reading it, using it
    def guess(self):
        ax, img, rings, xl, yl = self.ground()
        with self.segment("guess"):
            self.play(*[FadeIn(m) for m in (img, ax, rings, xl, yl)], run_time=0.8)
            self.until(1)
            p = self.pin(ax, 16, 5)
            g = T("(8, 0)", 60, C["error"], **W).move_to(PANEL + UP * 2.2)
            lab = T("time, sugar", 28, C["muted"]).next_to(g, DOWN, buff=0.12)
            self.play(GrowFromCenter(p), FadeIn(g), FadeIn(lab), run_time=0.8)
            self.until(2)
            q = VGroup(T("time: ?", 38, **W), T("sugar: ?", 38, **W)).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(PANEL + UP * 0.2)
            self.show(q, t=0.6)
            self.until_pause(0)
            self.countdown(4, position=PANEL + DOWN * 1.6, radius=0.42)
            self.until(3)
            a1 = T("time: shorter", 38, C["best"], **W).move_to(q[0], aligned_edge=LEFT).shift(LEFT * 0.4)
            dn = self.ray(ax, 16, 5, -grad(16, 5), C["best"], 0.2)
            self.play(FadeOut(q[0]), FadeIn(a1), GrowArrow(dn), run_time=0.8)
            self.bring_to_front(p)
            self.until(4)
            a2 = T("sugar: leave it", 38, C["best"], **W).move_to(q[1], aligned_edge=LEFT).shift(LEFT * 0.4)
            self.play(FadeOut(q[1]), FadeIn(a2), run_time=0.6)
        self.clear_all()

    def walk(self):
        ax, img, rings, xl, yl = self.ground()
        with self.segment("walk"):
            p = self.pin(ax, 8, 8)
            self.play(*[FadeIn(m) for m in (img, ax, rings, xl, yl, p)], run_time=0.8)
            self.until(1)
            r = VGroup(T("each knob moves by", 26, C["param"], **W), T("a tenth of its slope", 26, C["param"], **W)).arrange(DOWN, buff=0.06).move_to(PANEL + UP * 3.0)
            self.show(r, t=0.6)
            self.until(2)
            l1 = VGroup(T("time", 28, C["muted"]), T(f"8 + 0.8 = 8.8", 36, **W)).arrange(DOWN, buff=0.08).move_to(PANEL + UP * 1.9)
            l2 = VGroup(T("sugar", 28, C["muted"]), T(f"8 {M} 1.2 = 6.8", 36, **W)).arrange(DOWN, buff=0.08).move_to(PANEL + UP * 0.75)
            self.show(l1, t=0.5)
            self.until(2, 2.2)
            self.show(l2, t=0.5)
            pos, val = np.array([8.0, 8.0]), None
            def go(rt):
                nonlocal pos
                new = pos - 0.1 * grad(*pos)
                ln = Line(ax.c2p(*pos), ax.c2p(*new), color=WHITE, stroke_width=6)
                dt = Dot(ax.c2p(*pos), 0.07, color=WHITE)
                self.add(dt)
                self.bring_to_front(p)
                self.play(Create(ln), p.animate.move_to(ax.c2p(*new)), run_time=rt)
                self.bring_to_front(p)
                pos = new
            go(1.0)
            self.until(3)
            bl = T("badness", 28, C["muted"]).move_to(PANEL + DOWN * 0.5)
            val = T("34  →  17", 50, C["error"], **W).next_to(bl, DOWN, buff=0.1)
            self.show(bl, val, t=0.7)
            self.until(4)
            go(0.9)
            v2 = T("9", 50, C["error"], **W).move_to(val)
            self.play(FadeOut(val), FadeIn(v2), run_time=0.3)
            self.until(5)
            each = VGroup(T("big slope: big correction", 28, C["model"]), T("small slope: small correction", 28, C["model"])).arrange(DOWN, buff=0.12).move_to(PANEL + DOWN * 2.3)
            self.show(each[0], t=0.5)
            self.until(5, 2.6)
            self.show(each[1], t=0.5)
            self.until(6)
            for _ in range(9):
                go(0.24)
            v3 = T("0.1", 50, C["best"], **W).move_to(v2)
            self.play(FadeOut(v2), FadeIn(v3), Flash(p, color=C["best"]), run_time=0.6)
        self.clear_all()

    # ================================================================= the shortcut
    def billion(self):
        with self.segment("billion"):
            r = VGroup(T("2 knobs", 40, C["param"], **W), T("2 nudges", 40, C["best"], **W)).arrange(RIGHT, buff=1.4).move_to(UP * 2.2)
            self.show(r, t=0.7)
            self.until(1)
            r2 = VGroup(T("1,000,000,000 knobs", 44, C["param"], **W)).move_to(UP * 0.7)
            self.show(r2, t=0.7)
            self.until(2)
            r3 = T("1,000,000,000 runs of the model", 44, C["error"], **W).move_to(DOWN * 0.3)
            r4 = T("for one single step", 34).next_to(r3, DOWN, buff=0.2)
            self.show(r3, t=0.7)
            self.until(2, 3.4)
            self.show(r4, t=0.6)
            self.until(3)
            y = T("years", 80, C["error"], **W).move_to(DOWN * 2.4)
            self.show(y, t=0.7, scale=1.3)
            self.until(4)
            self.clear_all(0.4)
            self.show(T("there is a better way", 56, C["best"], **W), t=0.8)
        self.clear_all()

    def dial(self, x, title, unit):
        o = np.array([x, 0.35, 0])
        arc = Arc(radius=1.05, start_angle=PI, angle=-PI, arc_center=o, color=C["grid"], stroke_width=16)
        hand = Line(o, o + LEFT * 0.0 + UP * 0.85, color=C["model"], stroke_width=9)
        hub = Dot(o, 0.12, color=C["ink"])
        return VGroup(arc, hand, hub, T(title, 32, **W).move_to([x, 1.9, 0]), T(unit, 25, C["muted"]).move_to([x, -0.2, 0])), o

    def chain(self):
        with self.segment("chain"):
            (d1, o1), (d2, o2), (d3, o3) = self.dial(-4.9, "dial", "clicks"), self.dial(0, "oven", "degrees"), self.dial(4.9, "colour", "shades")
            ds = [(d1, o1), (d2, o2), (d3, o3)]
            for d, _ in ds:
                d.shift(UP * 0.7)
            self.until(1)
            ar = [Arrow([a, 1.3, 0], [b, 1.3, 0], buff=0, color=C["muted"], stroke_width=7) for a, b in ((-3.3, -1.6), (1.6, 3.3))]
            self.show(d1, t=0.5)
            self.until(1, 2.2)
            self.play(GrowArrow(ar[0]), FadeIn(d2), run_time=0.6)
            self.until(1, 4.0)
            self.play(GrowArrow(ar[1]), FadeIn(d3), run_time=0.6)
            up = UP * 0.7
            self.until(2)
            s1 = VGroup(T("× 20", 46, C["param"], **W), T("degrees per click", 24, C["muted"])).arrange(DOWN, buff=0.08).move_to([-2.45, -0.75, 0])
            self.play(Rotate(d1[1], -0.4, about_point=o1 + up), run_time=0.5)
            self.play(Rotate(d2[1], -0.7, about_point=o2 + up), FadeIn(s1), run_time=0.8)
            self.until(3)
            s2 = VGroup(T("× 0.5", 46, C["param"], **W), T("shades per degree", 24, C["muted"])).arrange(DOWN, buff=0.08).move_to([2.45, -0.75, 0])
            self.play(Rotate(d3[1], -0.6, about_point=o3 + up), FadeIn(s2), run_time=0.8)
            self.until(4)
            q = T("one click  =  ? shades", 40, **W).move_to(DOWN * 2.4)
            self.show(q, t=0.6)
            self.until(5)
            e = VGroup(T("20  ×  0.5  =", 46, **W), T("10 shades", 54, C["best"], **W)).arrange(RIGHT, buff=0.35).move_to(q)
            self.play(FadeOut(q), FadeIn(e), run_time=0.7)
            self.until(6)
            n = T("the chain rule: multiply along the way", 40, C["best"], **W).to_edge(DOWN, buff=0.4)
            self.show(n, t=0.7)
            self.until(7)
            self.clear_all(0.3)
            wm = T("why multiply?", 54, C["param"], **W)
            self.show(wm, t=0.4)
            self.until(8)
            self.fade(wm, t=0.3)
            def gear(r, teeth, col):
                body = Circle(r).set_fill(col, 0.35).set_stroke(col, 6)
                tt = VGroup(*[Square(0.3).set_fill(col, 1).set_stroke(width=0).move_to([(r + 0.1) * np.cos(a), (r + 0.1) * np.sin(a), 0]).rotate(a) for a in np.linspace(0, TAU, teeth, endpoint=False)])
                mark = Line(ORIGIN, UP * r * 0.8, color=WHITE, stroke_width=7)
                return VGroup(tt, body, mark)
            g1, g2, g3 = gear(1.5, 16, C["model"]).move_to(LEFT * 3.4), gear(0.75, 8, C["param"]).move_to(LEFT * 0.85), gear(1.1, 12, C["best"]).move_to(RIGHT * 1.3)
            cap = T("each one passes the change on", 36, **W).to_edge(DOWN, buff=0.7)
            self.show(g1, g2, g3, cap, t=0.6)
            c1, c2, c3 = g1[1].get_center(), g2[1].get_center(), g3[1].get_center()
            self.play(Rotate(g1, -1.6, about_point=c1), Rotate(g2, 3.2, about_point=c2), Rotate(g3, -2.13, about_point=c3), run_time=max(2.0, self.left() - 0.3), rate_func=linear)
        self.clear_all()

    def student(self):
        with self.segment("student"):
            ex = T("back to the exam scores", 46, C["model"], **W)
            self.show(ex, t=0.7)
            self.until(1)
            self.fade(ex, t=0.3)
            info = VGroup(T("learned 8 hours", 34), T("scored 76", 34, C["ink"], **W), T("guess 35", 34, C["model"], **W), T("miss 41", 34, C["error"], **W)).arrange(RIGHT, buff=0.8).to_edge(UP, buff=0.6)
            self.show(info[0], t=0.4)
            self.until(1, 1.9)
            self.show(info[1], t=0.4)
            self.until(1, 3.6)
            self.show(info[2], t=0.4)
            self.until(2)
            self.show(info[3], t=0.4)
            bx = [box("steepness", "the knob", C["param"], 2.7, 1.4, 30), box("guess", None, C["model"], 2.3, 1.4, 30), box("miss", None, C["error"], 2.3, 1.4, 30), box("miss²", "the loss", C["error"], 2.5, 1.4, 30)]
            row = VGroup(*bx).arrange(RIGHT, buff=1.15).move_to(UP * 0.9)
            ar = [arrow_between(a, b) for a, b in zip(bx[:-1], bx[1:])]
            self.play(LaggedStart(*[FadeIn(m) for m in (bx[0], ar[0], bx[1], ar[1], bx[2], ar[2], bx[3])], lag_ratio=0.3), run_time=2.4)
            vals = []
            for k, (v, why) in enumerate((("8", "the hours"), (f"{M}1", "guess up, miss down"), ("82", "2 × 41"))):
                x = ar[k].get_center()[0]
                g = VGroup(T(f"× {v}" if v[0] != M else f"× ({v})", 44, C["best"], **W), T(why, 24, C["muted"])).arrange(DOWN, buff=0.1).move_to([x, -0.75, 0])
                self.until(3 + k)
                self.play(Indicate(ar[k], color=C["best"]), FadeIn(g), run_time=0.9)
                vals.append(g)
            self.until(6)
            e = T(f"8  ×  ({M}1)  ×  82", 48, **W).move_to(DOWN * 2.2 + LEFT * 1.6)
            self.show(e, t=0.8)
            self.until(7)
            r = T(f"=  {M}656", 60, C["best"], **W).next_to(e, RIGHT, buff=0.4)
            self.show(r, t=0.6, scale=1.2)
            self.until(8)
            self.play(Circumscribe(bx[0], color=C["best"]), run_time=0.9)
            self.show(T("steepness: turn it up", 36, C["best"], **W).to_edge(DOWN, buff=0.4), t=0.6)
        self.clear_all()

    def backward(self):
        with self.segment("backward"):
            xs = np.linspace(-5.6, 5.6, 6)
            nodes = [box(s, None, C["model"] if i < 5 else C["error"], 1.45, 1.1, 27).move_to([x, 0.9, 0]) for i, (s, x) in enumerate(zip(("step 1", "step 2", "step 3", "step 4", "step 5", "loss"), xs))]
            ar = [arrow_between(a, b) for a, b in zip(nodes[:-1], nodes[1:])]
            kn = []
            for i in range(5):
                g = VGroup(*[VGroup(Circle(0.13, stroke_color=C["param"], stroke_width=3), Line(ORIGIN, UP * 0.1, color=C["param"], stroke_width=3)) for _ in range(9)]).arrange_in_grid(3, 3, buff=0.09).move_to([xs[i], -1.0, 0])
                kn.append(VGroup(g, Line(g.get_top() + UP * 0.08, nodes[i].get_bottom(), color=C["param"], stroke_width=3)))
            self.play(LaggedStart(*[FadeIn(VGroup(n, *( [ar[i]] if i < 5 else []))) for i, n in enumerate(nodes)], lag_ratio=0.2), run_time=1.6)
            self.play(LaggedStart(*[FadeIn(k) for k in kn], lag_ratio=0.15), run_time=1.2)
            self.until(1)
            self.play(*[Circumscribe(n, color=C["error"]) for n in nodes[4:]], run_time=1.6)
            self.until(2)
            tok = Dot(nodes[5].get_top() + UP * 0.45, 0.2, color=C["best"]).set_stroke(WHITE, 4)
            lab = T("start here, walk back", 34, C["best"], **W).to_edge(UP, buff=0.45)
            self.show(tok, lab, t=0.6)
            back = []
            for i in range(4, -1, -1):
                a = CurvedArrow(nodes[i + 1].get_top() + UP * 0.12, nodes[i].get_top() + UP * 0.12, angle=PI / 2.6, color=C["best"], stroke_width=6)
                back.append(a)
                self.play(Create(a), tok.animate.move_to(nodes[i].get_top() + UP * 0.45), run_time=0.65)
                self.play(kn[i][0].animate.set_color(C["best"]), run_time=0.35)
                if i == 3:
                    self.until(3)
            self.until(4)
            one = T("one walk back: a slope for every knob", 38, C["best"], **W).move_to(DOWN * 2.35)
            self.show(one, t=0.7)
            self.until(5)
            n = T("backpropagation", 54, C["best"], **W).move_to(DOWN * 3.2)
            self.show(n, t=0.7, scale=1.2)
        self.clear_all()

    # ================================================================= checking, recap
    def check(self):
        with self.segment("check"):
            sw = box("PyTorch", "calculates the slopes for you", C["model"], 5.4, 1.7, 40).move_to(UP * 2.3)
            self.show(sw, t=0.7)
            self.until(1)
            q = T("is it right?", 40, C["error"], **W).next_to(sw, DOWN, buff=0.35)
            self.show(q, t=0.5)
            self.until(2)
            a = box("calculated", None, C["model"], 4.6, 1.1, 32).move_to(LEFT * 3.2 + DOWN * 0.7)
            b = box("a tiny nudge", None, C["param"], 4.6, 1.1, 32).move_to(RIGHT * 3.2 + DOWN * 0.7)
            self.show(b, t=0.6)
            self.until(3)
            vb = T(f"{M}655.99", 56, C["param"], **W).next_to(b, DOWN, buff=0.35)
            self.show(vb, t=0.6)
            va = T(f"{M}656", 56, C["model"], **W).next_to(a, DOWN, buff=0.35)
            self.show(a, va, t=0.6)
            self.until(4)
            ok = T("they agree  ✓", 42, C["best"], **W).to_edge(DOWN, buff=0.5)
            self.show(ok, t=0.6)
            self.until(5)
            self.play(FadeOut(ok), run_time=0.3)
            self.show(T("a gradient check", 48, C["best"], **W).to_edge(DOWN, buff=0.45), t=0.6)
        self.clear_all()

    def recap(self):
        with self.segment("recap"):
            cards = VGroup(box("Gradient", "one slope for every knob", C["model"], 4.2, 2.1, 38), box("Step", "all knobs at once, downhill", C["best"], 4.2, 2.1, 38),
                           box("Chain rule", "multiply along the way", C["param"], 4.2, 2.1, 38)).arrange(RIGHT, buff=0.35).move_to(UP * 0.7)
            for k in range(3):
                self.until(k + 1)
                self.show(cards[k], t=0.8, shift=UP * 0.2)
            self.until(4)
            ck = cookie(12, 5, 0.9).move_to([-4.2, -2.2, 0])
            ar = Arrow([-3.1, -2.2, 0], [0.6, -2.2, 0], buff=0, color=C["muted"], stroke_width=7)
            ch = VGroup(RoundedRectangle(corner_radius=0.25, width=3.6, height=1.1, stroke_color=C["best"], stroke_width=4), T("the biggest chatbot", 28)).move_to([2.8, -2.2, 0])
            self.show(ck, t=0.5)
            self.play(GrowArrow(ar), FadeIn(ch), run_time=0.9)
        self.clear_all()
        with self.segment("outro"):
            yt = T("Your turn", 76, **W).move_to(UP * 0.4)
            self.show(yt, t=0.8, scale=0.9)
            self.until(1)
            self.show(T("scroll down and walk to the perfect cookie  ↓", 34, C["model"]).next_to(yt, DOWN, buff=0.6), t=0.8)
        self.wait(1.0)
