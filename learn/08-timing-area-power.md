# Lesson 8: Timing, area and power

## Timing

After each clock tick, values leave the flip-flops, pass through gates, and must reach the next flip-flops before the next tick. The slowest route is the **critical path**. The time left over is called **slack**. Negative slack means the chip fails at that speed.

This chip aims at 50 MHz, or 20 nanoseconds per tick. In the slowest routes a number goes through an 8 x 8 multiplier and then a 21-bit adder.

Chips vary. Silicon may turn out slow or fast, hot or cold, and the voltage may sag. So timing is checked at several **corners**, and the worst one counts.

There is also **hold** time. If a signal arrives too quickly, it can overwrite a value that is still being read. The tools add small delays to prevent this.

## Area

Synthesis produces about 3,300 cells covering roughly 31,000 square micrometres. That is about 40% of the 2 x 2 tile area. The rest is needed for wires and for cells added later, such as clock buffers.

Flip-flops take a large share. The buffers alone hold 32 bytes, or 256 flip-flops. Real accelerators store data in dense memory blocks instead.

## Power

Most power is used when signals change. Halving the clock speed roughly halves it. Idle parts should be kept still, which is why the PEs hold their values when nothing is being computed.

Next: [Exercises](09-exercises.md)
