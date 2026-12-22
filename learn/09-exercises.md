# Lesson 9: Exercises

1. **Follow a number.** In the dataflow picture of lesson 4, trace the 5 from A. Which PEs does it visit, and when?
2. **Break the skew.** In `src/systolic_core.v`, make every row start at once. Which test fails first, and why?
3. **Change the shift.** For a total of 1000, what shift gives the largest result that is not saturated in signed 8-bit?
4. **Bigger array.** Run `make N=3` in `test/scaling`. Predict the number of clock ticks for K = 8 before looking.
5. **Larger inputs.** The chip computes with K up to 8. How would you use it for K = 16? *Hint: totals add up. Read raw values and let the host add them.*
6. **New activation.** Add a "leaky ReLU", in which negative values are divided by 8 instead of becoming 0. Update the model first, then the hardware.
7. **Weight stationary.** Redesign the PE so that B stays put and totals move. What changes in the number of ticks when the same B is used many times?
