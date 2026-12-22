# Card 02 · Vectors & matrices

**In one sentence:** describe things as lists of numbers, and a computer can compare them, move them and learn from them.

## The ideas

| Idea | In plain words | Example |
|---|---|---|
| **Vector** | A list of numbers in a fixed order. Also an arrow. | You: (2, 8) = action 2, romance 8 |
| **Dot product** | Multiply the partners, then add up. Big = good match. | (2, 8) · (1, 6) = 2 + 48 = **50** |
| **Length** | √(each number × itself, added up) | (3, 4) → √25 = **5** |
| **Cosine similarity** | Dot product ÷ both lengths. Only direction counts. | 50 ÷ (8.25 × 6.08) ≈ **1.00** |
| **Matrix** | A grid of numbers: rows first, then columns. | 3 people × 2 features = "3 by 2" |
| **Matrix × vector** | One dot product per row | 3 rows → 3 answers |
| **Matrix × matrix** | Every row meets every column | (3 by 2) × (2 by 4) = 3 by 4 |

## Pictures to remember

- **Two arrows:** same way = big, square corner = 0, opposite = below 0.
- **The matrix machine:** the first column is where "1 step right" lands, the second is where "1 step up" lands. Everything else follows.

## Why is it done this way?

| Question | Answer |
|---|---|
| Why numbers? | A computer can only do arithmetic. |
| Why multiply the partners? | It works like "and": you like romance **and** the movie has romance. |
| Why divide by the length? | Long arrows win almost everywhere, even when they point somewhere else. |
| Why grids? | Thousands of dot products in one go. Graphics chips are built for exactly that. |
| What does it have to do with learning? | The numbers in the grids are the knobs. Training changes them. |

## A request you can reuse

> Here are my things, each described by these features **in this order: [ ... ]**.
> Score every **[person]** with every **[item]** in one matrix multiplication, using **[dot product / cosine similarity]**.
> Print the shape of every grid. Then ask me to check one number by hand.

## Reading the code

`A @ B` rows meet columns · `A * B` number by number, no adding · `A.T` turned on its side · `A.shape` rows, columns

## Before you trust the answer

- **Shape:** is it what I expect? "Shape mismatch" means the two middle numbers differ.
- **One number by hand:** the shape can be right while the features are in the wrong order.
- **Names:** do the titles still belong to the right rows and columns?
- **Scale:** minutes (90 to 150) drown out ratings (0 to 10). Put features on a similar scale.
- **Order:** turn-then-stretch is not stretch-then-turn. You can't swap matrices.
- **Zero:** an arrow of length 0 has no direction, so cosine would divide by 0.
