# 02 · Part 2: Matrices

> For complete beginners. Continues the movie story from part 1. Same numbers: You (2, 8), Sam (9, 1), Ana (5, 5).
> One sentence per line: each is an animation cue (self.until(k), counted from 0 in each block).

## hook: Not one person, but millions
In part 1, we matched one person with one movie.
But a streaming app has millions of people, and thousands of movies.
Doing that one pair at a time would be painfully slow to write down.
We need a way to do all of it in one go.
That is what a matrix is for.
And later in this video, the same thing will turn into a machine that bends space.

## grid: A grid of numbers
Here are three people, you, Sam and Ana.
Each of them is a list of 2 numbers, one for action and one for romance.
Now we simply stack the three lists on top of each other.
A grid of numbers like this is called a matrix.
Every row is a person, and every column is one question about them.
We say its shape is 3 by 2, because it has 3 rows and 2 columns.
Rows always come first.

## times: A matrix times a vector
Now we take one movie, Paris in June, with 1 for action and 6 for romance.
We want to know how well it suits each person.
Take the first row, that's you, and match it with the movie.
2 times 1, plus 8 times 6, gives 50.
The second row is Sam, and 9 times 1, plus 1 times 6, gives 15.
The third row is Ana, and 5 times 1, plus 5 times 6, gives 35.
So one movie went in, and three answers came out.
A matrix times a vector is nothing more than several dot products in one go.

## all: Everyone and every movie
And why stop at one movie?
Let's put a second movie next to it, and a third, and a fourth.
Now every row meets every column, and each meeting gives one number.
3 people and 4 movies give 12 answers.
This is called matrix multiplication.
It looks frightening in books, but it is only a table full of dot products.
Graphics chips can do trillions of these small sums every second, and that's why AI runs on them.

## shapes: The shapes have to fit
Can we multiply any two grids?
No, because every number in the row needs a partner in the column.
A person has 2 numbers, so a movie must have 2 numbers as well.
So 3 by 2, times 2 by 4, works, because the two numbers in the middle are the same.
The two numbers on the outside tell you the shape of the answer, 3 by 4.
But 3 by 2, times 3 by 4, can't work, because the middle doesn't match.
When code written by AI crashes, this is a very common reason, and now you can spot it.

## layer: The link to learning
What does this have to do with learning?
Remember the exam scores from Module 1, where each hour of study added some points.
Now suppose we also know how long each student slept, and how many practice tests they did.
Each clue gets its own knob, and we multiply and add.
That is a dot product again, so one row of a matrix is one set of knobs.
A matrix with 100 rows is like 100 small models, all looking at the same clues.
That is almost exactly what one layer of a neural network is.
So when an AI learns, it is changing the numbers inside its matrices.

## machine: A machine that moves things
Now let's look at the same thing in a completely different way.
A list of 2 numbers goes in, and a new list of 2 numbers comes out.
And a list of 2 numbers is a point on a map.
So the matrix takes a point, and moves it somewhere else.
If we do that to every point, the whole map moves.

## read: How to read a matrix
How can you tell what a matrix does, just by looking at it?
You only need to follow two arrows.
The first goes 1 step to the right, and the second goes 1 step up.
The first column of the matrix tells you where the right step lands.
The second column tells you where the up step lands.
Everything else follows, because every point is just some steps right, and some steps up.
Take the point that is 1 right, and 2 up.
It becomes 1 of the first arrow, plus 2 of the second arrow, so it lands on 4 and 2.

## kinds: What matrices can do
With only 4 numbers, you can do a surprising amount.
This one makes everything twice as wide.
This one turns everything to the left.
This one makes everything lean over.
Your phone uses exactly this kind of sum when you rotate a photo.

## guess: Read this one
Now try to read one yourself.
The first column says that the right step lands 1 step to the left.
The second column says that the up step stays where it is.
What will happen to the picture?
[pause 4]
It flips over, like in a mirror.

## order: Why the order matters
What if we want to do two things, one after the other?
First we turn the picture, and then we make it wider.
Now the other way round, first wider, and then turn.
The two results are not the same.
It's like putting on your socks and your shoes, the order matters.
With normal numbers, 2 times 3 is the same as 3 times 2, but with matrices you can't swap them.
And here's something useful, multiplying two matrices gives a single matrix that does both jobs at once.

## flat: When information gets lost
Some matrices do something more drastic.
This one squashes the whole map flat, onto a single line.
Points that were far apart can now land on the same spot.
So if you only see the result, you can't tell where they came from.
The information is gone, and no matrix can bring it back.
There is a number that warns you about this, called the determinant.
It says how much areas grow, and when it is 0, everything has been squashed flat.

## inside: Inside a chatbot
So where does all of this happen in real AI?
In a chatbot, every word starts out as a vector.
Then matrices move those vectors around, layer after layer.
They slowly move them to places where the next word is easier to guess.
Between the layers there is one more small step, which you'll meet in Module 12.
But most of the work is what you have just seen, rows meeting columns.

## role: Your job
AI can write all of these sums for you in one short line.
But it can also mix up the rows and the columns, and still give you an answer with no error.
So always do two quick checks.
Check that the shapes are what you expect.
And work out one single number by hand, to see if it matches.

## recap: The whole idea
Let's put it all together.
A matrix is a grid of numbers.
You can see it as many dot products done at once.
You can also see it as a machine that moves every point.
And in AI, the numbers in the grid are the knobs that get learned.

## outro: Your turn
Now it's your turn to run the machine.
Scroll down, grab the two arrows, and bend the picture yourself.
