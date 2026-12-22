# Lesson 6: Proving it works: verification

You cannot fix a chip after it is made. On real projects, checking a design takes more effort than creating it.

## Two versions

`test/model.py` calculates the right answer in a few lines of Python. The test feeds the same numbers to the model and to the simulated chip and compares every bit. The two were written differently, so the same mistake is unlikely in both.

## What to try

- **Known examples** you can check by hand
- **Extremes**, such as -128 x -128 added eight times
- **Random inputs**, hundreds of them, to find what you did not think of
- **Timing**: does it take exactly the promised number of ticks?
- **Realistic use**: a small neural network layer

The tests use **cocotb**, which lets Python drive a Verilog simulation through the chip's real pins.

## Checking the finished gates

The tools turn Verilog into thousands of gates. The same tests can run on that list of gates. This is **gate-level simulation**, and it confirms that the translation kept the meaning.

## Looking inside

When a test fails, you record all signals and look at them over time. The timing pictures in this repository come from such recordings. GTKWave is a free program for browsing them.

Next: [From Verilog to a layout](07-rtl-to-gds.md)
