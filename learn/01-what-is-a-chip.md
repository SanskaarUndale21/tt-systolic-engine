# Lesson 1: What a chip is made of

## Transistors

A chip is a slice of silicon carrying a huge number of **transistors**. Each is a switch: a voltage on one terminal decides whether current can pass between the other two.

Two kinds are used together, a style called **CMOS**. One turns on when its input is high, the other when it is low. Joined in pairs, they make circuits that use almost no power while nothing changes.

## Gates and flip-flops

Two transistors make an inverter, which outputs the opposite of its input. Four make a NAND gate, which outputs 0 only when both inputs are 1. Any calculation can be built from NAND gates.

A **flip-flop** remembers one bit. It takes in a new value only at the tick of the **clock**.

## Standard cells

Nobody draws each transistor of a large digital chip. The factory supplies a library of ready-drawn gates called **standard cells**, all the same height so they fit together in rows, like bricks. This design uses the open library for the SkyWater 130 nm process.

"130 nm" names a generation of technology. It dates from around 2001 and is still made today. It is also **open**: anyone may see its rules and design for it. Most processes are secret.

## Tiny Tapeout

Having a chip made normally costs a great deal. [Tiny Tapeout](https://tinytapeout.com) puts hundreds of small designs on one chip and shares the cost. Each gets one or more **tiles** of about 160 x 110 micrometres. This design uses 2 x 2 tiles.

Next: [Verilog](02-verilog.md)
