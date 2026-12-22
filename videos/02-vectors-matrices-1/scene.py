"""Module 02, part 1: Vectors.  Narration: script.md.
Build: uv run python videos/build.py 02-vectors-matrices-1"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import *

from kit import PALETTE as C, LessonScene, T, arrow_between, box, person

# (action, romance): the same numbers as the hub page and the notebook
YOU, ROCKET, PARIS, EVERY, SLOW, ROME = (2, 8), (9, 1), (1, 6), (10, 7), (2, 1), (2, 7)
PANEL = RIGHT * 3.7
B = dict(weight=BOLD)


def length(v):
    return float(np.hypot(*v))


def pair(v, size=34, color=None):
    return T(f"({v[0]}, {v[1]})", size, color or C["ink"], **B)


def movie_card(title, v, color=None):
    """A movie with its two numbers shown as bars from 0 to 10."""
    color = color or C["ink"]
    r = RoundedRectangle(corner_radius=0.2, width=4.6, height=2.3, stroke_color=color, stroke_width=3).set_fill(C["bg"], 1)
    name = T(title, 32, color, **B).move_to(r.get_top() + DOWN * 0.45)
    rows = VGroup()
    for k, (lab, x) in enumerate(zip(("action", "romance"), v)):
        y = r.get_center()[1] - 0.12 - 0.62 * k
        track = Line([-0.55, y, 0], [1.45, y, 0], color=C["grid"], stroke_width=12)
        bar = Line([-0.55, y, 0], [-0.55 + 0.2 * x, y, 0], color=C["model"], stroke_width=12)
        rows.add(VGroup(T(lab, 25, C["muted"]).move_to([-0.85, y, 0], aligned_edge=RIGHT), track, bar, T(str(x), 30, **B).move_to([1.9, y, 0])))
    return VGroup(r, name, rows)


class Lesson(LessonScene):
    PARTS = [["hook", "why"], ["describe", "map_"], ["arrows", "you"], ["add_"], ["guess", "dot_"], ["whydot", "angle"], ["trap", "length_"], ["cosine", "choose"], ["bigger", "recap"]]

    # ---- the movie map ---------------------------------------------------------
    def plane(self, center=LEFT * 3.0 + DOWN * 0.05, size=5.6, top=10):
        ax = Axes(x_range=[0, top, 2], y_range=[0, top, 2], x_length=size, y_length=size, tips=False,
                  axis_config={"color": C["muted"], "stroke_width": 2, "include_numbers": True, "font_size": 24}).move_to(center)
        xl = T("action", 26, C["muted"]).next_to(ax.x_axis, DOWN, buff=0.4)
        yl = T("romance", 26, C["muted"]).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.42)
        return ax, xl, yl

    @staticmethod
    def arr(ax, v, color=None, width=7, start=(0, 0)):
        end = (start[0] + v[0], start[1] + v[1])
        return Arrow(ax.c2p(*start), ax.c2p(*end), buff=0, color=color or C["ink"], stroke_width=width, max_tip_length_to_length_ratio=0.16, max_stroke_width_to_length_ratio=8)

    # ================================================================= opening
    def hook(self):
        with self.segment("hook"):
            friend = person(C["best"], 1.5).move_to(LEFT * 4.2 + DOWN * 0.2)
            say = VGroup(RoundedRectangle(corner_radius=0.25, width=4.4, height=1.0, stroke_color=C["muted"], stroke_width=3), T("What should I watch?", 27)).move_to(LEFT * 3.0 + UP * 1.7)
            self.show(friend, t=0.8)
            self.show(say, t=0.6)
            self.until(1)
            likes = movie_card("Your friend likes", YOU, C["best"]).move_to(RIGHT * 2.6 + UP * 1.2)
            self.show(likes[0], likes[1], t=0.5)
            self.play(FadeIn(likes[2][1]), run_time=0.7)
            self.until(1, 2.4)
            self.play(FadeIn(likes[2][0]), run_time=0.7)
            self.until(2)
            pick = VGroup(T("Paris in June", 40, C["best"], **B), T("✓", 44, C["best"], **B)).arrange(RIGHT, buff=0.3).move_to(RIGHT * 2.6 + DOWN * 1.3)
            self.show(pick, t=0.6, scale=1.2)
            self.until(3)
            self.play(FadeOut(say), FadeOut(likes), FadeOut(pick), FadeOut(friend), run_time=0.5)
            crowd = VGroup(*[person(C["best"], 0.28) for _ in range(96)]).arrange_in_grid(8, 12, buff=0.2).move_to(LEFT * 3.4)
            app = box("Streaming app", "has never met them", C["model"], 4.0, 1.8, 34).move_to(RIGHT * 3.6)
            self.play(LaggedStart(*[FadeIn(p) for p in crowd], lag_ratio=0.015), run_time=1.8)
            self.play(FadeIn(app), GrowArrow(Arrow(crowd.get_right(), app.get_left(), buff=0.25, color=C["muted"], stroke_width=6)), run_time=0.8)
            self.until(4)
            q = T("?", 110, C["error"], **B).move_to(app.get_top() + UP * 0.95)
            self.show(q, t=0.5, scale=1.5)
            self.until(5)
            self.clear_all(0.4)
            title = T("Vectors", 88, **B).move_to(UP * 0.4)
            sub = T("the idea underneath almost all of modern AI", 32, C["muted"]).next_to(title, DOWN, buff=0.4)
            self.play(Write(title), run_time=1.0)
            self.show(sub, t=0.6)
        self.clear_all()

    def why(self):
        with self.segment("why"):
            r = box("6 hours", None, C["ink"], 2.6, 1.2)
            m = box("the model", "two knobs", C["model"], 3.0, 1.4)
            s = box("69 points", None, C["best"], 2.6, 1.2)
            row = VGroup(r, m, s).arrange(RIGHT, buff=1.1).move_to(UP * 2.0)
            a, b = arrow_between(r, m), arrow_between(m, s)
            self.show(row, a, b, t=1.0)
            self.until(1)
            self.play(Circumscribe(r, color=C["best"]), Circumscribe(s, color=C["best"]), run_time=1.6)
            self.until(2)
            mv = movie_card("A movie", (0, 0))
            film = VGroup(RoundedRectangle(corner_radius=0.12, width=2.2, height=1.5, stroke_color=C["ink"], stroke_width=4),
                          *[Square(0.16).set_fill(C["ink"], 1).set_stroke(width=0).move_to([x, y, 0]) for x in np.linspace(-0.9, 0.9, 6) for y in (0.58, -0.58)],
                          Triangle().scale(0.32).rotate(-PI / 2).set_fill(C["ink"], 1).set_stroke(width=0)).move_to(LEFT * 3.2 + DOWN * 0.7)
            who = person(C["ink"], 1.4).move_to(RIGHT * 0.2 + DOWN * 0.7)
            l1, l2 = T("not a number", 27, C["error"]).next_to(film, DOWN, buff=0.35), T("not a number", 27, C["error"]).next_to(who, DOWN, buff=0.35)
            self.show(film, l1, t=0.7)
            self.until(2, 1.8)
            self.show(who, l2, t=0.7)
            self.until(3)
            comp = VGroup(box("Computer", None, None, 3.0, 1.1), T("+   −   ×   ÷", 44, C["param"], **B)).arrange(DOWN, buff=0.35).move_to(RIGHT * 4.3 + DOWN * 0.8)
            self.show(comp, t=0.8)
            self.until(4)
            self.play(FadeOut(VGroup(row, a, b)), run_time=0.4)
            goal = T("first: describe the world in numbers", 42, C["best"], **B).move_to(UP * 2.1)
            self.play(Write(goal), run_time=1.4)
            self.play(FadeOut(l1), FadeOut(l2), run_time=0.3)
            n1, n2 = pair(("9", "1"), 38, C["best"]).move_to(l1), pair(("2", "8"), 38, C["best"]).move_to(l2)
            self.show(n1, n2, t=0.8)
        self.clear_all()

    # ================================================================= describe a movie, draw a map
    def describe(self):
        with self.segment("describe"):
            empty = movie_card("A movie", (0, 0)).scale(1.25).move_to(UP * 0.5)
            self.show(empty[0], empty[1], t=0.7)
            self.until(1)
            self.play(FadeIn(empty[2][0]), run_time=0.7)
            self.until(2)
            self.play(FadeIn(empty[2][1]), run_time=0.7)
            self.until(3)
            c1 = movie_card("Rocket Chase", ROCKET).move_to(LEFT * 3.2 + UP * 0.9)
            c2 = movie_card("Paris in June", PARIS).move_to(RIGHT * 3.2 + UP * 0.9)
            self.play(FadeOut(empty), FadeIn(c1), run_time=0.7)
            v1 = pair(ROCKET, 52).next_to(c1, DOWN, buff=0.45)
            self.show(v1, t=0.6)
            self.until(4)
            v2 = pair(PARIS, 52).next_to(c2, DOWN, buff=0.45)
            self.show(c2, t=0.6)
            self.show(v2, t=0.6)
            self.until(5)
            note = VGroup(T("first number = action", 28, C["param"]), T("second number = romance", 28, C["param"])).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.55)
            self.play(v1[1].animate.set_color(C["param"]), v2[1].animate.set_color(C["param"]), FadeIn(note), run_time=0.9)
            self.until(6)
            self.play(FadeOut(note), v1.animate.set_color(C["best"]), v2.animate.set_color(C["best"]), run_time=0.5)
            name = T("a vector = a list of numbers in a fixed order", 40, C["best"], **B).to_edge(DOWN, buff=0.7)
            self.play(Write(name), run_time=1.6)
        self.clear_all()

    def map_(self):
        ax, xl, yl = self.plane()
        with self.segment("map"):
            v = pair(PARIS, 60).move_to(PANEL + UP * 1.5)
            self.show(v, t=0.6)
            self.until(1)
            self.play(Create(ax), run_time=1.2)
            self.until(2)
            right = self.arr(ax, (1, 0), C["param"])
            up = self.arr(ax, (0, 6), C["param"], start=(1, 0))
            self.play(FadeIn(xl), GrowArrow(right), v[1].animate.set_color(C["param"]), run_time=0.9)
            self.until(2, 1.7)
            self.play(FadeIn(yl), GrowArrow(up), v[3].animate.set_color(C["param"]), run_time=0.9)
            dot = Dot(ax.c2p(*PARIS), 0.12, color=C["ink"])
            self.play(GrowFromCenter(dot), run_time=0.4)
            self.until(3)
            self.play(FadeOut(right), FadeOut(up), FadeOut(v), run_time=0.4)
            spots = VGroup()
            for t, m, d in (("Paris in June", PARIS, DR), ("Rocket Chase", ROCKET, UP), ("Everything at Once", EVERY, UP), ("Slow Tuesday", SLOW, RIGHT), ("Letters from Rome", ROME, UR)):
                p = dot if m == PARIS else Dot(ax.c2p(*m), 0.12, color=C["ink"])
                lab = T(t, 22).next_to(p, d, buff=0.1)
                if m == EVERY:
                    lab.next_to(p, DOWN, buff=0.12).shift(LEFT * 0.7)
                if m == ROME:
                    lab.next_to(p, UP, buff=0.14).shift(RIGHT * 1.3)
                if m == PARIS:
                    lab.shift(RIGHT * 0.55 + DOWN * 0.12)
                if m == ROCKET:
                    lab.shift(LEFT * 0.3)
                spots.add(VGroup(p, lab))
            self.play(LaggedStart(*[FadeIn(s) for s in spots], lag_ratio=0.35), run_time=2.0)
            self.until(4)
            ring = Ellipse(width=1.35, height=1.7, color=C["best"], stroke_width=5).move_to(ax.c2p(1.5, 6.5))
            alike = T("alike = close together", 36, C["best"], **B).move_to(PANEL + UP * 0.6)
            self.play(Create(ring), FadeIn(alike), run_time=0.9)
            self.until(5)
            told = T("nobody told the computer", 28, C["muted"]).next_to(alike, DOWN, buff=0.35)
            self.show(told)
        self.clear_all()

    # ================================================================= arrows, and you
    def arrows(self):
        ax, xl, yl = self.plane()
        with self.segment("arrow"):
            dot = Dot(ax.c2p(*PARIS), 0.12, color=C["ink"])
            self.show(ax, xl, yl, dot, t=0.8)
            a = self.arr(ax, PARIS)
            self.play(GrowArrow(a), run_time=1.0)
            self.until(2)
            two = T("two things at once", 34, **B).move_to(PANEL + UP * 1.9)
            self.show(two)
            self.until(3)
            d = VGroup(T("direction", 38, C["model"], **B), T("what kind of movie", 27)).arrange(DOWN, buff=0.12).move_to(PANEL + UP * 0.7)
            ray = DashedLine(ax.c2p(*PARIS), ax.c2p(1.66, 9.96), color=C["model"], stroke_width=5)
            self.play(FadeIn(d), Create(ray), run_time=0.9)
            self.until(4)
            ln = VGroup(T("length", 38, C["best"], **B), T("how strong it is", 27)).arrange(DOWN, buff=0.12).move_to(PANEL + DOWN * 0.7)
            u = np.array(ax.c2p(*PARIS)) - np.array(ax.c2p(0, 0))
            br = BraceBetweenPoints(ax.c2p(*PARIS), ax.c2p(0, 0), direction=rotate_vector(normalize(u), -PI / 2), color=C["best"])
            self.play(FadeOut(ray), FadeIn(ln), GrowFromCenter(br), run_time=0.9)
            self.until(5)
            self.play(FadeOut(VGroup(a, br, dot)), run_time=0.4)
            big, small = self.arr(ax, (6, 9), C["muted"], 9), self.arr(ax, (2, 3), C["ink"], 9)
            self.play(GrowArrow(small), run_time=0.7)
            self.play(GrowArrow(big), run_time=1.0)
            self.bring_to_front(small)
        self.clear_all()

    def you(self):
        ax, xl, yl = self.plane()
        with self.segment("you"):
            self.show(ax, xl, yl, t=0.6)
            who = person(C["model"], 1.3).move_to(PANEL + UP * 1.6)
            self.until(1)
            self.show(who, t=0.7)
            self.until(2)
            v = pair(YOU, 56, C["model"]).next_to(who, DOWN, buff=0.35)
            lab = T("action, romance", 26, C["muted"]).next_to(v, DOWN, buff=0.15)
            self.show(v, lab, t=0.6)
            me = self.arr(ax, YOU, C["model"], 9)
            self.until(2, 2.2)
            self.play(GrowArrow(me), run_time=1.0)
            self.until(3)
            ms = VGroup()
            for t, m, off in (("Paris in June", PARIS, (0.15, -1.6)), ("Rocket Chase", ROCKET, (-1.2, 0.75)), ("Slow Tuesday", SLOW, (1.7, 0.15))):
                ms.add(VGroup(self.arr(ax, m, C["ink"], 5), T(t, 21).move_to(ax.c2p(m[0] + off[0], m[1] + off[1]))))
            ms[0][1].next_to(ax.c2p(1, 6), RIGHT, buff=0.42).shift(DOWN * 0.45)
            self.play(LaggedStart(*[FadeIn(x) for x in ms], lag_ratio=0.3), run_time=1.6)
            self.until(4)
            goal = T("points your way", 34, C["best"], **B).move_to(PANEL + DOWN * 1.6)
            self.play(ms[0][0].animate.set_color(C["best"]), ms[0][1].animate.set_color(C["best"]), FadeIn(goal), run_time=0.9)
        self.clear_all()

    # ================================================================= stretching and adding
    def add_(self):
        ax, xl, yl = self.plane()
        with self.segment("add"):
            self.show(ax, t=0.8)
            self.until(1)
            a = self.arr(ax, (2, 3), C["model"], 9)
            h = T("stretch", 44, C["param"], **B).move_to(PANEL + UP * 1.9)
            self.play(FadeIn(h), GrowArrow(a), run_time=0.9)
            self.until(2)
            eq = VGroup(T("2 ×", 42, C["param"], **B), pair((2, 3), 42, C["model"]), T("=", 42), pair((4, 6), 42, C["best"])).arrange(RIGHT, buff=0.22).move_to(PANEL + UP * 0.7)
            self.show(eq[0], eq[1], t=0.6)
            self.until(2, 2.0)
            big = self.arr(ax, (4, 6), C["best"], 9)
            self.play(FadeIn(eq[2]), FadeIn(eq[3]), TransformFromCopy(a, big), run_time=1.1)
            self.bring_to_front(a)
            self.until(4)
            self.play(FadeOut(VGroup(a, big, eq, h)), run_time=0.4)
            h2 = T("add", 44, C["param"], **B).move_to(PANEL + UP * 1.9)
            self.show(h2, t=0.4)
            self.until(5)
            p, q, r = (4, 1), (1, 3), (5, 4)
            s = VGroup(*[VGroup(T(n, 26, col), T(str(v[0]), 42, col, **B), T(str(v[1]), 42, col, **B)) for n, v, col in
                         (("first", p, C["model"]), ("second", q, C["param"]), ("together", r, C["best"]))])
            for k, row in enumerate(s):
                for m, x in zip(row, (-1.4, 0.35, 1.45)):
                    m.move_to(PANEL + RIGHT * x + UP * (0.75 - 0.85 * k))
            rule = Line(PANEL + LEFT * 2.2 + DOWN * 0.52, PANEL + RIGHT * 2.0 + DOWN * 0.52, color=C["muted"])
            self.show(s[0], t=0.6)
            self.until(5, 1.8)
            self.show(s[1], t=0.6)
            self.until(5, 3.8)
            self.play(Create(rule), FadeIn(s[2]), run_time=0.8)
            self.until(6)
            a1, a2, a3 = self.arr(ax, p, C["model"], 9), self.arr(ax, q, C["param"], 9, start=p), self.arr(ax, r, C["best"], 9)
            self.play(GrowArrow(a1), run_time=1.1)
            self.play(GrowArrow(a2), run_time=1.1)
            self.play(GrowArrow(a3), run_time=0.9)
            self.until(8)
            f1, f2 = person(C["model"], 0.8), person(C["param"], 0.8)
            screen = VGroup(RoundedRectangle(corner_radius=0.1, width=2.2, height=1.2, stroke_color=C["best"], stroke_width=5), T("one screen", 24, C["best"])).move_to(PANEL + DOWN * 2.35 + RIGHT * 1.0)
            VGroup(f1, f2).arrange(RIGHT, buff=0.2).next_to(screen, LEFT, buff=0.35)
            self.show(f1, f2, screen, t=0.8)
        self.clear_all()

    # ================================================================= matching
    def guess(self):
        with self.segment("guess"):
            self.until(1)
            me = movie_card("You", YOU, C["model"]).move_to(UP * 2.1)
            self.show(me, t=0.7)
            self.until(2)
            c1 = movie_card("Rocket Chase", ROCKET).move_to(LEFT * 3.4 + DOWN * 1.1)
            c2 = movie_card("Paris in June", PARIS).move_to(RIGHT * 3.4 + DOWN * 1.1)
            self.play(FadeIn(c1), FadeIn(c2), run_time=0.8)
            self.until_pause(0)
            self.countdown(4, position=DOWN * 1.0, radius=0.45)
            self.until(3)
            self.play(c2[0].animate.set_stroke(C["best"], 7), c2[1].animate.set_color(C["best"]), c1.animate.fade(0.6), run_time=0.8)
            self.until(4)
            q = T("but with only arithmetic?", 32, C["error"], **B).to_edge(DOWN, buff=0.45)
            self.show(q)
        self.clear_all()

    def calc(self, title, v, y, color):
        """One worked dot product: you, the movie, the products and the total."""
        a, r = YOU
        m = VGroup(T(title, 32, color, **B).move_to([-6.4, y, 0], aligned_edge=LEFT),
                   VGroup(T(str(a), 40, C["model"], **B), T("×", 32, C["muted"]), T(str(v[0]), 40, **B), T(f"= {a * v[0]}", 40, C["error"], **B)).arrange(RIGHT, buff=0.18).move_to([-0.7, y, 0]),
                   T("+", 40, C["muted"]).move_to([1.15, y, 0]),
                   VGroup(T(str(r), 40, C["model"], **B), T("×", 32, C["muted"]), T(str(v[1]), 40, **B), T(f"= {r * v[1]}", 40, C["error"], **B)).arrange(RIGHT, buff=0.18).move_to([2.9, y, 0]),
                   T("=", 40, C["muted"]).move_to([4.75, y, 0]),
                   T(str(a * v[0] + r * v[1]), 56, color, **B).move_to([5.8, y, 0]))
        return m

    def dot_(self):
        with self.segment("dot"):
            want = T("one number for “how well do they match?”", 38, **B).move_to(UP * 2.9)
            self.show(want)
            self.until(1)
            head = VGroup(T("action", 28, C["muted"]).move_to([-0.7, 1.75, 0]), T("romance", 28, C["muted"]).move_to([2.9, 1.75, 0]), T("match", 28, C["muted"]).move_to([5.8, 1.75, 0]))
            self.until(2)
            rule = T("multiply the partners, then add", 34, C["best"], **B).to_edge(DOWN, buff=0.7)
            self.show(head, rule, t=0.7)
            for k, (title, v, y) in enumerate((("Rocket Chase", ROCKET, 0.7), ("Paris in June", PARIS, -0.7))):
                m = self.calc(title, v, y, C["ink"])
                self.until(3 + 2 * k)
                self.show(m[0], m[1], t=0.7)
                self.until(3 + 2 * k, 2.9)
                self.show(m[2], m[3], t=0.7)
                self.until(4 + 2 * k)
                self.show(m[4], m[5], t=0.6)
                last = m
            self.until(7)
            self.play(last[5].animate.set_color(C["best"]).scale(1.2), last[0].animate.set_color(C["best"]), run_time=0.8)
            self.until(8)
            name = T("the dot product", 48, C["best"], **B).move_to(rule)
            self.play(ReplacementTransform(rule, name), run_time=0.8)
        self.clear_all()

    def whydot(self):
        with self.segment("whydot"):
            q = T("why multiply?", 44, **B).to_edge(UP, buff=0.6)
            self.show(q)
            self.until(1)
            word = T("× works like “and”", 46, C["param"], **B).move_to(q)
            self.play(ReplacementTransform(q, word), run_time=0.7)
            rows = VGroup()
            for k, (a, m, out, col) in enumerate(((8, 6, 48, C["best"]), (8, 0, 0, C["error"]), (0, 6, 0, C["error"]))):
                y = 1.1 - 1.25 * k
                rows.add(VGroup(T(f"you like it: {a}", 32, C["model"]).move_to([-3.9, y, 0]), T("×", 36, C["muted"]).move_to([-1.55, y, 0]),
                                T(f"movie has it: {m}", 32).move_to([0.9, y, 0]), T("=", 36, C["muted"]).move_to([3.2, y, 0]), T(str(out), 50, col, **B).move_to([4.5, y, 0])))
            self.until(2)
            self.show(rows[0], t=0.8)
            self.until(3)
            self.show(rows[1], t=0.6)
            self.show(rows[2], t=0.6)
            self.until(4)
            self.play(Circumscribe(VGroup(*[r[4] for r in rows]), color=C["best"]), run_time=1.4)
            self.until(5)
            minus = VGroup(T("you dislike it: −6", 32, C["error"]).move_to([-3.9, -2.75, 0]), T("×", 36, C["muted"]).move_to([-1.55, -2.75, 0]), T("movie has it: 6", 32).move_to([0.9, -2.75, 0]),
                           T("=", 36, C["muted"]).move_to([3.2, -2.75, 0]), T("−36", 50, C["error"], **B).move_to([4.5, -2.75, 0]))
            self.show(minus, t=0.8)
        self.clear_all()

    def angle(self):
        """One arrow turns; the dot product follows."""
        o = LEFT * 3.0 + DOWN * 0.3
        th = ValueTracker(18 * DEGREES)
        L = 2.7
        fixed = Arrow(o, o + RIGHT * L, buff=0, color=C["ink"], stroke_width=10)
        unit = lambda: np.array([np.cos(th.get_value()), np.sin(th.get_value()), 0])
        col = lambda: C["best"] if np.cos(th.get_value()) > 0.02 else (C["muted"] if np.cos(th.get_value()) > -0.02 else C["error"])
        mover = always_redraw(lambda: Arrow(o, o + L * unit(), buff=0, color=C["model"], stroke_width=10))
        value = lambda: 50 * np.cos(th.get_value())
        zero = PANEL + DOWN * 0.3
        bar = always_redraw(lambda: Rectangle(width=1.1, height=max(abs(value()) * 0.042, 0.02)).set_fill(col(), 0.85).set_stroke(width=0)
                            .move_to(zero + UP * value() * 0.021))
        base = Line(zero + LEFT * 1.4, zero + RIGHT * 1.4, color=C["muted"], stroke_width=3)
        num = always_redraw(lambda: T(f"{value():.0f}".replace("-0", "0").replace("-", "−"), 46, col(), **B).move_to(zero + RIGHT * 1.7 + UP * value() * 0.021))
        lab = T("dot product", 30, C["muted"]).move_to(PANEL + UP * 2.9)
        with self.segment("angle"):
            self.play(GrowArrow(fixed), GrowArrow(mover), FadeIn(base), FadeIn(bar), FadeIn(num), FadeIn(lab), run_time=1.0)
            self.until(1)
            self.play(th.animate.set_value(0.001), run_time=1.3)
            t1 = T("same way: large", 36, C["best"], **B).move_to(LEFT * 3.0 + DOWN * 3.2)
            self.show(t1, t=0.5)
            self.until(2)
            self.play(th.animate.set_value(PI / 2), FadeOut(t1), run_time=1.6)
            corner = VGroup(Line(o + RIGHT * 0.4, o + RIGHT * 0.4 + UP * 0.4), Line(o + UP * 0.4, o + RIGHT * 0.4 + UP * 0.4)).set_stroke(C["muted"], 4)
            t2 = T("square corner: exactly 0", 36, C["ink"], **B).move_to(LEFT * 3.0 + DOWN * 3.2)
            self.show(corner, t2, t=0.5)
            self.until(3)
            self.play(th.animate.set_value(PI - 0.02), FadeOut(t2), FadeOut(corner), run_time=1.8)
            t3 = T("opposite: below 0", 36, C["error"], **B).move_to(LEFT * 3.0 + DOWN * 3.2)
            self.show(t3, t=0.5)
        self.clear_all()

    # ================================================================= the trap, length, cosine
    def trap(self):
        ax, xl, yl = self.plane()
        with self.segment("trap"):
            me, pa = self.arr(ax, YOU, C["model"], 9), self.arr(ax, PARIS, C["ink"], 6)
            self.show(ax, xl, yl, me, pa, t=0.8)
            big = self.arr(ax, EVERY, C["error"], 9)
            name = T("Everything at Once", 36, C["error"], **B).move_to(PANEL + UP * 2.2)
            self.play(GrowArrow(big), FadeIn(name), run_time=1.0)
            self.until(1)
            v = pair(EVERY, 44, C["error"]).next_to(name, DOWN, buff=0.25)
            self.show(v)
            self.until(2)
            e = VGroup(T("20 + 56 =", 40), T("76", 58, C["error"], **B)).arrange(RIGHT, buff=0.25).next_to(v, DOWN, buff=0.45)
            self.show(e, t=0.7)
            self.until(3)
            p = VGroup(T("Paris in June", 32), T("50", 46, **B)).arrange(RIGHT, buff=0.35).next_to(e, DOWN, buff=0.45)
            self.show(p, t=0.6)
            self.until(5)
            why = VGroup(T("long arrow,", 34, C["error"], **B), T("big number", 34, C["error"], **B)).arrange(DOWN, buff=0.1).move_to(PANEL + DOWN * 2.0)
            self.play(FadeIn(why), Indicate(big, color=C["error"], scale_factor=1.05), run_time=1.2)
        self.clear_all()

    def length_(self):
        ax, xl, yl = self.plane(top=6)
        with self.segment("length"):
            self.show(ax, t=0.6)
            self.until(1)
            r, u = self.arr(ax, (3, 0), C["param"], 8), self.arr(ax, (0, 4), C["param"], 8, start=(3, 0))
            t3, t4 = T("3", 38, C["param"], **B).next_to(r, UP, buff=0.12), T("4", 38, C["param"], **B).next_to(u, RIGHT, buff=0.15)
            a = self.arr(ax, (3, 4), C["model"], 10)
            self.play(GrowArrow(a), run_time=0.7)
            self.play(GrowArrow(r), FadeIn(t3), run_time=0.7)
            self.play(GrowArrow(u), FadeIn(t4), run_time=0.7)
            self.until(2)
            l1 = T("3 × 3  +  4 × 4", 40).move_to(PANEL + UP * 1.7)
            l2 = T("9  +  16  =  25", 40).next_to(l1, DOWN, buff=0.35)
            self.show(l1, t=0.6)
            self.until(2, 2.6)
            self.show(l2, t=0.6)
            self.until(3)
            l3 = T("? × ? = 25", 40, C["error"], **B).next_to(l2, DOWN, buff=0.5)
            self.show(l3)
            self.until(4)
            l4 = T("5 × 5 = 25", 40, C["best"], **B).move_to(l3)
            t5 = T("5", 46, C["best"], **B).move_to(a.get_center() + UL * 0.4)
            self.play(ReplacementTransform(l3, l4), FadeIn(t5, scale=1.4), run_time=0.8)
            self.until(5)
            self.play(Circumscribe(t5, color=C["best"], shape=Circle), run_time=1.4)
        self.clear_all()

    def cosine(self):
        ax, xl, yl = self.plane()
        with self.segment("cosine"):
            me, pa, ev = self.arr(ax, YOU, C["model"], 9), self.arr(ax, PARIS, C["ink"], 6), self.arr(ax, EVERY, C["error"], 6)
            self.show(ax, xl, yl, me, pa, ev, t=0.7)
            f = VGroup(T("dot product", 36, **B), Line(LEFT * 1.8, RIGHT * 1.8, color=C["ink"], stroke_width=4), T("length × length", 36, **B)).arrange(DOWN, buff=0.18).move_to(PANEL + UP * 1.9)
            self.show(f, t=0.8)
            self.until(1)
            R = 4
            ring = Arc(radius=ax.c2p(R, 0)[0] - ax.c2p(0, 0)[0], start_angle=0, angle=PI / 2, arc_center=ax.c2p(0, 0), color=C["muted"], stroke_width=3)
            cut = lambda v: tuple(R * x / length(v) for x in v)
            self.play(Create(ring), Transform(me, self.arr(ax, cut(YOU), C["model"], 9)), Transform(pa, self.arr(ax, cut(PARIS), C["ink"], 6)), Transform(ev, self.arr(ax, cut(EVERY), C["error"], 6)), run_time=1.8)
            self.until(2)
            s1 = VGroup(T("1", 46, C["best"], **B), T("exactly the same way", 28)).arrange(RIGHT, buff=0.3).move_to(PANEL + UP * 0.35)
            s0 = VGroup(T("0", 46, C["muted"], **B), T("nothing in common", 28)).arrange(RIGHT, buff=0.3).next_to(s1, DOWN, buff=0.2).align_to(s1, LEFT)
            self.show(s1, t=0.6)
            self.until(3)
            self.show(s0, t=0.6)
            self.until(4)
            p = VGroup(T("Paris in June", 32), T("1.00", 46, C["best"], **B)).arrange(RIGHT, buff=0.35).move_to(PANEL + DOWN * 1.4)
            self.show(p, t=0.6)
            self.until(5)
            e = VGroup(T("Everything at Once", 32), T("0.76", 46, C["error"], **B)).arrange(RIGHT, buff=0.35).next_to(p, DOWN, buff=0.25).align_to(p, RIGHT)
            self.show(e, t=0.6)
            self.until(6)
            self.play(Circumscribe(p, color=C["best"]), pa.animate.set_color(C["best"]), run_time=1.3)
            self.until(7)
            self.play(*[FadeOut(m) for m in (f, s1, s0)], run_time=0.4)
            n = VGroup(T("cosine", 50, C["best"], **B), T("similarity", 50, C["best"], **B)).arrange(DOWN, buff=0.1).move_to(PANEL + UP * 1.2)
            self.show(n, t=0.7)
        self.clear_all()

    def choose(self):
        with self.segment("choose"):
            a = box("Dot product", "“the most of what I like”", C["error"], 5.4, 2.0, 38).move_to(LEFT * 3.2 + UP * 0.7)
            b = box("Cosine", "“my kind of movie”", C["best"], 5.4, 2.0, 38).move_to(RIGHT * 3.2 + UP * 0.7)
            self.show(a, b, t=0.8)
            self.until(2)
            ta, tb = T("when the amount matters", 30).next_to(a, DOWN, buff=0.4), T("when only the kind matters", 30).next_to(b, DOWN, buff=0.4)
            self.show(ta, t=0.6)
            self.until(2, 2.6)
            self.show(tb, t=0.6)
            self.until(3)
            y = T("you decide, not the computer", 38, C["model"], **B).to_edge(DOWN, buff=0.7)
            self.show(y, t=0.7)
        self.clear_all()

    # ================================================================= many numbers, recap
    def bigger(self):
        with self.segment("bigger"):
            v = T("(1, 6)", 54, **B).move_to(UP * 0.3)
            self.show(v)
            self.until(1)
            v2 = T("(1, 6, 3, 8, 2, 5, ...)", 54, **B).move_to(v)
            self.play(ReplacementTransform(v, v2), run_time=0.8)
            self.until(2)
            self.play(v2.animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.5)
            o = DOWN * 1.3 + LEFT * 0.6
            ex, ey, ez = RIGHT * 3.0, UP * 3.0, (LEFT * 1.6 + DOWN * 1.1)
            room = VGroup(*[Line(o, o + e, color=C["muted"], stroke_width=4) for e in (ex, ey, ez)])
            names = VGroup(T("action", 24, C["muted"]).next_to(o + ex, RIGHT, buff=0.1), T("romance", 24, C["muted"]).next_to(o + ey, RIGHT, buff=0.15), T("comedy", 24, C["muted"]).next_to(o + ez, LEFT, buff=0.1))
            ar = VGroup(*[Arrow(o, o + a * ex + b * ey + c * ez, buff=0, color=col, stroke_width=8) for a, b, c, col in ((0.8, 0.5, 0.2, C["ink"]), (0.3, 0.85, 0.5, C["model"]), (0.45, 0.3, 0.9, C["param"]))])
            self.play(FadeIn(room), FadeIn(names), LaggedStart(*[GrowArrow(a) for a in ar], lag_ratio=0.3), run_time=1.6)
            self.until(3)
            self.play(FadeOut(VGroup(room, names, ar)), run_time=0.4)
            same = VGroup(T("300 numbers?", 44, C["muted"], **B), T("multiply the partners, then add", 40, C["best"], **B)).arrange(DOWN, buff=0.35)
            self.show(same, t=0.7)
            self.until(4)
            self.play(FadeOut(same), FadeOut(v2), run_time=0.4)
            from sklearn.datasets import load_digits
            g = load_digits().images[25]
            n = 28
            from scipy.ndimage import zoom
            big = np.clip(zoom(g, n / 8, order=1), 0, 16) / 16
            photo = ImageMobject((255 * np.kron(big, np.ones((8, 8)))).astype(np.uint8)).set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            photo.height = 4.2
            photo.move_to(LEFT * 3.4)
            lines = VGroup(*[Line(photo.get_corner(UL) + RIGHT * k * 4.2 / n, photo.get_corner(DL) + RIGHT * k * 4.2 / n) for k in range(n + 1)],
                           *[Line(photo.get_corner(UL) + DOWN * k * 4.2 / n, photo.get_corner(UR) + DOWN * k * 4.2 / n) for k in range(n + 1)]).set_stroke(C["grid"], 1)
            self.play(FadeIn(photo), FadeIn(lines), run_time=0.8)
            t = VGroup(T("28 × 28 squares", 34), T("= 784 numbers", 44, C["best"], **B), T("(0, 0, 0.2, 0.9, 1, 0.6, ...)", 28, C["muted"])).arrange(DOWN, buff=0.3).move_to(PANEL)
            self.show(t, t=0.8)
            self.until(5)
            self.clear_all(0.4)
            words = VGroup()
            for k, w in enumerate(("cat", "dog", "bridge")):
                words.add(VGroup(T(w, 40, C["model"], **B).move_to([-5.4, 1.6 - 1.4 * k, 0], aligned_edge=LEFT), T(("(0.8, 0.1, 0.7, ...)", "(0.7, 0.2, 0.8, ...)", "(0.1, 0.9, 0.0, ...)")[k], 32).move_to([-3.1, 1.6 - 1.4 * k, 0], aligned_edge=LEFT)))
            self.play(LaggedStart(*[FadeIn(w) for w in words], lag_ratio=0.4), run_time=1.8)
            self.until(6)
            o2 = RIGHT * 3.6 + DOWN * 1.4
            A = lambda deg, L_, c: Arrow(o2, o2 + L_ * np.array([np.cos(deg * DEGREES), np.sin(deg * DEGREES), 0]), buff=0, color=c, stroke_width=8)
            ac, ad, ab = A(74, 3.0, C["best"]), A(60, 2.9, C["best"]), A(8, 2.7, C["ink"])
            self.play(GrowArrow(ac), GrowArrow(ad), GrowArrow(ab), run_time=0.9)
            self.show(T("cat", 28, C["best"], **B).next_to(ac.get_end(), UP, buff=0.1), T("dog", 28, C["best"], **B).next_to(ad.get_end(), RIGHT, buff=0.12), T("bridge", 28, **B).next_to(ab.get_end(), UP, buff=0.15), t=0.5)
        self.clear_all()

    def recap(self):
        with self.segment("recap"):
            cards = VGroup(box("Vector", "a list you can draw as an arrow", C["model"], 4.1, 2.0, 36), box("Dot product", "how well do two match?", C["best"], 4.1, 2.0, 36),
                           box("Cosine", "only the direction counts", C["param"], 4.1, 2.0, 36)).arrange(RIGHT, buff=0.4).move_to(UP * 0.2)
            for k in range(3):
                self.until(k + 1)
                self.show(cards[k], t=0.8, shift=UP * 0.2)
        self.clear_all()
        with self.segment("outro"):
            yt = T("Your turn", 76, **B).move_to(UP * 0.4)
            self.show(yt, t=0.8, scale=0.9)
            self.until(1)
            self.show(T("scroll down and drag your arrow  ↓", 34, C["model"]).next_to(yt, DOWN, buff=0.6), t=0.8)
        self.wait(1.0)
