<!---
This file is used to generate your project datasheet.
-->

## How it works

A 2x2 grid of multiply-accumulate processing elements computes C = A x B, where A is 2xK, B is Kx2 and K is 1 to 8. Operands are 8-bit, signed or unsigned. Rows of A flow left to right, columns of B flow top to bottom, each delayed by one cycle per row/column so matching elements meet in the right PE. Each PE keeps a 21-bit accumulator. After K+2 cycles the four results can be read out either as raw 24-bit values or requantized to 8 bits (arithmetic shift, optional ReLU, saturation), which is exactly the output stage of an INT8 neural network layer.

## How to test

Drive a command on uio[2:0] and a data byte on ui[7:0] for one clock:

| cmd | name | data |
|---|---|---|
| 1 | WRITE_A | next A element, row-major |
| 2 | WRITE_B | next B element, row-major |
| 3 | SET_CFG | {relu, signed, shift[2:0], K-1[2:0]} |
| 4 | START | - |
| 5 | READ_NEXT | - |
| 6 | RESET | resets load/read pointers |
| 7 | SET_MODE | bit0 = 1 raw 24-bit (3 bytes, LSB first), 0 = 8-bit requantized |

Example: SET_CFG 0x41 (signed, K=2), RESET, WRITE_A 1,2,3,4, WRITE_B 5,6,7,8, START, wait for done (uio[4]), SET_MODE 0x00, then read uo[7:0] four times with READ_NEXT in between: 19, 22, 43, 50.

## External hardware

A microcontroller (for example the RP2040 on the Tiny Tapeout demo board) to drive the pins.
