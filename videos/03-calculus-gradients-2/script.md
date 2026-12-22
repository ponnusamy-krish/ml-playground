# 03 · Part 2: Gradients and the chain rule

> For complete beginners. Continues the cookie story from part 1.
> One sentence per line: each is an animation cue (self.until(k), counted from 0 in each block).
> Two knobs: badness = (minutes - 12) squared + 2 times (sugar - 5) squared. Slopes: 2 x (minutes - 12), 4 x (sugar - 5).

## hook: More than one knob
In part 1, we had a single knob, the baking time.
But a real recipe has more than one.
There's sugar, butter, the heat of the oven, and all of them matter.
A modern AI even has billions of knobs.
So which one should you turn, in which direction, and how far?
That's the question we'll answer now, and the answer is surprisingly simple.

## two: Two knobs, one badness
Let's take two knobs, the baking time and the spoons of sugar.
The best cookie needs 12 minutes and 5 spoons.
Our first try is 8 minutes and 8 spoons, so it's too raw and too sweet.
Its badness is 34.
Now we want to know what each knob is doing to that number.

## one: One knob at a time
Here's the trick, change only one knob, and keep the other one still.
First we nudge the time, and leave the sugar alone.
The slope is minus 8, so a longer time makes it better.
Then we put the time back, and nudge only the sugar.
Now the slope is plus 12, so more sugar makes it worse.
Why not nudge both together?
Because then you couldn't tell which one made the difference.
A slope for one knob, while the others stay still, is called a partial derivative.

## gradient: The gradient
So now we have two slopes, minus 8 for the time, and plus 12 for the sugar.
Let's write them down as a list.
A list of numbers in a fixed order, you know this one, it's a vector.
This vector of slopes has a name, it's called the gradient.
And that is all a gradient is, one slope for every knob.

## map: The view from above
Because it's a vector, we can draw it as an arrow.
Let's look at the valley from above, like on a hiking map.
Every ring connects places with the same badness, and the lowest point is in the middle.
This is where we are, 8 minutes and 8 spoons.
And this arrow is the gradient.
It points in the direction where the badness grows fastest, straight up the hill.
So if you want to go down, you walk in the opposite direction.

## guess: Which knob?
Let's see if you can read one.
At a different spot, the gradient is 8 for the time, and 0 for the sugar.
What should you do with the two knobs?
[pause 4]
Bake a bit shorter, because the slope for the time is plus.
And leave the sugar alone, because a small change there makes no difference.

## walk: All knobs at once
Now we turn both knobs in one go.
Each knob moves by a tenth of its own slope, in the opposite direction.
So the time goes from 8 to 8.8, and the sugar goes from 8 to 6.8.
The badness drops from 34 to about 17.
Then we measure the gradient again, and take the next step.
Each knob gets its own correction, a big one if it matters a lot, and a small one if it doesn't.
After a handful of steps, we are very close to the perfect cookie.

## billion: A billion nudges?
With two knobs, nudging is easy.
But what about a billion knobs?
You would have to run the whole model a billion times, just to take one single step.
That would take years for one step, and training needs thousands of them.
So there must be a better way, and there is.

## chain: The chain rule
Let's go back to the kitchen for a moment.
You turn the dial on the oven, that changes the temperature, and the temperature changes how brown the cookies get.
One click on the dial makes the oven 20 degrees hotter.
And each degree makes the cookies half a shade browner.
So how much does one click change the colour?
20 times one half, that's 10 shades.
You simply multiply the slopes along the way, and that's called the chain rule.
Why do we multiply?
Because each step passes its change on to the next one, and makes it bigger or smaller, like gears in a clock.

## student: A real chain
Now let's use this on the exam scores from Module 1.
One student learned for 8 hours, and scored 76, but our line guessed 35.
So the miss is 41, and we want to know how the steepness knob affects the squared miss.
If the steepness goes up by 1, the guess goes up by 8, because the student learned for 8 hours.
If the guess goes up by 1, the miss goes down by 1.
And the square changes by 2 times the miss, that's 82, as we saw in part 1.
Now multiply the three slopes along the chain, 8 times minus 1 times 82.
That gives minus 656.
It's a big minus number, so the steepness should clearly go up.

## backward: Working backwards
In a big network, the chain has many steps, and millions of knobs hang on it.
But all of them share the last part of the chain.
So the computer starts at the loss, and walks backwards.
At every step it keeps what it has already worked out, and uses it again.
In one single walk back, it gets the slope for every knob.
This is called backpropagation, and without it, modern AI would not exist.
You'll build it piece by piece in Module 13.

## check: How you check it
You'll never have to work out these slopes yourself, the software does it for you.
But how do you know that it's right?
With the simplest tool you have, the nudge.
Turn one knob by a tiny amount, and see how much the loss really changes.
If the nudge and the calculated slope agree, you can trust it.
Professionals do exactly the same, and they call it a gradient check.

## recap: The whole idea
So here is the whole idea.
A gradient is a list with one slope for every knob.
It points uphill, so we step the other way, with all knobs at once.
And the chain rule finds all of those slopes quickly, by multiplying along the way.
That's how a machine learns, from this cookie to the biggest chatbot.

## outro: Your turn
Now try it yourself.
Scroll down, pick a spot on the map, and walk it down to the perfect cookie.
