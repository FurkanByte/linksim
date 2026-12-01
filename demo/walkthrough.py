"""Step-by-step walkthrough of ONE Hamming(7,4) codeword through the whole link.

Good for the first minutes of the live demo: every intermediate quantity is printed.

    python demo/walkthrough.py                     # AWGN, Eb/N0 = 3 dB
    python demo/walkthrough.py --ebn0 0 --seed 4   # noisier: watch the decoder fail
    python demo/walkthrough.py --channel bsc --p 0.15
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from linksim import capacity as C  # noqa: E402
from linksim.channels import awgn_sigma2  # noqa: E402
from linksim.codes import HammingCode  # noqa: E402
from linksim.modulation import bpsk_hard_decision, bpsk_llr, bpsk_modulate  # noqa: E402


def fmt_bits(b):
    return "[" + " ".join(str(int(x)) for x in np.ravel(b)) + "]"


def fmt_real(v):
    return "[" + " ".join(f"{x:+.2f}" for x in np.ravel(v)) + "]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", choices=["awgn", "bsc"], default="awgn")
    ap.add_argument("--ebn0", type=float, default=3.0)
    ap.add_argument("--p", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--message", type=str, default=None, help="4 bits, e.g. 1011")
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    code = HammingCode(3)
    line = "-" * 72

    print(line)
    print("Hamming (7,4) code   G = [I_4 | P],   H = [P^T | I_3]")
    print("G =\n" + "\n".join("    " + fmt_bits(r) for r in code.G))
    print("H =\n" + "\n".join("    " + fmt_bits(r) for r in code.H))
    print(f"rate R = 4/7 = {code.rate:.3f},  d_min = {code.dmin},  corrects t = 1 error")
    print(line)

    u = (np.array([int(c) for c in args.message], dtype=np.uint8)[None, :] if args.message
         else rng.integers(0, 2, size=(1, 4), dtype=np.uint8))
    c = code.encode(u)
    print(f"1) SOURCE      message u          = {fmt_bits(u)}")
    print(f"2) ENCODER     codeword c = uG    = {fmt_bits(c)}   (first 4 = message, last 3 = parity)")

    if args.channel == "awgn":
        x = bpsk_modulate(c)
        sigma2 = awgn_sigma2(args.ebn0, code.rate)
        print(f"3) BPSK        x = 1 - 2c         = {fmt_real(x)}")
        y = x + np.sqrt(sigma2) * rng.standard_normal(x.shape)
        print(f"4) AWGN        Eb/N0 = {args.ebn0} dB -> Es/N0 = R*Eb/N0 = "
              f"{10*np.log10(code.rate*10**(args.ebn0/10)):.2f} dB, sigma = {np.sqrt(sigma2):.3f}")
        print(f"               y = x + n          = {fmt_real(y)}")
        r = bpsk_hard_decision(y)
        llr = bpsk_llr(y, sigma2)
        print(f"5) DEMOD       hard bits r = [y<0] = {fmt_bits(r)}   "
              f"({int((r != c).sum())} channel bit error(s))")
        print(f"               LLR = 2y/sigma^2   = {fmt_real(llr)}")
    else:
        flips = (rng.random(c.shape) < args.p).astype(np.uint8)
        r = c ^ flips
        llr = None
        print(f"3) BSC         p = {args.p}, error pattern e = {fmt_bits(flips)}")
        print(f"               r = c + e          = {fmt_bits(r)}   ({int(flips.sum())} bit error(s))")

    s = code.syndrome(r)
    s_int = int((s @ code._syn_weights)[0])
    pos = code._syndrome_table[s_int]
    print(f"6) HARD DECODE syndrome s = rH^T  = {fmt_bits(s)}", end="  ")
    print("-> no error detected" if pos < 0 else f"-> matches column {pos} of H: flip bit {pos}")
    u_hard = code.decode_hard(r)
    print(f"               decoded message    = {fmt_bits(u_hard)}   "
          f"{'CORRECT' if np.array_equal(u_hard, u) else 'WRONG (more than 1 channel error)'}")

    if llr is not None:
        scores = llr @ code._bipolar_codebook_T
        best = int(np.argmax(scores))
        print("7) SOFT DECODE ML: correlate the LLRs with all 16 codewords, pick the largest")
        top = np.argsort(scores[0])[::-1][:3]
        for i in top:
            print(f"               codeword {fmt_bits(code.codebook[i])}  score {scores[0, i]:+7.2f}")
        u_soft = code.messages[best][None, :]
        print(f"               decoded message    = {fmt_bits(u_soft)}   "
              f"{'CORRECT' if np.array_equal(u_soft, u) else 'WRONG'}")
    print(line)
    if args.channel == "awgn":
        print(f"Shannon: rate 4/7 needs Eb/N0 > {C.min_ebn0_db(code.rate):.2f} dB (any input), "
              f"> {C.min_ebn0_db(code.rate, 'bpsk'):.2f} dB (BPSK)")
    else:
        print(f"Shannon: rate 4/7 is achievable on a BSC only if p < {C.bsc_max_crossover(code.rate):.4f}; "
              f"C({args.p}) = {C.bsc_capacity(args.p):.3f} bits/use")


if __name__ == "__main__":
    main()
