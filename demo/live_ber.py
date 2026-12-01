"""Live Monte-Carlo BER curves (~20-40 s): shows the simulator producing results in class.

The curves are drawn point by point while the simulation runs, on top of the
theoretical reference curves and the Shannon limit.

    python demo/live_ber.py
    python demo/live_ber.py --codes hamming74 conv_k7 ldpc --max-bits 3e5
    python demo/live_ber.py --channel bsc
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib  # noqa: E402

if "--save" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from linksim import capacity as C  # noqa: E402
from linksim import theory as T  # noqa: E402
from linksim.plotting import INK, STYLE, apply_style, code_line  # noqa: E402
from linksim.registry import LABELS, get_code  # noqa: E402
from linksim.simulate import simulate_point  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", choices=["awgn", "bsc"], default="awgn")
    ap.add_argument("--codes", nargs="+", default=["hamming74", "conv_k7", "ldpc"])
    ap.add_argument("--decoding", nargs="+", default=["hard", "soft"])
    ap.add_argument("--max-bits", type=float, default=4e5)
    ap.add_argument("--save", type=Path, default=None)
    args = ap.parse_args()
    apply_style()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    if args.channel == "awgn":
        grid = np.arange(0, 10.01, 1.0)
        e = np.linspace(-2, 11, 200)
        ax.semilogy(e, T.ber_uncoded_bpsk(e), color=STYLE["uncoded"]["color"], lw=1.8, label="Uncoded (theory)")
        ax.axvline(C.ULTIMATE_SHANNON_LIMIT_DB, color=INK, ls=":", lw=1.1)
        ax.axvline(C.min_ebn0_db(0.5), color=INK, ls=":", lw=1.1, label="Shannon limits: R→0, R=1/2")
        ax.set_xlim(-2, 11); ax.set_xlabel(r"$E_b/N_0$ [dB]")
    else:
        grid = np.array([0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2])
        pp = np.logspace(-3, np.log10(0.3), 100)
        ax.loglog(pp, pp, color=STYLE["uncoded"]["color"], lw=1.8, label="Uncoded")
        ax.axvline(C.bsc_max_crossover(0.5), color=INK, ls=":", lw=1.1, label="capacity limit, R=1/2")
        ax.set_xlim(3e-3, 0.3); ax.set_xlabel("crossover probability $p$")
    ax.set_ylim(1e-5, 0.6); ax.set_ylabel("BER")
    ax.set_title("Live Monte-Carlo simulation")
    ax.grid(True, which="both", alpha=0.4)
    ax.legend(loc="lower left", fontsize=8)
    plt.ion()
    decs = ["hard"] if args.channel == "bsc" else args.decoding
    for key in args.codes:
        code = get_code(key)
        for dec in decs:
            xs, ys = [], []
            line, = code_line(ax, key, [], [], dec, label=f"{LABELS[key]}, {dec}")
            ax.legend(loc="lower left", fontsize=8)
            for x in grid:
                r = simulate_point(code, args.channel, float(x), dec, min_bit_errors=50, min_frame_errors=5,
                                   max_bits=args.max_bits, batch_bits=50_000, seed=int(x * 1000) + 7)
                print(f"{LABELS[key]:<22s} {dec:<4s} x={x:<6g} BER={r.ber:.2e} ({r.bits:.0e} bits, {r.seconds:.1f}s)")
                if r.bit_errors == 0:
                    break
                xs.append(x); ys.append(r.ber)
                line.set_data(xs, ys)
                if not args.save:
                    plt.pause(0.01)
                if r.ber < 2e-5:
                    break
    if args.save:
        fig.savefig(args.save, dpi=120)
    else:
        plt.ioff()
        plt.show()


if __name__ == "__main__":
    main()
