"""linksim: an end-to-end digital communication link simulator.

Source -> Channel encoder -> BPSK -> {BSC, AWGN} -> Demodulator -> Decoder -> BER/FER,
compared against Shannon capacity limits.
"""
from .channels import AWGN, BSC, awgn_sigma2
from .codes import (ConvolutionalCode, HammingCode, LDPCCode, LinearBlockCode,
                    RepetitionCode, UncodedCode)
from .link import CommunicationLink
from .registry import CODES, get_code
from .simulate import SimResult, simulate_point, sweep

__all__ = [
    "AWGN", "BSC", "awgn_sigma2", "ConvolutionalCode", "HammingCode", "LDPCCode",
    "LinearBlockCode", "RepetitionCode", "UncodedCode", "CommunicationLink", "CODES",
    "get_code", "SimResult", "simulate_point", "sweep",
]
