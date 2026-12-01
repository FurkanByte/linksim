"""Source module: produce binary message streams and convert them back.

Supported sources
-----------------
* i.i.d. uniform random bits (the standard Monte-Carlo source, entropy 1 bit/bit)
* UTF-8 text  <->  bits
* arbitrary files  <->  bits
* 8-bit grayscale images  <->  bits (used by the visual demo)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


def random_bits(n_bits: int, rng: np.random.Generator) -> np.ndarray:
    """Return ``n_bits`` i.i.d. Bernoulli(1/2) bits as a uint8 array."""
    return rng.integers(0, 2, size=n_bits, dtype=np.uint8)


# ----------------------------------------------------------------------------- text
def text_to_bits(text: str) -> np.ndarray:
    """Encode text as UTF-8 and unpack every byte into 8 bits (MSB first)."""
    data = np.frombuffer(text.encode("utf-8"), dtype=np.uint8)
    return np.unpackbits(data)


def bits_to_bytes(bits: np.ndarray) -> bytes:
    bits = np.asarray(bits, dtype=np.uint8)
    bits = bits[: len(bits) - len(bits) % 8]
    return np.packbits(bits).tobytes()


def bits_to_text(bits: np.ndarray, printable_only: bool = True) -> str:
    """Inverse of :func:`text_to_bits`.

    Corrupted bytes may not be valid UTF-8; they are replaced so that the
    result can always be printed. With ``printable_only`` every non-printable
    ASCII byte is shown as a middle dot, which makes bit errors visible.
    """
    raw = bits_to_bytes(bits)
    if not printable_only:
        return raw.decode("utf-8", errors="replace")
    text = raw.decode("utf-8", errors="replace")
    return "".join(ch if (ch.isprintable() or ch in "\n\t") and ch != "�" else "·"
                   for ch in text)


# ----------------------------------------------------------------------------- files
def file_to_bits(path: str | Path) -> np.ndarray:
    data = np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
    return np.unpackbits(data)


def bits_to_file(bits: np.ndarray, path: str | Path) -> None:
    Path(path).write_bytes(bits_to_bytes(bits))


# ----------------------------------------------------------------------------- images
def image_to_bits(image: np.ndarray) -> tuple[np.ndarray, tuple[int, ...]]:
    """Flatten an 8-bit image into a bit stream. Returns (bits, shape)."""
    img = np.asarray(image, dtype=np.uint8)
    return np.unpackbits(img.ravel()), img.shape


def bits_to_image(bits: np.ndarray, shape: tuple[int, ...]) -> np.ndarray:
    n_bytes = int(np.prod(shape))
    data = np.packbits(np.asarray(bits[: 8 * n_bytes], dtype=np.uint8))
    return data.reshape(shape)


def make_test_image(size: int = 128) -> np.ndarray:
    """A synthetic 8-bit grayscale test image (no external file needed).

    It contains smooth gradients, sharp edges and fine stripes so that both
    isolated bit errors (salt & pepper noise) and burst errors are visible.
    """
    y, x = np.mgrid[0:size, 0:size] / (size - 1)
    img = 0.55 * x + 0.25 * y                                    # smooth gradient
    r = np.hypot(x - 0.32, y - 0.35)
    img = np.where(r < 0.22, 0.95, img)                          # bright disc
    img = np.where(r < 0.12, 0.10, img)                          # dark core (ring)
    box = (x > 0.58) & (x < 0.9) & (y > 0.55) & (y < 0.88)
    img = np.where(box, 0.15 + 0.7 * ((np.floor(x * 40) % 2) == 0), img)  # stripes
    tri = (y > 0.62) & (x < 0.45) & (x > 0.08) & (y - 0.62 > (0.45 - x) * 0.0) & (x - 0.08 > (y - 0.62) * 1.2)
    img = np.where(tri, 0.75, img)
    return np.clip(img * 255.0, 0, 255).astype(np.uint8)
