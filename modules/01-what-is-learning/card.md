# Card 01 · What is learning?

**In one sentence:** a machine learns by turning its knobs until its guesses are less wrong.

## The idea in four lines

1. Start with **examples** (the *data*).
2. Pick a rule for guessing, with knobs you can turn (the *model*; the knobs are its *parameters*).
3. Measure how wrong it is, as one number (the *loss*).
4. Turn the knobs to make that number smaller, again and again (*training*).

## The picture to remember

Dots and a line. Each miss is the side of a square. **Small squares = good line.**

## Why is it done this way?

| Question | Answer |
|---|---|
| Why do we need a number? | A computer can't see which line looks better. It can only compare numbers. |
| Why not add up the misses? | +10 and −10 cancel to 0 and hide two mistakes. |
| Why square them? | Nothing can cancel, and big mistakes count more. |
| Why the average? | So a big class and a small class can be compared fairly. |
| Why not try every setting? | Each extra knob multiplies the work. Modern AI has billions of knobs. |
| What do we do instead? | Feel which way is downhill and take small steps (*gradient descent*, Module 05). |

## In numbers, then in symbols

A student who studied 6 hours: 30 + 6.5 × 6 = **69**. In symbols: $\hat y = w \times x + b$.

$w$ is the steepness, $x$ the hours, $b$ the starting point, and $\hat y$ ("y hat") the guess.

## A request you can reuse

> Here is my data: **[what it is]**. Find a **[simple rule]** that predicts **[this]** from **[that]**.
> Measure how wrong it is with **[the average squared miss]**. Show me **[the picture and the number]**.
> Explain it in plain English, then test it on a case where we already know the answer.

## Before you trust the answer

- "It ran" is not "it's right". Test a case where you know the answer.
- A loss of 0 is a reason to look closer, not to celebrate.
- One strange example can pull the whole model off course.
- The model knows nothing outside its examples. It will happily predict 160 out of 100.
