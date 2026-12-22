"""Driver that talks to the chip through its pins, exactly like a microcontroller would."""
from cocotb.triggers import FallingEdge

WRITE_A, WRITE_B, SET_CFG, START, READ, RESET, SET_MODE = 1, 2, 3, 4, 5, 6, 7


class Engine:
    def __init__(self, dut, n=2, cmd_sig=None, din_sig=None, dout_sig=None, status=None):
        self.dut = dut
        self.n = n
        # default: Tiny Tapeout pins
        self.cmd_sig = cmd_sig
        self.din_sig = din_sig
        self.dout_sig = dout_sig
        self.status = status

    def _set(self, cmd, data=0):
        if self.cmd_sig is None:
            self.dut.uio_in.value = cmd & 7
            self.dut.ui_in.value = data & 0xFF
        else:
            self.cmd_sig.value = cmd & 7
            self.din_sig.value = data & 0xFF

    async def tick(self):
        """
        Advance one clock. Inputs change and outputs are read on the falling edge, half a
        period away from the edge the chip samples on, so the same tests work on the
        RTL and on the finished gates, whose outputs take time to settle.
        """
        await FallingEdge(self.dut.clk)

    async def command(self, cmd, data=0):
        self._set(cmd, data)
        await self.tick()
        self._set(0, 0)

    def dout(self):
        return int(self.dut.uo_out.value) if self.dout_sig is None else int(self.dout_sig.value)

    def busy(self):
        if self.status is None:
            return (int(self.dut.uio_out.value) >> 3) & 1
        return int(self.status["busy"].value)

    def done(self):
        if self.status is None:
            return (int(self.dut.uio_out.value) >> 4) & 1
        return int(self.status["done"].value)

    def sat(self):
        if self.status is None:
            return (int(self.dut.uio_out.value) >> 5) & 1
        return int(self.status["sat"].value)

    async def configure(self, k, shift=0, signed=True, relu=False):
        cfg = ((k - 1) & 7) | ((shift & 7) << 3) | (int(signed) << 6) | (int(relu) << 7)
        await self.command(SET_CFG, cfg)

    async def load(self, A, B):
        await self.command(RESET)
        for row in A:
            for v in row:
                await self.command(WRITE_A, int(v))
        for row in B:
            for v in row:
                await self.command(WRITE_B, int(v))

    async def run(self, timeout=100):
        await self.command(START)
        cycles = 1
        while self.busy():
            await self.tick()
            cycles += 1
            assert cycles < timeout, "engine never finished"
        assert self.done() == 1
        return cycles

    async def read_raw(self):
        await self.command(SET_MODE, 1)
        out = []
        for _ in range(self.n * self.n):
            v = 0
            for b in range(3):
                v |= self.dout() << (8 * b)
                await self.command(READ)
            out.append(v - (1 << 24) if v >> 23 else v)
        return out

    async def read_q8(self):
        await self.command(SET_MODE, 0)
        out, sats = [], []
        for _ in range(self.n * self.n):
            out.append(self.dout())
            sats.append(self.sat())
            await self.command(READ)
        return out, sats
