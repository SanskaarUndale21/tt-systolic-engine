"""Bit-exact Python reference model of the systolic matrix engine."""
import numpy as np

AW = 21


def to_signed(v, bits):
    v &= (1 << bits) - 1
    return v - (1 << bits) if v >> (bits - 1) else v


def matmul_acc(A, B, signed=True):
    """Exact accumulator values the hardware must produce (AW-bit wraparound)."""
    A = np.asarray(A, dtype=np.int64)
    B = np.asarray(B, dtype=np.int64)
    if signed:
        A = np.where(A > 127, A - 256, A)
        B = np.where(B > 127, B - 256, B)
    C = A @ B
    return np.vectorize(lambda x: to_signed(int(x), AW))(C)


def requantize(acc, shift=0, relu=False, signed=True):
    """acc >>> shift, optional ReLU, saturate to int8/uint8. Returns (byte, saturated)."""
    q = int(acc) >> shift                       # Python >> on negative ints is arithmetic
    if relu and q < 0:
        q = 0
    lo, hi = (-128, 127) if signed else (0, 255)
    sat = q < lo or q > hi
    q = min(max(q, lo), hi)
    return q & 0xFF, sat
