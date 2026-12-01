"""End-to-end link: Source -> Encoder -> (BPSK) -> Channel -> (Demod) -> Decoder -> Sink.

This is the "readable" pipeline used by the demos. The Monte-Carlo engine in
:mod:`linksim.simulate` runs exactly the same steps, only on many frames at once.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .channels import AWGN, BSC
from .codes import BlockCode
from .modulation import bpsk_hard_decision, bpsk_llr, bpsk_modulate
from .theory import crossover_from_ebn0


@dataclass
class Transmitter:
    code: BlockCode

    def transmit(self, bits: np.ndarray, modulate: bool) -> tuple[np.ndarray, np.ndarray, int]:
        """Returns (code bits, channel input, number of padding bits)."""
        coded, n_pad = self.code.encode_stream(bits)
        x = bpsk_modulate(coded) if modulate else coded
        return coded, x, n_pad


@dataclass
class Receiver:
    code: BlockCode
    decoding: str = "soft"          # 'hard' or 'soft'

    def receive(self, y: np.ndarray, channel, rate: float) -> np.ndarray:
        code = self.code
        if isinstance(channel, BSC):
            return code.decode_hard(y.reshape(-1, code.n), p=channel.p).ravel()
        if self.decoding == "hard":
            p = float(crossover_from_ebn0(channel.ebn0_db, rate))
            r = bpsk_hard_decision(y).reshape(-1, code.n)
            return code.decode_hard(r, p=p).ravel()
        llr = bpsk_llr(y, channel.sigma2(rate)).reshape(-1, code.n)
        return code.decode_soft(llr).ravel()


@dataclass
class LinkReport:
    sent: np.ndarray
    decoded: np.ndarray
    channel_bits_in: np.ndarray
    channel_bits_out: np.ndarray       # hard decisions at the channel output (before decoding)
    k: int
    info: dict = field(default_factory=dict)

    @property
    def raw_ber(self) -> float:
        """Bit error rate of the channel itself (on code bits, before decoding)."""
        return float(np.mean(self.channel_bits_in != self.channel_bits_out))

    @property
    def bit_errors(self) -> int:
        return int(np.sum(self.sent != self.decoded))

    @property
    def ber(self) -> float:
        return self.bit_errors / len(self.sent)

    @property
    def fer(self) -> float:
        n = len(self.sent) // self.k * self.k
        if n == 0:
            return float(self.bit_errors > 0)
        e = (self.sent[:n] != self.decoded[:n]).reshape(-1, self.k)
        return float(e.any(axis=1).mean())


class CommunicationLink:
    """A configurable point-to-point link.

    >>> link = CommunicationLink(HammingCode(3), AWGN(ebn0_db=4.0), decoding="soft")
    >>> report = link.send(bits, rng)
    """

    def __init__(self, code: BlockCode, channel, decoding: str = "soft"):
        self.code = code
        self.channel = channel
        self.decoding = "hard" if isinstance(channel, BSC) else decoding
        self.tx = Transmitter(code)
        self.rx = Receiver(code, self.decoding)

    def send(self, bits: np.ndarray, rng: np.random.Generator) -> LinkReport:
        bits = np.asarray(bits, dtype=np.uint8).ravel()
        rate = self.code.rate
        if isinstance(self.channel, BSC):
            coded, x, n_pad = self.tx.transmit(bits, modulate=False)
            y = self.channel.transmit(x, rng)
            hard_out = y
        elif isinstance(self.channel, AWGN):
            coded, x, n_pad = self.tx.transmit(bits, modulate=True)
            y = self.channel.transmit(x, rate, rng)
            hard_out = bpsk_hard_decision(y)
        else:
            raise TypeError("unknown channel")
        decoded = self.rx.receive(y, self.channel, rate)
        decoded = decoded[: len(bits)]
        return LinkReport(bits, decoded, coded, hard_out, self.code.k,
                          info={"code": self.code.name, "channel": self.channel.describe(),
                                "decoding": self.decoding, "rate": rate, "padding": n_pad})
