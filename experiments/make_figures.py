"""Turn the simulation JSON into report figures, LaTeX tables and a numeric summary.

    python experiments/make_figures.py            # uses results/full
    python experiments/make_figures.py --quick    # uses results/quick
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from linksim import capacity as C  # noqa: E402
from linksim import theory as T  # noqa: E402
from linksim.channels import AWGN  # noqa: E402
from linksim.link import CommunicationLink  # noqa: E402
from linksim.plotting import (BOUND_COLOR, INK, INK_2, MUTED, STYLE, apply_style,  # noqa: E402
                              code_line, save)
from linksim.registry import LABELS, get_code  # noqa: E402
from linksim.source import bits_to_image, image_to_bits, make_test_image  # noqa: E402

MIN_ERR_PLOT = 5          # points with fewer observed bit errors are not drawn
TARGETS = (1e-4, 1e-5)
DEC_LABEL = {"hard": "hard", "soft": "soft"}


# ============================================================================ data helpers
def load(path: Path):
    data = defaultdict(list)
    for d in json.loads(path.read_text()):
        data[(d["key"], d["channel"], d["decoding"])].append(d)
    for v in data.values():
        v.sort(key=lambda d: d["param"])
    return data


def curve(data, key, ch, dec, metric="ber"):
    pts = [d for d in data.get((key, ch, dec), []) if d["bit_errors"] >= MIN_ERR_PLOT]
    if metric == "fer":
        pts = [d for d in data.get((key, ch, dec), []) if d["frame_errors"] >= MIN_ERR_PLOT]
    return np.array([d["param"] for d in pts]), np.array([d[metric] for d in pts])


def crossing(x, y, target, logx=False):
    """x where the (monotone decreasing in x for AWGN / increasing for BSC) curve y crosses target."""
    if len(x) < 2:
        return None
    ly = np.log10(y)
    lt = np.log10(target)
    xx = np.log10(x) if logx else x
    for i in range(len(x) - 1):
        a, b = ly[i], ly[i + 1]
        if (a - lt) * (b - lt) <= 0 and a != b:
            xr = xx[i] + (lt - a) * (xx[i + 1] - xx[i]) / (b - a)
            return float(10 ** xr if logx else xr)
    return None


def label(key, dec=None):
    s = LABELS[key]
    return f"{s}, {dec}" if dec and key != "uncoded" else s


# ============================================================================ figures
def fig_bsc_capacity(out):
    p = np.linspace(0, 1, 801)
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.plot(p, C.bsc_capacity(p), color=STYLE["hamming74"]["color"], lw=2.2, label=r"$C = 1 - H_2(p)$")
    ax.plot(p, C.h2(p), color=MUTED, lw=1.4, ls="--", label=r"$H_2(p)$")
    ax.plot([0.11], [C.bsc_capacity(0.11)], "o", color=INK, ms=6)
    ax.annotate(r"$p=0.11\Rightarrow C\approx 0.5$", (0.11, 0.5), xytext=(0.2, 0.62), fontsize=8,
                arrowprops=dict(arrowstyle="->", color=INK_2, lw=0.8))
    ax.set_xlabel("crossover probability $p$")
    ax.set_ylabel("bits per channel use")
    ax.set_title("Binary symmetric channel capacity")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.legend(loc="center right")
    save(fig, out / "bsc_capacity")


def fig_awgn_capacity(out):
    esn0_db = np.linspace(-10, 15, 101)
    snr = 2 * C.undb(esn0_db)
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.plot(esn0_db, C.awgn_capacity(snr), color=INK, lw=2, label=r"Gaussian input: $\frac{1}{2}\log_2(1+2E_s/N_0)$")
    ax.plot(esn0_db, C.biawgn_capacity(snr), color=STYLE["hamming74"]["color"], lw=2, label="BPSK, soft output (BI-AWGN)")
    ax.plot(esn0_db, C.hard_bpsk_capacity(snr), color=STYLE["rep3"]["color"], lw=2, ls="--",
            label=r"BPSK, hard decisions (BSC, $p=Q(\sqrt{2E_s/N_0})$)")
    ax.set_xlabel(r"$E_s/N_0$ [dB]  (energy per channel symbol)")
    ax.set_ylabel("capacity [bits / channel use]")
    ax.set_title("AWGN channel capacity: input & quantisation constraints")
    ax.set_ylim(0, 2.6)
    ax.legend(loc="upper left")
    save(fig, out / "awgn_capacity")


def fig_capacity_plane(out, req):
    """Rate vs required Eb/N0: the 'how close to Shannon' plane."""
    rates = np.linspace(0.01, 0.999, 300)
    g = [C.min_ebn0_db(r) for r in rates]
    b = [C.min_ebn0_db(r, "bpsk") for r in rates[rates < 0.985]]
    h = [C.min_ebn0_db(r, "hard") for r in rates[rates < 0.985]]
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    ax.fill_betweenx(rates, -3, g, color="#f3f2ee", zorder=0)
    ax.plot(g, rates, color=INK, lw=2.2, label="Shannon limit (Gaussian input)")
    ax.plot(b, rates[rates < 0.985], color=STYLE["hamming74"]["color"], lw=1.6, label="BPSK, soft-decision limit")
    ax.plot(h, rates[rates < 0.985], color=STYLE["rep3"]["color"], lw=1.6, ls="--", label="BPSK, hard-decision limit")
    ax.axvline(C.ULTIMATE_SHANNON_LIMIT_DB, color=INK, ls=":", lw=1.2)
    ax.text(C.ULTIMATE_SHANNON_LIMIT_DB + 0.1, 0.93, "$-1.59$ dB\n($R\\to 0$)", fontsize=8, color=INK)
    ax.text(-2.5, 0.55, "unreachable\n($R > C$)", fontsize=9, color=INK_2, style="italic")
    for (key, dec), e in sorted(req.items()):
        if e is None:
            continue
        code = get_code(key)
        st = STYLE[key]
        ax.plot(e, code.rate, marker=st["marker"], ms=10 if key == "ldpc" else 8, ls="none",
                color=st["color"], mfc=st["color"] if dec == "soft" else "white", mew=1.6,
                label=label(key, dec))
    ax.set_xlim(-3, 12)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel(r"required $E_b/N_0$ [dB] for BER $=10^{-5}$")
    ax.set_ylabel(r"code rate $R$ [info bits / channel use]")
    ax.set_title(r"How close to capacity? Operating points at BER $10^{-5}$")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5, borderaxespad=0)
    save(fig, out / "capacity_plane")


def fig_validation(out, data):
    fig, axs = plt.subplots(2, 2, figsize=(10, 7.4))
    # (a) uncoded BPSK
    ax = axs[0, 0]
    e = np.linspace(0, 11, 200)
    ax.semilogy(e, T.ber_uncoded_bpsk(e), color=BOUND_COLOR, lw=1.2, label=r"theory $Q(\sqrt{2E_b/N_0})$")
    x, y = curve(data, "uncoded", "awgn", "soft")
    code_line(ax, "uncoded", x, y, "soft", label="simulation", lw=0)
    ax.set_title("(a) Uncoded BPSK on AWGN")
    ax.set_xlabel(r"$E_b/N_0$ [dB]"); ax.set_ylabel("BER"); ax.legend()
    # (b) BSC exact
    ax = axs[0, 1]
    p = np.logspace(-3, np.log10(0.3), 200)
    for key in ["rep3", "hamming74", "hamming1511"]:
        ber, _ = T.exact_bsc_performance(get_code(key), p)
        ax.loglog(p, ber, color=STYLE[key]["color"], lw=1.0)
        x, y = curve(data, key, "bsc", "hard")
        ax.loglog(x, y, ls="none", marker=STYLE[key]["marker"], color=STYLE[key]["color"], mfc="white",
                  mew=1.4, label=LABELS[key])
    ax.loglog(p, p, color=STYLE["uncoded"]["color"], lw=1.0, label="Uncoded ($P_b=p$)")
    ax.set_title("(b) BSC: simulation (markers) vs exact (lines)")
    ax.set_xlabel("crossover probability $p$"); ax.set_ylabel("BER"); ax.legend()
    # (c) Hamming hard on AWGN = BSC with p = Q(sqrt(2R Eb/N0))
    ax = axs[1, 0]
    for key in ["hamming74", "rep3"]:
        code = get_code(key)
        pe = T.crossover_from_ebn0(e, code.rate)
        ber, _ = T.exact_bsc_performance(code, pe)
        ax.semilogy(e, ber, color=STYLE[key]["color"], lw=1.0)
        x, y = curve(data, key, "awgn", "hard")
        code_line(ax, key, x, y, "hard", label=LABELS[key] + ", hard", lw=0)
    ax.semilogy(e, T.ber_uncoded_bpsk(e), color=BOUND_COLOR, lw=1.0, ls="-", label="Uncoded (theory)")
    ax.set_ylim(1e-7, 0.5)
    ax.set_title(r"(c) Hard decisions: exact via $p = Q(\sqrt{2RE_b/N_0})$")
    ax.set_xlabel(r"$E_b/N_0$ [dB]"); ax.set_ylabel("BER"); ax.legend()
    # (d) soft ML vs union bound
    ax = axs[1, 1]
    for key in ["hamming74", "hamming1511"]:
        code = get_code(key)
        ub, _ = T.union_bound_soft(code, e)
        ax.semilogy(e, ub, color=STYLE[key]["color"], lw=1.0, ls="-.")
        x, y = curve(data, key, "awgn", "soft")
        code_line(ax, key, x, y, "soft", label=LABELS[key] + ", soft ML", lw=0)
    x, y = curve(data, "rep3", "awgn", "soft")
    code_line(ax, "rep3", x, y, "soft", label="Repetition (3,1), soft", lw=0)
    ax.semilogy(e, T.ber_uncoded_bpsk(e), color=BOUND_COLOR, lw=1.0, label="Uncoded = Rep. soft (theory)")
    ax.set_ylim(1e-7, 0.5)
    ax.set_title("(d) Soft ML: simulation vs union bound (dash-dot)")
    ax.set_xlabel(r"$E_b/N_0$ [dB]"); ax.set_ylabel("BER"); ax.legend()
    for a in axs.ravel():
        a.grid(True, which="both", alpha=0.6)
    fig.tight_layout()
    save(fig, out / "validation")


def fig_bsc_ber(out, data):
    p = np.logspace(-3, np.log10(0.3), 300)
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    ax.loglog(p, p, color=STYLE["uncoded"]["color"], lw=1.4)
    x, y = curve(data, "uncoded", "bsc", "hard")
    ax.loglog(x, y, ls="none", marker="o", color=STYLE["uncoded"]["color"], label="Uncoded ($P_b = p$)")
    for key in ["rep3", "rep5", "hamming74", "hamming1511"]:
        code = get_code(key)
        ber, _ = T.exact_bsc_performance(code, p)
        ax.loglog(p, ber, color=STYLE[key]["color"], lw=1.4)
        x, y = curve(data, key, "bsc", "hard")
        ax.loglog(x, y, ls="none", marker=STYLE[key]["marker"], color=STYLE[key]["color"],
                  label=f"{LABELS[key]}  R={code.rate:.2f}")
    for key in ["conv_k7", "ldpc"]:
        x, y = curve(data, key, "bsc", "hard")
        code = get_code(key)
        code_line(ax, key, x, y, "soft", label=f"{LABELS[key]}  R={code.rate:.2f}")
    for r, txt, side in [(4 / 7, "R=4/7", "left"), (0.5, "R=1/2", "right")]:
        pm = C.bsc_max_crossover(r)
        ax.axvline(pm, color=INK, ls=":", lw=1.1)
        xt = pm / 1.03 if side == "left" else pm * 1.03
        ax.text(xt, 2e-7, f"capacity limit {txt}: $p^*={pm:.3f}$", fontsize=7, color=INK, rotation=90,
                va="bottom", ha="right" if side == "left" else "left")
    ax.set_xlim(1e-3, 0.3)
    ax.set_ylim(1e-7, 0.6)
    ax.set_xlabel("BSC crossover probability $p$")
    ax.set_ylabel("bit error rate after decoding")
    ax.set_title("BSC: BER after decoding (lines = exact, markers = simulation)")
    ax.legend(loc="upper left", fontsize=7)
    ax.grid(True, which="both", alpha=0.5)
    save(fig, out / "bsc_ber")


def fig_bsc_rate_plane(out, pstar):
    p = np.linspace(1e-4, 0.5, 400)
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.fill_between(p, C.bsc_capacity(p), 1.05, color="#f3f2ee", zorder=0)
    ax.plot(p, C.bsc_capacity(p), color=INK, lw=2.2, label="capacity $C(p) = 1 - H_2(p)$")
    ax.text(0.3, 0.75, "unreachable ($R > C$)", fontsize=9, color=INK_2, style="italic")
    for key, val in pstar.items():
        if val is None:
            continue
        code = get_code(key)
        st = STYLE[key]
        ax.plot(val, code.rate, marker=st["marker"], ms=9, ls="none", color=st["color"],
                label=f"{LABELS[key]}")
        cap_p = C.bsc_max_crossover(code.rate)
        ax.annotate("", xy=(cap_p, code.rate), xytext=(val, code.rate),
                    arrowprops=dict(arrowstyle="->", color=st["color"], lw=1.0, alpha=0.8))
    ax.set_xlim(0, 0.5); ax.set_ylim(0, 1.05)
    ax.set_xlabel("largest crossover probability $p$ tolerated")
    ax.set_ylabel("code rate $R$")
    ax.set_title(r"BSC: operating points at BER $=10^{-4}$ vs capacity")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7.5, borderaxespad=0)
    save(fig, out / "bsc_rate_plane")


def fig_awgn_block(out, data):
    fig, ax = plt.subplots(figsize=(7.0, 4.9))
    e = np.linspace(0, 12, 200)
    ax.semilogy(e, T.ber_uncoded_bpsk(e), color=STYLE["uncoded"]["color"], lw=1.8, label="Uncoded BPSK (theory)")
    for key in ["rep3", "rep5", "hamming74", "hamming1511"]:
        for dec in ["hard", "soft"]:
            x, y = curve(data, key, "awgn", dec)
            code_line(ax, key, x, y, dec, label=label(key, dec), lw=1.4)
    ax.set_ylim(1e-6, 0.5); ax.set_xlim(0, 12)
    lim = float(C.shannon_limit_ebn0_db(4 / 7))
    ax.axvline(lim, color=INK, ls=":", lw=1.2)
    ax.text(lim + 0.1, 2e-6, "Shannon limit, R=4/7\n(%.2f dB)" % lim, fontsize=7.5, color=INK)
    ax.set_xlabel(r"$E_b/N_0$ [dB]")
    ax.set_ylabel("bit error rate")
    ax.set_title("AWGN: block codes, hard (dashed) vs soft (solid) decoding")
    ax.legend(loc="lower left", fontsize=7, ncol=2)
    ax.grid(True, which="both", alpha=0.5)
    save(fig, out / "awgn_ber_block")


def fig_awgn_all(out, data):
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    e = np.linspace(-2, 11, 200)
    ax.semilogy(e, T.ber_uncoded_bpsk(e), color=STYLE["uncoded"]["color"], lw=1.8, label="Uncoded BPSK")
    for key in ["hamming74", "hamming1511", "conv_k3", "conv_k7", "ldpc"]:
        x, y = curve(data, key, "awgn", "soft")
        code_line(ax, key, x, y, "soft", label=label(key, "soft"))
    x, y = curve(data, "ldpc", "awgn", "hard")
    code_line(ax, "ldpc", x, y, "hard", label=label("ldpc", "hard"))
    # rate-distortion BER bound for R = 1/2 with BPSK input (no code of rate 1/2 can be left of it)
    eb = np.linspace(-1.0, 0.25, 400)
    bound = C.shannon_ber_bound(0.5, eb, channel="bpsk")
    m = bound > 0
    ax.semilogy(eb[m], bound[m], color=INK, lw=1.4, ls="-.", label="Shannon BER bound, R=1/2 (BPSK)")
    for x0, txt in [(C.ULTIMATE_SHANNON_LIMIT_DB, "$-1.59$ dB (R$\\to$0)"),
                    (float(C.min_ebn0_db(0.5, "bpsk")), "R=1/2 BPSK limit (0.19 dB)")]:
        ax.axvline(x0, color=INK, ls=":", lw=1.1)
        ax.text(x0 + 0.08, 2e-6, txt, rotation=90, fontsize=7, color=INK, va="bottom")
    ax.set_xlim(-2, 11); ax.set_ylim(1e-6, 0.5)
    ax.set_xlabel(r"$E_b/N_0$ [dB]")
    ax.set_ylabel("bit error rate")
    ax.set_title("AWGN: from Hamming to LDPC - closing the gap to capacity")
    ax.legend(loc="upper right", fontsize=7)
    ax.grid(True, which="both", alpha=0.5)
    save(fig, out / "awgn_ber_all")


def fig_awgn_fer(out, data):
    fig, ax = plt.subplots(figsize=(7.0, 4.8))
    e = np.linspace(-1, 10, 120)
    for key, dec in [("hamming74", "hard"), ("hamming74", "soft"), ("conv_k7", "soft"), ("ldpc", "soft")]:
        x, y = curve(data, key, "awgn", dec, metric="fer")
        code_line(ax, key, x, y, dec, label=label(key, dec) + " (sim.)")
    for key in ["hamming74", "ldpc"]:
        code = get_code(key)
        na = C.normal_approx_fer_biawgn(code.n, code.k, e)
        ax.semilogy(e, na, color=STYLE[key]["color"], lw=1.2, ls=":",
                    label=f"normal approx. best (n={code.n}, k={code.k}) code")
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 1); ax.set_xlim(-1, 10)
    ax.set_xlabel(r"$E_b/N_0$ [dB]")
    ax.set_ylabel("frame (block) error rate")
    ax.set_title("FER vs the finite-blocklength limit (normal approximation)")
    ax.legend(loc="lower left", fontsize=7)
    ax.grid(True, which="both", alpha=0.5)
    save(fig, out / "awgn_fer")


def fig_demo_image(out, ebn0_db=2.5, seed=7):
    img = make_test_image(128)
    bits, shape = image_to_bits(img)
    rng = np.random.default_rng(seed)
    panels = [("Original", img, None)]
    for key in ["uncoded", "hamming74", "conv_k7", "ldpc"]:
        link = CommunicationLink(get_code(key), AWGN(ebn0_db), decoding="soft")
        rep = link.send(bits, rng)
        panels.append((LABELS[key], bits_to_image(rep.decoded, shape), rep.ber))
    fig, axs = plt.subplots(1, len(panels), figsize=(13, 3.1))
    for ax, (title, im, ber) in zip(axs, panels):
        ax.imshow(im, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("" if ber is None else f"BER = {ber:.1e}" if ber > 0 else "BER = 0 (error-free)", fontsize=8)
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(f"128x128 8-bit image sent over AWGN at $E_b/N_0$ = {ebn0_db} dB (soft decoding)", fontsize=10)
    save(fig, out / "demo_image")


# ============================================================================ tables
def make_tables(data, out_tables, figs):
    unc_req = {t: C.min_ebn0_db(1.0) for t in TARGETS}  # placeholder; replaced by exact inverse below
    from scipy import optimize
    for t in TARGETS:
        unc_req[t] = optimize.brentq(lambda x: float(np.log10(T.ber_uncoded_bpsk(x)) - np.log10(t)), 0, 15)

    rows = []
    req_plane = {}
    for key in ["uncoded", "rep3", "rep5", "hamming74", "hamming1511", "conv_k3", "conv_k7", "ldpc"]:
        code = get_code(key)
        for dec in (["soft"] if key == "uncoded" else ["hard", "soft"]):
            x, y = curve(data, key, "awgn", dec)
            req = {t: (unc_req[t] if key == "uncoded" else crossing(x, y, t)) for t in TARGETS}
            req_plane[(key, dec)] = req[1e-5]
            lim_g = float(C.min_ebn0_db(code.rate)) if code.rate < 1 else 1.76
            if code.rate < 0.99:
                lim_c = float(C.min_ebn0_db(code.rate, "bpsk" if dec == "soft" else "hard"))
            else:
                lim_c = None
            if hasattr(code, "dmin") and key not in ("ldpc",) and not key.startswith("conv"):
                dist = str(code.dmin) if key != "uncoded" else "1"
            elif key.startswith("conv"):
                dist = f"{code.free_distance} (free)"
            else:
                dist = "--"
            rows.append(dict(key=key, code=LABELS[key], n=code.n, k=code.k, rate=code.rate, dist=dist,
                             decoding=dec, req_1e4=req[1e-4], req_1e5=req[1e-5],
                             gain_1e5=None if req[1e-5] is None else unc_req[1e-5] - req[1e-5],
                             shannon_gauss=lim_g, shannon_constrained=lim_c,
                             gap_1e5=None if req[1e-5] is None else req[1e-5] - lim_g))

    def f(v, fmt="{:.2f}"):
        return "--" if v is None else fmt.format(v)

    lines = [r"\begin{tabular}{l r r l r r r r r}", r"\toprule",
             r"Code & $R$ & $d$ & Dec. & \multicolumn{2}{c}{Req. $E_b/N_0$ [dB]} & Gain & Limit & Gap \\",
             r" & & & & $10^{-4}$ & $10^{-5}$ & [dB] & [dB] & [dB] \\", r"\midrule"]
    for r in rows:
        lines.append(f"{r['code']} & {r['rate']:.3f} & {r['dist'].replace(' (free)', '$^f$')} & {r['decoding']} & "
                     f"{f(r['req_1e4'])} & {f(r['req_1e5'])} & {f(r['gain_1e5'])} & "
                     f"{f(r['shannon_gauss'])} & {f(r['gap_1e5'])} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    out_tables.mkdir(parents=True, exist_ok=True)
    (out_tables / "awgn_gap_table.tex").write_text("\n".join(lines) + "\n")

    # BSC: largest p at BER 1e-4
    pstar = {}
    bsc_rows = []
    for key in ["uncoded", "rep3", "rep5", "hamming74", "hamming1511", "conv_k7", "ldpc"]:
        code = get_code(key)
        if key == "uncoded":
            ps = 1e-4
        elif key in ("rep3", "rep5", "hamming74", "hamming1511"):
            ps = optimize.brentq(lambda q: float(np.log10(T.exact_bsc_performance(code, q)[0][0]) + 4), 1e-6, 0.45)
        else:
            x, y = curve(data, key, "bsc", "hard")
            ps = crossing(x, y, 1e-4, logx=True)
        pstar[key] = ps
        pmax = C.bsc_max_crossover(code.rate) if code.rate < 1 else 0.0
        bsc_rows.append(dict(key=key, code=LABELS[key], rate=code.rate, p_star=ps, p_max=pmax,
                             ratio=None if (ps is None or pmax == 0) else ps / pmax))
    lines = [r"\begin{tabular}{l r r r r}", r"\toprule",
             r"Code & $R$ & $p$ at BER $10^{-4}$ & $p_{\max}=H_2^{-1}(1-R)$ & ratio \\", r"\midrule"]
    for r in bsc_rows:
        lines.append(f"{r['code']} & {r['rate']:.3f} & {f(r['p_star'], '{:.4f}')} & "
                     f"{f(r['p_max'], '{:.4f}')} & {f(r['ratio'], '{:.2f}')} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (out_tables / "bsc_table.tex").write_text("\n".join(lines) + "\n")

    # limits table
    lim_lines = [r"\begin{tabular}{l r r r r}", r"\toprule",
                 r"Rate $R$ & Gaussian input & BPSK soft & BPSK hard & BSC $p_{\max}$ \\", r"\midrule"]
    for R in [1 / 5, 1 / 3, 1 / 2, 4 / 7, 11 / 15]:
        lim_lines.append(f"{R:.3f} & {C.min_ebn0_db(R):.2f} dB & {C.min_ebn0_db(R, 'bpsk'):.2f} dB & "
                         f"{C.min_ebn0_db(R, 'hard'):.2f} dB & {C.bsc_max_crossover(R):.4f} \\\\")
    lim_lines += [r"$R\to 0$ & $-1.59$ dB & $-1.59$ dB & $0.37$ dB & $0.5$ \\", r"\bottomrule", r"\end{tabular}"]
    (out_tables / "limits_table.tex").write_text("\n".join(lim_lines) + "\n")
    return rows, bsc_rows, req_plane, pstar, unc_req


# ============================================================================ main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args(argv)
    mode = "quick" if args.quick else "full"
    base = ROOT / "results" / mode
    data = load(base / "data" / "simulations.json")
    figs = base / "figures"
    apply_style()

    rows, bsc_rows, req_plane, pstar, unc_req = make_tables(data, base / "tables", figs)
    fig_bsc_capacity(figs)
    fig_awgn_capacity(figs)
    fig_capacity_plane(figs, req_plane)
    fig_validation(figs, data)
    fig_bsc_ber(figs, data)
    fig_bsc_rate_plane(figs, pstar)
    fig_awgn_block(figs, data)
    fig_awgn_all(figs, data)
    fig_awgn_fer(figs, data)
    fig_demo_image(figs)

    summary = dict(awgn=rows, bsc=bsc_rows, uncoded_required=unc_req,
                   limits={f"{R:.4f}": dict(gauss=C.min_ebn0_db(R), bpsk=C.min_ebn0_db(R, "bpsk"),
                                            hard=C.min_ebn0_db(R, "hard"))
                           for R in [1 / 5, 1 / 3, 1 / 2, 506 / 1008, 500 / 1012, 4 / 7, 11 / 15]})
    (base / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    print(f"{'code':<22s} {'dec':<5s} {'R':>6s} {'@1e-4':>7s} {'@1e-5':>7s} {'gain':>6s} {'limit':>6s} {'gap':>6s}")
    for r in rows:
        def g(v):
            return "   --" if v is None else f"{v:7.2f}"
        print(f"{r['code']:<22s} {r['decoding']:<5s} {r['rate']:6.3f} {g(r['req_1e4'])} {g(r['req_1e5'])} "
              f"{g(r['gain_1e5'])} {g(r['shannon_gauss'])} {g(r['gap_1e5'])}")
    for r in bsc_rows:
        print(f"BSC {r['code']:<22s} R={r['rate']:.3f} p*={r['p_star']} pmax={r['p_max']:.4f}")
    print(f"figures -> {figs}")
    if mode == "full":
        export(base)


def export(base: Path):
    """Copy figures/tables next to the LaTeX sources so report/ and slides/ are self-contained."""
    import shutil
    for dest, exts in [(ROOT / "report" / "figures", (".pdf",)), (ROOT / "slides" / "figures", (".pdf", ".png"))]:
        dest.mkdir(parents=True, exist_ok=True)
        for f in (base / "figures").iterdir():
            if f.suffix in exts:
                shutil.copy2(f, dest / f.name)
    (ROOT / "report" / "tables").mkdir(parents=True, exist_ok=True)
    for f in (base / "tables").glob("*.tex"):
        shutil.copy2(f, ROOT / "report" / "tables" / f.name)
    print("exported figures/tables to report/ and slides/")


if __name__ == "__main__":
    main()
