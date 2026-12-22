# Card 03 · Calculus & gradients

**In one sentence:** nudge a knob, see what the loss does, and then turn it the way that helps.

## The ideas

| Idea | In plain words | Example (badness = (minutes − 12)²) |
|---|---|---|
| **Slope** | Change in the output ÷ change in the input | From 8 to 9 minutes: −7 ÷ 1 = −7 |
| **Derivative** | The slope at one exact spot, from a tiny nudge | At 8 minutes: **−8** |
| **Sign** | Minus: turning up helps. Plus: turn it down. Zero: flat. | At 14 minutes: +4, so bake shorter |
| **Rule for squares** | The slope of something² is 2 × that something | 2 × (8 − 12) = −8 |
| **Partial derivative** | The slope of one knob while the others stay still | Sugar: +12 |
| **Gradient** | All the slopes in one list. As an arrow, it points uphill. | (−8, 12) |
| **Chain rule** | Multiply the slopes along the way | 20 degrees per click × 0.5 shades per degree = 10 |

## The step that trains most modern AI

> **new knob = old knob − learning rate × slope**
>
> 8 − 0.1 × (−8) = 8.8

## Pictures to remember

- **The magnifying glass:** zoom in far enough and every smooth curve is a straight line. Its slope is the derivative.
- **The map with rings:** the gradient crosses the rings straight, pointing uphill. Walk the other way.

## Why is it done this way?

| Question | Answer |
|---|---|
| Why divide? | So that big and small nudges can be compared: "points **per** minute". |
| Why a tiny nudge? | A big one mixes steep and flat parts together. |
| Why the minus? | The slope points uphill, and you want to go down. |
| Why not nudge every knob? | With a billion knobs, one step would need a billion runs. The chain rule, worked backwards, finds them all in one go. |

## A request you can reuse

> Train **[this model]** on **[this data]** with gradient descent. Loss: **[...]**. Learning rate **[...]**, **[...]** steps.
> **Before training, compare the calculated slopes with a tiny nudge (0.0001) and show me both.**
> Then draw the loss after every step, and explain each line in plain English.

## Before you trust training code

- **Gradient check:** does the calculated slope match a nudge? "The loss goes down" is not enough: a wrong slope can still go down.
- **Exactly half or double?** A factor of 2 went missing.
- **Loss goes up straight away:** probably a plus where a minus should be.
- **Loss jumps, explodes or says "nan":** the learning rate is too big.
- **Loss hardly moves:** the learning rate is too small, or you're on flat ground.
- **A slope of 0 is not proof of the best answer.** Try other starting points.
- **Don't make the nudge too tiny:** at 0.0000000000000001 the computer doesn't notice it at all. 0.0001 is a good choice.
