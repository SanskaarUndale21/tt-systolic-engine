#!/usr/bin/env python3
"""
Teaching figures for the systolic array:
  systolic_dataflow.png   cycle-by-cycle snapshots of data moving through the 2x2 array
  architecture.png        block diagram of the chip
Values come from a cycle-accurate model of the same skewed dataflow as the RTL.
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/images"
os.makedirs(OUT, exist_ok=True)

A = [[1, 2, 3], [4, 5, 6]]
B = [[7, 8], [9, 10], [11, 12]]
N, K = 2, 3


def simulate():
    """returns per-cycle (a_in[i][j], b_in[i][j], acc after the edge)"""
    acc = [[0] * N for _ in range(N)]
    a_reg = [[0] * N for _ in range(N)]
    b_reg = [[0] * N for _ in range(N)]
    frames = []
    for t in range(K + 2 * (N - 1)):
        a_in = [[0] * N for _ in range(N)]
        b_in = [[0] * N for _ in range(N)]
        for i in range(N):
            k = t - i
            a_in[i][0] = A[i][k] if 0 <= k < K else 0
            for j in range(1, N):
                a_in[i][j] = a_reg[i][j - 1]
        for j in range(N):
            k = t - j
            b_in[0][j] = B[k][j] if 0 <= k < K else 0
            for i in range(1, N):
                b_in[i][j] = b_reg[i - 1][j]
        for i in range(N):
            for j in range(N):
                acc[i][j] += a_in[i][j] * b_in[i][j]
        a_reg = [row[:] for row in a_in]
        b_reg = [row[:] for row in b_in]
        frames.append((t, a_in, b_in, [r[:] for r in acc]))
    return frames


def dataflow():
    frames = simulate()
    fig, axes = plt.subplots(1, len(frames), figsize=(4.2 * len(frames), 4.6))
    for ax, (t, a_in, b_in, acc) in zip(axes, frames):
        ax.set_xlim(-1.6, 2.4)
        ax.set_ylim(-0.6, 3.2)
        ax.axis("off")
        ax.set_aspect("equal")
        for i in range(N):
            for j in range(N):
                x, y = j * 1.4, (N - 1 - i) * 1.4
                active = a_in[i][j] and b_in[i][j]
                ax.add_patch(FancyBboxPatch((x - 0.5, y - 0.5), 1.0, 1.0, boxstyle="round,pad=0.03",
                                            fc="#ffe7a8" if active else "#eef3fa", ec="#1f5aa6", lw=1.5))
                ax.text(x, y + 0.18, f"PE{i}{j}", ha="center", fontsize=8, color="#555")
                ax.text(x, y - 0.12, f"acc={acc[i][j]}", ha="center", fontsize=10, fontweight="bold")
                if active:
                    ax.text(x, y - 0.38, f"+{a_in[i][j]}x{b_in[i][j]}", ha="center", fontsize=8, color="#a33")
                if a_in[i][j]:
                    ax.annotate(str(a_in[i][j]), xy=(x - 0.52, y), xytext=(x - 0.95, y),
                                fontsize=11, color="#C44E52", fontweight="bold", va="center",
                                arrowprops=dict(arrowstyle="->", color="#C44E52"))
                if b_in[i][j]:
                    ax.annotate(str(b_in[i][j]), xy=(x, y + 0.52), xytext=(x - 0.08, y + 0.85),
                                fontsize=11, color="#2a6f2a", fontweight="bold",
                                arrowprops=dict(arrowstyle="->", color="#2a6f2a"))
        ax.set_title(f"cycle t = {t}", fontsize=12, fontweight="bold")
    fig.suptitle("Output-stationary systolic dataflow:  A = [[1,2,3],[4,5,6]] (red, from the left),  "
                 "B = [[7,8],[9,10],[11,12]] (green, from the top)   ->   C = [[58,64],[139,154]]",
                 fontsize=12)
    fig.text(0.5, 0.02, "Row 1 of A and column 1 of B start one cycle late (the 'skew'), so matching "
             "A[i][k] and B[k][j] arrive at PE(i,j) together. Yellow = PE doing a multiply this cycle.",
             ha="center", fontsize=10, style="italic")
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(os.path.join(OUT, "systolic_dataflow.png"), dpi=140)
    plt.close(fig)


def architecture():
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7)
    ax.axis("off")

    def box(x, y, w, h, text, fc, fs=10):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec="#333", lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    def arrow(x1, y1, x2, y2, label="", color="#333"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, color=color, lw=1.4))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, label, ha="center", fontsize=8, color=color)

    box(0.2, 3.0, 1.8, 1.2, "Pins\nui[7:0] data\nuio[2:0] cmd", "#eeeeee", 9)
    box(2.6, 4.6, 2.2, 1.6, "Command\ndecoder +\ncontrol FSM", "#dceaf7")
    box(2.6, 2.4, 2.2, 1.6, "Config reg\nK, shift,\nsigned, relu", "#dceaf7")
    box(5.4, 4.9, 2.4, 1.3, "A buffer\n2 x 8 bytes", "#f5d0d0")
    box(5.4, 0.7, 2.4, 1.3, "B buffer\n8 x 2 bytes", "#d5ecd5")
    box(5.4, 2.6, 2.4, 1.6, "Skew / feeder\nt counter selects\nA[i][t-i], B[t-j][j]", "#fff2cc", 9)
    # PE grid
    for i in range(2):
        for j in range(2):
            box(8.5 + j * 1.25, 3.9 - i * 1.25, 1.05, 1.05, f"PE{i}{j}\nMAC\n21-bit", "#ffe7a8", 8)
    ax.text(9.65, 5.25, "2x2 systolic array", ha="center", fontsize=10, fontweight="bold")
    box(11.3, 2.9, 1.5, 1.6, "Readout\nmux +\nrequantize\n(shift, ReLU,\nsaturate)", "#e8dcf5", 8)
    ax.text(12.05, 2.4, "uo[7:0] result\nuio[3] busy\nuio[4] done\nuio[5] sat", ha="center", va="top", fontsize=8)

    arrow(2.0, 3.6, 2.6, 5.2, "cmd")
    arrow(2.0, 3.6, 2.6, 3.2, "data")
    arrow(4.8, 5.6, 5.4, 5.6, "WRITE_A")
    arrow(4.8, 5.0, 5.4, 1.4, "WRITE_B")
    arrow(6.6, 4.9, 6.6, 4.2)
    arrow(6.6, 2.0, 6.6, 2.6)
    arrow(7.8, 3.9, 8.5, 4.4, "A rows", "#C44E52")
    arrow(7.8, 3.1, 8.5, 3.2, "", "#C44E52")
    arrow(7.8, 3.4, 9.0, 5.0, "B cols", "#2a6f2a")
    arrow(10.8, 3.7, 11.3, 3.7, "acc")
    arrow(4.8, 3.2, 5.4, 3.2, "K")
    ax.set_title("tt_um_systolic_engine: chip architecture", fontsize=13, fontweight="bold", loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "architecture.png"), dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    dataflow()
    architecture()
    print("ok")
