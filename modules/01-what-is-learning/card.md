# Card 01 · What is learning?

## The recipe (true for every model in this course)

| Ingredient | Here | In general |
|---|---|---|
| **Model** | $\hat y = w x + b$ | $f_\theta(x)$ |
| **Loss** | $L(w,b) = \frac1n \sum_i (y_i - \hat y_i)^2$ (MSE) | $\frac1n \sum_i \ell(f_\theta(x_i), y_i)$ |
| **Search** | $\arg\min_{w,b} L$ | $\arg\min_\theta L$ |

## Picture to remember

Two views of the same thing:
- **Data space**: dots and a line; each miss is a square, loss = average square area.
- **Parameter space**: a map with axes $w, b$; **every line is one point**; colour = loss.
  Training = finding the lowest point on that map.

## Words

- **Feature** $x$: what you know. **Label/target** $y$: what you predict.
- **Parameters** $w, b$: the knobs. **Prediction** $\hat y$. **Residual** $r = y - \hat y$.
- **MSE**: mean squared error. **RMSE** $=\sqrt{\text{MSE}}$: typical miss, in the original units.

## Code

```python
def predict(x, w, b):
    return w * x + b

def mse(x, y, w, b):
    return np.mean((y - predict(x, w, b)) ** 2)

from sklearn.linear_model import LinearRegression
model = LinearRegression().fit(x.reshape(-1, 1), y)   # model.coef_, model.intercept_
```

## Gotchas

- Squaring punishes big misses hard: **one outlier can tilt the whole line**. Absolute error (MAE) is more robust.
- **Zero training loss ≠ good model.** With 2 points any line fits perfectly. (→ Module 08)
- **Grid search cost = values^knobs.** Fine for 2 knobs, impossible for millions. We need the slope of the landscape. (→ Modules 03, 05)
- The MSE valley for a line is a **tilted ellipse**: slope and intercept trade off. (→ Module 05)
