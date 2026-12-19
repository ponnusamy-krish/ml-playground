"""Module 01 video: What is learning?  Narration: script.md.  Build: uv run python videos/build.py 01-what-is-learning"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from matplotlib import colormaps
from manim import *

from kit import FONT, PALETTE as C, NarratedScene, T

# Same 12 students as the hub and the notebook: score ≈ 30 + 6.5·hours + noise
XS = np.array([1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9])
YS = np.array([32.5, 45.8, 41.0, 54.5, 45.8, 59.0, 59.5, 73.8, 64.0, 77.5, 76.0, 92.5])
W_BEST, B_BEST = np.polyfit(XS, YS, 1)
W_RANGE, B_RANGE = (-2, 14), (-10, 70)


def mse(w, b):
    return float(np.mean((YS - (w * XS + b)) ** 2))


def clip_line(w, b, x0=0, x1=10, y0=0, y1=100):
    """The part of y = wx + b that stays inside the plot box."""
    lo, hi = x0, x1
    if abs(w) < 1e-9:
        if not y0 <= b <= y1:
            return None
    else:
        xa, xb = (y0 - b) / w, (y1 - b) / w
        lo, hi = max(lo, min(xa, xb)), min(hi, max(xa, xb))
        if lo >= hi:
            return None
    return (lo, w * lo + b), (hi, w * hi + b)


def heatmap_pixels(width=320, height=260):
    ws = np.linspace(*W_RANGE, width)
    bs = np.linspace(B_RANGE[1], B_RANGE[0], height)  # row 0 = top = high b
    Wg, Bg = np.meshgrid(ws, bs)
    L = ((YS - (Wg[..., None] * XS + Bg[..., None])) ** 2).mean(-1)
    t = (np.log(L) - np.log(mse(W_BEST, B_BEST))) / (np.log(L.max()) - np.log(mse(W_BEST, B_BEST)))
    rgb = colormaps["viridis"](np.clip(t, 0, 1) ** 0.8)[..., :3]
    rgb[(t * 16) % 1 < 0.07] *= 0.78  # contour lines
    return (rgb * 255).astype(np.uint8)


def gd_path(start, steps=4000, lr=0.018):
    """Plain gradient descent on the MSE, sampled for drawing arrows (preview of Module 05)."""
    w, b = start
    pts = [(w, b)]
    keep = {int(k) for k in np.unique(np.geomspace(1, steps, 9).astype(int))}
    for k in range(1, steps + 1):
        r = YS - (w * XS + b)
        w, b = w + lr * 2 * np.mean(r * XS), b + lr * 2 * np.mean(r)
        if k in keep:
            pts.append((w, b))
    return pts


def ingredient_cards(revealed):
    """The three ingredients. Shown as '?' in the hook, revealed in the recap."""
    specs = [
        ("Model", "a guess with knobs", r"\hat y = w x + b", C["model"]),
        ("Loss", "how wrong, as one number", r"L = \tfrac{1}{n}\sum (y - \hat y)^2", C["error"]),
        ("Search", "turn the knobs to shrink L", r"\min_{w,\,b}\; L", C["param"]),
    ]
    cards = VGroup()
    for title, sub, tex, col in specs:
        box = RoundedRectangle(corner_radius=0.25, width=3.9, height=3.3, stroke_color=col if revealed else C["grid"],
                               stroke_width=3, fill_color=C["bg"], fill_opacity=1)
        if revealed:
            content = VGroup(T(title, 40, col, weight=BOLD), T(sub, 22, C["muted"]),
                             MathTex(tex, font_size=40, color=C["ink"])).arrange(DOWN, buff=0.35)
        else:
            content = T("?", 96, C["muted"], weight=BOLD)
        content.move_to(box)
        cards.add(VGroup(box, content))
    return cards.arrange(RIGHT, buff=0.45)


class Lesson(NarratedScene):
    def construct(self):
        w = ValueTracker(6.5)
        b = ValueTracker(30.0)
        W = lambda: w.get_value()
        B = lambda: b.get_value()

        # ------------------------------------------------------------- hook
        with self.segment("hook"):
            eyebrow = T("MODULE 01 · ML PLAYGROUND", 22, C["muted"])
            title = T("What is learning?", 76, weight=BOLD)
            VGroup(eyebrow, title).arrange(DOWN, buff=0.3).move_to(UP * 0.4)
            self.play(FadeIn(eyebrow, shift=UP * 0.2), Write(title), run_time=1.8)
            self.until(2)
            self.play(VGroup(eyebrow, title).animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.8)
            cards = ingredient_cards(revealed=False).move_to(DOWN * 0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in cards], lag_ratio=0.25), run_time=1.6)
            self.until(3)
            self.play(LaggedStart(*[Indicate(c[1], color=C["ink"]) for c in cards], lag_ratio=0.3), run_time=1.5)
        self.play(FadeOut(VGroup(eyebrow, title, cards)), run_time=0.6)

        # ------------------------------------------------------------- data
        ax = Axes(x_range=[0, 10, 2], y_range=[0, 100, 20], x_length=6.4, y_length=4.7, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 24})
        ax.move_to(LEFT * 2.75 + DOWN * 0.15)
        xlab = T("hours studied", 24, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.5)
        ylab = T("exam score", 24, C["muted"]).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.5)
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.085, color=C["data"]) for x, y in zip(XS, YS)])
        with self.segment("data"):
            self.play(Create(ax), FadeIn(xlab), FadeIn(ylab), run_time=1.5)
            self.until(1)
            self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.12), run_time=self.dur(1) + 0.4)
            self.until(2)
            self.play(Flash(dots[8], color=C["ink"], line_length=0.25), dots[8].animate.scale(1.6), run_time=0.8)
            self.play(dots[8].animate.scale(1 / 1.6), run_time=0.4)
            self.until(3)
            self.play(Indicate(xlab, color=C["ink"]), ax.x_axis.animate.set_color(C["ink"]), run_time=1.2)
            self.play(ax.x_axis.animate.set_color(C["muted"]), run_time=0.3)
            self.until(4)
            self.play(Indicate(ylab, color=C["ink"]), ax.y_axis.animate.set_color(C["ink"]), run_time=1.2)
            self.play(ax.y_axis.animate.set_color(C["muted"]), run_time=0.3)
            self.until(5)
            trend = DashedLine(ax.c2p(0.5, 30), ax.c2p(9.5, 95), color=C["muted"], dash_length=0.12)
            self.play(Create(trend), run_time=1.2)
            self.play(FadeOut(trend), run_time=0.6)

        # ------------------------------------------------------------- model
        def model_line(color=C["model"], width=5):
            seg = clip_line(W(), B())
            if seg is None:
                return VMobject()
            return Line(ax.c2p(*seg[0]), ax.c2p(*seg[1]), color=color, stroke_width=width)

        line = always_redraw(model_line)
        with self.segment("model"):
            guide = DashedLine(ax.c2p(6, 0), ax.c2p(6, 100), color=C["muted"], dash_length=0.1)
            six = T("6 hours", 22, C["ink"]).next_to(ax.c2p(6, 100), UP, buff=0.1)
            self.play(Create(guide), FadeIn(six), run_time=1.0)
            self.until(1)
            qmark = T("?", 44, C["model"], weight=BOLD).move_to(ax.c2p(6.6, 88))
            self.play(FadeIn(qmark, scale=1.5), run_time=0.6)
            self.until(2)
            self.play(Create(line), run_time=self.dur(2) * 0.6)
            guess = Dot(ax.c2p(6, 6 * W() + B()), radius=0.11, color=C["model"])
            guess_lbl = T(f"≈ {6 * W() + B():.0f}", 26, C["model"], weight=BOLD).next_to(guess, LEFT, buff=0.2).shift(UP * 0.2)
            self.play(GrowFromCenter(guess), ReplacementTransform(qmark, guess_lbl), run_time=0.8)
            self.until(3)
            model_tag = T("model", 30, C["model"], weight=BOLD).next_to(ax.c2p(9.6, 9.6 * W() + B()), UP, buff=0.15)
            self.play(Write(model_tag), Indicate(line, color=C["model"], scale_factor=1.02), run_time=1.2)
            self.until(4)
            self.play(FadeOut(VGroup(guide, six, guess, guess_lbl)), run_time=0.8)

        # ------------------------------------------------------------- knobs
        formula = MathTex(r"\hat y", "=", "w", r"\,x", "+", "b", font_size=64)
        formula[0].set_color(C["model"]); formula[2].set_color(C["param"]); formula[5].set_color(C["param"])
        formula.move_to(RIGHT * 4.3 + UP * 2.3)

        def slider(tracker, lo, hi, name):
            track = Line(LEFT * 1.4, RIGHT * 1.4, stroke_width=6, color=C["grid"])
            label = MathTex(name, font_size=46, color=C["param"]).next_to(track, LEFT, buff=0.3)
            value = DecimalNumber(tracker.get_value(), num_decimal_places=1, font_size=34, color=C["ink"])
            value.next_to(track, RIGHT, buff=0.3)
            value.add_updater(lambda m: m.set_value(tracker.get_value()))
            knob = always_redraw(lambda: Dot(track.point_from_proportion(
                float(np.clip((tracker.get_value() - lo) / (hi - lo), 0, 1))), radius=0.14, color=C["param"]))
            return VGroup(track, label, value, knob)

        w_slider = slider(w, *W_RANGE, "w").move_to(RIGHT * 4.2 + UP * 0.9)
        b_slider = slider(b, *B_RANGE, "b").move_to(RIGHT * 4.2 + UP * 0.0)
        with self.segment("knobs"):
            self.play(FadeOut(model_tag), Write(formula), run_time=1.2)
            self.until(1)
            self.play(FadeIn(w_slider), Indicate(formula[2], color=C["param"], scale_factor=1.4), run_time=1.0)
            self.until(2)
            # slope triangle: 1 hour across, w points up
            tri = always_redraw(lambda: VGroup(
                Line(ax.c2p(2, 2 * W() + B()), ax.c2p(3, 2 * W() + B()), color=C["param"], stroke_width=4),
                Line(ax.c2p(3, 2 * W() + B()), ax.c2p(3, 3 * W() + B()), color=C["param"], stroke_width=4)))
            tri_lbl = T("+1 hour → +w points", 22, C["param"]).next_to(ax.c2p(3, 2 * W() + B()), DR, buff=0.12)
            self.play(Create(tri), FadeIn(tri_lbl), run_time=0.8)
            self.play(w.animate.set_value(9.5), run_time=1.3)
            self.play(w.animate.set_value(6.5), run_time=1.0)
            self.play(FadeOut(tri), FadeOut(tri_lbl), run_time=0.4)
            self.until(3)
            self.play(FadeIn(b_slider), Indicate(formula[5], color=C["param"], scale_factor=1.4), run_time=1.0)
            self.until(4)
            start_dot = always_redraw(lambda: Dot(ax.c2p(0, B()), radius=0.12, color=C["param"]))
            self.play(GrowFromCenter(start_dot), run_time=0.4)
            self.play(b.animate.set_value(48), run_time=1.1)
            self.play(b.animate.set_value(30), run_time=0.9)
            self.play(FadeOut(start_dot), run_time=0.3)
            self.until(5)
            self.play(w.animate.set_value(3.5), b.animate.set_value(45), run_time=1.2)
            self.play(w.animate.set_value(2.5), b.animate.set_value(15), run_time=1.2)
            self.until(6)
            params = T("parameters", 30, C["param"], weight=BOLD).next_to(b_slider, DOWN, buff=0.35)
            brace = Brace(VGroup(w_slider, b_slider), RIGHT, color=C["param"])
            self.play(Write(params), GrowFromCenter(brace), run_time=1.0)

        # ------------------------------------------------------------- residual
        k = 10  # the student at 8 hours, score 76
        def yhat_k():
            return W() * XS[k] + B()
        with self.segment("residual"):
            self.play(FadeOut(params), FadeOut(brace), run_time=0.5)
            self.until(2)
            others = VGroup(*[d for i, d in enumerate(dots) if i != k])
            ring = Circle(radius=0.2, color=C["ink"], stroke_width=3).move_to(dots[k])
            self.play(others.animate.set_opacity(0.25), Create(ring), run_time=0.8)
            self.until(3)
            pred = always_redraw(lambda: Dot(ax.c2p(XS[k], yhat_k()), radius=0.1, color=C["model"]))
            yhat_lbl = MathTex(r"\hat y", font_size=44, color=C["model"]).next_to(ax.c2p(XS[k], yhat_k()), RIGHT, buff=0.2)
            self.play(GrowFromCenter(pred), Write(yhat_lbl), run_time=0.8)
            self.until(4)
            y_lbl = MathTex("y", font_size=44, color=C["data"]).next_to(ring, LEFT, buff=0.15)
            self.play(Write(y_lbl), run_time=0.6)
            self.until(5)
            resid = always_redraw(lambda: Line(ax.c2p(XS[k], YS[k]), ax.c2p(XS[k], yhat_k()), color=C["error"], stroke_width=6))
            res_lbl = T("residual", 26, C["error"], weight=BOLD).next_to(ax.c2p(XS[k], (YS[k] + yhat_k()) / 2), RIGHT, buff=0.25)
            self.play(Create(resid), run_time=0.8)
            self.play(Write(res_lbl), run_time=0.6)
            self.until(6)
            eq = MathTex(r"y - \hat y", r"= 76 - 35", "= 41", font_size=40, color=C["error"]).next_to(b_slider, DOWN, buff=0.6)
            self.play(Write(eq), run_time=1.2)

        # ------------------------------------------------------------- square
        def square_for(i, opacity=0.2):
            p, q = ax.c2p(XS[i], YS[i]), ax.c2p(XS[i], W() * XS[i] + B())
            s = max(abs(p[1] - q[1]), 1e-3)
            left = p[0] if p[0] + s <= ax.c2p(10, 0)[0] else p[0] - s
            sq = Square(side_length=s).set_fill(C["error"], opacity).set_stroke(C["error"], 2, opacity=0.8)
            return sq.move_to([left + s / 2, min(p[1], q[1]) + s / 2, 0])

        with self.segment("square"):
            self.until(1)
            sq_k = always_redraw(lambda: square_for(k))
            self.play(FadeOut(res_lbl), FadeOut(eq), TransformFromCopy(resid, sq_k), run_time=1.2)
            self.until(3)
            plus = MathTex(r"(+41)^2 = (-41)^2", font_size=36, color=C["ink"]).next_to(b_slider, DOWN, buff=0.6)
            self.play(Write(plus), run_time=1.2)
            self.until(4)
            self.play(FadeOut(plus), FadeOut(w_slider), FadeOut(b_slider), run_time=0.5)
            # 1x vs 2x miss demo, built from unit tiles
            u = 0.55
            small = VGroup(Square(u).set_fill(C["error"], 0.35).set_stroke(C["error"], 2))
            big = VGroup(*[Square(u).set_fill(C["error"], 0.35).set_stroke(C["error"], 2).shift(RIGHT * u * (i % 2) + DOWN * u * (i // 2)) for i in range(4)])
            demo = VGroup(VGroup(small, T("miss 1", 24, C["ink"])).arrange(DOWN, buff=0.25),
                          VGroup(big, T("miss 2", 24, C["ink"])).arrange(DOWN, buff=0.25)).arrange(RIGHT, buff=1.0, aligned_edge=DOWN)
            demo.move_to(RIGHT * 4.3 + DOWN * 0.3)
            self.play(FadeIn(demo[0]), run_time=0.6)
            self.until(5)
            self.play(LaggedStart(*[GrowFromCenter(t) for t in big], lag_ratio=0.25), FadeIn(demo[1][1]), run_time=1.4)
            four = T("4× the area", 28, C["error"], weight=BOLD).next_to(demo, DOWN, buff=0.4)
            self.play(Write(four), run_time=0.8)

        # ------------------------------------------------------------- loss
        squares = always_redraw(lambda: VGroup(*[square_for(i, 0.16) for i in range(len(XS))]))
        residuals = always_redraw(lambda: VGroup(*[Line(ax.c2p(x, y), ax.c2p(x, W() * x + B()), color=C["error"], stroke_width=3)
                                                   for x, y in zip(XS, YS)]))
        loss_lbl = T("loss (mean squared error)", 24, C["muted"])
        loss_num = DecimalNumber(mse(W(), B()), num_decimal_places=0, font_size=72, color=C["error"])
        loss_num.add_updater(lambda m: m.set_value(mse(W(), B())))
        loss_box = VGroup(loss_lbl, loss_num).arrange(DOWN, buff=0.2).move_to(RIGHT * 4.3 + UP * 0.35)
        loss_tex = MathTex(r"L", "=", r"\frac{1}{n}", r"\sum_{i}", r"(y_i - \hat y_i)^2", font_size=46).move_to(RIGHT * 4.3 + DOWN * 1.4)
        loss_tex[0].set_color(C["error"]); loss_tex[4].set_color(C["error"])
        with self.segment("loss"):
            self.play(FadeOut(VGroup(demo, four)), others.animate.set_opacity(1), FadeOut(ring), FadeOut(yhat_lbl),
                      FadeOut(y_lbl), FadeOut(pred), run_time=0.6)
            self.remove(sq_k, resid)
            self.add(residuals, squares)
            self.play(LaggedStart(*[Indicate(d, color=C["error"]) for d in dots], lag_ratio=0.08), run_time=1.5)
            self.until(1)
            self.play(Write(loss_tex), run_time=1.5)
            self.until(2)
            self.play(FadeIn(loss_box, shift=UP * 0.2), run_time=0.8)
            self.play(Circumscribe(loss_num, color=C["error"]), run_time=1.0)
            self.until(3)
            self.play(w.animate.set_value(W_BEST), b.animate.set_value(B_BEST), run_time=self.dur(3))
            self.until(4)
            self.play(w.animate.set_value(2.5), b.animate.set_value(15), run_time=self.dur(4))

        # ------------------------------------------------------------- predict
        with self.segment("predict"):
            self.play(FadeOut(loss_tex), run_time=0.4)
            self.until(1)
            q = VGroup(T("Steeper line:", 30, C["ink"], weight=BOLD),
                       T("loss up or down?", 30, C["ink"])).arrange(DOWN, buff=0.15).move_to(RIGHT * 4.3 + DOWN * 1.3)
            ghost = DashedLine(ax.c2p(0, 15), ax.c2p(8.5, 15 + 8.5 * 9.5), color=C["model"], dash_length=0.12, stroke_opacity=0.6)
            self.play(Write(q), Create(ghost), run_time=1.4)
            self.until_pause(0)
            self.countdown(3, position=RIGHT * 4.3 + DOWN * 2.9, radius=0.35)
            self.until(3)
            self.play(FadeOut(q), FadeOut(ghost), run_time=0.5)

        # ------------------------------------------------------------- tune
        best_for_b15 = float(np.sum((YS - 15) * XS) / np.sum(XS * XS))
        with self.segment("tune"):
            self.play(w.animate.set_value(best_for_b15), run_time=self.dur(0) + 0.5, rate_func=smooth)
            down = T("↓ steeper was better", 26, C["best"], weight=BOLD).next_to(loss_box, DOWN, buff=0.35)
            self.play(FadeIn(down), run_time=0.4)
            self.until(2)
            self.play(FadeOut(down), w.animate.set_value(12.0), run_time=self.dur(2) + 0.3)
            self.until(3)
            self.play(w.animate.set_value(best_for_b15), run_time=1.6)
            self.until(4)
            self.play(w.animate.set_value(W_BEST), b.animate.set_value(B_BEST), run_time=self.dur(4))
            lowest = T("as small as it can be", 26, C["best"], weight=BOLD).next_to(loss_box, DOWN, buff=0.35)
            self.play(FadeIn(lowest), loss_num.animate.set_color(C["best"]), run_time=0.5)

        # ------------------------------------------------------------- landscape
        # The map: invisible axes for coordinates, plus a frame with ticks on the outside edges
        # (real axes would cross through the middle, since the ranges include negative values).
        mp = Axes(x_range=[-2, 14, 4], y_range=[-10, 70, 20], x_length=5.1, y_length=4.3, tips=False,
                  axis_config={"stroke_opacity": 0, "include_ticks": False})
        mp.move_to(RIGHT * 3.55 + DOWN * 0.1)
        img = ImageMobject(heatmap_pixels())
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        img.stretch_to_fit_width(mp.x_length).stretch_to_fit_height(mp.y_length).move_to(mp.c2p(6, 30))
        border = Rectangle(width=mp.x_length, height=mp.y_length, stroke_color=C["muted"], stroke_width=2).move_to(mp.c2p(6, 30))
        ticks = VGroup(*[T(str(v), 20, C["muted"]).next_to(mp.c2p(v, B_RANGE[0]), DOWN, buff=0.15) for v in (0, 4, 8, 12)],
                       *[T(str(v), 20, C["muted"]).next_to(mp.c2p(W_RANGE[0], v), LEFT, buff=0.15) for v in (0, 20, 40, 60)])
        map_frame = VGroup(border, ticks)
        mp_x = VGroup(MathTex("w", font_size=36, color=C["param"]), T("slope", 20, C["muted"])).arrange(RIGHT, buff=0.15)
        mp_x.next_to(border, DOWN, buff=0.5)
        mp_y = VGroup(MathTex("b", font_size=36, color=C["param"]), T("intercept", 20, C["muted"])).arrange(DOWN, buff=0.1)
        mp_y.next_to(border, LEFT, buff=0.55)
        clamp_w = lambda: float(np.clip(W(), *W_RANGE))
        clamp_b = lambda: float(np.clip(B(), *B_RANGE))
        pin = always_redraw(lambda: Dot(mp.c2p(clamp_w(), clamp_b()), radius=0.12, color=C["param"]).set_stroke(WHITE, 3))
        with self.segment("landscape"):
            self.play(FadeOut(VGroup(formula, loss_box, lowest)), run_time=0.6)
            loss_num.clear_updaters()
            self.play(VGroup(ax, xlab, ylab, dots).animate.scale(0.72).to_edge(LEFT, buff=0.55).shift(DOWN * 0.1), run_time=1.2)
            self.until(1)
            wb = MathTex("(", "w", ",", "b", ")", font_size=56).move_to(RIGHT * 3.55 + UP * 0.2)
            wb[1].set_color(C["param"]); wb[3].set_color(C["param"])
            self.play(Write(wb), run_time=0.8)
            self.until(2)
            self.add(mp)
            self.play(FadeOut(wb), Create(border), FadeIn(ticks), FadeIn(mp_x), FadeIn(mp_y), run_time=1.2)
            self.play(GrowFromCenter(pin), run_time=0.5)
            self.until(3)
            self.add(img); self.bring_to_front(map_frame, pin)
            self.play(FadeIn(img), run_time=1.5)
            self.until(4)
            dark = Circle(radius=0.5, color=WHITE, stroke_width=3).move_to(mp.c2p(W_BEST, B_BEST)).stretch(1.8, 0).rotate(-0.6)
            self.play(Create(dark), run_time=0.8)
            self.play(FadeOut(dark), run_time=0.4)
            self.until(5)
            for tw, tb in [(11, 55), (1.0, 60), (3, 5), (10, 15)]:
                self.play(w.animate.set_value(tw), b.animate.set_value(tb), run_time=1.0)

        # ------------------------------------------------------------- minimum
        argmin = MathTex(r"w^*,\, b^* \;=\; \arg\min_{w,\,b}\; L(w, b)", font_size=44).to_edge(DOWN, buff=0.35)
        with self.segment("minimum"):
            self.play(w.animate.set_value(W_BEST), b.animate.set_value(B_BEST), run_time=self.dur(0) + 0.3)
            target = Circle(radius=0.24, color=C["best"], stroke_width=5).move_to(mp.c2p(W_BEST, B_BEST))
            self.play(Create(target), line.animate.set_color(C["best"]), run_time=0.8)
            self.until(2)
            self.play(Write(argmin), run_time=self.dur(2))

        # ------------------------------------------------------------- search
        gw = np.linspace(*W_RANGE, 25)
        gb = np.linspace(*B_RANGE, 25)
        grid = VGroup(*[VGroup(*[Dot(mp.c2p(x, y), radius=0.028, color=WHITE, fill_opacity=0.8) for x in gw]) for y in gb[::-1]])
        with self.segment("search"):
            self.play(FadeOut(argmin), FadeOut(target), run_time=0.5)
            self.until(2)
            counter_v = ValueTracker(0)
            counter = always_redraw(lambda: T(f"{int(counter_v.get_value())} lines tested", 26, C["ink"]).next_to(mp, UP, buff=0.25))
            self.add(counter)
            self.play(LaggedStart(*[FadeIn(r) for r in grid], lag_ratio=0.15), counter_v.animate.set_value(625),
                      run_time=self.dur(2) + 0.6, rate_func=linear)
            self.until(4)
            scatter = VGroup(ax, xlab, ylab, dots)
            self.play(FadeOut(scatter), FadeOut(line), FadeOut(squares), FadeOut(residuals), run_time=0.6)
            rows = [("2", "625", "instant"), ("10", r"9.5 \times 10^{13}", "1 day"),
                    ("20", r"9.1 \times 10^{27}", "21 × age of universe"),
                    ("1{,}000{,}000", r"10^{1\,397\,940}", "never")]
            hdr = VGroup(T("knobs", 22, C["muted"]), T("lines to test", 22, C["muted"]), T("at 1 billion / s", 22, C["muted"]))
            table = VGroup()
            for kn, lines_, time_ in rows:
                table.add(VGroup(MathTex(kn, font_size=34, color=C["param"]), MathTex(lines_, font_size=34),
                                 T(time_, 20, C["error"] if "universe" in time_ or time_ == "never" else C["ink"])))
            cols_x = [-6.1, -4.3, -3.1]  # third column is left-aligned
            hdr_y, row_y = 1.6, [0.8, 0.0, -0.8, -1.6]
            for c, m in enumerate(hdr):
                m.move_to([cols_x[c], hdr_y, 0], aligned_edge=LEFT if c == 2 else ORIGIN)
            for r, row in enumerate(table):
                for c, m in enumerate(row):
                    m.move_to([cols_x[c], row_y[r], 0], aligned_edge=LEFT if c == 2 else ORIGIN)
            self.play(FadeIn(hdr), FadeIn(table[0]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(r, shift=DOWN * 0.15) for r in table[1:]], lag_ratio=0.5), run_time=self.dur(4) + 0.5)
            self.until(5)
            self.play(Indicate(table[2][2], color=C["error"]), Indicate(table[3][2], color=C["error"]), run_time=1.2)
            self.until(6)
            self.play(FadeOut(grid), FadeOut(counter), run_time=0.5)
            path = gd_path((1.0, 62.0))
            walker = Dot(mp.c2p(*path[0]), radius=0.12, color=C["param"]).set_stroke(WHITE, 3)
            self.play(FadeOut(pin), FadeIn(walker), run_time=0.3)
            arrows = VGroup()
            for p0, p1 in zip(path[:-1], path[1:]):
                a = Arrow(mp.c2p(*p0), mp.c2p(*p1), buff=0, color=WHITE, stroke_width=4, max_tip_length_to_length_ratio=0.25)
                arrows.add(a)
                self.play(GrowArrow(a), walker.animate.move_to(mp.c2p(*p1)), run_time=0.35)
            self.until(7)
            tag = T("walk downhill = gradient descent (Module 05)", 22, C["param"]).next_to(border, UP, buff=0.25)
            self.play(FadeIn(tag), run_time=0.6)

        # ------------------------------------------------------------- recap
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.7)
        with self.segment("recap"):
            heading = T("The recipe", 40, weight=BOLD).to_edge(UP, buff=0.6)
            cards = ingredient_cards(revealed=True).move_to(DOWN * 0.1)
            self.play(FadeIn(heading), run_time=0.6)
            for i in range(3):
                self.until(i + 1)
                self.play(FadeIn(cards[i], shift=UP * 0.3), run_time=0.8)
            self.until(4)
            chain = VGroup(T("a straight line", 26, C["ink"]), Arrow(LEFT * 0.4, RIGHT * 0.4, color=C["muted"]),
                           T("neural networks", 26, C["ink"]), Arrow(LEFT * 0.4, RIGHT * 0.4, color=C["muted"]),
                           T("large language models", 26, C["ink"])).arrange(RIGHT, buff=0.25).to_edge(DOWN, buff=0.75)
            self.play(LaggedStart(*[FadeIn(m) for m in chain], lag_ratio=0.3), run_time=self.dur(4))
            self.until(5)
            self.play(cards[0].animate.scale(1.12), run_time=0.7)  # "only the model gets bigger"
            self.play(cards[0].animate.scale(1 / 1.12), run_time=0.6)

        # ------------------------------------------------------------- outro
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
        with self.segment("outro"):
            yt = T("Your turn", 72, weight=BOLD).move_to(UP * 0.5)
            where = T("Playground  →  Module 01  →  See: fit the line yourself", 28, C["muted"]).next_to(yt, DOWN, buff=0.5)
            self.play(Write(yt), run_time=1.0)
            self.until(1)
            self.play(FadeIn(where, shift=UP * 0.2), run_time=0.8)
        self.wait(1.0)
