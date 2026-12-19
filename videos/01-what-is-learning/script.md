# 01 · What is learning?

> Rules: docs/how-we-teach.md. One idea per segment. Short sentences: each one is an animation cue.
> Numbers as digits. Sentence numbers below (0-based) are what scene.py waits on with self.until(k).

## hook: The question
What does it actually mean for a machine to learn?
It sounds mysterious.
By the end of this video, you'll see it comes down to three simple ingredients.
And you'll be able to draw every one of them.

## data: The data
Let's start with something concrete.
Here are 12 students.
Each dot is one student.
How far across tells you how many hours they studied.
How high up tells you their exam score.
More study means a higher score, roughly, but not exactly.

## model: A model
Now a new student tells you they studied 6 hours.
What score would you guess?
A natural idea is to draw a straight line through the dots, and read the answer off the line.
That line is our model.
It's a guess, in a shape we chose.

## knobs: Knobs (parameters)
A straight line has exactly two knobs.
The first is the slope, called w.
It says how many extra points each hour of study is worth.
The second is the intercept, called b.
It's where the line starts, at zero hours.
Turn the knobs, and you get a different line.
These knobs are the model's parameters.

## residual: How wrong?
So which line is the best one?
We need a way to measure how wrong a line is.
Take one student.
The line predicts a score for them, which we call y hat.
Their real score is y.
The gap between the two is called the residual.
It's simply how far the guess missed.

## square: Why square it
Now we square each miss.
Literally: we turn the gap into a square.
This does two things.
First, a square is never negative, so misses above and below the line can't cancel out.
Second, it punishes big misses hard.
A miss twice as large makes a square with four times the area.

## loss: The loss
Now do that for every student.
Then take the average of all the areas.
That one number is the loss, called the mean squared error.
A small loss means the line fits well.
A big loss means it doesn't.

## predict: Your guess
Here's a quick test for you.
If I make this line steeper, will the loss go up, or down?
Pause the video if you need, and decide.
[pause 3]
Let's see.

## tune: Turning the knobs
As the line gets steeper, most of the squares shrink, and the loss falls.
So steeper was better.
But keep going, and the squares start growing again.
There's a sweet spot in between.
Learning means turning the knobs until the loss is as small as it can be.

## landscape: The loss landscape
Here's a powerful way to picture this.
Every line is set by just two numbers, w and b.
So every line is a single point on a map, with w going across and b going up.
Colour each point by its loss, and you get a landscape.
Dark means low loss.
As the point moves on the map, the line moves with it.

## minimum: The lowest point
The best line sits at the very bottom of the valley.
Finding that lowest point is what training a model means.
In symbols, we choose w and b to make the loss as small as possible.

## search: Why search is hard
So how do we find the bottom?
The simplest way is to try everything.
Lay a grid over the map, test every point, and keep the best one.
With 2 knobs, that's 625 lines, which is easy.
But real models have millions of knobs.
Trying every combination would take longer than the age of the universe.
So instead, we'll feel the slope of the landscape, and walk downhill.
That idea gets its own module later.

## recap: Recap
So here's the whole recipe.
A model: a guess with knobs.
A loss: one number for how wrong it is.
And a search: turn the knobs to make the loss small.
The same recipe runs everything, from this straight line to the largest language models.
Only the model gets bigger.

## outro: Your turn
Now it's your turn.
Open the playground, and fit the line with your own hands.
