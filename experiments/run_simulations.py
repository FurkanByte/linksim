"""Run every Monte-Carlo experiment of the project and store the raw counts as JSON.

Usage
-----
    python experiments/run_simulations.py            # full run (~10-20 min on a laptop)
    python experiments/run_simulations.py --quick    # coarse run (~1-2 min)
    python experiments/run_simulations.py --workers 8 --force

Results are cached per operating point: re-running only simulates missing points
unless --force is given.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linksim.registry import get_code  # noqa: E402
from linksim.simulate import _seed_for, default_workers, simulate_point  # noqa: E402


def arange(a, b, step):
    return [round(float(x), 4) for x in np.arange(a, b + 1e-9, step)]


BSC_P = [0.001, 0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1,
         0.12, 0.15, 0.2, 0.25, 0.3]

# (code, channel, decoding, parameter list, budget class)
FULL = [
    ("uncoded",     "awgn", "soft", arange(0, 11, 1), "cheap"),
    ("rep3",        "awgn", "hard", arange(0, 12, 1), "cheap"),
    ("rep3",        "awgn", "soft", arange(0, 11, 1), "cheap"),
    ("rep5",        "awgn", "hard", arange(0, 12, 1), "cheap"),
    ("rep5",        "awgn", "soft", arange(0, 11, 1), "cheap"),
    ("hamming74",   "awgn", "hard", arange(0, 11, 0.5), "cheap"),
    ("hamming74",   "awgn", "soft", arange(0, 10, 0.5), "cheap"),
    ("hamming1511", "awgn", "hard", arange(0, 10, 0.5), "cheap"),
    ("hamming1511", "awgn", "soft", arange(0, 9.5, 0.5), "medium"),
    ("conv_k3",     "awgn", "hard", arange(0, 9, 0.5), "medium"),
    ("conv_k3",     "awgn", "soft", arange(0, 7, 0.5), "medium"),
    ("conv_k7",     "awgn", "hard", arange(0, 8, 0.5), "medium"),
    ("conv_k7",     "awgn", "soft", arange(0, 5.5, 0.5), "medium"),
    ("ldpc",        "awgn", "soft", arange(0.5, 2.25, 0.25), "heavy"),
    ("ldpc",        "awgn", "soft", [2.375, 2.5, 2.625, 2.75, 2.875], "xheavy"),
    ("ldpc",        "awgn", "hard", arange(2.0, 4.0, 0.5), "heavy"),
    ("ldpc",        "awgn", "hard", [4.25, 4.5, 4.75], "xheavy"),
    ("uncoded",     "bsc",  "hard", BSC_P, "cheap"),
    ("rep3",        "bsc",  "hard", BSC_P, "cheap"),
    ("rep5",        "bsc",  "hard", BSC_P, "cheap"),
    ("hamming74",   "bsc",  "hard", BSC_P, "cheap"),
    ("hamming1511", "bsc",  "hard", BSC_P, "cheap"),
    ("conv_k7",     "bsc",  "hard", BSC_P, "medium"),
    ("ldpc",        "bsc",  "hard", [p for p in BSC_P if p >= 0.02] + [0.065, 0.075], "heavy"),
]

BUDGETS = {
    "full":  {"cheap":  dict(min_bit_errors=200, min_frame_errors=50, max_bits=5e7, batch_bits=500_000),
              "medium": dict(min_bit_errors=200, min_frame_errors=30, max_bits=1.5e7, batch_bits=200_000),
              "heavy":  dict(min_bit_errors=200, min_frame_errors=30, max_bits=6e6, batch_bits=100_000),
              "xheavy": dict(min_bit_errors=200, min_frame_errors=30, max_bits=4e7, batch_bits=200_000)},
    "quick": {"cheap":  dict(min_bit_errors=60, min_frame_errors=15, max_bits=2e6, batch_bits=200_000),
              "medium": dict(min_bit_errors=60, min_frame_errors=15, max_bits=5e5, batch_bits=100_000),
              "heavy":  dict(min_bit_errors=60, min_frame_errors=10, max_bits=2e5, batch_bits=50_000),
              "xheavy": dict(min_bit_errors=60, min_frame_errors=10, max_bits=1e6, batch_bits=100_000)},
}


def quick_config():
    cfg = []
    for key, ch, dec, params, budget in FULL:
        cfg.append((key, ch, dec, params[::2] if len(params) > 6 else params, budget))
    return cfg


def _run(task):
    key, ch, dec, param, kwargs, _ = task
    code = get_code(key)
    seed = _seed_for(code.name, ch, dec, param, 1)
    res = simulate_point(code, ch, param, dec, seed=seed, **kwargs)
    d = res.to_dict()
    d["key"] = key
    return d


def task_id(key, ch, dec, param):
    return f"{key}|{ch}|{dec}|{param:.6f}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--workers", type=int, default=default_workers())
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    mode = "quick" if args.quick else "full"
    out = args.out or ROOT / "results" / mode / "data" / "simulations.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    cache = {}
    if out.exists() and not args.force:
        for d in json.loads(out.read_text()):
            cache[task_id(d["key"], d["channel"], d["decoding"], d["param"])] = d

    cfg = quick_config() if args.quick else FULL
    tasks = []
    for key, ch, dec, params, budget in cfg:
        for p in params:
            if task_id(key, ch, dec, p) not in cache:
                tasks.append((key, ch, dec, p, BUDGETS[mode][budget], budget))
    # heavy tasks first so that the pool finishes evenly
    order = {"xheavy": -1, "heavy": 0, "medium": 1, "cheap": 2}
    tasks.sort(key=lambda t: order[t[5]])
    print(f"[{mode}] {len(tasks)} operating points to simulate "
          f"({len(cache)} cached), {args.workers} workers", flush=True)

    t0 = time.time()
    results = dict(cache)
    if tasks:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(_run, t): t for t in tasks}
            for i, f in enumerate(as_completed(futs), 1):
                d = f.result()
                results[task_id(d["key"], d["channel"], d["decoding"], d["param"])] = d
                print(f"  [{i:3d}/{len(tasks)}] {d['code']:<22s} {d['channel']:<4s} {d['decoding']:<4s} "
                      f"param={d['param']:<7g} BER={d['ber']:.3e} FER={d['fer']:.3e} "
                      f"bits={d['bits']:.1e} ({d['seconds']:.1f}s)", flush=True)
                if i % 10 == 0:   # checkpoint
                    out.write_text(json.dumps(list(results.values()), indent=1))
    out.write_text(json.dumps(sorted(results.values(), key=lambda d: (d["key"], d["channel"],
                                                                      d["decoding"], d["param"])), indent=1))
    print(f"done in {time.time() - t0:.1f}s -> {out}")


if __name__ == "__main__":
    main()
