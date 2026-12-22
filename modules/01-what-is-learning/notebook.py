import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="01 · Build with AI: the lab")


@app.cell(hide_code=True)
def _():
    import sys

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np

    # make the playground's shared helpers importable (lib/)
    _root = mo.notebook_dir().parents[1]
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))
    from lib import COLORS

    plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
    return COLORS, mo, np, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Build with AI: the lab

    **You don't need to type any code here.** The program is already written. Your job is the part AI can't do for you:

    1. **Read** it, and follow what it does
    2. **Check** it, using cases where you already know the answer
    3. **Catch** a version that is quietly wrong
    4. **Judge** if the result can be trusted

    Move any slider and everything below it updates by itself.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · Read the program

    First, the examples: 12 students. The first list is hours studied, the second is their exam scores, in the same order.
    """)
    return


@app.cell
def _(np):
    hours = np.array([1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9])
    scores = np.array([32.5, 45.8, 41.0, 54.5, 45.8, 59.0, 59.5, 73.8, 64.0, 77.5, 76.0, 92.5])
    return hours, scores


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Next, two small tools. The lines starting with `#` are notes for people; the computer ignores them.
    """)
    return


@app.cell
def _(np):
    # The model: a rule for guessing.
    def guess_score(hours, start, steepness):
        return start + steepness * hours

    # The loss: how wrong the rule is. Square each miss, then take the average ("mean").
    def how_wrong(hours, scores, start, steepness):
        miss = scores - guess_score(hours, start, steepness)
        return np.mean(miss * miss)
    return guess_score, how_wrong


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    And the search. It tries many lines and remembers the best one so far.
    """)
    return


@app.cell
def _(how_wrong, np):
    def find_best_line(hours, scores, starts, steepnesses):
        best_loss = float("inf")                         # begin with "infinitely wrong"
        for start in starts:                             # try every starting point...
            for steepness in steepnesses:                # ...with every steepness
                loss = how_wrong(hours, scores, start, steepness)
                if loss < best_loss:                     # less wrong than the best so far?
                    best_loss = loss                     # then remember this line
                    best_start, best_steepness = start, steepness
        return best_start, best_steepness, best_loss

    many_starts = np.linspace(-10, 70, 161)              # 161 values from -10 to 70
    many_steepnesses = np.linspace(-2, 14, 161)          # 161 values from -2 to 14
    return find_best_line, many_starts, many_steepnesses


@app.cell(hide_code=True)
def _(COLORS, find_best_line, guess_score, hours, many_starts, many_steepnesses, mo, plt, scores):
    best_start, best_steepness, best_loss = find_best_line(hours, scores, many_starts, many_steepnesses)
    _fig, _ax = plt.subplots(figsize=(6.2, 3.8))
    _ax.vlines(hours, scores, guess_score(hours, best_start, best_steepness), color=COLORS["error"], lw=2)
    _ax.plot([0, 10], [best_start, best_start + 10 * best_steepness], color=COLORS["best"], lw=2.5)
    _ax.scatter(hours, scores, color=COLORS["data"], zorder=3)
    _ax.set(xlim=(0, 10), ylim=(0, 100), xlabel="hours studied", ylabel="exam score")
    _ax.grid(alpha=0.25)
    mo.vstack([
        mo.md(f"""**Result after trying {len(many_starts) * len(many_steepnesses):,} lines:** start at **{best_start:.1f}** points,
        add **{best_steepness:.1f}** points per hour. Loss: **{best_loss:.1f}**."""),
        _fig,
    ])
    return best_loss, best_start, best_steepness


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · Check it

    It ran without an error. **That doesn't mean it's right.** So let's give it questions where we already know the answer.

    | Test | What we know must be true |
    |---|---|
    | **Perfect students** | We invent students who sit exactly on the line "start 20, plus 5 per hour". The program must find 20 and 5, with a loss of 0. |
    | **One too low, one too high** | Two guesses, each off by 10. The loss must be (100 + 100) ÷ 2 = 100. |
    """)
    return


@app.cell(hide_code=True)
def _(find_best_line, hours, how_wrong, many_starts, many_steepnesses, mo, np):
    _s, _k, _l = find_best_line(hours, 20 + 5 * hours, many_starts, many_steepnesses)
    _two = how_wrong(np.array([1.0, 1.0]), np.array([60.0, 40.0]), 50, 0)
    ok_perfect = bool(abs(_s - 20) < 0.01 and abs(_k - 5) < 0.01 and _l < 1e-6)
    ok_two = bool(abs(_two - 100) < 1e-6)

    def _row(name, ok, text):
        return mo.callout(mo.md(f"{'✅' if ok else '❌'} **{name}.** {text}"), kind="success" if ok else "danger")

    mo.vstack([
        _row("Perfect students", ok_perfect, f"It found start {_s:.1f} and {_k:.1f} per hour, with a loss of {_l:.1f}."),
        _row("One too low, one too high", ok_two, f"It said {_two:.0f}."),
    ])
    return ok_perfect, ok_two


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Catch the bad version

    Imagine an AI gave you three versions of the loss. All of them run with no error. Pick one and see which line it thinks is best.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    version = mo.ui.radio(
        options={"Version A": "average_miss", "Version B": "average_square", "Version C": "biggest_square"},
        value="Version A", label="Which version?", inline=True)
    version
    return (version,)


@app.cell(hide_code=True)
def _(COLORS, hours, many_starts, many_steepnesses, mo, np, plt, scores, version):
    _code = {"average_miss": "abs(np.mean(miss))", "average_square": "np.mean(miss * miss)", "biggest_square": "np.max(miss * miss)"}
    _S, _K = np.meshgrid(many_starts, many_steepnesses, indexing="ij")
    _miss = scores - (_S[..., None] + _K[..., None] * hours)
    _loss = {"average_miss": np.abs(_miss.mean(-1)), "average_square": (_miss**2).mean(-1), "biggest_square": (_miss**2).max(-1)}[version.value]
    _i, _j = np.unravel_index(np.argmin(np.round(_loss, 9)), _loss.shape)
    _s, _k = many_starts[_i], many_steepnesses[_j]
    _fig, _ax = plt.subplots(figsize=(6.2, 3.6))
    _ax.plot([0, 10], [_s, _s + 10 * _k], color=COLORS["model"], lw=2.5)
    _ax.scatter(hours, scores, color=COLORS["data"], zorder=3)
    _ax.set(xlim=(0, 10), ylim=(0, 100), xlabel="hours studied", ylabel="exam score")
    _ax.grid(alpha=0.25)
    mo.vstack([mo.md(f"`loss = {_code[version.value]}` &nbsp; picked: start **{_s:.1f}**, **{_k:.1f}** per hour. It reports a loss of **{_loss[_i, _j]:.1f}**."), _fig])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "Decide first, then open this": mo.md(r"""
    - **Version A is broken.** It forgot to square, so misses above and below cancel out. It proudly reports almost 0 for a line that is
      obviously wrong. Nothing crashed, and nothing warned you.
    - **Version B is the one we want.**
    - **Version C isn't a mistake, it's a different choice.** It only cares about the single worst miss. The line looks fine here, but one
      unusual student would control everything. Ask yourself: is that what I want? AI can't answer that for you.
    """)
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Can you trust it?

    We made up a "true" rule: start at 30, add 6.5 points per hour. Then we invented **30 different classes** that follow it, with some luck
    mixed in, and let each class learn its own line. If learning were perfect, all the blue lines would sit on the black one.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    n_slider = mo.ui.slider(2, 100, value=12, label="students in each class", show_value=True)
    luck_slider = mo.ui.slider(0, 30, value=6, label="how much luck matters", show_value=True)
    ill_box = mo.ui.checkbox(label="every class has one student who was ill (9 hours, score 10)")
    mo.vstack([mo.hstack([n_slider, luck_slider], justify="start", gap=2), ill_box])
    return ill_box, luck_slider, n_slider


@app.cell(hide_code=True)
def _(COLORS, ill_box, luck_slider, mo, n_slider, np, plt):
    _rng = np.random.default_rng(0)
    _fig, _ax = plt.subplots(figsize=(6.2, 3.8))
    for _ in range(30):
        _x = _rng.uniform(0.5, 9.5, n_slider.value)
        _y = 30 + 6.5 * _x + _rng.normal(0, luck_slider.value, n_slider.value)
        if ill_box.value:
            _x, _y = np.append(_x, 9), np.append(_y, 10)
        _k, _s = np.polyfit(_x, _y, 1)  # a ready-made way to find the same best line
        _ax.plot([0, 10], [_s, _s + 10 * _k], color=COLORS["model"], alpha=0.25, lw=1.5)
    _ax.plot([0, 10], [30, 95], color="black", lw=2.5, label="the true rule")
    _ax.set(xlim=(0, 10), ylim=(-20, 140), xlabel="hours studied", ylabel="exam score")
    _ax.legend(loc="upper left")
    _ax.grid(alpha=0.25)
    mo.vstack([_fig, mo.md("""
    **Try these three:**

    1. **2 students per class.** Every line is perfect for its own 2 students, yet they point everywhere. A loss of zero can mean nothing.
    2. **100 students per class.** The lines hug the true rule. More examples, more trust.
    3. **12 students, and tick the ill student.** Now all the lines lean the *same wrong way*. Bad examples teach bad lessons, every time.
    """)])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · Change it by asking

    Want something different? Don't edit the code. Paste one of these into your chat with Claude and watch this page update:

    - *"In the Module 01 lab, add a slider for hours studied that shows the predicted score, and warn me if it's above 100."*
    - *"In the Module 01 lab, let me type in my own list of hours and scores."*
    - *"Explain the `find_best_line` part again, as if I've never seen code."*

    Then do what you did above: **how will you check that Claude got it right?**

    When you're done, go back to the hub page for step 6, **Break**.
    """)
    return


if __name__ == "__main__":
    app.run()
