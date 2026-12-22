# 02 · Part 1: Vectors

> For complete beginners. One story: finding a movie for someone. Why first, then picture, numbers, name.
> One sentence per line: each is an animation cue (self.until(k), counted from 0 in each block).
> Data used everywhere in Module 02, as (action, romance): You (2, 8). Rocket Chase (9, 1). Paris in June (1, 6).
> Everything at Once (10, 7). Slow Tuesday (2, 1).

## hook: A movie for tonight
A friend asks you to suggest a movie.
You know they love romance, and they don't care much for action.
So you have an answer in about a second.
A streaming app does the same for millions of people, and it has never met any of them.
How can it possibly know what they like?
The answer is one simple idea, and almost all of modern AI is built on it.

## why: Why we need numbers
In the last module, a machine learned by turning knobs.
But everything there was already a number, like hours and scores.
A movie is not a number, and neither is a person.
And the only thing a computer can really do is arithmetic.
So before it can learn anything, we have to describe the world in numbers.
That is what this module is about.

## describe: Describing a movie
Let's describe a movie using just 2 numbers.
The first number says how much action it has, from 0 to 10.
The second number says how much romance it has.
Rocket Chase gets 9 for action, and 1 for romance.
Paris in June gets 1 for action, and 6 for romance.
The order matters, because the first number always means action.
A list of numbers in a fixed order is called a vector.
It sounds technical, but that is all the word means.

## map: Lists you can see
Why is a list of numbers so useful?
Because we can draw it.
Go right for action, and go up for romance.
Now every movie has its own place on the map.
Movies that are alike end up close together.
Nobody told the computer that they are alike, the numbers show it.

## arrow: Why we draw arrows
You will often see a vector drawn as an arrow, starting from zero.
Why an arrow, when a dot would do?
Because an arrow shows two things at once.
Its direction tells you what kind of movie it is.
Its length tells you how strong it is.
These two point the same way, but the longer one has much more of everything.

## you: You are an arrow too
Now here's the clever part.
We can describe a person with the same 2 numbers.
Let's say you score 2 for action, and 8 for romance.
Now you and the movies live on the same map.
So finding a movie for you means finding an arrow that points your way.

## add: Stretching and adding
There are two simple things we can do with arrows.
We can stretch one, by multiplying every number by the same amount.
Two times the list 2 and 3 gives 4 and 6.
The direction stays the same, and the length doubles.
We can also add two arrows, by adding the numbers that belong together.
The list 4 and 1, plus the list 1 and 3, gives 5 and 4.
In the picture, you walk along the first arrow, and then along the second.
Why would we want that?
Because adding mixes things together, like the tastes of two friends who share one screen.

## guess: Which one fits you?
Time for a guess.
You are 2 for action, and 8 for romance.
Which movie fits you better, Rocket Chase or Paris in June?
[pause 4]
It's Paris in June, and you probably saw that straight away.
But a computer can't see it, so it needs a calculation.

## dot: One number for a match
We want one number that is big when two arrows agree.
Here is the recipe.
Multiply the numbers that belong together, then add up the results.
For Rocket Chase, 2 times 9 is 18, and 8 times 1 is 8.
Together that makes 26.
For Paris in June, 2 times 1 is 2, and 8 times 6 is 48.
Together that makes 50.
50 is more than 26, so the computer picks Paris in June.
This recipe is called the dot product.

## whydot: Why multiplying works
But why do we multiply, and not just add everything?
Because multiplying works like the word and.
The romance part is only big if you like romance, and the movie has romance.
If either one is zero, that part gives nothing at all.
Then adding collects all the agreement into one number.
And if you really dislike something, we use a minus number, and it pulls the match down.

## angle: What it looks like
You can also see the dot product in the picture.
When two arrows point the same way, it is large.
When they make a square corner, it is exactly zero, so they have nothing in common.
And when they point in opposite directions, it drops below zero.

## trap: The long arrow trap
Now let's add a new movie, called Everything at Once.
It has 10 for action, and 7 for romance, so there is a lot of everything.
Its match with you is 20 plus 56, which makes 76.
That beats Paris in June, although it points in quite a different direction.
Why did that happen?
Because a long arrow gets a big number almost no matter where it points.

## length: How long is an arrow?
To fix this, we first need to measure length.
Imagine an arrow that goes 3 to the right, and 4 up.
Multiply each number by itself, and add them, which gives 9 plus 16, so 25.
Then ask which number times itself makes 25.
The answer is 5, so the arrow is 5 long.
This is an old rule about triangles, and it works for every arrow.

## cosine: Comparing direction only
Now we take the dot product, and divide it by both lengths.
That removes the length, and only the direction is left.
The result is 1 when two arrows point exactly the same way.
It is 0 when they have nothing in common.
Paris in June gets almost exactly 1.
Everything at Once gets only about 0.76.
So now Paris in June wins, just as you would expect.
This is called cosine similarity, and search engines and chatbots use it all the time.

## choose: Which one is right?
So which of the two should we use?
That depends on what you want.
Use the dot product when the amount matters, and cosine when only the kind matters.
The computer can't make that choice for you.

## bigger: More than two numbers
Of course, 2 numbers can't say much about a movie.
So nothing stops us from using more.
With 3 numbers, the arrows live in a room instead of on a page.
With 300 numbers, nobody can picture it, but the recipe stays exactly the same.
A small black and white photo is a list of 784 numbers, one for the brightness of each tiny square.
In a chatbot, every word is a list of hundreds or thousands of numbers.
And words with a similar meaning point in similar directions.

## recap: The whole idea
Let's collect what you have learned.
A vector is a list of numbers in a fixed order, and you can draw it as an arrow.
The dot product gives one number for how well two arrows match.
And cosine similarity compares only their direction.

## outro: Your turn
Now go and try it yourself.
Scroll down, drag your own arrow, and watch the recommendations change.
