# SPDX-License-Identifier: Apache-2.0
"""
cocotb verification of the 2x2 systolic matrix engine through its Tiny Tapeout pins.
Every result is checked bit-exactly against the Python model in model.py.
"""
import random

import cocotb
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

from engine import Engine
from model import matmul_acc, requantize

N = 2


async def setup(dut):
    clock = Clock(dut.clk, 20, unit="ns")          # 50 MHz, the Tiny Tapeout clock
    cocotb.start_soon(clock.start())
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)
    await FallingEdge(dut.clk)
    return Engine(dut, n=N)


async def check_matmul(eng, A, B, signed=True):
    k = len(A[0])
    await eng.configure(k, signed=signed)
    await eng.load(A, B)
    cycles = await eng.run()
    got = await eng.read_raw()
    want = matmul_acc(A, B, signed).flatten().tolist()
    assert got == want, f"A={A} B={B} got={got} want={want}"
    return cycles


@cocotb.test()
async def test_reset_state(dut):
    """After reset the engine is idle and the IO enables are correct."""
    eng = await setup(dut)
    assert eng.busy() == 0
    assert eng.done() == 0
    assert int(dut.uio_oe.value) == 0b0011_1000


@cocotb.test()
async def test_identity(dut):
    """I x B = B"""
    eng = await setup(dut)
    B = [[5, 250], [17, 128]]
    await check_matmul(eng, [[1, 0], [0, 1]], B, signed=False)


@cocotb.test()
async def test_known_signed_example(dut):
    """Hand-checkable signed example: [[1,2],[3,4]] x [[5,6],[7,8]] = [[19,22],[43,50]]"""
    eng = await setup(dut)
    await check_matmul(eng, [[1, 2], [3, 4]], [[5, 6], [7, 8]])
    A = [[-1 & 0xFF, 2], [3, -4 & 0xFF]]
    B = [[5, -6 & 0xFF], [-7 & 0xFF, 8]]
    await check_matmul(eng, A, B)          # [[-19, 22], [43, -50]]


@cocotb.test()
async def test_latency_is_k_plus_2n_minus_2(dut):
    """The array finishes in exactly K + 2(N-1) + 1 cycles (including the START edge)."""
    eng = await setup(dut)
    for k in range(1, 9):
        A = [[1] * k for _ in range(N)]
        B = [[1] * N for _ in range(k)]
        cycles = await check_matmul(eng, A, B)
        assert cycles == k + 2 * (N - 1) + 1, f"K={k}: {cycles} cycles"
        dut._log.info(f"K={k}: {cycles} clock cycles")


@cocotb.test()
async def test_extremes(dut):
    """Largest magnitudes: (-128 x -128) x 8 = 131072 and 255 x 255 x 8 = 520200."""
    eng = await setup(dut)
    K = 8
    await check_matmul(eng, [[0x80] * K, [0x7F] * K], [[0x80, 0x7F]] * K, signed=True)
    await check_matmul(eng, [[0xFF] * K, [0x01] * K], [[0xFF, 0x00]] * K, signed=False)


@cocotb.test()
async def test_random_matmul(dut):
    """300 random matrix products, every K, signed and unsigned, bit-exact."""
    eng = await setup(dut)
    rng = random.Random(2024)
    for trial in range(300):
        k = rng.randint(1, 8)
        signed = rng.random() < 0.6
        A = [[rng.randrange(256) for _ in range(k)] for _ in range(N)]
        B = [[rng.randrange(256) for _ in range(N)] for _ in range(k)]
        await check_matmul(eng, A, B, signed)


@cocotb.test()
async def test_requantize_relu_saturate(dut):
    """INT8 output path: shift, ReLU and saturation flag against the model."""
    eng = await setup(dut)
    rng = random.Random(7)
    for trial in range(120):
        k = rng.randint(1, 8)
        signed = rng.random() < 0.7
        shift = rng.randint(0, 7)
        relu = rng.random() < 0.5
        A = [[rng.randrange(256) for _ in range(k)] for _ in range(N)]
        B = [[rng.randrange(256) for _ in range(N)] for _ in range(k)]
        await eng.configure(k, shift=shift, signed=signed, relu=relu)
        await eng.load(A, B)
        await eng.run()
        got, sats = await eng.read_q8()
        acc = matmul_acc(A, B, signed).flatten()
        for g, s, a in zip(got, sats, acc):
            want, want_sat = requantize(a, shift, relu, signed)
            assert g == want and s == int(want_sat), \
                f"acc={a} shift={shift} relu={relu} signed={signed}: got {g}/{s} want {want}/{want_sat}"


@cocotb.test()
async def test_rerun_without_reload(dut):
    """START again reuses the stored operands and gives the same answer (accumulators are cleared)."""
    eng = await setup(dut)
    A, B = [[3, 1, 4], [1, 5, 9]], [[2, 6], [5, 3], [5, 8]]
    await check_matmul(eng, A, B)
    await eng.run()
    assert await eng.read_raw() == matmul_acc(A, B).flatten().tolist()


@cocotb.test()
async def test_neural_network_layer(dut):
    """
    A real use case: a 2-neuron INT8 dense layer with ReLU on a batch of 2 inputs.
        out = relu((X @ W) >> 6),   X: 2 samples x 8 features, W: 8 x 2 neurons
    """
    eng = await setup(dut)
    rng = np.random.default_rng(1)
    X = rng.integers(-60, 60, size=(2, 8))
    W = rng.integers(-40, 40, size=(8, 2))
    await eng.configure(8, shift=6, signed=True, relu=True)
    await eng.load((X & 0xFF).tolist(), (W & 0xFF).tolist())
    await eng.run()
    got, _ = await eng.read_q8()
    ref = np.clip(np.maximum((X @ W) >> 6, 0), -128, 127).flatten()
    assert [g if g < 128 else g - 256 for g in got] == ref.tolist()
    dut._log.info(f"layer output {ref.tolist()} matches")
