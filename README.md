# linksim — How close can real codes get to the Shannon limit?

An end-to-end digital communication link simulator written in Python for an
**Information Theory term project**. A bit stream is protected by an error-correcting
code, BPSK-modulated, sent through a noisy channel (BSC or AWGN), decoded with hard or
soft decisions, and the measured BER/FER is compared with the limits from Shannon's
channel coding theorem, **in dB**.

> 🇹🇷 Türkçe özet için [aşağıya](#-türkçe-özet) bakın.

![From Hamming to LDPC: closing the gap to capacity](results/full/figures/awgn_ber_all.png)

## Contents

- [Headline result](#headline-result)
- [The link](#the-link)
- [Quick start](#quick-start)
- [Results](#results)
- [Report and presentation](#report-and-presentation)
- [Repository layout](#repository-layout)
- [How the requirements are covered](#how-the-requirements-are-covered)
- [Conventions](#conventions)
- [Validation](#validation)
- [Türkçe özet](#-türkçe-özet)

## Headline result

At BER = 10⁻⁵ on the AWGN channel:

| | Required E<sub>b</sub>/N<sub>0</sub> | Gap to the Shannon limit |
|---|---:|---:|
| Uncoded BPSK | 9.59 dB | 7.8 dB |
| Hamming (7,4), soft ML decoding | 7.77 dB | **7.5 dB** |
| Convolutional K=7, Viterbi | 4.24 dB | 4.3 dB |
| LDPC n=1008, belief propagation | 2.66 dB | **2.65 dB** |

Short block codes stay far from capacity. Getting close needs **long blocks, soft
information and iterative decoding** — exactly the gap that took coding theory 50 years
to close after Shannon (1948).

## The link

```
Source ─► Channel encoder ─► BPSK ─► Channel (BSC / AWGN) ─► Demodulator ─► Decoder ─► Sink
 random    Repetition (3,1),(5,1)    p  or  Eb/N0             hard bits      syndrome / ML /    BER, FER
 bits,     Hamming (7,4),(15,11)                              or LLRs        Viterbi / BP       vs. Shannon
 text,     Convolutional K=3, K=7
 images    LDPC (3,6), n=1008
```

Every code has both `decode_hard` (on the channel's hard bits) and `decode_soft`
(on log-likelihood ratios).

## Quick start

Requires Python 3.10+.

```bash
git clone https://github.com/FurkanByte/linksim.git
cd linksim
pip install -r requirements.txt
python -m pytest -q                          # 29 unit tests, a few seconds
```

### Demos

```bash
python demo/walkthrough.py                   # one Hamming (7,4) codeword through the link, every step printed
python demo/walkthrough.py --ebn0 0 --seed 4 # noisier channel: watch the decoder fail
python demo/send_text.py --ebn0 3            # send a text message with 5 different codes
python demo/interactive.py                   # GUI: sliders for Eb/N0 or p, choose code/channel/decoding
python demo/live_ber.py                      # live Monte-Carlo BER curves (~25 s)
```

Sample output of `walkthrough.py`:

```
2) ENCODER     codeword c = uG    = [1 1 0 0 0 1 1]   (first 4 = message, last 3 = parity)
3) BPSK        x = 1 - 2c         = [-1.00 -1.00 +1.00 +1.00 +1.00 -1.00 -1.00]
4) AWGN        Eb/N0 = 3.0 dB -> Es/N0 = R*Eb/N0 = 0.57 dB, sigma = 0.662
5) DEMOD       hard bits r = [y<0] = [1 1 0 0 0 1 1]   (0 channel bit error(s))
               LLR = 2y/sigma^2   = [-2.08 -3.56 +0.62 +7.29 +5.91 -6.18 -2.81]
6) HARD DECODE syndrome s = rH^T  = [0 0 0]  -> no error detected
```

### Reproducing the results

```bash
python experiments/run_simulations.py --quick && python experiments/make_figures.py --quick   # ~1-2 min
python experiments/run_simulations.py        # full campaign: 355 operating points, ~2.2 billion bits
python experiments/make_figures.py           # all figures, LaTeX tables and summary.json
```

The full campaign is cached per operating point (re-running only simulates missing
points) and runs in parallel. Our run took about 7 minutes on a multi-core desktop; expect longer on a laptop.
The results used in the report are already committed in `results/full/`.

## Results

### AWGN channel (BPSK, BER = 10⁻⁵)

| Code | R | Decoding | Required E<sub>b</sub>/N<sub>0</sub> | Coding gain | Shannon limit | Gap |
|---|---:|---|---:|---:|---:|---:|
| Uncoded BPSK | 1 | – | 9.59 dB | – | 1.76 dB | 7.83 dB |
| Repetition (3,1) | 1/3 | hard | 11.03 dB | −1.44 dB | −0.55 dB | 11.58 dB |
| Repetition (3,1) | 1/3 | soft | 9.57 dB | 0.02 dB | −0.55 dB | 10.12 dB |
| Hamming (7,4) | 4/7 | hard | 9.18 dB | 0.41 dB | 0.24 dB | 8.94 dB |
| Hamming (7,4) | 4/7 | soft | 7.77 dB | 1.82 dB | 0.24 dB | 7.53 dB |
| Hamming (15,11) | 11/15 | soft | 7.02 dB | 2.57 dB | 0.80 dB | 6.22 dB |
| Conv. K=3 (7,5) | ≈1/2 | soft | 5.87 dB | 3.71 dB | −0.01 dB | 5.88 dB |
| Conv. K=7 (171,133) | ≈1/2 | soft | 4.24 dB | 5.35 dB | −0.02 dB | 4.26 dB |
| LDPC n=1008 (3,6) | ≈1/2 | hard | 4.54 dB | 5.05 dB | 0.01 dB | 4.53 dB |
| **LDPC n=1008 (3,6)** | ≈1/2 | soft | **2.66 dB** | **6.93 dB** | 0.01 dB | **2.65 dB** |

The "Shannon limit" column is the Gaussian-input limit for each code's rate. Other
reference limits at R = 1/2: 0.19 dB with BPSK input, 1.77 dB with BPSK and hard
decisions. As R → 0 the limit is −1.59 dB (ln 2).
All rows, including the hard-decision ones: [`results/full/tables/`](results/full/tables/);
every number: [`results/full/summary.json`](results/full/summary.json).

Three observations worth remembering:

1. **Repetition codes give no gain.** With soft decisions they are exactly as good as
   uncoded BPSK; with hard decisions they are 1.4–1.7 dB *worse*. Spending energy on
   repeats only pays off if the decoder can exploit structure.
2. **Hard decisions cost about 2 dB.** Throwing away the reliability of each bit turns the
   AWGN channel into a BSC; the measured hard/soft difference is 1.4 dB for Hamming (7,4)
   and 1.9 dB for LDPC, close to the ~2 dB theory predicts.
3. **Block length matters.** Hamming (7,4) cannot get much closer, even in principle: the
   finite-blocklength (normal approximation) bound shows that even the best possible
   length-7 code needs about 5.5 dB at FER 10⁻³.

### BSC

At BER 10⁻⁴, Hamming (7,4) tolerates a crossover probability of p = 0.0033, about 4 % of
the p<sub>max</sub> = 0.0876 that capacity permits at its rate. The LDPC code reaches
p = 0.053, 49 % of its limit.

<table>
  <tr>
    <td><img src="results/full/figures/capacity_plane.png" alt="Operating points vs. capacity"></td>
    <td><img src="results/full/figures/bsc_ber.png" alt="BER over the BSC"></td>
  </tr>
  <tr>
    <td align="center"><sub>Each code's operating point against the capacity curve</sub></td>
    <td align="center"><sub>BER over the BSC: exact analysis (lines) vs. simulation (markers)</sub></td>
  </tr>
</table>

### Image transmission at E<sub>b</sub>/N<sub>0</sub> = 2.5 dB

![The same image sent with different codes](results/full/figures/demo_image.png)

## Report and presentation

Both are written in LaTeX, in English, with full Turkish translations.

| | English | Türkçe |
|---|---|---|
| Report (~30 pages) | [`report/main.pdf`](report/main.pdf) · [source](report/main.tex) | [`report/main_tr.pdf`](report/main_tr.pdf) · [kaynak](report/main_tr.tex) |
| Slides (23) | [`slides/slides.pdf`](slides/slides.pdf) · [source](slides/slides.tex) | [`slides/slides_tr.pdf`](slides/slides_tr.pdf) · [kaynak](slides/slides_tr.tex) |
| Speaker notes | [`SPEAKER_NOTES.md`](slides/SPEAKER_NOTES.md) | [`SPEAKER_NOTES_TR.md`](slides/SPEAKER_NOTES_TR.md) |
| Live-demo script | [`DEMO_SCRIPT.md`](slides/DEMO_SCRIPT.md) | [`DEMO_SCRIPT_TR.md`](slides/DEMO_SCRIPT_TR.md) |
| Short report (11 pages) | [`simple_report.pdf`](simplified/report/simple_report.pdf) | [`simple_report_tr.pdf`](simplified/report/simple_report_tr.pdf) |
| Short slides (14 + 2 backup) | [`simple_slides.pdf`](simplified/slides/simple_slides.pdf) | [`simple_slides_tr.pdf`](simplified/slides/simple_slides_tr.pdf) · [konuşma notları](simplified/slides/KONUSMA_NOTLARI.md) |
| Q&A study guide | – | [`CALISMA_REHBERI.md`](simplified/CALISMA_REHBERI.md) |

**Compiling.** On Overleaf, upload the whole `report/` (or `slides/`) folder and choose the
main file (`main.tex` / `main_tr.tex`). Locally, `pdflatex` + `bibtex` work, and so do
XeLaTeX, LuaLaTeX and [Tectonic](https://tectonic-typesetting.github.io/):

```bash
cd report && tectonic main_tr.tex
```

The Turkish files detect the engine and load the right font setup automatically.

## Repository layout

```
linksim/                the simulator (importable package)
  source.py             bit sources: random bits, text, files, images
  codes.py              Uncoded, Repetition, Hamming, generic linear code (ML),
                        Convolutional (Viterbi), LDPC (belief propagation)
  modulation.py         BPSK mapping, hard decisions, LLRs
  channels.py           BSC and AWGN, with the Eb/N0 <-> noise-variance normalisation
  capacity.py           capacities, Shannon limits, BER bound, finite-blocklength approximation
  theory.py             closed-form / exact BER and FER used for validation
  link.py               readable Transmitter -> Channel -> Receiver pipeline (used by the demos)
  simulate.py           vectorised, parallel Monte-Carlo BER/FER estimation
  registry.py           named code configurations ("hamming74", "conv_k7", "ldpc", ...)
  plotting.py           shared figure style
experiments/
  run_simulations.py    the full simulation campaign -> results/<mode>/data/simulations.json
  make_figures.py       figures, LaTeX tables, summary.json (also copied into report/ and slides/)
demo/                   walkthrough, send_text, interactive GUI, live BER curves
tests/                  pytest unit tests: codes, channels, capacity, simulation vs. theory
results/full/           simulation data, figures (PDF + PNG), LaTeX tables, summary.json
report/                 LaTeX report  (sections/ = English, sections_tr/ = Turkish)
slides/                 Beamer presentation, speaker notes, demo script (EN + TR)
simplified/             short versions of the report and slides (EN + TR), speaker notes, Q&A study guide
docs/                   Turkish study guide and project summary
```

## How the requirements are covered

| Requirement | Where |
|---|---|
| Source: random bits, text file | `linksim/source.py` (also files and images) |
| Block codes: Hamming (7,4), repetition | `linksim/codes.py` → `HammingCode`, `RepetitionCode` |
| Modulation: BPSK | `linksim/modulation.py` |
| BSC, C = 1 − H₂(p) | `linksim/channels.py` → `BSC`; `linksim/capacity.py` → `bsc_capacity` |
| AWGN with E<sub>b</sub>/N<sub>0</sub>, C = ½ log₂(1 + SNR) | `channels.py` → `AWGN`; `capacity.py` → `awgn_capacity`, `shannon_limit_ebn0` |
| Hard- and soft-decision decoding | `decode_hard` / `decode_soft` on every code |
| BER and FER | `linksim/simulate.py` (Monte Carlo), `linksim/link.py` (`LinkReport`) |
| Comparison with the Shannon limit | `capacity.py` (Gaussian, BPSK and hard-decision limits, finite-length bound), `experiments/make_figures.py` |
| Extensions | convolutional codes + Viterbi, LDPC + belief propagation, Hamming (15,11), exact BSC analysis, union bounds, normal approximation |

## Conventions

These matter for getting correct numbers:

- **BPSK:** bit 0 → +1, bit 1 → −1, E<sub>s</sub> = 1. LLR = ln P(0|y)/P(1|y) = 2y/σ².
- **Fair comparison:** σ² = 1 / (2 R · E<sub>b</sub>/N<sub>0</sub>). Each coded bit carries
  only R·E<sub>b</sub> of energy, so codes are compared per *information* bit — the same
  way the Shannon limit is stated. Without the factor R a rate-1/3 code would look
  4.8 dB better than it really is.
- **Stopping rule:** each Monte-Carlo point runs until at least 200 bit errors and
  30–50 frame errors, or until a bit budget of up to 5·10⁷ bits is used. Points with fewer than 5 errors
  are not plotted. Confidence intervals are Wilson score intervals.
- **Reproducibility:** every operating point has a fixed seed derived from
  (code, channel, decoding, parameter), so results are identical across runs.

## Validation

Before any result is used, the simulator is checked against theory: uncoded BPSK against
Q(√(2E<sub>b</sub>/N<sub>0</sub>)), every block code on the BSC against exact binomial
error sums, hard-decision AWGN against the equivalent BSC, and soft ML decoding against
the union bound (figure below). The unit tests in `tests/` automate the uncoded-BPSK and
BSC checks and also verify code properties: Hamming structure and weight distribution,
syndrome decoding = hard ML decoding, the convolutional free distance, LDPC structure, and
noiseless round trips for every code.

![Validation of the simulator against closed-form results](results/full/figures/validation.png)

---

## 🇹🇷 Türkçe özet

**Bilgi Teorisi dönem projesi.** Bitleri gürültülü bir kanaldan (BSC ve AWGN) geçirip hata
düzeltme kodlarıyla koruyoruz, BER/FER'i Monte Carlo benzetimiyle ölçüyoruz ve sonuçları
Shannon'ın kanal kodlama teoreminin verdiği sınırla **dB cinsinden** karşılaştırıyoruz.

**Ana sonuç** (AWGN, BER = 10⁻⁵):

- Kodsuz BPSK 9.59 dB gerektiriyor.
- **Hamming (7,4)** yumuşak kararlı çözmeyle 7.77 dB'ye iniyor (1.82 dB kodlama kazancı), ama
  Shannon sınırına hâlâ **7.5 dB** uzakta.
- K=7 evrişimli kod 4.24 dB'ye, **LDPC (n=1008)** ise 2.66 dB'ye ulaşıyor: Shannon sınırına
  yalnızca **2.65 dB** kalıyor.
- Tekrarlama kodları hiç kazanç sağlamıyor; sert kararla kodsuzdan bile kötü.
- Kapasiteye yaklaşmak için **uzun blok, yumuşak bilgi ve iteratif çözme** gerekiyor.

**Hızlı başlangıç:**

```bash
pip install -r requirements.txt
python -m pytest -q              # 29 test
python demo/walkthrough.py       # tek bir Hamming kod sözcüğü adım adım
python demo/interactive.py       # sürgülü arayüz
```

**Türkçe belgeler:**

- Rapor: [`report/main_tr.pdf`](report/main_tr.pdf)
- Sunum: [`slides/slides_tr.pdf`](slides/slides_tr.pdf)
- Konuşma notları: [`slides/SPEAKER_NOTES_TR.md`](slides/SPEAKER_NOTES_TR.md)
- Demo betiği: [`slides/DEMO_SCRIPT_TR.md`](slides/DEMO_SCRIPT_TR.md)
- Çalışma rehberi (sözlü sınava hazırlık): [`docs/CALISMA_REHBERI.md`](docs/CALISMA_REHBERI.md)
