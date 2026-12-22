# Lesson 2: Describing hardware with Verilog

Verilog describes circuits. It resembles a programming language, but everything in it exists at once.

```verilog
module mac (
    input  wire        clk, clear,
    input  wire [7:0]  a, b,
    output reg  [20:0] acc
);
    always @(posedge clk)
        if (clear) acc <= 0;
        else       acc <= acc + a * b;
endmodule
```

- `[7:0]` is a bundle of 8 wires.
- `always @(posedge clk)` means "at each clock tick". What it assigns becomes flip-flops.
- `<=` updates everything together at the tick.
- `a * b` becomes a multiplier circuit that is always there, always multiplying.

This little module multiplies two numbers and adds the result to a running total. It is called a **multiply-accumulate**, or MAC, and it is the heart of this chip.

## Copying hardware

```verilog
for (gi = 0; gi < N; gi = gi + 1) ...
```

inside a `generate` block does not repeat over time. It makes N copies of the circuit. Changing N from 2 to 4 turns 4 MACs into 16.

**See it in the code:** `src/pe.v` is the real MAC, about 20 lines. `src/systolic_core.v` arranges them in a grid.

Next: [Matrix multiplication](03-matrix-multiplication.md)
