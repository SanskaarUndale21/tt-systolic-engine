# Lesson 3: Why AI needs matrix multiplication

## One artificial neuron

A neuron takes some numbers, multiplies each by a **weight**, and adds them up:

```
output = x1*w1 + x2*w2 + x3*w3 + ...
```

Training a network means finding good weights. Using it means doing this sum, over and over.

## Many neurons at once

Put the inputs in the rows of a table A and the weights in the columns of a table B. Every combination of a row and a column gives one output. That is exactly **matrix multiplication**:

```
[1 2 3]   [ 7  8]   [1*7+2*9+3*11  1*8+2*10+3*12]   [ 58  64]
[4 5 6] x [ 9 10] = [4*7+5*9+6*11  4*8+5*10+6*12] = [139 154]
          [11 12]
```

Large language models spend most of their time doing this with enormous matrices.

## Why special hardware?

A normal processor fetches an instruction, fetches two numbers, multiplies, and stores the result. The multiplication is a tiny part of the effort. Most of the energy goes into moving data around.

A matrix engine loads each number once and uses it several times. That idea leads to the next lesson.

Next: [Systolic arrays](04-systolic-arrays.md)
