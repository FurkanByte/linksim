"""Error-correcting codes with hard- and soft-decision decoders.

Every code is presented as a *block code*: ``encode`` maps an array of messages
with shape (F, k) to codewords with shape (F, n), where F is the number of frames
processed in parallel (vectorisation is what makes Monte-Carlo fast in NumPy).

Decoder interface
-----------------
``decode_hard(r, p=None)``  r: (F, n) received hard bits. ``p`` is the BSC crossover
                            probability (only needed by iterative decoders).
``decode_soft(llr)``        llr: (F, n) channel LLRs, LLR = ln P(c=0|y)/P(c=1|y).
Both return the estimated messages, shape (F, k), dtype uint8.

Implemented codes
-----------------
* :class:`UncodedCode`            reference system (n = k)
* :class:`RepetitionCode`         (n, 1), majority / LLR-sum decoding
* :class:`HammingCode`            (2^m - 1, 2^m - 1 - m), syndrome decoding + soft ML
* :class:`LinearBlockCode`        generic (n, k) linear code, exhaustive ML decoders
* :class:`ConvolutionalCode`      rate-1/2 feed-forward, zero-terminated, Viterbi (extension)
* :class:`LDPCCode`               regular Gallager LDPC, belief propagation (extension)
"""
from __future__ import annotations

from functools import cached_property

import numpy as np

from .modulation import bsc_llr

# ============================================================================ helpers


def gf2_matmul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Matrix product over GF(2)."""
    return ((np.asarray(a, dtype=np.int64) @ np.asarray(b, dtype=np.int64)) & 1).astype(np.uint8)


def gf2_rref(m: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """Reduced row-echelon form over GF(2). Returns (R without zero rows, pivot columns)."""
    m = np.array(m, dtype=np.uint8) & 1
    rows, cols = m.shape
    pivots: list[int] = []
    r = 0
    for c in range(cols):
        if r == rows:
            break
        nz = np.flatnonzero(m[r:, c])
        if nz.size == 0:
            continue
        p = r + nz[0]
        if p != r:
            m[[r, p]] = m[[p, r]]
        ones = np.flatnonzero(m[:, c])
        ones = ones[ones != r]
        m[ones] ^= m[r]
        pivots.append(c)
        r += 1
    return m[:r], pivots


def int_to_bits(values: np.ndarray, width: int) -> np.ndarray:
    """Integers -> rows of bits, MSB first."""
    shifts = np.arange(width - 1, -1, -1)
    return ((np.asarray(values)[:, None] >> shifts) & 1).astype(np.uint8)


# ============================================================================ base classes


class BlockCode:
    name: str = "code"
    n: int
    k: int

    @property
    def rate(self) -> float:
        return self.k / self.n

    def encode(self, u: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def decode_hard(self, r: np.ndarray, p: float | None = None) -> np.ndarray:
        raise NotImplementedError

    def decode_soft(self, llr: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    # -- stream helpers (used by the demos: arbitrary-length bit streams) -------------
    def encode_stream(self, bits: np.ndarray) -> tuple[np.ndarray, int]:
        """Pad ``bits`` with zeros to a multiple of k, encode. Returns (code bits, n_pad)."""
        bits = np.asarray(bits, dtype=np.uint8).ravel()
        n_pad = (-len(bits)) % self.k
        u = np.concatenate([bits, np.zeros(n_pad, np.uint8)]).reshape(-1, self.k)
        return self.encode(u).ravel(), n_pad

    def __repr__(self) -> str:
        return f"{self.name} (n={self.n}, k={self.k}, R={self.rate:.3f})"


class LinearBlockCode(BlockCode):
    """Generic binary linear block code defined by a k x n generator matrix.

    Decoding is *exhaustive maximum likelihood* over the 2^k codewords:
      * hard: minimum Hamming distance  (= ML on a BSC with p < 1/2)
      * soft: maximum correlation  sum_i llr_i (1 - 2 c_i)  (= ML on AWGN)
    Feasible for k <= ~12; subclasses provide fast algebraic decoders.
    """

    MAX_ML_K = 12

    def __init__(self, G: np.ndarray, H: np.ndarray | None = None, name: str | None = None):
        self.G = np.asarray(G, dtype=np.uint8) & 1
        self.k, self.n = self.G.shape
        self.H = None if H is None else np.asarray(H, dtype=np.uint8) & 1
        self.name = name or f"Linear({self.n},{self.k})"

    def encode(self, u: np.ndarray) -> np.ndarray:
        return gf2_matmul(u, self.G)

    # -- codebook based quantities ---------------------------------------------------------
    @cached_property
    def messages(self) -> np.ndarray:
        if self.k > 20:
            raise ValueError("codebook too large")
        return int_to_bits(np.arange(2 ** self.k), self.k)

    @cached_property
    def codebook(self) -> np.ndarray:
        return self.encode(self.messages)

    @cached_property
    def _bipolar_codebook_T(self) -> np.ndarray:
        return (1.0 - 2.0 * self.codebook.astype(np.float64)).T.copy()  # (n, 2^k)

    @cached_property
    def weight_distribution(self) -> np.ndarray:
        """A_d = number of codewords of Hamming weight d, d = 0..n."""
        w = self.codebook.sum(axis=1, dtype=np.int64)
        return np.bincount(w, minlength=self.n + 1)

    @cached_property
    def info_weight_distribution(self) -> np.ndarray:
        """B_d = sum over weight-d codewords of (message weight)/k  (for the BER union bound)."""
        w = self.codebook.sum(axis=1, dtype=np.int64)
        iw = self.messages.sum(axis=1, dtype=np.int64) / self.k
        return np.bincount(w, weights=iw, minlength=self.n + 1)

    @cached_property
    def dmin(self) -> int:
        a = self.weight_distribution
        return int(np.flatnonzero(a[1:])[0] + 1)

    def _ml_correlate(self, metric: np.ndarray) -> np.ndarray:
        if self.k > self.MAX_ML_K:
            raise ValueError(f"exhaustive ML decoding infeasible for k={self.k}")
        metric = np.asarray(metric, dtype=np.float64)
        out = np.empty((metric.shape[0], self.k), dtype=np.uint8)
        chunk = max(1, (1 << 22) // (2 ** self.k))
        for s in range(0, metric.shape[0], chunk):
            scores = metric[s:s + chunk] @ self._bipolar_codebook_T
            out[s:s + chunk] = self.messages[np.argmax(scores, axis=1)]
        return out

    def decode_hard(self, r: np.ndarray, p: float | None = None) -> np.ndarray:
        # maximising the correlation with (1 - 2r) == minimising the Hamming distance
        return self._ml_correlate(1.0 - 2.0 * np.asarray(r, dtype=np.float64))

    def decode_soft(self, llr: np.ndarray) -> np.ndarray:
        return self._ml_correlate(llr)


# ============================================================================ simple codes


class UncodedCode(LinearBlockCode):
    """No coding: the reference system. ``k`` only sets the frame length used for FER."""

    def __init__(self, k: int = 4):
        super().__init__(np.eye(k, dtype=np.uint8), np.zeros((0, k), np.uint8), name="Uncoded")

    def encode(self, u):
        return np.asarray(u, dtype=np.uint8).copy()

    def decode_hard(self, r, p=None):
        return np.asarray(r, dtype=np.uint8).copy()

    def decode_soft(self, llr):
        return (np.asarray(llr) < 0).astype(np.uint8)


class RepetitionCode(LinearBlockCode):
    """(n, 1) repetition code. d_min = n, corrects floor((n-1)/2) errors."""

    def __init__(self, n: int = 3):
        if n % 2 == 0:
            raise ValueError("use an odd repetition factor so that majority voting has no ties")
        G = np.ones((1, n), dtype=np.uint8)
        H = np.hstack([np.ones((n - 1, 1), np.uint8), np.eye(n - 1, dtype=np.uint8)])
        super().__init__(G, H, name=f"Repetition({n},1)")

    def encode(self, u):
        return np.repeat(np.asarray(u, dtype=np.uint8), self.n, axis=1)

    def decode_hard(self, r, p=None):
        # majority vote = minimum-distance decoding
        return (np.asarray(r).sum(axis=1, keepdims=True) > self.n // 2).astype(np.uint8)

    def decode_soft(self, llr):
        # ML for AWGN: add the LLRs (maximal-ratio combining)
        return (np.asarray(llr).sum(axis=1, keepdims=True) < 0).astype(np.uint8)


class HammingCode(LinearBlockCode):
    """Binary Hamming code (2^m - 1, 2^m - 1 - m), systematic form G = [I_k | P], H = [P^T | I_m].

    The columns of H are all 2^m - 1 non-zero m-bit vectors, so every single error
    has a distinct non-zero syndrome: d_min = 3 and the code is *perfect*
    (the radius-1 Hamming spheres around codewords tile {0,1}^n exactly).
    """

    def __init__(self, m: int = 3):
        n = 2 ** m - 1
        k = n - m
        cols = int_to_bits(np.arange(1, n + 1), m)                   # all non-zero m-tuples
        parity_cols = cols[cols.sum(axis=1) >= 2]                    # weight >= 2 -> P^T columns
        P = parity_cols                                              # (k, m)
        if m == 3:  # the textbook ordering used in the report
            P = np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1], [1, 1, 1]], dtype=np.uint8)
        G = np.hstack([np.eye(k, dtype=np.uint8), P])
        H = np.hstack([P.T, np.eye(m, dtype=np.uint8)])
        super().__init__(G, H, name=f"Hamming({n},{k})")
        self.m = m
        # syndrome (as integer, MSB first) -> error position
        weights = 1 << np.arange(m - 1, -1, -1)
        self._syn_weights = weights
        table = np.full(2 ** m, -1, dtype=np.int64)
        for j in range(n):
            table[int(self.H[:, j] @ weights)] = j
        self._syndrome_table = table

    def syndrome(self, r: np.ndarray) -> np.ndarray:
        return gf2_matmul(r, self.H.T)

    def decode_hard(self, r, p=None):
        """Syndrome decoding: flip the bit whose H-column equals the syndrome."""
        r = np.array(r, dtype=np.uint8, copy=True)
        s_int = self.syndrome(r).astype(np.int64) @ self._syn_weights
        pos = self._syndrome_table[s_int]
        rows = np.flatnonzero(pos >= 0)
        r[rows, pos[rows]] ^= 1
        return r[:, : self.k]


# ============================================================================ convolutional code


class ConvolutionalCode(BlockCode):
    """Rate-1/n feed-forward convolutional code, zero-terminated, decoded with Viterbi.

    Generators are given in octal, e.g. (0o7, 0o5) for the K=3 code and
    (0o171, 0o133) for the NASA/CCSDS K=7 code. Each frame carries L information
    bits followed by K-1 zero tail bits, so the code is an (n_out (L+K-1), L) block code.
    """

    def __init__(self, generators=(0o7, 0o5), L: int = 500, name: str | None = None):
        self.generators = tuple(int(g) for g in generators)
        self.K = max(g.bit_length() for g in self.generators)
        self.m = self.K - 1
        self.n_out = len(self.generators)
        self.L = L
        self.k = L
        self.T = L + self.m
        self.n = self.n_out * self.T
        self.name = name or "Conv(" + ",".join(oct(g)[2:] for g in self.generators) + f"), K={self.K}"
        S = 2 ** self.m
        self.n_states = S
        parity = np.array([bin(i).count("1") & 1 for i in range(2 ** self.K)], dtype=np.uint8)
        # state = (u_{t-1}, ..., u_{t-m}) with u_{t-1} as MSB; register = (u_t, state)
        self.next_state = np.zeros((S, 2), dtype=np.int64)
        self.output = np.zeros((S, 2, self.n_out), dtype=np.uint8)
        for s in range(S):
            for b in range(2):
                reg = (b << self.m) | s
                self.next_state[s, b] = reg >> 1
                for j, g in enumerate(self.generators):
                    self.output[s, b, j] = parity[reg & g]
        # predecessor description for the add-compare-select step
        half = S // 2
        self.pred = np.zeros((S, 2), dtype=np.int64)
        self.in_bit = np.zeros(S, dtype=np.uint8)
        signs = np.zeros((S, 2, self.n_out))
        for ns in range(S):
            b = ns >> (self.m - 1) if self.m > 0 else 0
            base = (ns & (half - 1)) << 1
            self.in_bit[ns] = b
            for i in range(2):
                ps = base | i
                assert self.next_state[ps, b] == ns
                self.pred[ns, i] = ps
                signs[ns, i] = 1.0 - 2.0 * self.output[ps, b]
        self._branch_signs = signs.reshape(S * 2, self.n_out).T.copy()  # (n_out, 2S)

    @property
    def free_distance(self) -> int:
        """d_free via a shortest-path search on the trellis (detour from state 0)."""
        import heapq
        S = self.n_states
        dist = {}
        start_w = int(self.output[0, 1].sum())
        heap = [(start_w, int(self.next_state[0, 1]))]
        while heap:
            w, s = heapq.heappop(heap)
            if s == 0:
                return w
            if dist.get(s, 1 << 30) <= w:
                continue
            dist[s] = w
            for b in range(2):
                heapq.heappush(heap, (w + int(self.output[s, b].sum()), int(self.next_state[s, b])))
        return -1

    def encode(self, u):
        u = np.asarray(u, dtype=np.uint8)
        F = u.shape[0]
        u_pad = np.concatenate([u, np.zeros((F, self.m), np.uint8)], axis=1)
        state = np.zeros(F, dtype=np.int64)
        out = np.empty((F, self.T, self.n_out), dtype=np.uint8)
        for t in range(self.T):
            b = u_pad[:, t]
            out[:, t] = self.output[state, b]
            state = self.next_state[state, b]
        return out.reshape(F, self.n)

    def decode_soft(self, llr):
        llr = np.asarray(llr, dtype=np.float64)
        F = llr.shape[0]
        out = np.empty((F, self.k), dtype=np.uint8)
        chunk = max(1, (1 << 25) // (self.T * self.n_states))
        for s in range(0, F, chunk):
            out[s:s + chunk] = self._viterbi(llr[s:s + chunk])
        return out

    def decode_hard(self, r, p=None):
        # Viterbi with Hamming-distance branch metric == correlation with (1 - 2r)
        return self.decode_soft(1.0 - 2.0 * np.asarray(r, dtype=np.float64))

    def _viterbi(self, llr: np.ndarray) -> np.ndarray:
        F = llr.shape[0]
        S = self.n_states
        llr = llr.reshape(F, self.T, self.n_out)
        pm = np.full((F, S), -np.inf)
        pm[:, 0] = 0.0
        decisions = np.empty((self.T, F, S), dtype=np.uint8)
        for t in range(self.T):
            bm = (llr[:, t] @ self._branch_signs).reshape(F, S, 2)   # correlation metric
            cand = pm[:, self.pred] + bm                             # (F, S, 2)
            d = (cand[:, :, 1] > cand[:, :, 0])
            decisions[t] = d
            pm = np.where(d, cand[:, :, 1], cand[:, :, 0])
            pm -= pm.max(axis=1, keepdims=True)                      # keep numbers bounded
        # trace back from the all-zero state (the code is terminated)
        state = np.zeros(F, dtype=np.int64)
        u_hat = np.empty((F, self.T), dtype=np.uint8)
        rows = np.arange(F)
        for t in range(self.T - 1, -1, -1):
            u_hat[:, t] = self.in_bit[state]
            state = self.pred[state, decisions[t, rows, state]]
        return u_hat[:, : self.L]


# ============================================================================ LDPC code


def gallager_parity_check(n: int, dv: int, dc: int, rng: np.random.Generator,
                          remove_4cycles: bool = True, max_passes: int = 200) -> np.ndarray:
    """Regular (dv, dc) Gallager parity-check matrix, optionally free of 4-cycles.

    H is a stack of dv blocks; block b has n/dc rows, each with dc consecutive ones
    in a column-permuted copy of the identity layout. Each column has exactly one
    1 per block, so H is (dv, dc)-regular by construction. Length-4 cycles (two
    columns sharing two checks) are removed by random column swaps inside a block.
    """
    if n % dc:
        raise ValueError("n must be a multiple of dc")
    mb = n // dc
    # row_of[b, v] = row (within block b) of column v
    row_of = np.empty((dv, n), dtype=np.int64)
    for b in range(dv):
        perm = np.arange(n) if b == 0 else rng.permutation(n)
        row_of[b, perm] = np.arange(n) // dc
    if remove_4cycles:
        members = [[set(np.flatnonzero(row_of[b] == i)) for i in range(mb)] for b in range(dv)]

        def rows(v):
            return [(b, int(row_of[b, v])) for b in range(dv)]

        def has_4cycle(v):
            seen = set()
            for b, i in rows(v):
                nb = members[b][i] - {v}
                if seen & nb:
                    return True
                seen |= nb
            return False

        for _ in range(max_passes):
            bad = [v for v in range(n) if has_4cycle(v)]
            if not bad:
                break
            for v in bad:
                if not has_4cycle(v):
                    continue
                b = int(rng.integers(1, dv))
                w = int(rng.integers(n))
                i, j = row_of[b, v], row_of[b, w]
                if i == j:
                    continue
                members[b][i].remove(v); members[b][j].remove(w)
                members[b][i].add(w); members[b][j].add(v)
                row_of[b, v], row_of[b, w] = j, i
    H = np.zeros((dv * mb, n), dtype=np.uint8)
    for b in range(dv):
        H[b * mb + row_of[b], np.arange(n)] = 1
    return H


class LDPCCode(BlockCode):
    """Regular LDPC code with belief-propagation (sum-product) decoding.

    Encoding uses a systematic form obtained by Gaussian elimination of H over GF(2):
    the non-pivot columns carry the message, the pivot columns the parity bits.
    """

    def __init__(self, n: int = 1008, dv: int = 3, dc: int = 6, seed: int = 2024,
                 max_iter: int = 50, algorithm: str = "sum-product", name: str | None = None):
        rng = np.random.default_rng(seed)
        self.H = gallager_parity_check(n, dv, dc, rng)
        self.n, self.dv, self.dc = n, dv, dc
        self.m = self.H.shape[0]
        R, pivots = gf2_rref(self.H)
        nonpivots = np.setdiff1d(np.arange(n), pivots)
        self.k = len(nonpivots)
        self.pivots = np.array(pivots)
        self.info_pos = nonpivots
        self._P = R[:, nonpivots].T.copy()          # (k, rank): parity = u @ P
        self.max_iter = max_iter
        self.algorithm = algorithm
        self.name = name or f"LDPC({n},{self.k}) ({dv},{dc})-regular"
        # edge bookkeeping: edges sorted by check node, and the permutation to variable order
        chk, var = np.nonzero(self.H)                # row-major => sorted by check
        self.edge_var = var
        self.edge_chk = chk
        self.to_var_order = np.argsort(var, kind="stable")
        self.to_chk_order = np.argsort(self.to_var_order)
        self.E = len(var)

    def encode(self, u):
        u = np.asarray(u, dtype=np.uint8)
        c = np.empty((u.shape[0], self.n), dtype=np.uint8)
        c[:, self.info_pos] = u
        c[:, self.pivots] = gf2_matmul(u, self._P)
        return c

    def syndrome_ok(self, c: np.ndarray) -> np.ndarray:
        s = c[:, self.edge_var].reshape(c.shape[0], self.m, self.dc).sum(axis=2) & 1
        return ~s.any(axis=1)

    def decode_hard(self, r, p=None):
        p = 0.05 if p is None else p
        return self.decode_soft(bsc_llr(r, p))

    def decode_soft(self, llr):
        llr = np.asarray(llr, dtype=np.float64)
        out = np.empty((llr.shape[0], self.k), dtype=np.uint8)
        chunk = 512
        for s in range(0, llr.shape[0], chunk):
            cw, _ = self.decode_codeword(llr[s:s + chunk])
            out[s:s + chunk] = cw[:, self.info_pos]
        return out

    def _check_update(self, v2c: np.ndarray) -> np.ndarray:
        F = v2c.shape[0]
        x = v2c.reshape(F, self.m, self.dc)
        if self.algorithm == "min-sum":
            sgn = np.where(x < 0, -1.0, 1.0)
            mag = np.abs(x)
            tot_sgn = np.prod(sgn, axis=2, keepdims=True)
            order = np.argsort(mag, axis=2)
            min1 = np.take_along_axis(mag, order[:, :, :1], axis=2)
            min2 = np.take_along_axis(mag, order[:, :, 1:2], axis=2)
            is_min = np.zeros_like(mag, dtype=bool)
            np.put_along_axis(is_min, order[:, :, :1], True, axis=2)
            out = 0.8 * tot_sgn * sgn * np.where(is_min, min2, min1)   # normalised min-sum
            return out.reshape(F, self.E)
        t = np.tanh(np.clip(x, -40.0, 40.0) / 2.0)
        ones = np.ones((F, self.m, 1))
        prefix = np.concatenate([ones, np.cumprod(t, axis=2)[:, :, :-1]], axis=2)
        suffix = np.concatenate([np.cumprod(t[:, :, ::-1], axis=2)[:, :, ::-1][:, :, 1:], ones], axis=2)
        prod = np.clip(prefix * suffix, -1.0 + 1e-15, 1.0 - 1e-15)
        return (2.0 * np.arctanh(prod)).reshape(F, self.E)

    def decode_codeword(self, llr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Flooding BP. Returns (hard codeword estimates, iterations used per frame)."""
        F = llr.shape[0]
        out = (llr < 0).astype(np.uint8)
        iters = np.full(F, self.max_iter, dtype=np.int64)
        active = np.arange(F)
        lch = llr
        v2c = lch[:, self.edge_var]
        ok = self.syndrome_ok(out)
        iters[ok] = 0
        active, lch, v2c = active[~ok], lch[~ok], v2c[~ok]
        for it in range(1, self.max_iter + 1):
            if active.size == 0:
                break
            c2v = self._check_update(v2c)
            c2v_v = c2v[:, self.to_var_order].reshape(-1, self.n, self.dv)
            total = lch + c2v_v.sum(axis=2)
            hard = (total < 0).astype(np.uint8)
            out[active] = hard
            done = self.syndrome_ok(hard)
            iters[active[done]] = it
            keep = ~done
            v2c_v = (total[:, :, None] - c2v_v).reshape(-1, self.E)
            v2c = v2c_v[keep][:, self.to_chk_order]
            active, lch = active[keep], lch[keep]
        return out, iters
