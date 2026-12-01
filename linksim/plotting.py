"""Consistent figure style for the report, slides and demos.

* Every code keeps the same colour and marker in every figure (colour follows the entity).
* Soft-decision results: solid lines; hard-decision results: dashed lines.
* Theory / bounds: thin neutral lines; Shannon limits: dotted vertical lines.
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#8a8984"
GRID = "#e4e3df"
SURFACE = "#fcfcfb"

# fixed categorical order (validated CVD-safe on the adjacent pair list)
SLOTS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]

STYLE = {
    "uncoded":     dict(color=INK_2,    marker="o"),
    "hamming74":   dict(color=SLOTS[0], marker="s"),
    "rep3":        dict(color=SLOTS[1], marker="^"),
    "hamming1511": dict(color=SLOTS[2], marker="D"),
    "rep5":        dict(color=SLOTS[3], marker="v"),
    "conv_k3":     dict(color=SLOTS[4], marker="P"),
    "conv_k7":     dict(color=SLOTS[5], marker="X"),
    "ldpc":        dict(color=SLOTS[6], marker="*"),
}

LIMIT_COLOR = INK
BOUND_COLOR = MUTED


def apply_style():
    mpl.rcParams.update({
        "figure.figsize": (6.4, 4.4),
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.grid": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": GRID,
        "grid.linewidth": 0.7,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8,
        "legend.frameon": True,
        "legend.framealpha": 0.92,
        "legend.edgecolor": GRID,
        "lines.linewidth": 1.8,
        "lines.markersize": 6,
        "font.family": "DejaVu Sans",
        "mathtext.fontset": "dejavusans",
    })


def code_line(ax, key, x, y, decoding="soft", label=None, **kw):
    st = STYLE.get(key, dict(color=INK, marker="o"))
    ls = "-" if decoding == "soft" else "--"
    if kw.get("lw", None) == 0:
        kw.pop("lw")
        ls = "none"
    mfc = st["color"] if decoding == "soft" else "white"
    return ax.plot(x, y, ls=ls, color=st["color"], marker=st["marker"], mfc=mfc,
                   mec=st["color"], mew=1.4, label=label, **kw)


def vline_limit(ax, x, text, y=None, color=LIMIT_COLOR, ls=":", rotate=True, fontsize=7.5):
    ax.axvline(x, color=color, ls=ls, lw=1.2)
    if text:
        ylim = ax.get_ylim()
        yy = y if y is not None else ylim[0] * 3 if ax.get_yscale() == "log" else ylim[0]
        ax.text(x, yy, " " + text, rotation=90 if rotate else 0, va="bottom", ha="right",
                fontsize=fontsize, color=color)


def save(fig, path_stem):
    """Save as both PDF (report) and PNG (slides / quick viewing)."""
    path_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path_stem.with_suffix(".pdf"))
    fig.savefig(path_stem.with_suffix(".png"))
    plt.close(fig)
