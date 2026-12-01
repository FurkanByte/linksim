"""BPSK modulation / demodulation.

Mapping convention (used everywhere in the package):

    bit 0  ->  symbol +1
    bit 1  ->  symbol -1          i.e.  x = 1 - 2c,   E_s = 1

Log-likelihood ratio convention:

    LLR(c) = ln P(c = 0 | y) / P(c = 1 | y)      (positive  => bit 0 more likely)

For y = x + n with n ~ N(0, sigma^2) and equiprobable bits this gives
LLR = 2 y / sigma^2.
"""
from __future__ import annotations

import numpy as np


def bpsk_modulate(bits: np.ndarray) -> np.ndarray:
    return 1.0 - 2.0 * np.asarray(bits, dtype=np.float64)


def bpsk_hard_decision(y: np.ndarray) -> np.ndarray:
    """Minimum-distance (= ML) symbol-by-symbol decision. Ties (y == 0) -> 0."""
    return (np.asarray(y) < 0).astype(np.uint8)


def bpsk_llr(y: np.ndarray, sigma2: float) -> np.ndarray:
    """Channel LLRs for BPSK over AWGN with noise variance ``sigma2``."""
    return 2.0 * np.asarray(y, dtype=np.float64) / sigma2


def bsc_llr(r: np.ndarray, p: float) -> np.ndarray:
    """Channel LLRs for hard bits observed through a BSC(p)."""
    p = float(np.clip(p, 1e-12, 0.5))
    mag = np.log((1.0 - p) / p)
    return mag * (1.0 - 2.0 * np.asarray(r, dtype=np.float64))
