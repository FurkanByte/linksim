"""Monte-Carlo BER / FER estimation.

For every operating point (crossover p or Eb/N0) frames are simulated in vectorised
batches until a target number of bit *and* frame errors has been observed (so the
relative accuracy is roughly constant along the curve) or a bit budget is exhausted.

Accuracy: with N_e observed errors the relative standard deviation of the estimate
is about 1/sqrt(N_e) (10 % for 100 errors). A Wilson score interval is reported.
"""
from __future__ import annotations

import os
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass

import numpy as np

from .channels import awgn_sigma2
from .codes import BlockCode
from .modulation import bpsk_hard_decision, bpsk_llr, bpsk_modulate
from .theory import crossover_from_ebn0


@dataclass
class SimResult:
    code: str
    channel: str          # 'bsc' or 'awgn'
    decoding: str         # 'hard' or 'soft'
    param: float          # p for BSC, Eb/N0 [dB] for AWGN
    n: int
    k: int
    bits: int
    bit_errors: int
    frames: int
    frame_errors: int
    channel_bit_errors: int
    channel_bits: int
    seconds: float

    @property
    def ber(self) -> float:
        return self.bit_errors / self.bits if self.bits else float("nan")

    @property
    def fer(self) -> float:
        return self.frame_errors / self.frames if self.frames else float("nan")

    @property
    def raw_ber(self) -> float:
        return self.channel_bit_errors / self.channel_bits if self.channel_bits else float("nan")

    def ber_ci(self, z: float = 1.96) -> tuple[float, float]:
        return wilson_interval(self.bit_errors, self.bits, z)

    def to_dict(self) -> dict:
        d = asdict(self)
        d.update(ber=self.ber, fer=self.fer, raw_ber=self.raw_ber)
        lo, hi = self.ber_ci()
        d.update(ber_lo=lo, ber_hi=hi)
        return d


def wilson_interval(errors: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    if trials == 0:
        return (0.0, 1.0)
    phat = errors / trials
    denom = 1 + z * z / trials
    centre = (phat + z * z / (2 * trials)) / denom
    half = z * np.sqrt(phat * (1 - phat) / trials + z * z / (4 * trials * trials)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def run_batch(code: BlockCode, channel: str, param: float, decoding: str, frames: int,
              rng: np.random.Generator) -> tuple[int, int, int]:
    """Simulate ``frames`` frames. Returns (bit errors, frame errors, raw channel bit errors)."""
    u = rng.integers(0, 2, size=(frames, code.k), dtype=np.uint8)
    c = code.encode(u)
    if channel == "bsc":
        flips = (rng.random(c.shape) < param).astype(np.uint8)
        r = c ^ flips
        raw = int(flips.sum())
        u_hat = code.decode_hard(r, p=param)
    elif channel == "awgn":
        sigma2 = awgn_sigma2(param, code.rate)
        y = bpsk_modulate(c) + np.sqrt(sigma2) * rng.standard_normal(c.shape)
        r = bpsk_hard_decision(y)
        raw = int((r != c).sum())
        if decoding == "hard":
            u_hat = code.decode_hard(r, p=float(crossover_from_ebn0(param, code.rate)))
        else:
            u_hat = code.decode_soft(bpsk_llr(y, sigma2))
    else:
        raise ValueError(channel)
    err = u_hat != u
    return int(err.sum()), int(err.any(axis=1).sum()), raw


def simulate_point(code: BlockCode, channel: str, param: float, decoding: str = "soft",
                   min_bit_errors: int = 100, min_frame_errors: int = 20,
                   max_bits: float = 1e7, batch_bits: int = 200_000, seed: int = 0,
                   max_seconds: float | None = None) -> SimResult:
    rng = np.random.default_rng(seed)
    frames_per_batch = max(1, batch_bits // code.k)
    bits = bit_err = frames = frame_err = raw = 0
    t0 = time.perf_counter()
    while True:
        remaining = int(max_bits - bits)
        f = max(1, min(frames_per_batch, remaining // code.k if remaining > 0 else 1))
        be, fe, re = run_batch(code, channel, param, decoding, f, rng)
        bits += f * code.k
        frames += f
        bit_err += be
        frame_err += fe
        raw += re
        if bit_err >= min_bit_errors and frame_err >= min_frame_errors:
            break
        if bits >= max_bits:
            break
        if max_seconds is not None and time.perf_counter() - t0 > max_seconds:
            break
    return SimResult(code.name, channel, decoding, float(param), code.n, code.k, bits, bit_err,
                     frames, frame_err, raw, frames * code.n, time.perf_counter() - t0)


def _seed_for(code_name: str, channel: str, decoding: str, param: float, base: int) -> int:
    key = f"{code_name}|{channel}|{decoding}|{param:.6f}|{base}".encode()
    return zlib.crc32(key)


def _task(args):
    code, channel, param, decoding, kwargs = args
    return simulate_point(code, channel, param, decoding, **kwargs)


def sweep(code: BlockCode, channel: str, params, decoding: str = "soft", workers: int | None = None,
          base_seed: int = 1, stop_below_ber: float | None = None, **kwargs) -> list[SimResult]:
    """Simulate a list of operating points (in parallel processes when workers > 1).

    ``stop_below_ber`` (serial mode only) skips the remaining points once the BER
    falls below the given value, saving time on the error floor of the plot.
    """
    params = list(params)
    tasks = [(code, channel, p, decoding,
              dict(kwargs, seed=_seed_for(code.name, channel, decoding, p, base_seed))) for p in params]
    if workers is None:
        workers = 1
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            return list(ex.map(_task, tasks))
    out = []
    for t in tasks:
        res = _task(t)
        out.append(res)
        if stop_below_ber is not None and (res.bit_errors == 0 or res.ber < stop_below_ber):
            break
    return out


def default_workers() -> int:
    return max(1, (os.cpu_count() or 2) - 2)
