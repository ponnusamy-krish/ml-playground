# 01 · What is learning?

> About 10 minutes, for someone who has never seen any of this. Rules: docs/how-we-teach.md.
> Every new idea starts with WHY we need it. No word is used before it is explained.
> One sentence per line: each one is an animation cue (self.until(k), counted from 0 in each block).

## hook: You already do this
You look outside, and you see dark clouds.
So you take an umbrella.
Nobody ever gave you a formula for that.
You have seen dark clouds before, and you remember that rain often followed.
You learned a pattern from examples.
Machine learning is a computer doing the same thing.
In the next ten minutes, we'll build the whole idea from nothing.
You don't need any maths beyond adding and multiplying.

## whyml: Why machine learning exists
First, why do we need this at all?
Normally, a person writes the rules, and the computer follows them.
That works well when we know the rules.
But try writing the rules for recognising a cat in a photo.
Pointy ears, you might say, but foxes have those too.
Some rules are simply too hard to write down.
So we turn it around.
We give the computer many examples, and let it find the rule for itself.

## data: The examples
Let's use an example small enough to see all at once.
Here is one student, who studied for 2 hours and scored 41.
We can draw that student as a dot.
Further right means more hours of study.
Higher up means a better score.
Now let's add the other 11 students.
These examples are called the data.

## guess: Your first prediction
Now it's your turn to guess.
A new student studied for 6 hours, but we don't know the score.
Look at the dots, and pick a number.
[pause 4]
You probably said something between 60 and 75.
Notice what you just did.
You looked at past examples, found a pattern, and used it on someone new.
That is the whole goal of machine learning.

## line: A rule for guessing
Now, how could a computer make that guess?
It needs the pattern written as a rule it can calculate.
The simplest pattern we can draw is a straight line.
To make a guess, start at 6 hours, go up to the line, and read across.
The line says about 69.
A rule for guessing like this is called a model.
Why a straight line, and not a fancy curve?
Because we always start with the simplest thing that might work.

## knobs: Two knobs
So how do we describe a line to a computer?
We only need two numbers, and you can think of them as knobs.
The first knob is the starting point, the score with no study at all.
Turning it slides the whole line up or down.
The second knob is the steepness, the extra points for each hour of study.
Turning it tilts the line.
Let's try it with a starting point of 30, and 6 and a half points per hour.
For 6 hours, that's 30 plus 39, which gives us 69.
These knobs have a proper name, they are called parameters.
When you hear that an AI has billions of parameters, it means billions of knobs.

## whynumber: Why we need a score
Here are two different lines.
You can see that the blue one is better.
But a computer has no eyes, so it can't just look.
It needs a number that says how wrong a line is.
If we have that number, then better simply means smaller.
So let's build that number together.

## miss: One miss
We'll start with just one student.
This student studied for 8 hours, and really scored 76.
But this line guessed only 35.
So the guess missed by 41 points.
That gap is how wrong the line is, for one student.

## cancel: Why not just add them up?
There are 12 students, so there are 12 misses.
Why not simply add them all up?
Here's the problem.
Say one guess is 10 points too low, and another is 10 points too high.
Add plus 10 and minus 10, and you get zero.
Zero sounds perfect, but both guesses were wrong.
The misses cancelled each other out, and hid the problem.

## square: Why we square
We need to get rid of the minus signs.
One way is to multiply each miss by itself, which is called squaring.
Minus 10 times minus 10 is plus 100, so nothing can cancel any more.
And you can really see it as a square, with the miss as its side.
There's a second reason to like squares.
A miss of 1 gives an area of 1.
A miss of 2 gives an area of 4.
And a miss of 3 gives an area of 9.
So one big mistake costs much more than a few small ones.
That is often what we want, because big mistakes hurt the most.

## loss: One number for wrong
Now we draw a square for every student.
Then we take the average size of all the squares.
Why the average, and not the total?
Because a bigger class would have a bigger total, even with equally good guesses.
The average keeps the comparison fair.
This number is called the loss.
Its full name is mean squared error, and now you know what each word means.
The error is the miss, squared makes it a square, and mean is another word for average.

## checkpoint: Quick recap
Let's stop for a moment and collect what we have.
The data is our examples.
The model is our rule for guessing, with knobs we can turn.
And the loss is one number that says how wrong the model is.

## predict: Will it go up or down?
Now let's use them together.
Right now the line is too flat, and the loss is 1250.
What happens to the loss if we make the line steeper?
Take a moment and decide, up or down.
[pause 4]
Let's turn the knob and find out.

## tune: This is learning
The squares shrink, and the loss drops.
So the line is getting better.
But if we keep turning, the squares grow again, because now the line is too steep.
Somewhere in between is a sweet spot.
Now we adjust both knobs, and the loss falls to about 24.
We can't get it to zero, because real students never sit on a perfect line.
And that's it, this is what learning means for a machine.
It turns the knobs until the loss is as small as possible.
There's no magic in it, and no understanding, only smaller and smaller mistakes.

## map: A map of every line
But how does the computer know which way to turn the knobs?
To see that, we need one more picture.
We'll put one knob along the bottom, and the other knob up the side.
Now every point on this map is one setting of the knobs, so every point is one line.
Move the point, and the line changes with it.
Next, let's colour each point by its loss.
Bright means very wrong, and dark means nearly right.
It looks like a valley, and the best line is at the very bottom.

## search: Why not try everything?
So how do we find the bottom of the valley?
The obvious way is to try every point, and keep the best one.
With 25 settings for each knob, that's 625 lines, which is easy for a computer.
So why don't we always do that?
Because every extra knob multiplies the work by 25.
With 10 knobs, it already takes a fast computer a whole day.
With 20 knobs, it would take longer than the age of the universe.
And modern AI has billions of knobs.

## downhill: Walking downhill
So we need a smarter way.
Imagine you're standing on a hill in thick fog, and you want to reach the bottom.
You can't see the valley, but you can feel which way the ground slopes.
So you take a small step downhill.
Then you feel the ground again, and take another step.
Step by step, you reach the bottom, without ever seeing the whole map.
This is called gradient descent, and it's how almost all modern AI is trained.
We'll take it apart properly in a later module.

## careful: Why you still have to think
One warning before we finish.
Suppose somebody studies for 20 hours.
Our line predicts a score of 160, on an exam that stops at 100.
The computer doesn't notice that this is silly.
It only knows the 12 examples we gave it.
So a low loss does not mean the model is right about everything.

## role: Your job when AI writes the code
And that brings us to your part in this.
Today, an AI can write all of this code for you in seconds.
But it can't decide what's worth predicting, or whether the examples are fair.
And somebody has to notice when the answer is 160 out of 100.
That's why you're learning how it works, and not how to type it.

## recap: The whole idea
So here is the whole idea in one picture.
We start with examples.
We choose a model, which is a rule with knobs.
We measure the loss, which says how wrong it is.
And we turn the knobs to make the loss smaller, again and again.
This straight line has 2 knobs, and a chatbot has billions, but the recipe is the same.

## outro: Your turn
Now it's your turn to be the computer.
Scroll down, grab the line, and make those squares as small as you can.
