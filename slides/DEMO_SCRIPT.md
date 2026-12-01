# Live demo script (about 5 minutes, Presenter B)

## Before the talk (do this once, at home and again on the classroom PC)
```bash
cd <project folder>                 # the folder that contains linksim/, demo/, results/
pip install -r requirements.txt
python -m pytest -q                 # expect: 29 passed
python demo/interactive.py          # make sure a window opens; then close it
```
- Open a terminal with a **large font** (≥ 18 pt) and maximise it.
- Keep `results/full/figures/` open in a file browser as the fallback.
- If the classroom PC has no Python, run the demo from your own laptop.

---

## Step 1: one codeword, step by step (≈ 1 min)
```bash
python demo/walkthrough.py
```
**Say:** "This is the whole link for a single Hamming (7,4) codeword. We have the message, the codeword u·G, the BPSK symbols and the noisy samples at 3 dB. Then come the hard bits, the syndrome, and the soft ML decoder comparing the LLRs with all 16 codewords."

**Expect:** both decoders print CORRECT. Then show the case where soft decoding wins:
```bash
python demo/walkthrough.py --ebn0 1 --seed 12
```
**Expect (verified):** message `[0 1 1 1]`, 2 channel bit errors. The syndrome `[0 1 1]` points at the
wrong bit, so the hard decoder outputs `[0 1 0 0]` and prints WRONG. The soft ML decoder still
picks the right codeword (score +14.03 against +13.78 for the runner-up) and prints CORRECT.
**Say:** "Two bits were flipped, but one of them, −0.01, was barely flipped. The hard decoder
throws that information away. The soft decoder uses it." (The script numbers bits from 0, so
"bit 2" is c₃ in the slide's syndrome table.) Other seeds with the same behaviour at 1 dB: 26, 46, 50.

## Step 2: a text message through the channel (≈ 1 min)
```bash
python demo/send_text.py --ebn0 3
```
**Say:** "Same Shannon quote, same channel at 3 dB. Uncoded, it has visible typos. Notice that Hamming's *raw* channel BER is higher than uncoded, because each coded bit has less energy. After decoding it is better. LDPC delivers the text perfectly."

**Expect (verified with the default seed):** uncoded BER ≈ 1.6e-2, Repetition (3,1) ≈ 2.8e-2
(worse than uncoded!) and Hamming (7,4) ≈ 2.0e-2, all with visibly corrupted text. Conv K=7 and LDPC
give BER 0 and the text is perfect. A final table compares the raw channel BER (higher for coded
links) with the decoded BER.

Optional BSC version:
```bash
python demo/send_text.py --channel bsc --p 0.05
```

## Step 3: interactive GUI (≈ 2 min)
```bash
python demo/interactive.py
```
1. Start with Hamming (7,4) at **2.5 dB**. The coded image is only slightly better than the uncoded one.
2. Click **LDPC**. The image becomes error-free. **Say:** "Same channel, same noise: a long code with iterative decoding."
3. Drag the slider down to about **0 dB**. The text turns red, "R > C ... IMPOSSIBLE with ANY code". **Say:** "Here we are below the Shannon limit for this rate. No code can work, and LDPC collapses too."
4. Switch **Decoding → hard** at 3 dB with LDPC. The image degrades, which shows the ~2 dB loss from hard decisions.
5. Switch **Channel → BSC**, choose LDPC and move p from 0.04 to about 0.09. It breaks before the capacity limit of 0.11.

The lower plot shows where the current transmission lies on the simulated BER curve and where the Shannon limit is.

## Step 4: optional, only if time allows (≈ 30 s)
```bash
python demo/live_ber.py
```
It draws BER curves point by point while the Monte Carlo runs (about 25 s).

---

## Fallback if something fails
- **GUI does not open** (no display or backend error): run
  `python demo/interactive.py --save gui.png` and open `gui.png`. Alternatively, show
  `results/full/figures/demo_image.png`.
- **Python not available:** show the PNGs in `results/full/figures/` in this order:
  `demo_image.png`, `validation.png`, `awgn_ber_all.png`, `capacity_plane.png`.
- **A run is slow:** LDPC is the heaviest part. Keep `--codes uncoded hamming74 conv_k7` for `send_text.py`.
- Never re-run the full simulation campaign live. It takes several minutes.
