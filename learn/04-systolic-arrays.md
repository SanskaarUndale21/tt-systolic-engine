# Lesson 4: Systolic arrays

The name comes from the heart (systole is its contraction). Data is pumped through a grid in a steady rhythm.

## The idea

Arrange the MACs in a grid. Each is called a **processing element**, or PE.

- Rows of A enter from the left and move one PE to the right per clock tick.
- Columns of B enter from the top and move one PE down per clock tick.
- Each PE multiplies whatever two numbers are passing through and adds the product to its own total.

Each PE talks only to its neighbours, so wires stay short. That is why the arrangement suits silicon.

![dataflow](../docs/images/systolic_dataflow.png)

## The trick: skewing

For the right numbers to meet, row 1 must start one tick later than row 0, and column 1 one tick later than column 0. Follow the picture: at t = 1, PE01 receives 1 from the left and 8 from above, which are the first pair for output C[0][1].

## Watching it happen

![waveform](../docs/images/waveform_compute.png)

This is a recording of the simulated chip. `A -> row 1` begins one clock after `A -> row 0`. The total `acc C[0][0]` grows 7, 25, 58.

## How long does it take?

For N x N PEs and inputs of length K, the last pair meets after K + 2(N - 1) ticks. For this 2 x 2 chip with K = 8 that is 10 ticks. A single multiplier would need 32.

This arrangement, where totals stay put, is called **output stationary**. Google's first TPU used a 256 x 256 grid in which the weights stayed put instead.

Next: [INT8](05-int8.md)
