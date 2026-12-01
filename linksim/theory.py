"""Closed-form / exact performance expressions used to validate the simulator."""
from __future__ import annotations

from math import comb

import numpy as np

from .capacity import q_func, undb
from .codes import LinearBlockCode


def ber_uncoded_bpsk(ebn0_db):
    """P_b = Q(sqrt(2 Eb/N0)) for uncoded BPSK on AWGN."""
    return q_func(np.sqrt(2.0 * undb(ebn0_db)))


def crossover_from_ebn0(ebn0_db, rate: float):
    """Equivalent BSC crossover of hard-decided BPSK: p = Q(sqrt(2 R Eb/N0))."""
    return q_func(np.sqrt(2.0 * rate * undb(ebn0_db)))


def repetition_bsc_error(n: int, p):
    """Exact majority-vote error probability of the (n,1) repetition code on BSC(p)."""
    p = np.asarray(p, dtype=np.float64)
    t = n // 2
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(t + 1, n + 1))


def hamming_fer_bsc(n: int, p):
    """Exact block error rate of a single-error-correcting perfect code: 1 - (1-p)^n - n p (1-p)^(n-1)."""
    p = np.asarray(p, dtype=np.float64)
    return 1.0 - (1 - p) ** n - n * p * (1 - p) ** (n - 1)


def exact_bsc_performance(code: LinearBlockCode, p):
    """Exact (BER, FER) of ``code.decode_hard`` on BSC(p) by enumerating all 2^n error patterns.

    Valid for decoders whose decision depends only on the error pattern
    (syndrome / majority decoders of linear codes), so the all-zero codeword
    may be assumed. Feasible for n <= ~20.
    """
    if code.n > 20:
        raise ValueError("enumeration only for short codes")
    patterns = ((np.arange(2 ** code.n)[:, None] >> np.arange(code.n - 1, -1, -1)) & 1).astype(np.uint8)
    u_hat = code.decode_hard(patterns)              # transmitted message = all zeros
    bit_err = u_hat.sum(axis=1) / code.k            # fraction of wrong info bits per pattern
    frame_err = u_hat.any(axis=1).astype(np.float64)
    w = patterns.sum(axis=1)
    p = np.atleast_1d(np.asarray(p, dtype=np.float64))
    prob = p[:, None] ** w[None, :] * (1 - p[:, None]) ** (code.n - w[None, :])   # (P, 2^n)
    return prob @ bit_err, prob @ frame_err


def union_bound_soft(code: LinearBlockCode, ebn0_db):
    """Union bounds for soft ML decoding on AWGN:

    P_b <= sum_d B_d Q(sqrt(2 d R Eb/N0)),   P_F <= sum_d A_d Q(sqrt(2 d R Eb/N0)).
    """
    ebn0 = undb(np.atleast_1d(ebn0_db))
    d = np.arange(code.n + 1)
    A = code.weight_distribution.astype(np.float64)
    B = code.info_weight_distribution
    A[0] = 0.0
    B = B.copy(); B[0] = 0.0
    q = q_func(np.sqrt(2.0 * d[None, :] * code.rate * ebn0[:, None]))
    return q @ B, q @ A


def coding_gain_asymptotic_db(code: LinearBlockCode, soft: bool = True) -> float:
    """Asymptotic coding gain: 10 log10(R d_min) (soft) or 10 log10(R (t+1)) (hard)."""
    if soft:
        return 10 * np.log10(code.rate * code.dmin)
    t = (code.dmin - 1) // 2
    return 10 * np.log10(code.rate * (t + 1))
