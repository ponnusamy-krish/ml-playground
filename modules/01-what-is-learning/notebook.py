import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="01 · What is learning? (Build)")


@app.cell
def _():
    import sys

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import Rectangle

    # make the playground's shared helpers importable (lib/)
    _root = mo.notebook_dir().parents[1]
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))
    from lib import COLORS

    plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
    return COLORS, Rectangle, mo, np, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 01 · What is learning? — **Build**

    In the hub you fitted a line by dragging it. Now you'll write the machinery yourself, in about 20 lines of NumPy.

    **How this notebook works:** it's *reactive*. Change a cell or move a slider and every cell that depends on it reruns.
    Cells marked ✏️ are yours to fill in. Until your version passes its check, the notebook quietly uses a reference
    solution so the rest still runs. Try first, then peek at the solution if you're stuck.

    1. ✏️ `predict` and `mse`
    2. Fit by hand with sliders
    3. ✏️ Grid search and the loss landscape
    4. The library way (scikit-learn)
    5. Real data: diabetes vs body-mass index
    6. **Break it**: noise, tiny datasets, outliers
    """)
    return


@app.cell
def _(np):
    # The same 12 students as in the hub: hours studied → exam score
    x = np.array([1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9])
    y = np.array([32.5, 45.8, 41.0, 54.5, 45.8, 59.0, 59.5, 73.8, 64.0, 77.5, 76.0, 92.5])
    return x, y


@app.cell(hide_code=True)
def _(COLORS, plt, x, y):
    _fig, _ax = plt.subplots(figsize=(6, 3.6))
    _ax.scatter(x, y, color=COLORS["data"], zorder=3)
    _ax.set(xlabel="hours studied", ylabel="exam score", xlim=(0, 10), ylim=(0, 100), title="The data")
    _ax.grid(alpha=0.25)
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · ✏️ Predict and measure

    The model: $\hat y = w\,x + b$. The loss: $L(w,b) = \frac{1}{n}\sum_i (y_i - \hat y_i)^2$.

    Write both below. NumPy works on whole arrays at once, so `w * x + b` computes all 12 predictions in one go:
    no loops needed.
    """)
    return


@app.cell
def _(np):
    # ✏️ YOUR TURN: replace the `return None` lines


    def predict(x, w, b):
        """Predicted scores for hours x, with slope w and intercept b."""
        return None


    def mse(x, y, w, b):
        """Mean squared error of the line (w, b) on data (x, y). Hint: np.mean."""
        return None
    return mse, predict


@app.cell(hide_code=True)
def _(mo, mse, np, predict, x, y):
    def ref_predict(x, w, b):
        return w * x + b


    def ref_mse(x, y, w, b):
        return float(np.mean((y - ref_predict(x, w, b)) ** 2))


    try:
        ok_predict = bool(np.allclose(predict(x, 2.0, 1.0), ref_predict(x, 2.0, 1.0)))
    except Exception:
        ok_predict = False
    try:
        ok_mse = bool(np.isclose(mse(x, y, 6.5, 30.0), ref_mse(x, y, 6.5, 30.0)))
    except Exception:
        ok_mse = False

    use_predict = predict if ok_predict else ref_predict
    use_mse = mse if ok_mse else ref_mse

    def _status(name, ok):
        return mo.callout(
            mo.md(f"`{name}` ✅ works. The notebook is now using **your** version." if ok
                  else f"`{name}` not done yet. Using the reference solution for now."),
            kind="success" if ok else "warn",
        )

    mo.hstack([_status("predict", ok_predict), _status("mse", ok_mse)], widths="equal")
    return ref_mse, ref_predict, use_mse, use_predict


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"💡 Solution (try first!)": mo.md("""
    ```python
    def predict(x, w, b):
        return w * x + b

    def mse(x, y, w, b):
        return np.mean((y - predict(x, w, b)) ** 2)
    ```
    """)})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · Fit by hand

    Same game as the hub, now running on *your* functions. Get the loss as low as you can.
    """)
    return


@app.cell
def _(mo):
    w_slider = mo.ui.slider(-2, 14, step=0.1, value=2.5, label="slope w", show_value=True)
    b_slider = mo.ui.slider(-10, 70, step=0.5, value=15, label="intercept b", show_value=True)
    mo.hstack([w_slider, b_slider], justify="start", gap=2)
    return b_slider, w_slider


@app.cell(hide_code=True)
def _(COLORS, Rectangle, b_slider, plt, use_mse, use_predict, w_slider, x, y):
    _w, _b = w_slider.value, b_slider.value
    _yhat = use_predict(x, _w, _b)
    _fig, _ax = plt.subplots(figsize=(6.4, 4))
    _ax.set(xlim=(0, 10), ylim=(0, 100), xlabel="hours studied", ylabel="exam score")
    # squares need equal *screen* sides: convert a y-length into x-units
    _pos = _ax.get_position()
    _xy = (10 / 100) * (_fig.get_figheight() * _pos.height) / (_fig.get_figwidth() * _pos.width)
    for _xi, _yi, _hi in zip(x, y, _yhat):
        _s = abs(_yi - _hi)
        _ax.add_patch(Rectangle((_xi, min(_yi, _hi)), _s * _xy, _s, color=COLORS["error"], alpha=0.15))
        _ax.plot([_xi, _xi], [_yi, _hi], color=COLORS["error"], lw=1.5)
    _xs = [0, 10]
    _ax.plot(_xs, [_w * 0 + _b, _w * 10 + _b], color=COLORS["model"], lw=2.5)
    _ax.scatter(x, y, color=COLORS["data"], zorder=3)
    _ax.set_title(f"MSE = {use_mse(x, y, _w, _b):.1f}", color=COLORS["error"], fontweight="bold")
    _ax.grid(alpha=0.25)
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · ✏️ Grid search: let the computer try everything

    Try every combination of a list of slopes `ws` and intercepts `bs`, record each loss in a 2D array,
    and return the best. `losses[i, j]` should hold the loss for `bs[i]` and `ws[j]`
    (rows = intercepts, columns = slopes, so it plots naturally as a picture).
    """)
    return


@app.cell
def _(np, use_mse):
    # ✏️ YOUR TURN


    def grid_search(x, y, ws, bs):
        """Return (best_w, best_b, best_loss, losses)."""
        losses = np.zeros((len(bs), len(ws)))
        # 1. two nested loops over bs (i) and ws (j), filling losses[i, j] with use_mse(...)
        # 2. find the position of the smallest loss:
        #    i, j = np.unravel_index(np.argmin(losses), losses.shape)
        # 3. return ws[j], bs[i], losses[i, j], losses
        return None
    return (grid_search,)


@app.cell(hide_code=True)
def _(grid_search, mo, np, ref_mse, x, y):
    import time


    def ref_grid_search(x, y, ws, bs):
        losses = np.array([[ref_mse(x, y, w, b) for w in ws] for b in bs])
        i, j = np.unravel_index(np.argmin(losses), losses.shape)
        return ws[j], bs[i], losses[i, j], losses


    ws = np.linspace(-2, 14, 161)
    bs = np.linspace(-10, 70, 161)
    try:
        _t = time.perf_counter()
        _mine = grid_search(x, y, ws, bs)
        _secs = time.perf_counter() - _t
        _ref = ref_grid_search(x, y, ws, bs)
        ok_grid = bool(np.allclose(_mine[3], _ref[3]) and np.isclose(_mine[2], _ref[2]))
    except Exception:
        ok_grid = False
    use_grid_search = grid_search if ok_grid else ref_grid_search
    gw, gb, gloss, glosses = use_grid_search(x, y, ws, bs)

    mo.vstack([
        mo.callout(
            mo.md(f"`grid_search` ✅ works: tested {len(ws) * len(bs):,} lines in {_secs:.2f} s." if ok_grid
                  else "`grid_search` not done yet. Using the reference solution for now."),
            kind="success" if ok_grid else "warn",
        ),
        mo.md(f"**Best line found:** w = {gw:.2f}, b = {gb:.2f}, loss = {gloss:.2f}"),
    ])
    return bs, gb, gloss, glosses, gw, use_grid_search, ws


@app.cell(hide_code=True)
def _(COLORS, b_slider, bs, gb, glosses, gw, np, plt, w_slider, ws):
    _fig, _ax = plt.subplots(figsize=(6, 4.4))
    _im = _ax.imshow(np.log(glosses), origin="lower", aspect="auto", cmap="viridis",
                     extent=[ws[0], ws[-1], bs[0], bs[-1]])
    _ax.contour(ws, bs, np.log(glosses), levels=14, colors="white", linewidths=0.5, alpha=0.4)
    _ax.scatter([gw], [gb], s=160, facecolors="none", edgecolors=COLORS["best"], linewidths=2.5, label="grid search best")
    _ax.scatter([w_slider.value], [b_slider.value], s=90, color=COLORS["param"], edgecolors="white", linewidths=2, label="your sliders")
    _ax.set(xlabel="w (slope)", ylabel="b (intercept)", title="The loss landscape: log(MSE), dark = low")
    _ax.legend(loc="upper right", fontsize=8)
    _fig.colorbar(_im, ax=_ax, label="log(MSE)")
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Move the sliders in section 2: the purple dot moves on this map. **Every line is a point here.**

    Notice the valley is a long, tilted ellipse, not a round bowl: making the slope bigger can be partly undone
    by making the intercept smaller. That shape will matter a lot when we slide downhill in Module 05.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"💡 Solution (try first!)": mo.md("""
    ```python
    def grid_search(x, y, ws, bs):
        losses = np.zeros((len(bs), len(ws)))
        for i, b in enumerate(bs):
            for j, w in enumerate(ws):
                losses[i, j] = use_mse(x, y, w, b)
        i, j = np.unravel_index(np.argmin(losses), losses.shape)
        return ws[j], bs[i], losses[i, j], losses
    ```
    """)})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · The library way

    Real projects use a library. scikit-learn's `LinearRegression` doesn't search at all: it solves for the best line
    *exactly* with a formula (you'll derive it in Module 06). Same answer, no grid.
    """)
    return


@app.cell
def _(b_slider, gb, gloss, gw, mo, use_mse, w_slider, x, y):
    from sklearn.linear_model import LinearRegression

    model = LinearRegression().fit(x.reshape(-1, 1), y)  # sklearn wants a 2D table of features
    sk_w, sk_b = model.coef_[0], model.intercept_

    mo.md(f"""
    | method | w | b | MSE |
    |---|---|---|---|
    | your sliders | {w_slider.value:.2f} | {b_slider.value:.2f} | {use_mse(x, y, w_slider.value, b_slider.value):.2f} |
    | your grid search | {gw:.2f} | {gb:.2f} | {gloss:.2f} |
    | scikit-learn (exact) | {sk_w:.3f} | {sk_b:.3f} | {use_mse(x, y, sk_w, sk_b):.3f} |
    """)
    return (LinearRegression,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · Real data: diabetes progression vs body-mass index

    442 real patients (bundled with scikit-learn, no download). Feature: body-mass index, already rescaled
    to small numbers centred on 0. Target: a measure of how much the disease progressed one year later.
    We fit it with **your** grid search.
    """)
    return


@app.cell
def _(COLORS, np, plt, use_grid_search):
    from sklearn.datasets import load_diabetes

    diabetes = load_diabetes()
    bmi = diabetes.data[:, 2]  # column 2 is BMI
    progression = diabetes.target

    dw, db, dloss, _ = use_grid_search(bmi, progression, np.linspace(0, 2000, 201), np.linspace(100, 200, 101))

    _fig, _ax = plt.subplots(figsize=(6.4, 4))
    _ax.scatter(bmi, progression, s=12, alpha=0.5, color=COLORS["data"])
    _xs = np.array([bmi.min(), bmi.max()])
    _ax.plot(_xs, dw * _xs + db, color=COLORS["model"], lw=2.5)
    _ax.set(xlabel="body-mass index (rescaled)", ylabel="disease progression",
            title=f"w = {dw:.0f}, b = {db:.0f}   MSE = {dloss:,.0f}   typical miss ≈ {np.sqrt(dloss):.0f}")
    _ax.grid(alpha=0.25)
    _fig
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Think about it** (you'll be asked in the teach-back):

    - The "typical miss" is the square root of the MSE (called **RMSE**): back in the original units. Is that good or bad, given progression ranges from about 25 to 346?
    - The line clearly captures *something*: higher BMI, more progression. What is it missing? The dataset has 9 other features (age, blood pressure, ...). Using many features at once is Module 06.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Break it

    Below, we invent the "true" rule (score = 30 + 6.5 × hours), generate **30 different classes** of students from it,
    add noise, and fit a line to each class. Each faint line is what one class would have learned.
    If learning were perfect, all 30 lines would sit on the black true line.
    """)
    return


@app.cell
def _(mo):
    n_slider = mo.ui.slider(2, 100, value=12, label="students per class", show_value=True)
    noise_slider = mo.ui.slider(0, 30, value=6, label="noise (how random scores are)", show_value=True)
    outlier_box = mo.ui.checkbox(label="every class has one ill student (9 h, score 10)")
    resample = mo.ui.button(label="🎲 new random classes", value=0, on_click=lambda v: v + 1)
    mo.vstack([mo.hstack([n_slider, noise_slider], justify="start", gap=2), mo.hstack([outlier_box, resample], justify="start", gap=2)])
    return n_slider, noise_slider, outlier_box, resample


@app.cell(hide_code=True)
def _(COLORS, mo, n_slider, noise_slider, np, outlier_box, plt, resample):
    _rng = np.random.default_rng(resample.value)
    _fig, _ax = plt.subplots(figsize=(6.4, 4))
    _slopes = []
    for _k in range(30):
        _x = _rng.uniform(0.5, 9.5, n_slider.value)
        _y = 30 + 6.5 * _x + _rng.normal(0, noise_slider.value, n_slider.value)
        if outlier_box.value:
            _x, _y = np.append(_x, 9), np.append(_y, 10)
        _w, _b = np.polyfit(_x, _y, 1)  # least-squares line, same as LinearRegression
        _slopes.append(_w)
        _ax.plot([0, 10], [_b, 10 * _w + _b], color=COLORS["model"], alpha=0.18, lw=1.5)
    _ax.plot([0, 10], [30, 95], color="black", lw=2.5, label="true rule")
    _ax.set(xlim=(0, 10), ylim=(-20, 140), xlabel="hours studied", ylabel="exam score",
            title=f"30 fitted lines · slope = {np.mean(_slopes):.2f} ± {np.std(_slopes):.2f}  (truth: 6.5)")
    _ax.legend(loc="upper left")
    _ax.grid(alpha=0.25)
    mo.vstack([_fig, mo.md("""
    **Experiments:**
    1. Set students to **2**. Every line fits its 2 points perfectly (loss 0), yet they point everywhere. *Zero loss ≠ good model.*
    2. Set students to **100**. The lines bundle tightly around the truth. More data → more trustworthy.
    3. Tick the **ill student** box with 12 students. The lines aren't just spread out: they're all tilted the *same wrong way*.
       That's **bias**, and no amount of resampling averages it away. (Bias vs variance is Module 08.)
    """)])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Done?

    Go back to the hub page, click **I finished the notebook**, then do the Check and the teach-back.
    """)
    return


if __name__ == "__main__":
    app.run()
