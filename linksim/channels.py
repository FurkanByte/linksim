"""Channel models: Binary Symmetric Channel and AWGN.

Eb/N0 normalisation (important!)
--------------------------------
BPSK symbols have energy E_s = 1 per real dimension. A code of rate R spends
E_s = R * E_b per coded bit, so for a given *information* bit energy E_b

    E_s / N0 = R * E_b / N0,         sigma^2 = N0 / 2 = 1 / (2 R E_b/N0).

Forgetting the factor R makes coded systems look ~10 log10(1/R) dB better than
they are; with it, codes are compared fairly against each other and against
the Shannon limit, which is also stated per information bit.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import capacity


def db_to_lin(x_db):
    return 10.0 ** (np.asarray(x_db, dtype=np.float64) / 10.0)


def lin_to_db(x):
    return 10.0 * np.log10(x)


def awgn_sigma2(ebn0_db: float, rate: float) -> float:
    """Per-dimension noise variance for BPSK (E_s = 1) at a given Eb/N0 and code rate."""
    return 1.0 / (2.0 * rate * float(db_to_lin(ebn0_db)))


@dataclass
class BSC:
    """Binary symmetric channel: every bit is flipped independently with probability p."""

    p: float
    kind: str = "bsc"

    def __post_init__(self):
        if not 0.0 <= self.p <= 1.0:
            raise ValueError("crossover probability must be in [0, 1]")

    def transmit(self, bits: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        bits = np.asarray(bits, dtype=np.uint8)
        flips = rng.random(bits.shape) < self.p
        return bits ^ flips.astype(np.uint8)

    @property
    def capacity(self) -> float:
        """C = 1 - H2(p) bits per channel use."""
        return float(capacity.bsc_capacity(self.p))

    def describe(self) -> str:
        return f"BSC(p={self.p:g})"


@dataclass
class AWGN:
    """Real AWGN channel for BPSK symbols, parameterised by Eb/N0 [dB].

    The code rate is needed to translate Eb/N0 into a noise variance; it is
    supplied by the link (or explicitly) at transmission time.
    """

    ebn0_db: float
    kind: str = "awgn"

    def sigma2(self, rate: float) -> float:
        return awgn_sigma2(self.ebn0_db, rate)

    def esn0(self, rate: float) -> float:
        """Linear SNR per coded symbol, E_s/N0 = R Eb/N0."""
        return rate * float(db_to_lin(self.ebn0_db))

    def transmit(self, symbols: np.ndarray, rate: float, rng: np.random.Generator) -> np.ndarray:
        sigma = np.sqrt(self.sigma2(rate))
        return symbols + sigma * rng.standard_normal(np.shape(symbols))

    def capacity(self, rate: float) -> float:
        """Gaussian-input capacity per real channel use at this operating point."""
        return float(capacity.awgn_capacity(2.0 * self.esn0(rate)))

    def describe(self) -> str:
        return f"AWGN(Eb/N0={self.ebn0_db:g} dB)"
