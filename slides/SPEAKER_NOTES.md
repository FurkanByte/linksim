# Speaker notes (25 min total)

Two presenters. **Presenter A** covers the problem and theory (slides 1–8, about 10 min).
**Presenter B** covers decoding, simulation, results and the demo (slides 9–19, about 15 min including about 5 min of live demo).
Times are cumulative targets. 🇹🇷 lines give a one-sentence Turkish summary for rehearsal.

---

### 1. Title (A, 0:00–0:30)
- Introduce both team members. One sentence: "We built a complete digital link in Python and measured how far real codes are from Shannon's limit."
- 🇹🇷 *Kendimizi tanıtıyoruz: Python'da uçtan uca bir haberleşme linki kurduk ve kodların Shannon limitine ne kadar uzak olduğunu ölçtük.*

### 2. The problem (A, 0:30–1:45)
- Read the Shannon quote briefly.
- The channel coding theorem says every rate below capacity C is achievable, and nothing above it is.
- Shannon's proof uses random codes. It shows good codes exist but does not tell us how to build them, and that gap took 50 years to close.
- Our goal is to **quantify that gap in dB** for real codes.
- 🇹🇷 *Shannon, C'nin altındaki her hızın hatasız iletilebileceğini kanıtladı ama kodu nasıl kuracağımızı söylemedi; biz bu açığı dB cinsinden ölçüyoruz.*

### 3. System model (A, 1:45–3:00)
- Walk the diagram left to right: source → encoder (u·G) → BPSK (0→+1, 1→−1) → channel → demodulator → decoder → BER/FER.
- A hard decision is just the sign of y. A soft decision is the LLR 2y/σ², which tells the decoder how sure each bit is.
- BER counts wrong information bits. FER counts frames that contain at least one error.
- 🇹🇷 *Bloklar: kaynak, kodlayıcı, BPSK, kanal, demodülatör, çözücü; hard karar işaret, soft karar LLR=2y/σ².*

### 4. Two channels (A, 3:00–4:15)
- BSC: each bit flips with probability p. Its capacity is 1 − H₂(p). Example: p = 0.11 gives exactly half a bit per use.
- AWGN: Shannon–Hartley gives ½ log₂(1+SNR) per real dimension. Only Gaussian inputs achieve it, and BPSK saturates at 1 bit.
- Hard-deciding an AWGN channel turns it into a BSC with p = Q(√(2R Eb/N0)). That equation links the two parts of the project.
- 🇹🇷 *BSC kapasitesi 1−H₂(p), AWGN kapasitesi ½log₂(1+SNR); AWGN'de hard karar vermek onu BSC'ye çevirir.*

### 5. Fair normalisation (A, 4:15–5:30)
- **The most important slide for correctness.** A code of rate R sends n > k bits, so every coded bit gets only R·E_b of energy.
- Therefore σ² = 1/(2R Eb/N0). If you forget R, coded systems look 10·log10(1/R) dB too good.
- Example: at 3 dB, Hamming sees *more* raw errors (6.6 %) than uncoded transmission (2.3 %), and still has to come out ahead.
- 🇹🇷 *Adil karşılaştırma için σ²=1/(2R·Eb/N0); kodlu bitler daha az enerji taşıdığı için kanal hatası artar.*

### 6. Shannon limit (A, 5:30–7:00)
- Write R ≤ ½ log₂(1 + 2R Eb/N0) and solve for Eb/N0 ≥ (2^{2R} − 1)/(2R).
- As R → 0 this becomes ln 2, which is −1.59 dB. Below that value no code of any rate can work.
- Table: at rate 1/2 the limit is 0 dB with Gaussian inputs, 0.19 dB with BPSK and 1.77 dB with hard decisions.
- 🇹🇷 *R≤C eşitsizliğinden Eb/N0≥(2^{2R}−1)/(2R) çıkar; R→0'da −1.59 dB mutlak sınır.*

### 7. Capacity curves (A, 7:00–8:15)
- Left: the BSC capacity curve, which is symmetric around p = 0.5.
- Right: the Gaussian input curve keeps growing, BPSK saturates at 1, and hard decisions lose about 2 dB.
- 🇹🇷 *BPSK düşük SNR'da Gauss'a yakın, 1 bitte doyar; hard karar ~2 dB kaybettirir.*

### 8. The codes (A, 8:15–10:00)
- Repetition: send the same bit n times and decode by majority vote. Hamming (7,4): G = [I | P], H = [Pᵀ | I].
- Every column of H is a distinct non-zero 3-bit vector, so the syndrome directly names the flipped bit.
- d_min = 3 and the code is perfect: 16 · 8 = 128 = 2⁷, so the radius-1 spheres tile the whole space.
- **Hand over to Presenter B.**
- 🇹🇷 *Hamming(7,4): sendrom hatalı bitin konumunu gösterir; d_min=3, mükemmel (perfect) kod.*

### 9. Hard vs soft (B, 10:00–11:15)
- Hard ML means minimum Hamming distance. For a perfect code that is exactly syndrome decoding.
- Soft ML means maximum correlation with the LLRs. We search all 16 codewords, Viterbi does the same job for convolutional codes and BP for LDPC.
- Asymptotic gains: 2.3 dB soft and 0.6 dB hard.
- 🇹🇷 *Hard ML = en yakın kod sözcüğü (Hamming mesafesi), soft ML = LLR ile en büyük korelasyon.*

### 10. Simulation & validation (B, 11:15–12:30)
- Monte Carlo: simulate until at least 200 bit errors are seen, so the relative accuracy is about 7 %. Low-BER LDPC points use up to 40 million bits.
- Four panels: uncoded vs the Q-function, exact BSC enumeration, hard decisions computed exactly through the BSC mapping, and the union bound.
- Every simulated point lies on its theoretical curve, so the simulator can be trusted.
- 🇹🇷 *Her simülasyon noktası teorik eğrinin üzerine oturuyor, yani sonuçlar güvenilir.*

### 11. BSC results (B, 12:30–13:45)
- Left: BER versus p. Repetition looks good at low rate, but rate is the price.
- Right: the capacity plane. The arrows show how far each code is from the capacity curve.
- Hamming tolerates p = 0.0033 while capacity allows 0.088. LDPC reaches 0.053 against a limit of 0.11.
- 🇹🇷 *BSC'de Hamming p=0.0033'e dayanıyor, kapasite 0.088'e izin veriyor; LDPC 0.053 ile limite en yakın.*

### 12. AWGN block codes (B, 13:45–15:00)
- **The repetition paradox:** soft repetition gives exactly the uncoded curve, because energy splitting and recombining cancel. Hard repetition is *worse* than no coding (−1.4 dB).
- Hamming (7,4) gains 0.4 dB with hard and 1.8 dB with soft decoding. Soft decoding is worth about 1.4 dB on the Hamming codes (1.9–2.2 dB on the long codes).
- 🇹🇷 *Repetition soft'ta kodsuzla aynı, hard'da daha kötü; Hamming soft 1.8 dB kazanç.*

### 13. Conv + LDPC (B, 15:00–16:15)
- The K=7 convolutional code reaches 4.24 dB and the LDPC code 2.66 dB at BER 10⁻⁵.
- The dash-dot curve is the Shannon BER bound for rate 1/2 (rate–distortion). No rate-1/2 code can operate to its left.
- 🇹🇷 *Uzun blok + iteratif soft çözme (LDPC) limite 2.65 dB'ye kadar yaklaşıyor.*

### 14. Capacity plane (B, 16:15–17:00)
- The headline plot: the y-axis is rate, the x-axis is the Eb/N0 required at 10⁻⁵.
- The black curve is the wall. Filled markers are soft decoding, hollow markers are hard decoding, and each code's horizontal distance to the wall is its gap.
- 🇹🇷 *Her noktanın siyah eğriye yatay uzaklığı = kapasiteye olan açık.*

### 15. Gap table (B, 17:00–17:45)
- The gap goes from 7.5 dB for Hamming soft, to 4.3 dB for convolutional, to 2.65 dB for LDPC.
- 🇹🇷 *Açık: Hamming 7.5 dB → evrişimli 4.3 dB → LDPC 2.65 dB.*

### 16. Finite block length (B, 17:45–18:45)
- Why can't Hamming get closer? With n = 7 the noise does not average out.
- The normal approximation says even the best possible (7,4) code needs about 5.5 dB at FER 10⁻³.
- At n = 1008 the bound is about 1.1 dB. Capacity is a limit as n → ∞.
- 🇹🇷 *n=7 çok kısa; en iyi (7,4) kod bile ~5.5 dB ister. Kapasite n→∞ limitidir.*

### 17. Live demo (B, 18:45–23:30), see DEMO_SCRIPT.md
- 🇹🇷 *Canlı demo: walkthrough, metin gönderimi, etkileşimli arayüz.*

### 18. Take-aways (A, 23:30–24:30)
- Read the five points. Stress the fair normalisation and the order of magnitude of the gaps: 7–9 dB for short codes and 2.65 dB for LDPC.
- 🇹🇷 *Özet: kapasite hesaplanabilir bir duvar; kısa kodlar 7–9 dB uzak, LDPC 2.65 dB.*

### 19. Questions (both, 24:30–25:00)
- Backup slides cover the BSC capacity proof, the union bound, the BP equations and Viterbi.

---

## Likely questions (prepare answers)
1. **Why is soft repetition the same as uncoded?** n copies of energy E_b/n combine, using the sum of LLRs, into one observation with energy E_b. Pb = Q(√(2Eb/N0)) is identical.
2. **Why does hard decoding lose about 2 dB?** Quantising y to one bit discards the reliability information. The capacity of the induced BSC is lower (π/2, i.e. 1.96 dB, in the R→0 limit).
3. **How do you know the simulation is right?** It matches the exact enumeration on the BSC, the Q-function for uncoded BPSK, the exact hard-decision AWGN curves and the union bound. 29 unit tests also pass.
4. **Why BER 10⁻⁵?** It is a common engineering reference. The table also gives values at 10⁻⁴.
5. **How would you close the remaining 2.65 dB?** Longer blocks (n of 10⁴–10⁵), irregular LDPC degree distributions, turbo or polar codes with list decoding.
6. **Is the Hamming syndrome decoder ML?** Yes on the BSC. The code is perfect, so every received word is within distance 1 of exactly one codeword.
7. **Confidence intervals?** A Wilson interval is computed for every point. With 200 errors the relative standard deviation is about 7 %.
