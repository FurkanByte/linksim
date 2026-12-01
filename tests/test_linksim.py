"""Unit tests: run with  `python -m pytest -q`  from the project root."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from linksim import capacity as C  # noqa: E402
from linksim import theory as T  # noqa: E402
from linksim.channels import AWGN, BSC, awgn_sigma2  # noqa: E402
from linksim.codes import (ConvolutionalCode, HammingCode, LDPCCode, RepetitionCode,  # noqa: E402
                           UncodedCode, gf2_matmul)
from linksim.link import CommunicationLink  # noqa: E402
from linksim.registry import CODES, get_code  # noqa: E402
from linksim.simulate import simulate_point  # noqa: E402
from linksim.source import (bits_to_image, bits_to_text, image_to_bits, make_test_image,  # noqa: E402
                            text_to_bits)

RNG = np.random.default_rng(12345)


# ----------------------------------------------------------------------------- source
def test_text_roundtrip():
    msg = "Information theory - Shannon 1948 ✓"
    assert bits_to_text(text_to_bits(msg), printable_only=False) == msg


def test_image_roundtrip():
    img = make_test_image(32)
    bits, shape = image_to_bits(img)
    assert np.array_equal(bits_to_image(bits, shape), img)


# ----------------------------------------------------------------------------- codes
@pytest.mark.parametrize("key", sorted(CODES))
def test_noiseless_roundtrip(key):
    code = get_code(key)
    u = RNG.integers(0, 2, size=(20, code.k), dtype=np.uint8)
    c = code.encode(u)
    assert c.shape == (20, code.n)
    assert np.array_equal(code.decode_hard(c), u)
    assert np.array_equal(code.decode_soft(5.0 * (1.0 - 2.0 * c)), u)


@pytest.mark.parametrize("m", [3, 4, 5])
def test_hamming_structure(m):
    code = HammingCode(m)
    assert code.n == 2 ** m - 1 and code.k == 2 ** m - 1 - m
    assert not gf2_matmul(code.G, code.H.T).any()          # G H^T = 0
    cols = {tuple(c) for c in code.H.T}
    assert len(cols) == code.n and (0,) * m not in cols    # all distinct, non-zero


def test_hamming74_weight_distribution_and_perfect():
    code = HammingCode(3)
    assert list(code.weight_distribution) == [1, 0, 0, 7, 7, 0, 0, 1]
    assert code.dmin == 3
    # perfect code: 2^k * (1 + n) == 2^n
    assert 2 ** code.k * (1 + code.n) == 2 ** code.n


@pytest.mark.parametrize("m", [3, 4])
def test_hamming_corrects_every_single_error(m):
    code = HammingCode(m)
    u = code.messages
    c = code.encode(u)
    for j in range(code.n):
        r = c.copy()
        r[:, j] ^= 1
        assert np.array_equal(code.decode_hard(r), u)


def test_hamming_syndrome_equals_ml_hard():
    code = HammingCode(3)
    r = RNG.integers(0, 2, size=(500, 7), dtype=np.uint8)
    # syndrome decoding is ML (min distance) because the code is perfect
    ml = super(HammingCode, code).decode_hard(r)
    assert np.array_equal(code.decode_hard(r), ml)


def test_repetition_majority():
    code = RepetitionCode(5)
    r = np.array([[1, 1, 0, 0, 1], [0, 0, 1, 0, 1], [1, 1, 1, 1, 1]], dtype=np.uint8)
    assert code.decode_hard(r).ravel().tolist() == [1, 0, 1]


def test_convolutional_free_distance_and_burst():
    k3 = ConvolutionalCode((0o7, 0o5), L=50)
    k7 = ConvolutionalCode((0o171, 0o133), L=50)
    assert k3.free_distance == 5 and k7.free_distance == 10
    u = RNG.integers(0, 2, size=(10, 50), dtype=np.uint8)
    c = k7.encode(u)
    r = c.copy()
    r[:, [10, 40, 70]] ^= 1         # 3 well separated errors are always corrected (t = 4)
    assert np.array_equal(k7.decode_hard(r), u)


def test_ldpc_structure():
    code = LDPCCode(n=240, dv=3, dc=6, seed=1)
    assert set(code.H.sum(axis=0)) == {3} and set(code.H.sum(axis=1)) == {6}
    hth = code.H.T.astype(int) @ code.H.astype(int)
    np.fill_diagonal(hth, 0)
    assert hth.max() <= 1           # no 4-cycles
    u = RNG.integers(0, 2, size=(8, code.k), dtype=np.uint8)
    assert code.syndrome_ok(code.encode(u)).all()


def test_ldpc_corrects_noise():
    code = get_code("ldpc")
    res = simulate_point(code, "awgn", 3.0, "soft", max_bits=50_000, min_bit_errors=10**9, seed=3)
    assert res.ber < 1e-3


# ----------------------------------------------------------------------------- channels
def test_bsc_flip_rate():
    ch = BSC(0.1)
    out = ch.transmit(np.zeros(200_000, np.uint8), RNG)
    assert abs(out.mean() - 0.1) < 0.003


def test_awgn_noise_variance():
    ch = AWGN(3.0)
    y = ch.transmit(np.zeros(200_000), 0.5, RNG)
    assert abs(y.var() / awgn_sigma2(3.0, 0.5) - 1.0) < 0.02


# ----------------------------------------------------------------------------- capacity
def test_capacity_values():
    assert C.bsc_capacity(0.0) == pytest.approx(1.0)
    assert C.bsc_capacity(0.5) == pytest.approx(0.0)
    assert C.bsc_capacity(0.11) == pytest.approx(0.5, abs=1e-3)
    assert C.ULTIMATE_SHANNON_LIMIT_DB == pytest.approx(-1.5917, abs=1e-3)
    assert C.min_ebn0_db(0.5) == pytest.approx(0.0, abs=1e-6)          # (2^1-1)/1 = 1
    assert C.min_ebn0_db(0.5, "bpsk") == pytest.approx(0.187, abs=0.01)
    assert C.min_ebn0_db(0.5, "hard") == pytest.approx(1.77, abs=0.03)
    assert C.min_ebn0_db(1e-4, "hard") == pytest.approx(10 * np.log10(np.pi / 2 * np.log(2)), abs=0.02)


def test_biawgn_below_gaussian():
    for snr in [0.1, 1.0, 10.0]:
        assert C.biawgn_capacity(snr) <= C.awgn_capacity(snr) + 1e-9
        assert C.hard_bpsk_capacity(snr) <= C.biawgn_capacity(snr) + 1e-9


# ----------------------------------------------------------------------------- theory vs simulation
def test_uncoded_simulation_matches_q_function():
    res = simulate_point(UncodedCode(4), "awgn", 4.0, "soft", min_bit_errors=2000, seed=1)
    assert res.ber == pytest.approx(float(T.ber_uncoded_bpsk(4.0)), rel=0.08)


def test_exact_bsc_enumeration_matches_closed_form():
    p = np.array([0.01, 0.05, 0.1])
    _, fer = T.exact_bsc_performance(HammingCode(3), p)
    assert np.allclose(fer, T.hamming_fer_bsc(7, p))
    ber, _ = T.exact_bsc_performance(RepetitionCode(3), p)
    assert np.allclose(ber, T.repetition_bsc_error(3, p))


def test_hamming_bsc_simulation_matches_exact():
    code = HammingCode(3)
    res = simulate_point(code, "bsc", 0.03, "hard", min_bit_errors=3000, seed=2)
    ber, fer = T.exact_bsc_performance(code, 0.03)
    assert res.ber == pytest.approx(ber[0], rel=0.06)
    assert res.fer == pytest.approx(fer[0], rel=0.06)


def test_link_end_to_end_text():
    msg = "Hello, Shannon!"
    link = CommunicationLink(HammingCode(3), AWGN(12.0), decoding="soft")
    rep = link.send(text_to_bits(msg), np.random.default_rng(0))
    assert bits_to_text(rep.decoded) == msg
    assert rep.ber == 0.0
