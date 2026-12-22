"""Module 02, part 2: Matrices.  Narration: script.md.
Build: uv run python videos/build.py 02-vectors-matrices-2"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from manim import *

from kit import PALETTE as C, LessonScene, NumGrid, T, arrow_between, box, person

# (action, romance): the same numbers as part 1, the hub page and the notebook
PEOPLE = [("You", (2, 8)), ("Sam", (9, 1)), ("Ana", (5, 5))]
MOVIES = [("Paris in June", (1, 6)), ("Rocket Chase", (9, 1)), ("Everything at Once", (10, 7)), ("Slow Tuesday", (2, 1))]
PANEL = RIGHT * 3.9
B = dict(weight=BOLD)
WIDER, TURN, LEAN, MIRROR, SQUASH = [[2, 0], [0, 1]], [[0, -1], [1, 0]], [[1, 1], [0, 1]], [[-1, 0], [0, 1]], [[1, 1], [0.5, 0.5]]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def mat3(M):
    m = np.eye(3)
    m[:2, :2] = M
    return m


class Space(VGroup):
    """A map with grid lines, a house and the two arrows that define a matrix. morph(M) gives the moved copy."""

    def __init__(self, center=ORIGIN, unit=0.8, reach=5, house=True, arrows=True):
        super().__init__()
        self.c, self.u = np.array(center, dtype=float), unit
        lines = VGroup()
        for k in range(-reach, reach + 1):
            w = 3 if k == 0 else 1.5
            lines.add(Line(self.p(k, -reach), self.p(k, reach), stroke_width=w), Line(self.p(-reach, k), self.p(reach, k), stroke_width=w))
        self.lines = lines.set_stroke(C["model"], opacity=0.35)
        poly = lambda pts, **k: Polygon(*[self.p(*q) for q in pts], **k)
        self.house = VGroup(
            poly([(1.5, 1.9), (1.5, 2.6), (1.8, 2.6), (1.8, 1.6)]).set_fill(C["best"], 0.6).set_stroke(width=0),
            poly([(0, 0), (2, 0), (2, 1.5), (1, 2.4), (0, 1.5)]).set_fill(C["best"], 0.35).set_stroke(C["best"], 4),
            poly([(0.3, 0), (0.8, 0), (0.8, 0.95), (0.3, 0.95)]).set_fill(C["best"], 1).set_stroke(width=0)) if house else VGroup()
        self.r = self.arrow((1, 0), C["model"]) if arrows else VGroup()
        self.up = self.arrow((0, 1), C["param"]) if arrows else VGroup()
        self.add(self.lines, self.house, self.r, self.up)

    def p(self, x, y):
        return self.c + self.u * np.array([x, y, 0.0])

    def arrow(self, v, color, width=9, start=(0, 0)):
        return Arrow(self.p(*start), self.p(start[0] + v[0], start[1] + v[1]), buff=0, color=color, stroke_width=width,
                     max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=12)

    def bend(self, M):
        """Animations that apply M to everything as it is now. Arrows are redrawn so their tips keep their shape."""
        def now(a):
            d = (a.get_end() - self.c) / self.u
            v = np.array(M) @ d[:2]
            return self.arrow(tuple(v), a.get_color())
        f = lambda m: ApplyMatrix(mat3(M), m, about_point=self.c)
        out = [f(self.lines)]
        if len(self.house):
            out.append(f(self.house))
        if len(self.r):
            out += [Transform(self.r, now(self.r)), Transform(self.up, now(self.up))]
        return out


def small_matrix(M, size=46):
    g = NumGrid([[f"{x:g}" for x in row] for row in M], size=size, dx=1.45 if any(x != int(x) for row in M for x in row) else 1.15, dy=0.85, bold=True)
    g.col(0).set_color(C["model"])
    g.col(1).set_color(C["param"])
    return g


class Lesson(LessonScene):
    PARTS = [["hook", "grid"], ["times"], ["all_"], ["shapes", "layer"], ["machine", "read"], ["kinds", "guess"], ["order"], ["flat", "inside"], ["role", "recap"]]

    # ================================================================= from one to everybody
    def hook(self):
        with self.segment("hook"):
            you = person(C["model"], 1.2).move_to(LEFT * 3 + UP * 0.3)
            m = box("Paris in June", None, C["ink"], 3.4, 1.3).move_to(RIGHT * 2.6 + UP * 0.3)
            ln = Line(you.get_right() + RIGHT * 0.2, m.get_left() + LEFT * 0.2, color=C["best"], stroke_width=6)
            n = T("50", 44, C["best"], **B).next_to(ln, UP, buff=0.15)
            self.play(FadeIn(you), FadeIn(m), Create(ln), FadeIn(n), run_time=1.0)
            self.until(1)
            self.play(*[FadeOut(x) for x in (you, m, ln, n)], run_time=0.4)
            people = VGroup(*[person(C["model"], 0.24) for _ in range(84)]).arrange_in_grid(12, 7, buff=0.16).move_to(LEFT * 4.6)
            films = VGroup(*[RoundedRectangle(corner_radius=0.05, width=0.5, height=0.34).set_fill(C["ink"], 0.85).set_stroke(width=0) for _ in range(60)]).arrange_in_grid(12, 5, buff=0.13).move_to(RIGHT * 4.6)
            l1, l2 = T("millions of people", 30).next_to(people, UP, buff=0.25), T("thousands of movies", 30).next_to(films, UP, buff=0.25)
            self.play(LaggedStart(*[FadeIn(p) for p in people], lag_ratio=0.01), FadeIn(l1), run_time=1.3)
            self.play(LaggedStart(*[FadeIn(p) for p in films], lag_ratio=0.01), FadeIn(l2), run_time=1.0)
            self.until(2)
            rng = np.random.default_rng(3)
            web = VGroup(*[Line(people[rng.integers(84)].get_center(), films[rng.integers(60)].get_center(), color=C["error"], stroke_width=1.5, stroke_opacity=0.6) for _ in range(70)])
            self.play(LaggedStart(*[Create(x) for x in web], lag_ratio=0.03), run_time=2.4)
            self.until(3)
            self.play(FadeOut(web), run_time=0.3)
            g = NumGrid([[" "] * 4] * 4, dx=0.7, dy=0.7)
            cells = VGroup(*[Square(0.58).set_fill(C["best"], 0.25 + 0.6 * rng.random()).set_stroke(width=0).move_to(c) for c in [[(x - 1.5) * 0.7, (1.5 - y) * 0.7, 0] for y in range(4) for x in range(4)]])
            self.play(LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.05), run_time=1.0)
            self.until(4)
            t = T("a matrix", 48, C["best"], **B).next_to(cells, DOWN, buff=0.4)
            self.show(t, scale=1.2)
            self.until(5)
            self.clear_all(0.4)
            sp = Space(unit=0.75, reach=6, arrows=False)
            self.play(FadeIn(sp), run_time=0.6)
            self.play(*sp.bend([[1, 0.6], [0.3, 1]]), run_time=2.0)
        self.clear_all()

    def people_grid(self, center):
        g = NumGrid([p for _, p in PEOPLE], size=46, dx=1.2, dy=1.0, bold=True).move_to(center)
        names = VGroup(*[T(n, 32, C["model"], **B).next_to(g.brackets, LEFT, buff=0.35).set_y(g.cell[r][0].get_y()) for r, (n, _) in enumerate(PEOPLE)])
        return g, names

    def grid(self):
        with self.segment("grid"):
            g, names = self.people_grid(LEFT * 0.4)
            heads = VGroup(*[person(C["model"], 1.0).move_to([x, 1.7, 0]) for x in (-4.2, 0, 4.2)])
            tags = VGroup(*[T(n, 34, C["model"], **B).next_to(h, DOWN, buff=0.25) for h, (n, _) in zip(heads, PEOPLE)])
            self.play(LaggedStart(*[FadeIn(VGroup(h, t)) for h, t in zip(heads, tags)], lag_ratio=0.4), run_time=1.6)
            self.until(1)
            lists = VGroup(*[T(f"({v[0]}, {v[1]})", 44, **B).next_to(t, DOWN, buff=0.3) for t, (_, v) in zip(tags, PEOPLE)])
            self.play(LaggedStart(*[FadeIn(x) for x in lists], lag_ratio=0.4), run_time=1.4)
            self.until(2)
            self.play(FadeOut(heads), *[ReplacementTransform(tags[r], names[r]) for r in range(3)], *[ReplacementTransform(lists[r], g.row(r)) for r in range(3)], run_time=1.6)
            self.until(3)
            title = T("a matrix", 50, C["best"], **B).move_to(UP * 2.9)
            self.play(FadeIn(g.brackets), FadeIn(title), run_time=0.7)
            self.until(4)
            rr = SurroundingRectangle(VGroup(names[0], g.row(0)), color=C["model"], buff=0.13, corner_radius=0.1)
            rl = T("a row = one person", 30, C["model"]).next_to(g, RIGHT, buff=1.0).set_y(g.cell[0][0].get_y())
            self.play(Create(rr), FadeIn(rl), run_time=0.7)
            self.until(4, 2.2)
            cr = SurroundingRectangle(g.col(1), color=C["param"], buff=0.13, corner_radius=0.1)
            heads2 = VGroup(T("action", 24, C["param"]).next_to(g.cell[0][0], UP, buff=0.5), T("romance", 24, C["param"]).next_to(g.cell[0][1], UP, buff=0.5))
            cl = T("a column = one question", 30, C["param"]).next_to(rl, DOWN, buff=0.7).align_to(rl, LEFT)
            self.play(Create(cr), FadeIn(cl), FadeIn(heads2), run_time=0.7)
            self.until(5)
            sh = T("3 by 2", 54, C["best"], **B).move_to(DOWN * 2.5 + LEFT * 0.4)
            self.show(sh, t=0.6)
            self.until(6)
            su = T("rows first, then columns", 30, C["muted"]).next_to(sh, DOWN, buff=0.2)
            self.show(su, t=0.6)
        self.clear_all()

    def times(self):
        with self.segment("times"):
            g, names = self.people_grid(LEFT * 3.7 + UP * 0.3)
            v = NumGrid([[1], [6]], size=46, dy=1.0, bold=True).move_to(LEFT * 0.7 + UP * 0.3)
            vt = T("Paris in June", 26).next_to(v, UP, buff=0.3)
            self.show(g, names, t=0.7)
            self.show(v, vt, t=0.7)
            self.until(1)
            eq = T("=", 50).next_to(v, RIGHT, buff=0.35)
            out = NumGrid([["50"], ["15"], ["35"]], size=46, dy=1.0, color=C["best"], bold=True).next_to(eq, RIGHT, buff=0.35).set_y(g.get_y())
            self.show(eq, out.brackets, t=0.6)
            col = SurroundingRectangle(v.nums, color=C["param"], buff=0.18, corner_radius=0.1)
            rowbox = None
            work_at = DOWN * 2.7
            work = None
            for r, (k_box, k_num) in enumerate(((2, 3), (4, 4), (5, 5))):
                nb = SurroundingRectangle(g.row(r), color=C["model"], buff=0.18, corner_radius=0.1)
                p = PEOPLE[r][1]
                self.until(k_box)
                if rowbox is None:
                    self.play(Create(nb), Create(col), run_time=0.8)
                    rowbox = nb
                else:
                    self.play(Transform(rowbox, nb), FadeOut(work), run_time=0.6)
                work = VGroup(T(str(p[0]), 44, C["model"], **B), T("×", 34, C["muted"]), T("1", 44, C["param"], **B), T("+", 40, C["muted"]),
                              T(str(p[1]), 44, C["model"], **B), T("×", 34, C["muted"]), T("6", 44, C["param"], **B), T("=", 40, C["muted"]),
                              T(str(dot(p, (1, 6))), 52, C["best"], **B)).arrange(RIGHT, buff=0.25).move_to(work_at)
                self.until(k_num, 0.0 if r == 0 else 1.6)
                self.play(LaggedStart(*[FadeIn(x) for x in work[:3]], lag_ratio=0.3), run_time=0.8)
                self.play(LaggedStart(*[FadeIn(x) for x in work[3:7]], lag_ratio=0.3), run_time=0.9)
                self.play(FadeIn(work[7]), FadeIn(work[8]), TransformFromCopy(work[8], out.cell[r][0]), run_time=0.8)
            self.until(6)
            ins = T("one movie in,", 34, C["param"], **B).move_to(RIGHT * 4.7 + UP * 0.8)
            outs = T("three answers out", 34, C["best"], **B).next_to(ins, DOWN, buff=0.15)
            self.play(FadeOut(rowbox), FadeOut(col), FadeOut(work), FadeIn(ins), run_time=0.6)
            self.show(outs, t=0.5)
            self.until(7)
            self.show(T("several dot products in one go", 42, C["best"], **B).move_to(work_at), t=0.8)
        self.clear_all()

    def all_(self):
        """People down the left, movies along the top: every meeting is one number."""
        X = [-0.55, 1.45, 3.45, 5.45]
        Y = [0.35, -0.95, -2.25]
        with self.segment("all"):
            people = VGroup(*[VGroup(T(n, 32, C["model"], **B).move_to([-5.9, y, 0]), T(str(v[0]), 42, **B).move_to([-4.3, y, 0]), T(str(v[1]), 42, **B).move_to([-3.2, y, 0])) for (n, v), y in zip(PEOPLE, Y)])
            films = VGroup()
            for (n, v), x in zip(MOVIES, X):
                parts = n.split(" ")
                name = VGroup(*[T(s, 22, C["param"], **B) for s in ((n,) if len(n) < 9 else (" ".join(parts[:-1]), parts[-1]))]).arrange(DOWN, buff=0.06).move_to([x, 3.2, 0])
                films.add(VGroup(name, T(str(v[0]), 42, **B).move_to([x, 2.35, 0]), T(str(v[1]), 42, **B).move_to([x, 1.6, 0])))
            sep = VGroup(Line([-2.4, 3.6, 0], [-2.4, -2.9, 0]), Line([-6.6, 1.05, 0], [6.5, 1.05, 0])).set_stroke(C["grid"], 3)
            self.show(people, films[0], sep, t=0.8)
            self.until(1)
            self.play(LaggedStart(*[FadeIn(f, shift=LEFT * 0.3) for f in films[1:]], lag_ratio=0.6), run_time=2.6)
            self.until(2)
            num = [[T(str(dot(p, m)), 44, C["best"], **B).move_to([x, y, 0]) for (_, m), x in zip(MOVIES, X)] for (_, p), y in zip(PEOPLE, Y)]
            rb = SurroundingRectangle(people[0][1:], color=C["model"], buff=0.16, corner_radius=0.1)
            cb = SurroundingRectangle(films[0][1:], color=C["param"], buff=0.16, corner_radius=0.1)
            self.play(Create(rb), Create(cb), run_time=0.6)
            self.play(FadeIn(num[0][0], scale=1.4), run_time=0.4)
            for c in (1, 2, 3):
                self.play(cb.animate.move_to(films[c][1:]), run_time=0.45)
                self.play(FadeIn(num[0][c], scale=1.4), run_time=0.3)
            self.until(3)
            for r in (1, 2):
                self.play(rb.animate.move_to(people[r][1:]), run_time=0.35)
                self.play(LaggedStart(*[FadeIn(num[r][c], scale=1.4) for c in range(4)], lag_ratio=0.3), run_time=0.9)
            self.play(FadeOut(rb), FadeOut(cb), run_time=0.3)
            self.until(4)
            name = T("matrix multiplication", 44, C["best"], **B).to_edge(DOWN, buff=0.25)
            self.show(name, t=0.7)
            self.until(5)
            self.play(LaggedStart(*[Indicate(num[r][c], color=C["ink"]) for r in range(3) for c in range(4)], lag_ratio=0.08), run_time=2.2)
            self.until(6)
            self.clear_all(0.4)
            chip = VGroup(RoundedRectangle(corner_radius=0.15, width=3.4, height=3.4, stroke_color=C["model"], stroke_width=5).set_fill(C["bg"], 1),
                          *[Line([s * 1.7, y, 0], [s * 2.1, y, 0], color=C["model"], stroke_width=5) for s in (-1, 1) for y in np.linspace(-1.3, 1.3, 7)]).move_to(LEFT * 3.2)
            cells = VGroup(*[Square(0.24).set_fill(C["model"], 0.25).set_stroke(width=0) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.05).move_to(chip[0])
            lab = VGroup(T("trillions", 60, C["best"], **B), T("of small sums every second", 32)).arrange(DOWN, buff=0.2).move_to(RIGHT * 3.2)
            self.show(chip, cells, lab, t=0.7)
            rng = np.random.default_rng(1)
            for _ in range(5):
                self.play(*[cells[i].animate.set_fill(C["best"], 0.2 + 0.8 * rng.random()) for i in range(100)], run_time=0.5)
        self.clear_all()

    # ================================================================= shapes, and the link to learning
    def shapes(self):
        def shape_box(a, b, x, color):
            r = Rectangle(width=0.62 * b + 0.3, height=0.62 * a + 0.3, stroke_color=color, stroke_width=5).move_to([x, 0.6, 0])
            cells = VGroup(*[Square(0.5).set_fill(color, 0.25).set_stroke(width=0) for _ in range(a * b)]).arrange_in_grid(a, b, buff=0.12).move_to(r)
            return VGroup(r, cells)
        with self.segment("shapes"):
            A, D = shape_box(3, 2, -4.6, C["model"]), shape_box(2, 4, -0.9, C["param"])
            x1 = T("×", 54, C["muted"]).move_to([-3.1, 0.6, 0])
            self.show(A, x1, D, t=0.8)
            self.until(1)
            row, col = A[1][0:2], VGroup(D[1][0], D[1][4])
            self.play(row.animate.set_fill(C["best"], 0.9), run_time=0.6)
            self.play(col.animate.set_fill(C["best"], 0.9), run_time=0.6)
            links = VGroup(*[ArcBetweenPoints(row[i].get_center(), col[i].get_center(), angle=-0.7 if i == 0 else 0.9, color=C["best"], stroke_width=4) for i in range(2)])
            self.play(Create(links), run_time=0.8)
            self.until(2)
            s1 = VGroup(T("3", 50, C["model"], **B), T("by", 30, C["muted"]), T("2", 50, C["best"], **B)).arrange(RIGHT, buff=0.2).move_to([-4.6, -1.6, 0])
            s2 = VGroup(T("2", 50, C["best"], **B), T("by", 30, C["muted"]), T("4", 50, C["param"], **B)).arrange(RIGHT, buff=0.2).move_to([-0.9, -1.6, 0])
            self.show(s1, s2, t=0.8)
            self.until(3)
            mid = CurvedArrow(s1[2].get_bottom() + DOWN * 0.1, s2[0].get_bottom() + DOWN * 0.1, angle=PI / 2.5, color=C["best"], stroke_width=5)
            ok = T("the same: it fits", 30, C["best"], **B).next_to(mid, DOWN, buff=0.12)
            self.play(Create(mid), FadeIn(ok), run_time=0.9)
            self.until(4)
            R = shape_box(3, 4, 4.4, C["best"])
            eq = T("=", 54, C["muted"]).move_to([1.95, 0.6, 0])
            s3 = VGroup(T("3", 50, C["model"], **B), T("by", 30, C["muted"]), T("4", 50, C["param"], **B)).arrange(RIGHT, buff=0.2).move_to([4.4, -1.6, 0])
            self.play(FadeOut(links), FadeIn(eq), FadeIn(R), TransformFromCopy(s1[0], s3[0]), TransformFromCopy(s2[2], s3[2]), FadeIn(s3[1]), run_time=1.3)
            self.until(5)
            D2 = shape_box(3, 4, -0.9, C["param"])
            n3 = T("3", 50, C["error"], **B).move_to(s2[0])
            no = T("no partner: it can't work", 30, C["error"], **B).move_to(ok)
            self.play(FadeOut(VGroup(R, eq, s3)), FadeOut(D), FadeIn(D2), Transform(s2[0], n3), s1[2].animate.set_color(C["error"]), mid.animate.set_color(C["error"]), ReplacementTransform(ok, no), run_time=1.0)
            self.until(6)
            err = VGroup(RoundedRectangle(corner_radius=0.12, width=5.0, height=1.4, stroke_color=C["error"], stroke_width=4).set_fill("#2a1a12", 1),
                         Text("shape mismatch: (3,2) and (3,4)", font="Consolas", font_size=19, color=C["error"])).move_to([4.3, 0.6, 0])
            self.show(err, t=0.7)
        self.clear_all()

    def layer(self):
        with self.segment("layer"):
            self.until(1)
            m1 = VGroup(T("start", 36, C["param"], **B), T("+", 36), T("steepness", 36, C["param"], **B), T("× hours studied", 36)).arrange(RIGHT, buff=0.22).move_to(UP * 2.9)
            self.show(m1, t=0.8)
            self.until(2)
            clues = VGroup(*[T(s, 34) for s in ("hours studied", "hours slept", "practice tests")])
            vals = VGroup(*[T(s, 42, **B) for s in ("6", "8", "3")])
            for k, (a, v) in enumerate(zip(clues, vals)):
                a.move_to([-6.3, 1.4 - k, 0], aligned_edge=LEFT)
                v.move_to([-2.7, 1.4 - k, 0])
            self.play(LaggedStart(*[FadeIn(VGroup(a, v)) for a, v in zip(clues, vals)], lag_ratio=0.6), run_time=2.4)
            self.until(3)
            knobs = VGroup(*[T(s, 42, C["param"], **B).move_to([-0.7, 1.4 - k, 0]) for k, s in enumerate(("5", "2", "4"))])
            xs = VGroup(*[T("×", 34, C["muted"]).move_to([-1.7, 1.4 - k, 0]) for k in range(3)])
            prods = VGroup(*[T(f"= {p}", 42, C["error"], **B).move_to([0.8, 1.4 - k, 0]) for k, p in enumerate((30, 16, 12))])
            kl = T("knobs", 28, C["param"]).move_to([-0.7, 2.15, 0])
            self.show(xs, knobs, kl, t=0.7)
            rule = Line([0.1, -1.15, 0], [1.6, -1.15, 0], color=C["muted"], stroke_width=3)
            tot = T("58", 50, C["best"], **B).move_to([0.95, -1.65, 0])
            self.show(prods, t=0.6)
            self.play(Create(rule), FadeIn(tot), run_time=0.6)
            self.until(4)
            dp = T("a dot product again", 34, C["best"], **B).move_to([4.4, 1.6, 0])
            self.show(dp, t=0.5)
            row = NumGrid([["5", "2", "4"]], size=44, dx=1.0, color=C["param"], bold=True).move_to([4.4, 0.4, 0])
            rl = T("one row = one set of knobs", 27, C["param"]).next_to(row, DOWN, buff=0.25)
            self.play(TransformFromCopy(knobs, row.nums), FadeIn(row.brackets), FadeIn(rl), run_time=1.2)
            self.until(5)
            self.play(*[FadeOut(x) for x in (m1, clues, vals, xs, knobs, kl, prods, rule, tot, dp, rl, row)], run_time=0.4)
            rng = np.random.default_rng(5)
            big = VGroup(*[Square(0.2).set_fill(C["param"], 0.2 + 0.8 * rng.random()).set_stroke(width=0) for _ in range(20 * 3)]).arrange_in_grid(20, 3, buff=0.045).move_to(LEFT * 0.3)
            br = Brace(big, LEFT, color=C["muted"])
            bl = VGroup(T("100 rows", 36, C["param"], **B), T("= 100 small models", 30)).arrange(DOWN, buff=0.12).next_to(br, LEFT, buff=0.25)
            inp = VGroup(*[Dot([4.6, 1.0 - k, 0], 0.18, color=C["ink"]) for k in range(3)])
            il = T("the same 3 clues", 28).next_to(inp, DOWN, buff=0.35)
            self.play(LaggedStart(*[FadeIn(s) for s in big], lag_ratio=0.02), GrowFromCenter(br), FadeIn(bl), run_time=1.6)
            fan = VGroup(*[Line(d.get_center(), [big.get_right()[0] + 0.1, y, 0], color=C["muted"], stroke_width=1.5, stroke_opacity=0.6) for d in inp for y in np.linspace(big.get_bottom()[1], big.get_top()[1], 12)])
            self.play(FadeIn(inp), FadeIn(il), Create(fan), run_time=0.9)
            self.until(6)
            t = T("one layer of a neural network", 42, C["best"], **B).to_edge(UP, buff=0.35)
            self.play(big.animate.shift(DOWN * 0.35), br.animate.shift(DOWN * 0.35), bl.animate.shift(DOWN * 0.35), inp.animate.shift(DOWN * 0.35), il.animate.shift(DOWN * 0.35), fan.animate.shift(DOWN * 0.35), FadeIn(t), run_time=0.7)
            self.until(7)
            for _ in range(4):
                self.play(*[s.animate.set_fill(C["param"], 0.2 + 0.8 * rng.random()) for s in big], run_time=0.7)
        self.clear_all()

    # ================================================================= the machine
    def machine(self):
        with self.segment("machine"):
            self.until(1)
            m = box("matrix", None, C["best"], 3.0, 1.7, 40)
            a, b = T("(1, 2)", 50, **B).move_to(LEFT * 5.2), T("(4, 2)", 50, C["best"], **B).move_to(RIGHT * 5.2)
            self.show(m, a, t=0.7)
            self.play(a.animate.move_to(m.get_left() + LEFT * 0.2).set_opacity(0), Indicate(m[0], color=C["best"], scale_factor=1.05), run_time=1.1)
            self.play(FadeIn(b, shift=RIGHT * 1.2), run_time=0.9)
            self.until(2)
            self.play(FadeOut(m), FadeOut(a), FadeOut(b), run_time=0.4)
            sp = Space(center=LEFT * 1.6 + DOWN * 1.2, unit=0.95, reach=8, house=False, arrows=False)
            p, q = Dot(sp.p(1, 2), 0.15, color=C["ink"]), Dot(sp.p(4, 2), 0.15, color=C["best"])
            lp, lq = T("(1, 2)", 34, **B).next_to(p, UL, buff=0.1), T("(4, 2)", 34, C["best"], **B).next_to(q, UR, buff=0.1)
            self.show(sp, p, lp, t=0.8)
            self.until(3)
            mv = CurvedArrow(p.get_center() + UR * 0.12, q.get_center() + UL * 0.12, angle=-PI / 3, color=C["best"], stroke_width=6)
            self.play(Create(mv), run_time=0.9)
            self.play(FadeIn(q), FadeIn(lq), run_time=0.5)
            self.until(4)
            self.play(*[FadeOut(x) for x in (mv, lp, lq, q)], run_time=0.3)
            self.play(*sp.bend([[2, 1], [0, 1]]), p.animate.move_to(sp.p(4, 2)), run_time=1.8)
        self.clear_all()

    def read(self):
        M = [[2, 1], [0, 1]]
        with self.segment("read"):
            g = small_matrix(M, 60).move_to(PANEL + RIGHT * 0.5 + UP * 1.6)
            self.show(g, t=0.7)
            sp = Space(center=LEFT * 4.4 + DOWN * 1.6, unit=1.15, reach=9, house=False)
            cover = Rectangle(width=5.4, height=8.2).set_fill(C["bg"], 1).set_stroke(width=0).move_to(RIGHT * 4.8)
            self.until(1)
            self.play(FadeIn(sp.lines), run_time=0.6)
            self.add(cover, g)
            self.until(2)
            lr, lu = T("1 step right", 28, C["model"], **B).next_to(sp.r, DOWN, buff=0.15).shift(RIGHT * 0.5), T("1 step up", 28, C["param"], **B).next_to(sp.up, LEFT, buff=0.12).shift(UP * 0.2)
            self.play(GrowArrow(sp.r), FadeIn(lr), run_time=0.8)
            self.until(2, 2.0)
            self.play(GrowArrow(sp.up), FadeIn(lu), run_time=0.8)
            self.until(3)
            b1 = SurroundingRectangle(g.col(0), color=C["model"], buff=0.13, corner_radius=0.1)
            self.play(Create(b1), FadeOut(lr), FadeOut(lu), run_time=0.6)
            self.play(Transform(sp.r, sp.arrow((2, 0), C["model"])), run_time=1.2)
            t1 = T("right lands on (2, 0)", 30, C["model"], **B).move_to(PANEL + RIGHT * 0.5 + DOWN * 0.1)
            self.show(t1, t=0.5)
            self.until(4)
            b2 = SurroundingRectangle(g.col(1), color=C["param"], buff=0.13, corner_radius=0.1)
            self.play(Create(b2), Transform(sp.up, sp.arrow((1, 1), C["param"])), run_time=1.2)
            t2 = T("up lands on (1, 1)", 30, C["param"], **B).next_to(t1, DOWN, buff=0.25)
            self.show(t2, t=0.5)
            self.until(5)
            self.play(ApplyMatrix(mat3(M), sp.lines, about_point=sp.c), run_time=2.0)
            self.bring_to_front(sp.r, sp.up, cover, g, b1, b2, t1, t2)
            self.until(6)
            pt = T("the point (1, 2)", 34, **B).move_to(PANEL + RIGHT * 0.5 + DOWN * 1.6)
            self.show(pt, t=0.6)
            self.until(7)
            u1 = sp.arrow((1, 1), C["param"], start=(2, 0))
            u2 = sp.arrow((1, 1), C["param"], start=(3, 1))
            self.play(Indicate(sp.r, color=C["model"], scale_factor=1.05), run_time=0.9)
            self.play(GrowArrow(u1), run_time=0.9)
            self.play(GrowArrow(u2), run_time=0.9)
            d = Dot(sp.p(4, 2), 0.17, color=C["best"])
            res = T("lands on (4, 2)", 38, C["best"], **B).next_to(pt, DOWN, buff=0.25)
            self.play(GrowFromCenter(d), FadeIn(res), run_time=0.8)
        self.clear_all()

    def kinds(self):
        with self.segment("kinds"):
            xs = (-4.6, 0.1, 4.6)
            spaces = [Space(center=[x, -0.9, 0], unit=0.62, reach=0) for x in (-5.9, 0.9, 3.4)]
            grids = [small_matrix(M, 38).scale(0.8).move_to([x, 2.6, 0]) for x, M in zip(xs, (WIDER, TURN, LEAN))]
            for s in spaces:
                s.lines.set_opacity(0)
            self.show(*[s.house for s in spaces], t=0.8)
            for k, (s, g, M, name) in enumerate(zip(spaces, grids, (WIDER, TURN, LEAN), ("wider", "turned left", "leaning"))):
                self.until(k + 1)
                self.play(FadeIn(g), ApplyMatrix(mat3(M), s.house, about_point=s.c, path_arc=PI / 2 if M is TURN else 0), run_time=1.3)
                self.show(T(name, 32, C["best"], **B).move_to([xs[k], -2.6, 0]), t=0.4)
            self.until(4)
            f = SurroundingRectangle(VGroup(spaces[1].house, grids[1]), color=C["ink"], buff=0.28, corner_radius=0.3, stroke_width=6)
            self.play(Create(f), run_time=1.0)
        self.clear_all()

    def guess(self):
        with self.segment("guess"):
            sp = Space(center=LEFT * 2.6 + DOWN * 1.4, unit=1.15, reach=8)
            cover = Rectangle(width=5.4, height=8.2).set_fill(C["bg"], 1).set_stroke(width=0).move_to(RIGHT * 4.8)
            g = small_matrix(MIRROR, 60).move_to(PANEL + RIGHT * 0.4 + UP * 1.7)
            self.play(FadeIn(sp), run_time=0.7)
            self.add(cover)
            self.show(g, t=0.6)
            self.until(1)
            b1 = SurroundingRectangle(g.col(0), color=C["model"], buff=0.13, corner_radius=0.1)
            self.play(Create(b1), run_time=0.7)
            self.until(2)
            b2 = SurroundingRectangle(g.col(1), color=C["param"], buff=0.13, corner_radius=0.1)
            self.play(Create(b2), run_time=0.7)
            self.until(3)
            q = VGroup(T("what happens", 32, **B), T("to the house?", 32, **B)).arrange(DOWN, buff=0.1).move_to(PANEL + RIGHT * 0.4 + DOWN * 0.3)
            self.show(q)
            self.until_pause(0)
            self.countdown(4, position=PANEL + RIGHT * 0.4 + DOWN * 1.7, radius=0.45)
            self.until(4)
            self.play(*sp.bend(MIRROR), run_time=1.5)
            self.bring_to_front(cover, g, b1, b2, q)
            self.show(T("a mirror", 44, C["best"], **B).move_to(PANEL + RIGHT * 0.4 + DOWN * 1.5), t=0.5)
        self.clear_all()

    def order(self):
        with self.segment("order"):
            L_, R_ = Space(center=[-3.6, -0.9, 0], unit=0.62, reach=0), Space(center=[3.6, -0.9, 0], unit=0.62, reach=0)
            for s in (L_, R_):
                s.lines.set_opacity(0)
            mid = DashedLine(UP * 3.2, DOWN * 3.2, color=C["grid"], stroke_width=3)
            base = lambda s: VGroup(Line(s.p(-4.6, 0), s.p(4.6, 0)), Line(s.p(0, -1.2), s.p(0, 4.8))).set_stroke(C["grid"], 2)
            self.play(FadeIn(mid), FadeIn(base(L_)), FadeIn(base(R_)), FadeIn(L_.house), FadeIn(R_.house), run_time=0.8)
            word = lambda s, x, y: T(s, 32, C["param"], **B).move_to([x, y, 0])
            self.until(1)
            l1 = word("1. turn", -4.9, 3.0)
            self.play(FadeIn(l1), ApplyMatrix(mat3(TURN), L_.house, about_point=L_.c, path_arc=PI / 2), run_time=1.3)
            self.until(1, 2.2)
            l2 = word("2. wider", -2.5, 3.0)
            self.play(FadeIn(l2), ApplyMatrix(mat3(WIDER), L_.house, about_point=L_.c), run_time=1.3)
            self.until(2)
            r1 = word("1. wider", 2.4, 3.0)
            self.play(FadeIn(r1), ApplyMatrix(mat3(WIDER), R_.house, about_point=R_.c), run_time=1.3)
            self.until(2, 2.6)
            r2 = word("2. turn", 4.8, 3.0)
            self.play(FadeIn(r2), ApplyMatrix(mat3(TURN), R_.house, about_point=R_.c, path_arc=PI / 2), run_time=1.3)
            self.until(3)
            ne = T("≠", 90, C["error"], **B).move_to(UP * 0.4)
            bg = Circle(0.75).set_fill(C["bg"], 1).set_stroke(C["error"], 4).move_to(ne)
            self.show(bg, ne, t=0.6, scale=1.3)
            self.until(4)
            self.clear_all(0.4)
            def sock(c):
                return VGroup(RoundedRectangle(corner_radius=0.18, width=0.62, height=1.5).move_to([0, 0.35, 0]), RoundedRectangle(corner_radius=0.25, width=1.35, height=0.6).move_to([0.36, -0.55, 0])).set_fill(c, 1).set_stroke(width=0)
            def shoe(c):
                return VGroup(RoundedRectangle(corner_radius=0.2, width=1.95, height=0.72).move_to([0.45, -0.62, 0]).set_fill(c, 1), RoundedRectangle(corner_radius=0.12, width=0.95, height=0.6).move_to([-0.05, -0.2, 0]).set_fill(c, 1),
                              Rectangle(width=2.0, height=0.13).move_to([0.45, -1.0, 0]).set_fill(C["ink"], 1)).set_stroke(width=0)
            good = VGroup(sock(C["best"]), shoe(C["model"])).move_to(LEFT * 3.4 + UP * 0.4)
            bad = VGroup(shoe(C["model"]), sock(C["error"]).scale(1.25)).move_to(RIGHT * 3.4 + UP * 0.4)
            self.show(good, T("socks, then shoes", 30, C["best"], **B).next_to(good, DOWN, buff=0.45), t=0.7)
            self.show(bad, T("shoes, then socks", 30, C["error"], **B).next_to(bad, DOWN, buff=0.45), t=0.7)
            self.until(5)
            self.clear_all(0.4)
            e1 = T("2 × 3  =  3 × 2", 54, C["best"], **B).move_to(UP * 1.4)
            self.show(e1, t=0.7)
            self.until(5, 3.8)
            A, D, A2, D2 = (small_matrix(m, 34).scale(0.85) for m in (WIDER, TURN, WIDER, TURN))
            e2 = VGroup(A, D, T("≠", 54, C["error"], **B), D2, A2).arrange(RIGHT, buff=0.4).move_to(DOWN * 1.0)
            self.show(e2, t=0.8)
            self.until(6)
            both = small_matrix((np.array(WIDER) @ np.array(TURN)).tolist(), 40)
            e3 = VGroup(small_matrix(WIDER, 40), small_matrix(TURN, 40), T("=", 50), both).arrange(RIGHT, buff=0.45).move_to(UP * 0.8)
            cap = VGroup(T("wider", 26, C["muted"]).next_to(e3[0], DOWN, buff=0.25), T("turn (first)", 26, C["muted"]).next_to(e3[1], DOWN, buff=0.25), T("both jobs at once", 28, C["best"], **B).next_to(e3[3], DOWN, buff=0.25))
            self.play(FadeOut(e1), FadeOut(e2), run_time=0.4)
            self.show(e3[0], e3[1], cap[0], cap[1], t=0.8)
            self.play(FadeIn(e3[2]), FadeIn(e3[3]), FadeIn(cap[2]), run_time=0.9)
        self.clear_all()

    # ================================================================= losing information, real AI
    def flat(self):
        with self.segment("flat"):
            sp = Space(center=LEFT * 2.2 + DOWN * 0.9, unit=0.8, reach=8)
            cover = Rectangle(width=5.6, height=8.2).set_fill(C["bg"], 1).set_stroke(width=0).move_to(RIGHT * 4.7)
            g = small_matrix(SQUASH, 46).move_to(PANEL + RIGHT * 0.3 + UP * 2.2)
            p, q = Dot(sp.p(3, 0), 0.16, color=C["error"]), Dot(sp.p(0, 3), 0.16, color=C["param"])
            self.play(FadeIn(sp), run_time=0.7)
            self.add(cover)
            self.show(g, p, q, t=0.6)
            self.until(1)
            self.play(*sp.bend(SQUASH), p.animate.move_to(sp.p(3, 1.5)), q.animate.move_to(sp.p(3, 1.5)), run_time=2.4)
            self.bring_to_front(p, q, cover, g)
            self.until(2)
            both = Circle(0.35, color=C["ink"], stroke_width=5).move_to(p)
            lab = T("two points, one spot", 30, **B).move_to(PANEL + RIGHT * 0.3 + UP * 0.7)
            self.play(Create(both), FadeIn(lab), run_time=0.8)
            self.until(3)
            g1 = DashedLine(sp.p(3, 1.5), sp.p(3, 0), color=C["error"], stroke_width=5)
            g2 = DashedLine(sp.p(3, 1.5), sp.p(0, 3), color=C["param"], stroke_width=5)
            qq = T("which one was it?", 30, C["error"], **B).next_to(lab, DOWN, buff=0.3)
            self.play(Create(g1), Create(g2), FadeIn(qq), run_time=1.0)
            self.until(4)
            gone = T("the information is gone", 30, C["error"], **B).next_to(qq, DOWN, buff=0.3)
            self.play(FadeOut(g1), FadeOut(g2), FadeIn(gone), run_time=0.8)
            self.until(5)
            self.clear_all(0.4)
            t = T("determinant", 50, C["best"], **B).to_edge(UP, buff=0.7)
            self.show(t, t=0.6)
            sq = [Square(1.3).set_fill(C["best"], 0.35).set_stroke(C["best"], 4).move_to([x, 0.2, 0]) for x in (-4.6, 0, 4.4)]
            self.until(6)
            self.show(*sq, t=0.4)
            self.play(sq[0].animate.stretch(2, 0), run_time=0.8)
            self.play(sq[1].animate.apply_matrix(mat3([[1, 0.6], [0, 1]]), about_point=sq[1].get_center()), run_time=0.6)
            self.play(sq[2].animate.apply_matrix(mat3([[1, 0.6], [0.5, 0.3]]), about_point=sq[2].get_center()).set_stroke(C["error"]), run_time=0.8)
            labs = VGroup(*[VGroup(T(a, 50, c, **B), T(b, 28)).arrange(DOWN, buff=0.12).move_to([x, -2.0, 0]) for x, a, b, c in
                            ((-4.6, "2", "twice the area", C["best"]), (0, "1", "same area", C["best"]), (4.4, "0", "squashed flat", C["error"]))])
            self.play(LaggedStart(*[FadeIn(x) for x in labs], lag_ratio=0.4), run_time=1.4)
        self.clear_all()

    def inside(self):
        with self.segment("inside"):
            self.until(1)
            words = VGroup(*[T(w, 34, C["model"], **B).move_to([-5.7, y, 0]) for w, y in zip(("the", "cat", "sat", "on"), (1.8, 0.6, -0.6, -1.8))])
            rng = np.random.default_rng(8)
            strip = lambda x, c: VGroup(*[VGroup(*[Square(0.24).set_fill(c, 0.15 + 0.85 * rng.random()).set_stroke(width=0) for _ in range(6)]).arrange(RIGHT, buff=0.04).move_to([x, y, 0]) for y in (1.8, 0.6, -0.6, -1.8)])
            v0 = strip(-3.6, C["model"])
            self.show(words, t=0.6)
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.3) for s in v0], lag_ratio=0.2), run_time=1.0)
            self.until(2)
            layers = VGroup(*[box("matrix", None, C["param"], 1.5, 4.4, 27).move_to([x, 0, 0]) for x in (-1.5, 1.1, 3.7)])
            strips = [strip(x, C["model"]) for x in (-0.2, 2.4)]
            self.play(FadeIn(layers[0]), run_time=0.6)
            self.play(FadeIn(layers[1]), run_time=0.6)
            self.play(FadeIn(layers[2]), run_time=0.6)
            self.until(3)
            out = VGroup(T("mat", 40, C["best"], **B), T("sofa", 32, C["best"]), T("roof", 26, C["muted"])).arrange(DOWN, buff=0.25).move_to([5.9, 0, 0])
            flow = v0.copy()
            self.play(flow.animate.move_to([1.1, 0, 0]).set_opacity(0.0), run_time=1.6)
            self.remove(flow)
            self.play(FadeIn(out, shift=RIGHT * 0.4), run_time=0.8)
            nx = T("next word?", 26, C["muted"]).next_to(out, UP, buff=0.35)
            self.show(nx, t=0.4)
            self.until(4)
            gaps = VGroup(*[Dot([x, 0, 0], 0.13, color=C["error"]) for x in (-0.2, 2.4)])
            gl = T("a small extra step: Module 12", 28, C["error"]).move_to([1.1, -2.9, 0])
            self.show(gaps, gl, t=0.7)
            self.until(5)
            self.play(LaggedStart(*[Circumscribe(l[0], color=C["best"], buff=0.05) for l in layers], lag_ratio=0.4), run_time=2.2)
        self.clear_all()

    def role(self):
        with self.segment("role"):
            code = VGroup(RoundedRectangle(corner_radius=0.15, width=8.4, height=1.4, stroke_color=C["model"], stroke_width=4).set_fill("#1c1c1f", 1),
                          Text("scores = people @ movies", font="Consolas", font_size=40, color=C["ink"])).move_to(UP * 2.0)
            self.show(code, t=0.8)
            self.until(1)
            w = VGroup(T("no error", 36, C["best"], **B), T("but wrong", 36, C["error"], **B)).arrange(RIGHT, buff=0.6).next_to(code, DOWN, buff=0.4)
            self.show(w[0], t=0.5)
            self.until(1, 2.6)
            self.show(w[1], t=0.5)
            self.until(2)
            t = T("two quick checks", 32, C["muted"]).move_to(DOWN * 0.45)
            self.show(t)
            self.until(3)
            c1 = box("1. the shape", "3 people × 4 movies = 3 by 4", C["best"], 5.6, 1.7, 34).move_to(LEFT * 3.1 + DOWN * 2.0)
            self.show(c1, t=0.7)
            self.until(4)
            c2 = box("2. one number by hand", "2 × 1 + 8 × 6 = 50", C["best"], 5.6, 1.7, 34).move_to(RIGHT * 3.1 + DOWN * 2.0)
            self.show(c2, t=0.7)
        self.clear_all()

    def recap(self):
        with self.segment("recap"):
            self.until(1)
            g = NumGrid([[2, 8], [9, 1], [5, 5]], size=54, dx=1.2, dy=1.0, bold=True)
            t = T("a grid of numbers", 40, **B).next_to(g, UP, buff=0.5)
            self.show(g, t, t=0.8)
            self.until(2)
            a = box("many dot products", "rows meet columns", C["best"], 4.0, 1.8, 30).move_to(LEFT * 4.6)
            self.show(a, t=0.7, shift=LEFT * 0.3)
            self.until(3)
            b = box("a machine", "that moves every point", C["model"], 4.0, 1.8, 30).move_to(RIGHT * 4.6)
            self.show(b, t=0.7, shift=RIGHT * 0.3)
            self.until(4)
            k = T("in AI, these numbers are the knobs", 40, C["param"], **B).to_edge(DOWN, buff=0.7)
            self.play(g.nums.animate.set_color(C["param"]), FadeIn(k), run_time=0.9)
        self.clear_all()
        with self.segment("outro"):
            yt = T("Your turn", 76, **B).move_to(UP * 0.4)
            self.show(yt, t=0.8, scale=0.9)
            self.until(1)
            self.show(T("scroll down and bend the picture  ↓", 34, C["model"]).next_to(yt, DOWN, buff=0.6), t=0.8)
        self.wait(1.0)
