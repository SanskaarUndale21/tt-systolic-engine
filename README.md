# Systolic Matrix Engine

**A 2 x 2 systolic array for INT8 matrix multiplication, the core operation of neural networks, built as a real ASIC tile for [Tiny Tapeout](https://tinytapeout.com) on the open SkyWater 130 nm process.**

[![test](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/test.yaml/badge.svg)](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/test.yaml) [![gds](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/gds.yaml/badge.svg)](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/gds.yaml) [![docs](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/docs.yaml/badge.svg)](https://github.com/SanskaarUndale21/tt-systolic-engine/actions/workflows/docs.yaml)

![dataflow](docs/images/systolic_dataflow.png)

## What it does

Computes C = A x B, where A is 2 x K and B is K x 2, with K from 1 to 8.

- Four processing elements, each multiplying and accumulating every clock
- Signed or unsigned 8-bit inputs, 21-bit accumulators that cannot overflow
- Output stage of an INT8 neural network layer: shift, optional ReLU, saturation
- K + 2 clocks per product, driven through a simple byte-wide command interface
- The array size is a parameter: the same code is verified at 2 x 2, 3 x 3 and 4 x 4

![architecture](docs/images/architecture.png)

## Verification

Every result is compared bit for bit with a Python model.

| Test | Checks |
|---|---|
| Random products | 300 matrix products, every K, signed and unsigned |
| Output stage | 120 random cases of shift, ReLU and saturation |
| Extremes | -128 x -128 and 255 x 255, summed eight times |
| Latency | Exact clock count for every K |
| Neural network layer | Two neurons, eight inputs, batch of two |
| Scaling | 100 products each on 3 x 3 and 4 x 4 arrays |

![waveform](docs/images/waveform_compute.png)

*One product, recorded from simulation. Row 1 and column 1 start one clock late so that matching numbers meet.*

## Try it

```bash
cd test
pip install -r requirements.txt      # also needs Icarus Verilog 12 or newer
make                                 # nine tests through the chip's pins
cd scaling && make N=4               # the same design with 16 processing elements
```

The command set and a worked example are in the [datasheet](docs/info.md).

## Learn

**[Chip design, from zero](learn/README.md)**: nine short lessons, from what a transistor is to how Verilog becomes a layout.

## License

Apache 2.0. Based on the Tiny Tapeout Verilog template.
