"""Interactive live demo (matplotlib GUI).

An image is sent through the selected channel twice: once uncoded and once with
the selected code. Move the sliders / click the buttons and watch the effect;
the lower plot places the current operating point on the simulated BER curve
and on the Shannon limit for the code's rate.

    python demo/interactive.py
    python demo/interactive.py --save demo_screenshot.png   # render once, no window
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

if "--save" in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.widgets import RadioButtons, Slider  # noqa: E402

from linksim import capacity as C  # noqa: E402
from linksim import theory as T  # noqa: E402
from linksim.channels import AWGN, BSC  # noqa: E402
from linksim.link import CommunicationLink  # noqa: E402
from linksim.plotting import INK, INK_2, STYLE, apply_style  # noqa: E402
from linksim.registry import LABELS, get_code  # noqa: E402
from linksim.source import bits_to_image, image_to_bits, make_test_image  # noqa: E402

CODE_KEYS = ["rep3", "hamming74", "hamming1511", "conv_k3", "conv_k7", "ldpc"]


def load_curves():
    for mode in ("full", "quick"):
        f = ROOT / "results" / mode / "data" / "simulations.json"
        if f.exists():
            data = {}
            for d in json.loads(f.read_text()):
                if d["bit_errors"] >= 5:
                    data.setdefault((d["key"], d["channel"], d["decoding"]), []).append((d["param"], d["ber"]))
            return {k: np.array(sorted(v)) for k, v in data.items()}
    return {}


class Demo:
    def __init__(self, ebn0=2.5, p=0.04, code="hamming74", channel="AWGN", decoding="soft"):
        apply_style()
        self.img = make_test_image(128)
        self.bits, self.shape = image_to_bits(self.img)
        self.curves = load_curves()
        self.state = dict(ebn0=ebn0, p=p, code=code, channel=channel, decoding=decoding)

        self.fig = plt.figure(figsize=(13.5, 7.6))
        self.fig.canvas.manager.set_window_title("Digital communication link simulator") \
            if hasattr(self.fig.canvas, "manager") and self.fig.canvas.manager else None
        gs = self.fig.add_gridspec(2, 4, left=0.04, right=0.80, top=0.88, bottom=0.17,
                                   height_ratios=[1.0, 0.95], hspace=0.35, wspace=0.12)
        self.ax_img = [self.fig.add_subplot(gs[0, i]) for i in range(3)]
        self.ax_txt = self.fig.add_subplot(gs[0, 3])
        self.ax_ber = self.fig.add_subplot(gs[1, :])
        for ax in self.ax_img + [self.ax_txt]:
            ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
            for s in ax.spines.values():
                s.set_visible(False)
        self.ims = [ax.imshow(self.img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
                    for ax in self.ax_img]
        self.ax_img[0].set_title("Original (source)", fontsize=10)

        # widgets
        self.s_ebn0 = Slider(self.fig.add_axes([0.09, 0.07, 0.62, 0.03]), "Eb/N0 [dB]", -2.0, 10.0,
                             valinit=ebn0, valstep=0.25, color=STYLE["hamming74"]["color"])
        self.s_p = Slider(self.fig.add_axes([0.09, 0.025, 0.62, 0.03]), "BSC p", 0.0, 0.2,
                          valinit=p, valstep=0.0025, color=STYLE["rep3"]["color"])
        self.r_code = RadioButtons(self.fig.add_axes([0.82, 0.50, 0.17, 0.42]),
                                   [LABELS[k] for k in CODE_KEYS], active=CODE_KEYS.index(code))
        self.r_chan = RadioButtons(self.fig.add_axes([0.82, 0.30, 0.17, 0.15]), ["AWGN", "BSC"],
                                   active=0 if channel == "AWGN" else 1)
        self.r_dec = RadioButtons(self.fig.add_axes([0.82, 0.10, 0.17, 0.15]), ["soft", "hard"],
                                  active=0 if decoding == "soft" else 1)
        for rb, title in [(self.r_code, "Code"), (self.r_chan, "Channel"), (self.r_dec, "Decoding (AWGN)")]:
            rb.ax.set_title(title, fontsize=9, loc="left")
        self.r_code.on_clicked(self._on_code)
        self.r_chan.on_clicked(lambda v: self._set(channel=v))
        self.r_dec.on_clicked(lambda v: self._set(decoding=v))
        self.fig.canvas.mpl_connect("button_release_event", self._on_release)
        self.update()

    # -- callbacks ---------------------------------------------------------------------------
    def _on_code(self, label):
        key = CODE_KEYS[[LABELS[k] for k in CODE_KEYS].index(label)]
        self._set(code=key)

    def _on_release(self, event):
        if event.inaxes in (self.s_ebn0.ax, self.s_p.ax):
            changed = (self.s_ebn0.val != self.state["ebn0"]) or (self.s_p.val != self.state["p"])
            if changed:
                self._set(ebn0=float(self.s_ebn0.val), p=float(self.s_p.val))

    def _set(self, **kw):
        self.state.update(kw)
        self.update()

    # -- main update ---------------------------------------------------------------------------
    def update(self):
        st = self.state
        code = get_code(st["code"])
        ch = AWGN(st["ebn0"]) if st["channel"] == "AWGN" else BSC(st["p"])
        dec = st["decoding"] if st["channel"] == "AWGN" else "hard"
        rng_u = np.random.default_rng(11)
        rng_c = np.random.default_rng(11)
        rep_u = CommunicationLink(get_code("uncoded"), ch, decoding=dec).send(self.bits, rng_u)
        rep_c = CommunicationLink(code, ch, decoding=dec).send(self.bits, rng_c)
        self.ims[1].set_data(bits_to_image(rep_u.decoded, self.shape))
        self.ims[2].set_data(bits_to_image(rep_c.decoded, self.shape))
        self.ax_img[1].set_title(f"Uncoded\nBER = {rep_u.ber:.1e}", fontsize=10)
        self.ax_img[2].set_title(f"{LABELS[st['code']]} ({dec})\nBER = {rep_c.ber:.1e}"
                                 if rep_c.ber > 0 else f"{LABELS[st['code']]} ({dec})\nBER = 0  (error-free)",
                                 fontsize=10)

        # text panel
        R = code.rate
        self.ax_txt.clear(); self.ax_txt.set_axis_off()
        if st["channel"] == "AWGN":
            lim = C.min_ebn0_db(R, "bpsk" if dec == "soft" else "hard")
            ok = st["ebn0"] > lim
            lines = [f"Channel: AWGN, Eb/N0 = {st['ebn0']:.2f} dB",
                     f"Es/N0 per coded bit = {10*np.log10(R*10**(st['ebn0']/10)):.2f} dB",
                     f"Code rate R = {code.k}/{code.n} = {R:.3f}",
                     "",
                     f"raw channel BER : {rep_c.raw_ber:.2e}",
                     f"decoded BER     : {rep_c.ber:.2e}",
                     f"decoded FER     : {rep_c.fer:.2e}",
                     "",
                     f"Shannon limit (Gaussian): {C.min_ebn0_db(R):.2f} dB",
                     f"Limit, BPSK {dec}: {lim:.2f} dB",
                     f"gap to limit: {st['ebn0'] - lim:+.2f} dB"]
        else:
            pmax = C.bsc_max_crossover(R)
            ok = st["p"] < pmax
            lines = [f"Channel: BSC, p = {st['p']:.4f}",
                     f"capacity C = 1 - H2(p) = {C.bsc_capacity(st['p']):.3f}",
                     f"Code rate R = {code.k}/{code.n} = {R:.3f}",
                     "",
                     f"raw channel BER : {rep_c.raw_ber:.2e}",
                     f"decoded BER     : {rep_c.ber:.2e}",
                     f"decoded FER     : {rep_c.fer:.2e}",
                     "",
                     f"R < C requires p < {pmax:.4f}"]
        self.ax_txt.text(0.0, 1.0, "\n".join(lines), va="top", ha="left", family="monospace",
                         fontsize=8, color=INK, transform=self.ax_txt.transAxes)
        verdict = ("R < C : reliable communication is POSSIBLE\n(with a good enough code)" if ok else
                   "R > C : reliable communication is\nIMPOSSIBLE with ANY code (Shannon)")
        self.ax_txt.text(0.0, 0.02, verdict, va="bottom", ha="left", fontsize=8.5, weight="bold",
                         color="#008300" if ok else "#c43c3b", transform=self.ax_txt.transAxes)

        # BER plot
        ax = self.ax_ber
        ax.clear()
        kind = "awgn" if st["channel"] == "AWGN" else "bsc"
        if kind == "awgn":
            e = np.linspace(-2, 11, 200)
            ax.semilogy(e, T.ber_uncoded_bpsk(e), color=STYLE["uncoded"]["color"], lw=1.6, label="Uncoded (theory)")
            for d in ("hard", "soft"):
                cv = self.curves.get((st["code"], "awgn", d))
                if cv is not None:
                    ax.semilogy(cv[:, 0], cv[:, 1], color=STYLE[st["code"]]["color"], lw=1.6,
                                ls="-" if d == "soft" else "--", label=f"{LABELS[st['code']]}, {d} (sim.)")
            ax.axvline(C.min_ebn0_db(R), color=INK, ls=":", lw=1.2, label=f"Shannon limit R={R:.2f}")
            x0 = st["ebn0"]
            ax.set_xlim(-2, 11); ax.set_xlabel("Eb/N0 [dB]")
        else:
            pp = np.logspace(-3, np.log10(0.3), 200)
            ax.loglog(pp, pp, color=STYLE["uncoded"]["color"], lw=1.6, label="Uncoded")
            cv = self.curves.get((st["code"], "bsc", "hard"))
            if cv is not None:
                ax.loglog(cv[:, 0], cv[:, 1], color=STYLE[st["code"]]["color"], lw=1.6,
                          label=f"{LABELS[st['code']]} (sim.)")
            ax.axvline(C.bsc_max_crossover(R), color=INK, ls=":", lw=1.2, label=f"capacity limit R={R:.2f}")
            x0 = max(st["p"], 1e-3)
            ax.set_xlim(1e-3, 0.3); ax.set_xlabel("crossover probability p")
        ax.axvline(x0, color=INK_2, lw=0.8)
        if rep_c.ber > 0:
            ax.plot([x0], [rep_c.ber], "o", ms=9, color=STYLE[st["code"]]["color"], mec="white", mew=1.5,
                    label="this transmission", zorder=5)
        if rep_u.ber > 0:
            ax.plot([x0], [rep_u.ber], "o", ms=8, color=STYLE["uncoded"]["color"], mec="white", mew=1.5, zorder=5)
        ax.set_ylim(1e-6, 0.6)
        ax.set_ylabel("BER")
        ax.grid(True, which="both", alpha=0.4)
        ax.legend(loc="lower left", fontsize=7.5)
        self.fig.suptitle("End-to-end link: source -> encoder -> BPSK -> channel -> decoder -> sink",
                          fontsize=11, weight="bold", y=0.985)
        self.fig.canvas.draw_idle()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", type=Path, default=None, help="render once to a file and exit")
    ap.add_argument("--ebn0", type=float, default=2.5)
    ap.add_argument("--code", default="hamming74", choices=CODE_KEYS)
    args = ap.parse_args()
    demo = Demo(ebn0=args.ebn0, code=args.code)
    if args.save:
        demo.fig.savefig(args.save, dpi=110)
        print(f"saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
