"""Run the systolic core with N = 3 or 4 (9 or 16 PEs) and check random products bit-exactly."""
import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

from engine import Engine
from model import matmul_acc

N = int(os.environ.get("ARRAY_N", "4"))


@cocotb.test()
async def test_scaled_array(dut):
    cocotb.start_soon(Clock(dut.clk, 25, unit="ns").start())
    dut.cmd.value = 0
    dut.din.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 4)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)
    await FallingEdge(dut.clk)
    eng = Engine(dut, n=N, cmd_sig=dut.cmd, din_sig=dut.din, dout_sig=dut.dout,
                 status={"busy": dut.busy, "done": dut.done, "sat": dut.sat})
    rng = random.Random(N)
    for trial in range(100):
        k = rng.randint(1, 8)
        signed = rng.random() < 0.5
        A = [[rng.randrange(256) for _ in range(k)] for _ in range(N)]
        B = [[rng.randrange(256) for _ in range(N)] for _ in range(k)]
        await eng.configure(k, signed=signed)
        await eng.load(A, B)
        cycles = await eng.run()
        assert cycles == k + 2 * (N - 1) + 1
        got = await eng.read_raw()
        assert got == matmul_acc(A, B, signed).flatten().tolist(), f"trial {trial}"
    dut._log.info(f"{N}x{N} array ({N * N} PEs): 100 random products correct")
