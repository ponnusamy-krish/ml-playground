import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="03 · Build with AI: the lab")


@app.cell(hide_code=True)
def _():
    import sys

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd

    # make the playground's shared helpers importable (lib/)
    _root = mo.notebook_dir().parents[1]
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))
    from lib import COLORS

    plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
    return COLORS, mo, np, pd, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Build with AI: the lab

    **You don't need to type any code here.** In Module 01 the computer found the best line by trying 25,921 lines.
    Now it will *walk* there instead, using slopes. Your job is to make sure that the slopes are right and that it really goes downhill.

    Move a slider and everything below it updates by itself.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · Read the program

    The same 12 students as in Module 01, and the same loss: the average of the squared misses.
    """)
    return


@app.cell
def _(np):
    hours = np.array([1, 1.5, 2, 3, 3.5, 4, 5, 5.5, 6, 7, 8, 9])
    scores = np.array([32.5, 45.8, 41.0, 54.5, 45.8, 59.0, 59.5, 73.8, 64.0, 77.5, 76.0, 92.5])

    def loss(start, steepness):
        miss = scores - (start + steepness * hours)
        return np.mean(miss**2)                      # ** 2 means "times itself"
    return hours, loss, scores


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Two knobs, so two slopes. This is the chain rule from the page: **2 × miss**, times **−1**, and for the steepness also times **the hours**.
    """)
    return


@app.cell
def _(hours, np, scores):
    def slopes(start, steepness):
        miss = scores - (start + steepness * hours)
        slope_start = np.mean(-2 * miss)              # what the starting-point knob does to the loss
        slope_steepness = np.mean(-2 * miss * hours)  # what the steepness knob does to the loss
        return slope_start, slope_steepness
    return (slopes,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    And the training loop: measure the slopes, take a small step against them, repeat.
    """)
    return


@app.cell
def _(loss, np, slopes):
    def train(learning_rate, steps, start=15.0, steepness=2.5):
        history = [(start, steepness, loss(start, steepness))]
        for step in range(steps):
            slope_start, slope_steepness = slopes(start, steepness)
            start = start - learning_rate * slope_start              # against the slope
            steepness = steepness - learning_rate * slope_steepness  # both knobs at once
            history.append((start, steepness, loss(start, steepness)))
            if history[-1][2] > 1e12:                                # it exploded, so stop
                break
        return np.array(history)
    return (train,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · Check the slopes, in three ways

    Three methods that work completely differently. If they agree, you can trust the number.

    1. **The nudge:** turn a knob by 0.0001 and see how much the loss really changes
    2. **The chain rule:** the code you just read
    3. **PyTorch:** the tool most AI is built with. It works out slopes by itself, by walking backwards through the sums (`backward`)
    """)
    return


@app.cell
def _(hours, loss, scores, slopes):
    import torch

    def by_nudge(start, steepness, h=0.0001):
        here = loss(start, steepness)
        return (loss(start + h, steepness) - here) / h, (loss(start, steepness + h) - here) / h

    def by_pytorch(start, steepness):
        s = torch.tensor(float(start), dtype=torch.float64, requires_grad=True)      # "keep track of this knob"
        k = torch.tensor(float(steepness), dtype=torch.float64, requires_grad=True)
        miss = torch.tensor(scores) - (s + k * torch.tensor(hours))
        (miss**2).mean().backward()                                                  # walk backwards, find every slope
        return s.grad.item(), k.grad.item()

    three_ways = {"The nudge": by_nudge(15, 2.5), "The chain rule": slopes(15, 2.5), "PyTorch": by_pytorch(15, 2.5)}
    return (three_ways,)


@app.cell(hide_code=True)
def _(mo, np, pd, three_ways):
    _v = np.array(list(three_ways.values()), dtype=float)
    ok_slopes = bool(np.abs(_v - _v[1]).max() < 0.01)
    mo.vstack([
        mo.ui.table(pd.DataFrame([{"method": k, "slope for the starting point": round(float(a), 3), "slope for the steepness": round(float(b), 3)} for k, (a, b) in three_ways.items()]),
                    selection=None, show_download=False),
        mo.callout(mo.md("✅ **All three agree.** Both slopes are minus, so both knobs should go up." if ok_slopes else "❌ **They don't agree.** Something is wrong with one of them."),
                   kind="success" if ok_slopes else "danger"),
    ])
    return (ok_slopes,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Train it

    Choose how many steps to take, and how big they are. **Can you make it explode?**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    rate = mo.ui.slider(steps=[0.0001, 0.001, 0.005, 0.01, 0.02, 0.03, 0.035, 0.036, 0.037, 0.04], value=0.01, label="learning rate", show_value=True)
    steps = mo.ui.slider(steps=[1, 2, 5, 10, 30, 100, 300, 1000, 3000], value=30, label="steps", show_value=True)
    mo.hstack([rate, steps], justify="start", gap=2)
    return rate, steps


@app.cell(hide_code=True)
def _(COLORS, hours, mo, np, plt, rate, scores, steps, train):
    _h = train(rate.value, steps.value)
    _s, _k, _l = _h[-1]
    _boom = _l > _h[0, 2]
    _fig, (_a, _b) = plt.subplots(1, 2, figsize=(8.6, 3.6))
    _show = np.unique(np.geomspace(1, len(_h), 14).astype(int)) - 1
    for _i in _show[:-1]:
        _a.plot([0, 10], [_h[_i, 0], _h[_i, 0] + 10 * _h[_i, 1]], color=COLORS["model"], alpha=0.18, lw=1.5)
    _a.plot([0, 10], [_s, _s + 10 * _k], color=COLORS["error"] if _boom else COLORS["best"], lw=2.8)
    _a.scatter(hours, scores, color=COLORS["data"], zorder=3, s=22)
    _a.set(xlim=(0, 10), ylim=(0, 100), xlabel="hours studied", ylabel="exam score", title="The line, from first to last step")
    _b.plot(np.arange(len(_h)), _h[:, 2], color=COLORS["error"], lw=2)
    _b.set(xlabel="step", ylabel="loss", title="The loss after every step", yscale="log")
    _b.axhline(24.47, color=COLORS["best"], ls="--", lw=1.2)
    _fig.tight_layout()
    if _boom:
        _msg = mo.callout(mo.md(f"**It exploded.** After {len(_h) - 1} steps the loss is {_l:,.0f}, and it started at 1,250. The steps are too big."), kind="danger")
    elif _l < 24.6:
        _msg = mo.callout(mo.md(f"**It arrived.** Start {_s:.1f}, {_k:.2f} points per hour, loss {_l:.2f}. That's the same line that Module 01 found by trying 25,921 of them."), kind="success")
    else:
        _msg = mo.callout(mo.md(f"**On its way.** Start {_s:.1f}, {_k:.2f} points per hour, loss {_l:.1f}. The green dashed line (24.5) is the best possible."), kind="info")
    mo.vstack([_fig, _msg])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "Why does the loss fall fast at first, and then so slowly?": mo.md(r"""
    Look at the picture on the left: after a few steps the line is already close to the dots. What's left is a long, almost flat part of the valley.
    The slopes there are tiny, so the steps are tiny too.

    The steepness knob has a much bigger slope than the starting-point knob, because it gets multiplied by the hours. So one learning rate has to
    serve two very different knobs. If it's big enough for one, it's too big for the other. **Fixing exactly this is what Module 05 is about.**
    """)
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Catch the bad version

    Three versions of the slopes. None of them shows an error. Train with each one, and look at **both** checks before you decide.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    version = mo.ui.radio(options={"Version A": "no_hours", "Version B": "plus", "Version C": "good"}, value="Version A", label="Which version?", inline=True)
    version
    return (version,)


@app.cell(hide_code=True)
def _(hours, loss, mo, np, pd, scores, three_ways, version):
    _code = {"no_hours": "slope_steepness = np.mean(-2 * miss)", "plus": "slope_steepness = np.mean(2 * miss * hours)", "good": "slope_steepness = np.mean(-2 * miss * hours)"}[version.value]

    def _slopes(s, k):
        m = scores - (s + k * hours)
        return np.mean(-2 * m), {"no_hours": np.mean(-2 * m), "plus": np.mean(2 * m * hours), "good": np.mean(-2 * m * hours)}[version.value]

    _s, _k, _first = 15.0, 2.5, None
    for _i in range(1000):
        _a, _b = _slopes(_s, _k)
        _s, _k = _s - 0.01 * _a, _k - 0.01 * _b
        if _i == 9:
            _first = loss(_s, _k)
        if loss(_s, _k) > 1e9:
            break
    _end = loss(_s, _k)
    mo.vstack([
        mo.md(f"`{_code}`"),
        mo.ui.table(pd.DataFrame([
            {"check": "Slope for the steepness, by this code", "result": f"{_slopes(15.0, 2.5)[1]:.1f}"},
            {"check": "The same slope, by a nudge", "result": f"{three_ways['The nudge'][1]:.1f}"},
            {"check": "Loss at the start", "result": "1250.4"},
            {"check": "Loss after 10 steps", "result": f"{_first:,.1f}" if _first and _first < 1e9 else "exploded"},
            {"check": "Loss at the end", "result": f"{_end:,.2f}" if _end < 1e9 else "exploded"},
        ]), selection=None, show_download=False),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "Decide first, then open this": mo.md(r"""
    - **Version A is the dangerous one.** It forgot to multiply by the hours. The loss still goes down a lot, so it *looks* like it works. But it
      stops at a worse line and never gets to 24.47. The nudge check catches it immediately: the two slopes don't match.
    - **Version B is easy to spot.** The minus is missing, so the steepness walks uphill and the loss explodes.
    - **Version C is right.** The slopes match, and the loss arrives at 24.47.

    Remember Version A: **"the loss went down" is not proof that the code is right.**
    """)
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · Change it by asking

    Paste one of these into your chat with Claude and watch this page update:

    - *"In the Module 03 lab, draw the path that training takes on the loss map from Module 01."*
    - *"In the Module 03 lab, let me choose the starting line with two sliders. Does it always end up at the same place?"*
    - *"In the Module 03 lab, add one student who was ill, and show me how the slopes change."*

    Then decide: **what do I expect to see, and how will I check it?**

    When you're done, go back to the hub page for step 6, **Break**.
    """)
    return


if __name__ == "__main__":
    app.run()
