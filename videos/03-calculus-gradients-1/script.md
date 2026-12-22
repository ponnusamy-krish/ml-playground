# 03 · Part 1: Slopes

> For complete beginners. One story: baking the perfect cookie. Why first, then picture, numbers, name.
> One sentence per line: each is an animation cue (self.until(k), counted from 0 in each block).
> Numbers used everywhere in Module 03: badness = (minutes - 12) times itself. Slope = 2 times (minutes - 12).

## hook: The perfect cookie
You bake a batch of cookies for 8 minutes, and they come out pale and raw.
So next time, you leave them in a little longer.
If they come out burnt, you take them out a little earlier.
You didn't need a formula for that.
You tasted, you noticed which way was better, and you moved a bit in that direction.
A machine learns in exactly the same way.
In this video, you'll see how it finds the right direction, using nothing but simple sums.

## why: Why we need this
Remember the foggy hill from Module 1.
The computer wants to reach the lowest point, but it can't see the whole valley.
It can only feel which way the ground slopes, right where it stands.
We never said how it does that.
The answer comes from a part of maths called calculus.
The name sounds frightening, but the whole idea fits in one question.
If I change this a tiny bit, what happens to that?

## badness: A number for bad cookies
First, we need a number that says how bad a batch is.
Let's say the perfect time is 12 minutes.
We take the distance from 12, and multiply it by itself, just like the squares in Module 1.
At 8 minutes we are 4 away, so the badness is 16.
At 10 minutes we are 2 away, so the badness is 4.
At 12 minutes it is zero, and after that it goes up again.
If we draw all of this, we get a valley.
In Module 1 we called this number the loss.

## nudge: Give it a nudge
Now pretend that you don't know the perfect time.
You're standing at 8 minutes, and you see only one number, 16.
Should you bake longer, or shorter?
There's a simple way to find out, just try a little more.
At 9 minutes, the badness is 9.
So one extra minute made it 7 points better.
Now you know the direction, longer is better.
A small change like this, just to see what happens, is called a nudge.

## slope: What a slope is
We can turn that into one useful number.
Take how much the badness changed, and divide it by how much the time changed.
It went down by 7, for 1 extra minute, so that's minus 7 per minute.
This number is called the slope.
You already know numbers like this, a speed of 50 kilometres per hour works the same way.
It says how fast one thing changes, when you change another.
On a hill, it tells you how steep the path is.

## guess: Up or down?
Here's a question for you.
This time you are at 14 minutes, where the cookies are slightly burnt.
If you bake them a little longer, does the badness go up or down?
[pause 4]
It goes up, so here the slope is a plus number.

## sign: Reading the sign
So the sign of the slope tells you the direction.
Minus means that turning the knob up makes things better.
Plus means that turning the knob up makes things worse, so you should turn it down.
And zero means the ground is flat, so a tiny change makes no difference.
At the very bottom of the valley, the slope is exactly zero.

## tiny: Why the nudge must be tiny
But there's a problem with our nudge.
From 8 to 9 minutes the slope was minus 7, but from 9 to 10 it is only minus 5.
The ground gets flatter as we walk, so a big nudge mixes different slopes together.
What we want is the slope at exactly 8 minutes.
So we make the nudge smaller.
With a nudge of a tenth of a minute, we get minus 7.9.
With a nudge of a hundredth, we get minus 7.99.
You can see where this is going, it settles at minus 8.

## zoom: Looking through a magnifying glass
You can also see why this works.
Take the curve, and zoom in on one point.
Zoom in more, and more again.
The closer you look, the straighter the curve becomes.
Up close, every smooth curve looks like a straight line, and a straight line has just one slope.
That slope, at one single point, is called the derivative.
So a derivative is nothing more than the result of a very tiny nudge.

## pattern: The shortcut
Nudging works, but doing it at every point is slow.
So let's look for a pattern.
At 8 minutes the slope is minus 8.
At 10 minutes it is minus 4, and at 12 minutes it is zero.
At 14 minutes it is plus 4.
Do you see it?
The slope is always 2 times the distance from 12.
So for anything that is squared, the slope is 2 times that thing.
Calculus is mostly a collection of shortcuts like this one, so that nobody has to nudge by hand.
And today, software knows all of these shortcuts and applies them for you.

## walk: Walking downhill
Now we can finally walk down the hill.
We stand at 8 minutes, and the slope is minus 8.
We want to go the opposite way of the slope, because the slope points uphill.
How far should we go?
We take a small part of the slope, let's say one tenth, so that's 0.8.
So we move from 8 minutes to 8.8.
There the slope is only minus 6.4, so the next step is a bit shorter.
Step by step we get closer to 12, and the steps shrink all by themselves.
That's gradient descent, and you have just done it by hand.

## step: How big a step?
That one tenth is a number you have to choose, and it's called the learning rate.
If it's too small, you'll get there, but it takes forever.
If it's too big, you jump right over the valley, and land on the other side.
With a learning rate of 1, you jump back and forth between 8 and 16, and never arrive.
And a little more than 1 makes every jump bigger than the last, until everything explodes.
When someone says that training blew up, this is often what happened.

## flat: When flat is not the bottom
One last warning.
A slope of zero only tells you that the ground is flat.
On a bumpy path, you could be in a small dip, while a much deeper valley is hiding behind the next hill.
You could even be standing on top of a hill.
The computer can't see the difference, it only feels the ground under its feet.

## recap: The whole idea
Let's put it together.
A slope tells you how much one thing changes, when you nudge another.
Its sign gives you the direction, and its size tells you how steep it is.
And to get better, you take a small step against the slope, again and again.

## outro: Your turn
Now it's your turn to nudge.
Scroll down, move the point along the curve, and watch the slope change.
