"""Information-theoretic limits: capacities, Shannon limits and finite-length bounds.

Notation
--------
* ``snr``   : P / sigma^2 per real dimension (for BPSK with E_s = 1: snr = 2 E_s/N0)
* ``R``     : code rate in information bits per (binary) channel use
* Eb/N0     : energy per *information* bit over noise PSD; E_s/N0 = R Eb/N0

Main results implemented here
-----------------------------
BSC(p)          C = 1 - H2(p)
AWGN, Gaussian  C = 1/2 log2(1 + snr)                    (Shannon-Hartley per dimension)
Shannon limit   R <= C  =>  Eb/N0 >= (2^{2R} - 1) / (2R) -> ln 2 = -1.59 dB as R -> 0
BI-AWGN         C = 1 - E[log2(1 + e^{-L})],  L ~ N(2/sigma^2, 4/sigma^2)   (BPSK input)
Hard decisions  BPSK + sign detector = BSC with p = Q(sqrt(2 R Eb/N0))
Lossy target    allowing bit error rate Pb, reliable transmission needs R (1 - H2(Pb)) <= C
Normal approx.  log2 M*(n, eps) ~= nC - sqrt(nV) Q^{-1}(eps) + 1/2 log2 n   (Polyanskiy et al. 2010)
"""
from __future__ import annotations

import numpy as np
from scipy import integrate, optimize, special

LN2 = np.log(2.0)


# ----------------------------------------------------------------------------- basics
def h2(p):
    """Binary entropy function in bits (vectorised, H2(0) = H2(1) = 0)."""
    p = np.asarray(p, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = -p * np.log2(p) - (1.0 - p) * np.log2(1.0 - p)
    return np.where((p <= 0.0) | (p >= 1.0), 0.0, out)


def h2_inv(h: float) -> float:
    """Inverse of H2 on [0, 1/2]."""
    if h <= 0.0:
        return 0.0
    if h >= 1.0:
        return 0.5
    return optimize.brentq(lambda p: float(h2(p)) - h, 1e-300, 0.5, xtol=1e-15)


def q_func(x):
    """Gaussian tail function Q(x) = P(N(0,1) > x)."""
    return 0.5 * special.erfc(np.asarray(x, dtype=np.float64) / np.sqrt(2.0))


def q_inv(eps):
    return np.sqrt(2.0) * special.erfcinv(2.0 * np.asarray(eps, dtype=np.float64))


def db(x):
    return 10.0 * np.log10(x)


def undb(x_db):
    return 10.0 ** (np.asarray(x_db, dtype=np.float64) / 10.0)


# ----------------------------------------------------------------------------- BSC
def bsc_capacity(p):
    """C_BSC(p) = 1 - H2(p) bits per channel use."""
    return 1.0 - h2(p)


def bsc_max_crossover(rate: float) -> float:
    """Largest p (< 1/2) for which a rate-R code can be reliable: 1 - H2(p) = R."""
    return h2_inv(1.0 - rate)


def bsc_dispersion(p: float) -> float:
    """Channel dispersion V of the BSC in bits^2."""
    if p <= 0.0 or p >= 0.5:
        return 0.0
    return p * (1.0 - p) * np.log2((1.0 - p) / p) ** 2


# ----------------------------------------------------------------------------- AWGN
def awgn_capacity(snr):
    """Gaussian-input capacity of the real AWGN channel, bits per real dimension."""
    return 0.5 * np.log2(1.0 + np.asarray(snr, dtype=np.float64))


def shannon_limit_ebn0(rate):
    """Minimum Eb/N0 (linear) for reliable communication at rate R over the real AWGN channel."""
    rate = np.asarray(rate, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = (2.0 ** (2.0 * rate) - 1.0) / (2.0 * rate)
    return np.where(rate <= 0, LN2, out)


def shannon_limit_ebn0_db(rate):
    return db(shannon_limit_ebn0(rate))


ULTIMATE_SHANNON_LIMIT_DB = float(db(LN2))  # -1.5917 dB


def snr_from_ebn0(ebn0_db, rate):
    """Per-dimension SNR P/sigma^2 = 2 R Eb/N0 for BPSK."""
    return 2.0 * rate * undb(ebn0_db)


# ----------------------------------------------------------------------------- BI-AWGN (BPSK input)
def _llr_expectation(func, sigma2: float) -> float:
    """E[func(L)] where L = 2y/sigma^2, y = 1 + N(0, sigma^2) (i.e. given x = +1)."""
    mu = 2.0 / sigma2
    sd = np.sqrt(2.0 * mu)

    def integrand(z):
        return func(mu + sd * z) * np.exp(-0.5 * z * z) / np.sqrt(2.0 * np.pi)

    val, _ = integrate.quad(integrand, -12.0, 12.0, limit=200, epsabs=1e-12, epsrel=1e-10)
    return val


def _info_density_bits(llr):
    """Information density i(x; y) in bits for the BI-AWGN channel given x = +1."""
    return 1.0 - np.logaddexp(0.0, -llr) / LN2


def biawgn_capacity_sigma2(sigma2: float) -> float:
    """Capacity (bits/channel use) of BPSK over real AWGN with noise variance sigma^2."""
    return _llr_expectation(_info_density_bits, sigma2)


def biawgn_capacity(snr):
    """BI-AWGN capacity as a function of per-dimension SNR = 1/sigma^2."""
    snr = np.atleast_1d(np.asarray(snr, dtype=np.float64))
    out = np.array([biawgn_capacity_sigma2(1.0 / s) for s in snr])
    return out if out.size > 1 else float(out[0])


def biawgn_dispersion_sigma2(sigma2: float) -> float:
    c = biawgn_capacity_sigma2(sigma2)
    second = _llr_expectation(lambda l: _info_density_bits(l) ** 2, sigma2)
    return max(second - c * c, 0.0)


def hard_bpsk_capacity(snr):
    """Capacity after hard decisions: BSC with p = Q(sqrt(snr)) (snr = 2 Es/N0)."""
    p = q_func(np.sqrt(np.asarray(snr, dtype=np.float64)))
    return bsc_capacity(p)


def _solve_ebn0_db(func, lo=-3.0, hi=20.0) -> float:
    """Find Eb/N0 [dB] at which the monotone ``func(ebn0_db)`` crosses zero."""
    return optimize.brentq(func, lo, hi, xtol=1e-6)


def min_ebn0_db(rate: float, channel: str = "gaussian", ber: float = 0.0) -> float:
    """Minimum Eb/N0 [dB] for rate R, optionally allowing a residual bit error rate.

    channel: 'gaussian' (unconstrained input), 'bpsk' (soft BPSK), 'hard' (BPSK + hard decisions)
    ber    : tolerated BER Pb; by the rate-distortion / source-channel separation argument
             the condition becomes R (1 - H2(Pb)) <= C.
    """
    eff_rate = rate * (1.0 - float(h2(ber)))
    if channel == "gaussian":
        return float(shannon_limit_ebn0_db(eff_rate)) if ber == 0.0 else _solve_ebn0_db(
            lambda e: float(awgn_capacity(snr_from_ebn0(e, rate))) - eff_rate, lo=-10.0)
    if channel == "bpsk":
        return _solve_ebn0_db(
            lambda e: biawgn_capacity_sigma2(1.0 / float(snr_from_ebn0(e, rate))) - eff_rate, lo=-10.0)
    if channel == "hard":
        return _solve_ebn0_db(
            lambda e: float(hard_bpsk_capacity(snr_from_ebn0(e, rate))) - eff_rate, lo=-10.0)
    raise ValueError(f"unknown channel {channel!r}")


def shannon_ber_bound(rate: float, ebn0_db, channel: str = "gaussian"):
    """Smallest BER any rate-R code can achieve at the given Eb/N0 (rate-distortion bound).

    Solves R (1 - H2(Pb)) = C(Eb/N0) for Pb; returns 0 above the error-free Shannon limit.
    """
    ebn0_db = np.atleast_1d(np.asarray(ebn0_db, dtype=np.float64))
    out = np.zeros_like(ebn0_db)
    for i, e in enumerate(ebn0_db):
        snr = float(snr_from_ebn0(e, rate))
        if channel == "gaussian":
            c = float(awgn_capacity(snr))
        elif channel == "bpsk":
            c = biawgn_capacity_sigma2(1.0 / snr)
        else:
            c = float(hard_bpsk_capacity(snr))
        if c >= rate:
            out[i] = 0.0
        else:
            out[i] = h2_inv(1.0 - c / rate)
    return out


# ----------------------------------------------------------------------------- finite blocklength
def normal_approx_fer_biawgn(n: int, k: int, ebn0_db) -> np.ndarray:
    """Normal approximation of the best achievable FER for an (n, k) code, soft BPSK.

    eps ~= Q( (n C - k + 1/2 log2 n) / sqrt(n V) )
    """
    ebn0_db = np.atleast_1d(np.asarray(ebn0_db, dtype=np.float64))
    rate = k / n
    out = np.empty_like(ebn0_db)
    for i, e in enumerate(ebn0_db):
        sigma2 = 1.0 / float(snr_from_ebn0(e, rate))
        c = biawgn_capacity_sigma2(sigma2)
        v = biawgn_dispersion_sigma2(sigma2)
        out[i] = q_func((n * c - k + 0.5 * np.log2(n)) / np.sqrt(n * v))
    return out


def normal_approx_fer_bsc(n: int, k: int, p) -> np.ndarray:
    p = np.atleast_1d(np.asarray(p, dtype=np.float64))
    c = bsc_capacity(p)
    v = np.array([bsc_dispersion(pi) for pi in p])
    with np.errstate(divide="ignore"):
        return q_func((n * c - k + 0.5 * np.log2(n)) / np.sqrt(n * v))


def normal_approx_min_ebn0_db(n: int, k: int, fer: float) -> float:
    """Eb/N0 [dB] at which the normal approximation predicts the target FER (soft BPSK)."""
    def f(e):
        return float(np.log10(fer) - np.log10(max(normal_approx_fer_biawgn(n, k, e)[0], 1e-300)))

    return _solve_ebn0_db(f, lo=-2.0, hi=15.0)
