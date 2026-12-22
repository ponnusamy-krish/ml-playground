import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="02 · Build with AI: the lab")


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

    **You don't need to type any code here.** You'll read a finished movie recommender, check it, catch two broken versions,
    and then use exactly the same idea to recognise real handwriting.

    Move a slider and everything below it updates by itself.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · Read the recommender

    Two grids. Every row is one person or one movie. The two columns are always **action, romance**, in that order.
    """)
    return


@app.cell
def _(np):
    people_names = ["You", "Sam", "Ana"]
    people = np.array([[2, 8],
                       [9, 1],
                       [5, 5]])

    movie_names = ["Rocket Chase", "Paris in June", "Everything at Once", "Slow Tuesday"]
    movies = np.array([[9, 1],
                       [1, 6],
                       [10, 7],
                       [2, 1]])
    return movie_names, movies, people, people_names


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now the whole engine. Three signs to know:

    - `@` multiplies two grids: every row meets every column (dot products)
    - `*` multiplies number by number, with no adding
    - `.T` turns a grid on its side, so its rows become columns
    """)
    return


@app.cell
def _(movies, np, people):
    # Dot product: every person (row) with every movie (column)
    scores = people @ movies.T

    # Cosine: the same, but divided by the length of both arrows
    people_lengths = np.sqrt((people * people).sum(axis=1))     # one length per person
    movie_lengths = np.sqrt((movies * movies).sum(axis=1))      # one length per movie
    similarity = scores / (people_lengths[:, None] * movie_lengths)
    return scores, similarity


@app.cell(hide_code=True)
def _(mo, movie_names, movies, pd, people, people_names, scores, similarity):
    _t = lambda a, d: mo.ui.table(pd.DataFrame(a, index=people_names, columns=movie_names).round(d).reset_index(names=""), selection=None, show_download=False)
    mo.vstack([
        mo.md(f"Shapes: people **{people.shape[0]} by {people.shape[1]}**, movies on their side **{movies.T.shape[0]} by {movies.T.shape[1]}**, answer **{scores.shape[0]} by {scores.shape[1]}**."),
        mo.md("**Dot product:** how much of what they like is in there?"), _t(scores, 0),
        mo.md("**Cosine similarity:** is it their kind of movie?"), _t(similarity, 2),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Look at your row. The dot product puts *Everything at Once* first. Cosine puts *Paris in June* first.
    Both tables are correct. They answer different questions.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · Check it

    | Check | What must be true |
    |---|---|
    | **Shape** | 3 people and 4 movies must give a 3 by 4 answer |
    | **One number by hand** | You and Paris in June: 2 × 1 + 8 × 6 = 50 |
    | **A twin** | A movie that is exactly like you must get a cosine of 1 |
    """)
    return


@app.cell(hide_code=True)
def _(mo, np, people, scores):
    ok_shape = scores.shape == (3, 4)
    ok_hand = bool(scores[0, 1] == 50)
    _twin = people[0] * 3  # same direction as you, three times as long
    _c = float(people[0] @ _twin / np.sqrt((people[0] @ people[0]) * (_twin @ _twin)))
    ok_twin = abs(_c - 1) < 1e-9

    def _row(ok, text):
        return mo.callout(mo.md(f"{'✅' if ok else '❌'} {text}"), kind="success" if ok else "danger")

    mo.vstack([
        _row(ok_shape, f"**Shape.** The answer is {scores.shape[0]} by {scores.shape[1]}."),
        _row(ok_hand, f"**One number by hand.** The program says {scores[0, 1]}."),
        _row(ok_twin, f"**A twin.** Cosine is {_c:.2f}."),
    ])
    return ok_hand, ok_shape, ok_twin


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Catch the bad version

    Three versions of the scoring. None of them shows an error. Which ones would you send back?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    version = mo.ui.radio(options={"Version A": "swap", "Version B": "good", "Version C": "names"}, value="Version A", label="Which version?", inline=True)
    version
    return (version,)


@app.cell(hide_code=True)
def _(mo, movie_names, movies, pd, people, people_names, version):
    _code, _s, _names = {
        "swap": ("people @ movies[:, ::-1].T", people @ movies[:, ::-1].T, movie_names),
        "good": ("people @ movies.T", people @ movies.T, movie_names),
        "names": ("people @ movies.T   # with sorted(movie_names) as the column titles", people @ movies.T, sorted(movie_names)),
    }[version.value]
    mo.vstack([mo.md(f"`scores = {_code}`"),
               mo.ui.table(pd.DataFrame(_s, index=people_names, columns=_names).reset_index(names=""), selection=None, show_download=False)])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({
        "Decide first, then open this": mo.md(r"""
    - **Version A is broken.** `[:, ::-1]` flips the two columns, so romance is read as action. The shape is still 3 by 4.
      You catch it with your one number: you and Paris in June should be 50, and it says 20.
    - **Version B is right.**
    - **Version C is the sneakiest.** Every number is correct, but the *titles* were sorted by alphabet and the numbers weren't.
      Now the 50 sits under the wrong movie. Only comparing a number *with its name* catches this one.
    """)
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Real data: handwriting is a vector too

    1,797 real handwritten digits (they come with scikit-learn, nothing to download). Each picture is 8 by 8 squares,
    so it is a list of **64 numbers**. Pick one, and the computer looks for the pictures that point most in the same direction,
    with the cosine from above.
    """)
    return


@app.cell
def _(np):
    from sklearn.datasets import load_digits

    digits = load_digits()
    pictures = digits.data                                       # 1797 rows, 64 numbers each
    directions = pictures / np.sqrt((pictures**2).sum(axis=1))[:, None]   # every arrow gets length 1

    def look_alikes(i, how_many=6):
        match = directions @ directions[i]                       # one dot product with every picture
        order = np.argsort(-match)                               # best match first
        order = order[order != i][:how_many]                     # leave out the picture itself
        return order, match[order]
    return digits, directions, look_alikes, pictures


@app.cell(hide_code=True)
def _(mo):
    pick = mo.ui.slider(0, 1796, value=25, label="picture number", show_value=True, full_width=True)
    pick
    return (pick,)


@app.cell(hide_code=True)
def _(COLORS, digits, look_alikes, mo, pick, pictures, plt):
    _order, _match = look_alikes(pick.value)
    _fig, _axes = plt.subplots(1, 7, figsize=(8.4, 1.7))
    for _k, (_ax, _i) in enumerate(zip(_axes, [pick.value, *_order])):
        _ax.imshow(digits.images[_i], cmap="gray_r")
        _ax.set_xticks([]); _ax.set_yticks([])
        for _s in _ax.spines.values():
            _s.set_visible(True); _s.set_color(COLORS["model"] if _k == 0 else "#cccccc"); _s.set_linewidth(2.5 if _k == 0 else 1)
        _ax.set_title("your pick" if _k == 0 else f"{_match[_k - 1]:.2f}", fontsize=9)
    _fig.tight_layout()
    _same = int((digits.target[_order] == digits.target[pick.value]).sum())
    mo.vstack([_fig, mo.md(f"Your picture is a **{digits.target[pick.value]}**. Of its 6 closest look-alikes, **{_same}** are the same digit."),
               mo.accordion({"Show the 64 numbers": mo.md("`" + " ".join(str(int(x)) for x in pictures[pick.value]) + "`")})])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · One matrix that reads

    Now the big step. Take the average of all the 0s, the average of all the 1s, and so on. That gives 10 typical pictures.
    Stack them into a matrix with **10 rows and 64 columns**. Multiply it with a new picture, and you get **10 scores, one for each digit**.

    To keep it fair, the averages are made from the first 1,000 pictures only, and the test uses the other 797.
    """)
    return


@app.cell
def _(digits, directions, np):
    typical = np.array([directions[:1000][digits.target[:1000] == d].mean(axis=0) for d in range(10)])
    typical = typical / np.sqrt((typical**2).sum(axis=1))[:, None]

    test_pictures, test_answers = directions[1000:], digits.target[1000:]
    all_scores = test_pictures @ typical.T                       # (797, 64) times (64, 10) gives (797, 10)
    guesses = all_scores.argmax(axis=1)                          # the digit with the highest score
    correct = (guesses == test_answers).mean()
    return all_scores, correct, guesses, test_answers, test_pictures, typical


@app.cell(hide_code=True)
def _(all_scores, correct, digits, guesses, mo, np, plt, test_answers, typical):
    _fig, _axes = plt.subplots(2, 10, figsize=(8.6, 2.5))
    for _d in range(10):
        _axes[0, _d].imshow(typical[_d].reshape(8, 8), cmap="gray_r")
        _axes[0, _d].set_title(str(_d), fontsize=9)
    _wrong = np.flatnonzero(guesses != test_answers)[:10]
    for _k, _i in enumerate(_wrong):
        _axes[1, _k].imshow(digits.images[1000 + _i], cmap="gray_r")
        _axes[1, _k].set_title(f"said {guesses[_i]}, is {test_answers[_i]}", fontsize=6.5, color="#e5580c")
    for _ax in _axes.ravel():
        _ax.set_xticks([]); _ax.set_yticks([])
    _fig.tight_layout()
    mo.vstack([
        mo.md(f"""**{correct:.0%} of the {len(guesses)} new pictures are read correctly**, with one matrix multiplication
        ({all_scores.shape[0]} by {all_scores.shape[1]} scores). Guessing at random would give 10%.

        Top row: the 10 typical pictures, which are the 10 rows of the matrix. Bottom row: 10 pictures it got wrong."""),
        _fig,
        mo.md("""Here the matrix was made by averaging. In the coming modules you'll see how a computer *learns* a better one, by turning
        those 640 numbers like knobs until the loss is small. That's the bridge from Module 01 to neural networks."""),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Change it by asking

    Paste one of these into your chat with Claude and watch this page update:

    - *"In the Module 02 lab, add a third feature, comedy, to every person and movie. Show me the new shapes and what I should check."*
    - *"In the Module 02 lab, let me set my own taste with two sliders and show my top movie with both methods."*
    - *"In the Module 02 lab, show me which digits get mixed up most often, and explain why in plain English."*

    Then decide: **which shape do I expect, and which one number will I check by hand?**

    When you're done, go back to the hub page for step 6, **Break**.
    """)
    return


if __name__ == "__main__":
    app.run()
