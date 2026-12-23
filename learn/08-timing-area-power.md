# Lesson 8: Timing, area and power

## Timing

After each clock tick, values leave the flip-flops, pass through gates, and must reach the next flip-flops before the next tick. The slowest route is the **critical path**. The time left over is called **slack**. Negative slack means the chip fails at that speed.

This chip runs at 40 MHz, or 25 nanoseconds per tick. Within one tick a number has to pass through an 8 x 8 multiplier and then a 21-bit adder.

Chips vary. Silicon may turn out slow or fast, hot or cold, and the voltage may sag. So timing is checked at several **corners**, and the worst one counts:

| Corner | Slack at 25 ns |
|---|---|
| Typical: 25 C, 1.8 V | 12.0 ns |
| Slowest: 100 C, 1.6 V | 0.8 ns |

The first attempt aimed at 50 MHz. It passed easily in the typical corner and failed by 2.1 ns in the slowest. A chip built that way would have worked on a cool desk and failed on a hot day. The choice was to redesign the slow route or to slow the clock, and here the clock was slowed.

There is also **hold** time. If a signal arrives too quickly, it can overwrite a value that is still being read. The tools add small delays to prevent this.

## Area

Synthesis produced about 3,300 cells. The finished chip has 5,598. The extra ones spread the clock, strengthen weak signals, add delays, and connect the silicon to the supply. They fill 69% of the area. The rest is filler.

![layout](../docs/images/layout_detail.png)

*A small part of the chip. Each row holds standard cells side by side.*

Flip-flops take a large share of the area. The two input buffers alone hold 32 bytes, or 256 of the 402 flip-flops. Real accelerators store data in dense memory blocks instead.

## Power

Most power is used when signals change. Halving the clock speed roughly halves it. Idle parts should be kept still, which is why the PEs hold their values when nothing is being computed.

Next: [Exercises](09-exercises.md)
