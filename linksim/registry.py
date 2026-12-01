"""Named code configurations shared by experiments, demos and tests."""
from __future__ import annotations

from functools import lru_cache

from .codes import (BlockCode, ConvolutionalCode, HammingCode, LDPCCode, RepetitionCode,
                    UncodedCode)

CODES = {
    "uncoded":     lambda: UncodedCode(4),
    "rep3":        lambda: RepetitionCode(3),
    "rep5":        lambda: RepetitionCode(5),
    "hamming74":   lambda: HammingCode(3),
    "hamming1511": lambda: HammingCode(4),
    "conv_k3":     lambda: ConvolutionalCode((0o7, 0o5), L=500, name="Conv K=3 (7,5)"),
    "conv_k7":     lambda: ConvolutionalCode((0o171, 0o133), L=500, name="Conv K=7 (171,133)"),
    "ldpc":        lambda: LDPCCode(n=1008, dv=3, dc=6, seed=2024, name="LDPC (1008, 3/6)"),
}

LABELS = {
    "uncoded": "Uncoded BPSK",
    "rep3": "Repetition (3,1)",
    "rep5": "Repetition (5,1)",
    "hamming74": "Hamming (7,4)",
    "hamming1511": "Hamming (15,11)",
    "conv_k3": "Conv. K=3 (7,5)",
    "conv_k7": "Conv. K=7 (171,133)",
    "ldpc": "LDPC n=1008 (3,6)",
}


@lru_cache(maxsize=None)
def get_code(key: str) -> BlockCode:
    """Return a (cached) instance of a named code."""
    try:
        return CODES[key]()
    except KeyError as exc:
        raise KeyError(f"unknown code {key!r}; choose from {sorted(CODES)}") from exc
