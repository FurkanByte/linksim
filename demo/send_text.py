"""Send a text message (or a file) through the link with several codes and compare.

    python demo/send_text.py
    python demo/send_text.py --ebn0 2 --message "Shannon was right."
    python demo/send_text.py --channel bsc --p 0.05
    python demo/send_text.py --file README.md --codes uncoded hamming74 ldpc
"""
from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from linksim import capacity as C  # noqa: E402
from linksim.channels import AWGN, BSC  # noqa: E402
from linksim.link import CommunicationLink  # noqa: E402
from linksim.registry import LABELS, get_code  # noqa: E402
from linksim.source import bits_to_text, file_to_bits, text_to_bits  # noqa: E402

DEFAULT_MSG = ("A mathematical theory of communication: the fundamental problem of communication "
               "is that of reproducing at one point either exactly or approximately a message "
               "selected at another point. - C. E. Shannon, 1948")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--message", default=DEFAULT_MSG)
    ap.add_argument("--file", type=Path, default=None)
    ap.add_argument("--channel", choices=["awgn", "bsc"], default="awgn")
    ap.add_argument("--ebn0", type=float, default=3.0)
    ap.add_argument("--p", type=float, default=0.03)
    ap.add_argument("--decoding", choices=["soft", "hard"], default="soft")
    ap.add_argument("--codes", nargs="+", default=["uncoded", "rep3", "hamming74", "conv_k7", "ldpc"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--width", type=int, default=90)
    args = ap.parse_args()

    bits = file_to_bits(args.file) if args.file else text_to_bits(args.message)
    rng = np.random.default_rng(args.seed)
    ch = AWGN(args.ebn0) if args.channel == "awgn" else BSC(args.p)
    print("=" * args.width)
    print(f"Channel: {ch.describe()}   decoding: {args.decoding if args.channel == 'awgn' else 'hard'}"
          f"   message: {len(bits)} bits")
    print("=" * args.width)
    rows = []
    for key in args.codes:
        code = get_code(key)
        link = CommunicationLink(code, ch, decoding=args.decoding)
        rep = link.send(bits, rng)
        if args.channel == "awgn":
            limit = C.min_ebn0_db(code.rate, "bpsk") if code.rate < 0.99 else float("inf")
            ok = args.ebn0 > limit
            cap = f"Shannon(BPSK) needs > {limit:5.2f} dB -> {'possible' if ok else 'IMPOSSIBLE'}"
        else:
            pmax = C.bsc_max_crossover(code.rate) if code.rate < 1 else 0.0
            cap = f"capacity allows p < {pmax:.4f} -> {'possible' if args.p < pmax else 'IMPOSSIBLE'}"
        print(f"\n[{LABELS[key]}]  R = {code.rate:.3f}   {cap}")
        print(f"  channel bit errors (before decoding): {rep.raw_ber:.2e}")
        print(f"  information BER after decoding     : {rep.ber:.2e}   ({rep.bit_errors} wrong bits)   "
              f"FER: {rep.fer:.2e}")
        if not args.file:
            txt = bits_to_text(rep.decoded)
            print(textwrap.indent(textwrap.fill(txt, args.width - 4), "  > "))
        rows.append((LABELS[key], code.rate, rep.raw_ber, rep.ber))
    print("\n" + "=" * args.width)
    print(f"{'code':<24s}{'rate':>7s}{'channel BER':>14s}{'decoded BER':>14s}")
    for name, r, raw, ber in rows:
        print(f"{name:<24s}{r:7.3f}{raw:14.2e}{ber:14.2e}")


if __name__ == "__main__":
    main()
