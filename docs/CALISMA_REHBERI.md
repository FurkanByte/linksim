# Çalışma Rehberi (Türkçe)

Bu dosya projeyi **anlamanız ve savunmanız** için yazıldı. Sunumda hoca kodun ve
matematiğin her satırını sorabilir. Bu rehberi okuyup aşağıdaki komutları kendiniz
çalıştırırsanız hazır olursunuz.

---

## 1. Projenin tek cümlelik özeti

> Bitleri gürültülü bir kanaldan (BSC ve AWGN) geçirip hata düzeltme kodlarıyla koruyoruz,
> BER/FER'i Monte-Carlo ile ölçüyoruz ve **Shannon'ın "bundan iyisi imkânsız" dediği sınıra
> ne kadar yaklaştığımızı** dB cinsinden gösteriyoruz.

Ana sonuç:
- **Hamming (7,4)** Shannon limitine **~7.5 dB** uzakta kalıyor.
- **LDPC (n=1008)** bu açığı **~2.7 dB**'e indiriyor.
- Kısa kodlar kapasiteden uzak kalır. Kapasiteye yaklaşmak için **uzun blok, soft bilgi ve iteratif decoding** gerekir.

---

## 2. Temel kavramlar (sözlü sınav seviyesi)

### Entropi ve kapasite
- **İkili entropi:** H₂(p) = −p log₂p − (1−p) log₂(1−p). p=0.5'te en büyük değerini (1 bit) alır.
- **Kanal kapasitesi:** C = max over p(x) of I(X;Y). Kanal kullanımı başına güvenilir biçimde aktarılabilecek maksimum bit sayısıdır.
- **Kanal kodlama teoremi (Shannon 1948):**
  - R < C ise hata olasılığı istendiği kadar küçük yapılabilir; yeterince uzun bir kod vardır.
  - R > C ise hiçbir kod hatayı sıfıra indiremez.
  - Teorem kodun **varlığını** söyler ama nasıl inşa edileceğini söylemez. Projenin konusu tam olarak bu boşluk.

### BSC (Binary Symmetric Channel)
- Her bit bağımsız olarak p olasılıkla ters çevrilir.
- **C = 1 − H₂(p).** İspatı: I(X;Y) = H(Y) − H(Y|X) = H(Y) − H₂(p) ≤ 1 − H₂(p). Eşitlik, giriş uniform olduğunda sağlanır.
- Örnek: p = 0.11 ise C ≈ 0.5. Yani rate 1/2 bir kod en fazla p ≈ 0.11'e dayanabilir.

### AWGN kanalı
- y = x + n, n ~ N(0, σ²).
- **C = ½ log₂(1 + SNR)** (gerçek boyut başına). Gaussian giriş, verilen güç için diferansiyel entropiyi maksimize ettiği için optimumdur.
- **Shannon limiti:** R ≤ ½ log₂(1 + 2R·Eb/N0) eşitsizliğinden **Eb/N0 ≥ (2^{2R} − 1)/(2R)** çıkar.
  - R → 0 iken bu değer **ln 2 = −1.59 dB**'e gider. Hiçbir sistem bunun altında güvenilir iletişim yapamaz.
  - R = 1/2 için 0 dB, R = 4/7 için 0.24 dB.
- **BPSK kısıtlı (BI-AWGN) kapasite:** Giriş sadece ±1 olabildiği için kapasite biraz düşer. R = 1/2 için limit 0.19 dB.
- **Hard decision:** Alıcı önce işarete bakıp karar verirse kanal bir BSC'ye dönüşür (p = Q(√(2R·Eb/N0))). Bunun bedeli yaklaşık **2 dB**'dir; R → 0 iken limit −1.59 yerine +0.37 dB olur.

### En önemli tuzak: Eb/N0 normalizasyonu
- Rate'i R olan bir kodda kodlu bit başına enerji **E_s = R·E_b** olur.
- Bu yüzden gürültü varyansı **σ² = 1/(2R·Eb/N0)** alınmalı. Kodda: `linksim/channels.py` içindeki `awgn_sigma2`.
- Bunu yapmazsanız kodlu sistem haksız biçimde 10·log₁₀(1/R) dB daha iyi görünür.
- Sonuç olarak aynı Eb/N0'da kodlu sistemin **ham kanal BER'i daha kötüdür**: `send_text.py` çıktısında Hamming'in channel BER'i %6.8, kodlamasız sistemin %1.6. Decoder bu fazladan hatayı telafi etmek zorunda.

### Kodlar
| Kod | (n,k) | R | d_min | Düzeltir | Decoder |
|---|---|---|---|---|---|
| Repetition | (3,1) | 1/3 | 3 | 1 hata | çoğunluk oyu (hard), LLR toplamı (soft) |
| Hamming | (7,4) | 4/7 | 3 | 1 hata | sendrom (hard), 16 kod sözcüğüne ML korelasyon (soft) |
| Hamming | (15,11) | 11/15 | 3 | 1 hata | aynı |
| Konvolüsyonel K=7 | (1012,500) | ≈1/2 | d_free=10 | | Viterbi |
| LDPC (3,6) | (1008,506) | ≈1/2 | | | belief propagation (sum-product) |

- **t = ⌊(d_min − 1)/2⌋** hata düzeltilir. Hamming için d_min = 3 olduğundan t = 1.
- **Hamming bir "perfect" koddur:** 2⁴ · (1 + 7) = 2⁷. Yarıçapı 1 olan küreler uzayı boşluksuz doldurur. Bu yüzden sendrom decoding, ML hard decoding'e eşittir.
- **Sendrom decoding:** s = r·Hᵀ. s ≠ 0 ise H'nin s'ye eşit olan sütununun indisi hatalı bittir ve o bit çevrilir. Kodda: `HammingCode.decode_hard`.
- **Soft ML:** AWGN'de ML, Σ yᵢxᵢ korelasyonunu maksimize eden kod sözcüğünü seçmektir; LLR ile de aynı şey yapılır. Kodda: `LinearBlockCode._ml_correlate`.
- **Hard ile soft farkı:** Hard decoding her bitin "ne kadar emin" olduğunu atar, soft decoding bu bilgiyi kullanır. Hamming'de soft yaklaşık 1.4 dB daha iyi, LDPC'de yaklaşık 1.9 dB.

### "Repetition paradoksu" (sunumun güzel anlarından biri)
- AWGN + soft decoding'de repetition kodu, kodlamasız BPSK ile **birebir aynı** sonucu verir.
  - Sebep: n kopyanın LLR'leri toplandığında SNR n katına çıkar, ama her kopya Eb/n enerjiyle gönderildiği için net kazanç sıfırdır.
- Hard decoding'de ise repetition **kaybettirir**: 3 kopyada −1.4 dB, 5 kopyada −1.7 dB.
- BSC'de ise repetition faydalıdır (p sabit kalır, rate düşer).
- Ders: kodlama kazancı "fazladan bit göndermekten" değil, **bitler arasındaki akıllı bağımlılıktan** gelir.

---

## 3. Kod haritası: "Bu nerede?" sorusuna cevap

| Soru | Dosya / fonksiyon |
|---|---|
| Rastgele bit / metin / resim kaynağı | `linksim/source.py` |
| Hamming G ve H matrisleri | `linksim/codes.py` → `HammingCode.__init__` |
| Sendrom tablosu | `HammingCode._syndrome_table` |
| BPSK, LLR = 2y/σ² | `linksim/modulation.py` |
| BSC bit çevirme | `channels.py` → `BSC.transmit`, `simulate.py` → `run_batch` |
| AWGN gürültüsü ve σ² | `channels.py` → `awgn_sigma2` |
| BER / FER hesabı | `simulate.py` → `run_batch` (son 3 satır) |
| Monte-Carlo durma kuralı | `simulate.py` → `simulate_point` |
| Kapasite formülleri | `linksim/capacity.py` |
| Teorik / kesin BER (doğrulama) | `linksim/theory.py` |
| Tüm deneyler | `experiments/run_simulations.py` |
| Grafikler ve tablolar | `experiments/make_figures.py` |

**Monte-Carlo neden güvenilir?** En az 100–200 bit hatası ve 20–50 frame hatası görene kadar simüle ediyoruz. Göreli hata yaklaşık 1/√(hata sayısı), yani %7–10. Simülasyon, BSC için kesin formüllerle (bütün 2ⁿ hata desenini sayarak) ve AWGN için Q-fonksiyonu ve union bound ile **örtüşüyor**: `validation.png`.

---

## 4. Sonuçlar (ezberlemeniz gereken sayılar)

BER = 10⁻⁵ için gereken Eb/N0:

| Sistem | Eb/N0 | Kodlama kazancı | Shannon limitine açık |
|---|---|---|---|
| Kodlamasız BPSK | 9.59 dB | 0 | — |
| Repetition (3,1), soft | 9.57 dB | ≈ 0 | 10.1 dB |
| Repetition (3,1), hard | 11.03 dB | **−1.44 dB** | 11.6 dB |
| Hamming (7,4), hard | 9.18 dB | 0.41 dB | 8.9 dB |
| Hamming (7,4), soft | 7.77 dB | 1.82 dB | **7.5 dB** |
| Hamming (15,11), soft | 7.02 dB | 2.57 dB | 6.2 dB |
| Konv. K=7, soft | 4.24 dB | 5.35 dB | 4.3 dB |
| LDPC n=1008, soft | **2.66 dB** | **6.93 dB** | **2.65 dB** |

BSC'de BER = 10⁻⁴ için dayanılabilen en büyük p:

| Kod | Ulaşılan p | Kapasitenin izin verdiği p |
|---|---|---|
| Hamming (7,4) | 0.0033 | 0.0876 |
| LDPC | 0.053 | 0.109 |

---

## 5. Hocanın sorabileceği sorular ve kısa cevaplar

1. **Neden Hamming kapasiteye bu kadar uzak?**
   n = 7 çok kısa. Shannon'ın ispatı n → ∞ ve tipik küme (büyük sayılar kanunu) üzerine kuruludur. Kısa blokta gürültü "ortalamasına" yakınsamaz. Sonlu blok uzunluğu teorisine göre (normal yaklaşım) n = 7 için en iyi kod bile ~5.5 dB'e ihtiyaç duyar (FER 10⁻³'te).
2. **Hamming (15,11) neden (7,4)'ten iyi, rate'i daha yüksek olduğu halde?**
   Aynı d_min'e sahip ama daha az redundancy ile, yani daha az enerji kaybıyla. Ayrıca daha uzun.
3. **Soft decoding neden daha iyi?**
   Hard decision bir veri işleme adımıdır ve veri işleme eşitsizliği gereği bilgi kaybettirir: I(X;sign(Y)) ≤ I(X;Y). Bu kayıp yaklaşık 2 dB.
4. **−1.59 dB nereden geliyor?**
   Eb/N0 ≥ (2^{2R} − 1)/(2R) ifadesinde R → 0 limiti alınınca (L'Hôpital) ln 2 çıkar.
5. **σ²'yi nasıl seçtiniz?**
   σ² = N0/2 ve E_s = R·E_b = 1 olduğundan σ² = 1/(2R·Eb/N0).
6. **BER ile FER farkı nedir?**
   BER, yanlış bilgi biti oranıdır. FER, en az bir hatalı biti olan blok oranıdır. FER kod uzunluğuna bağlıdır; LDPC'de bir blok çözülemediğinde çok sayıda bit birden hatalı olur.
7. **Simülasyonunuzun doğru olduğunu nereden biliyorsunuz?**
   `validation.png`'de 4 panel var: Q-fonksiyonu, kesin BSC formülleri, hard decision için BSC eşdeğerliği ve union bound. Ayrıca 29 birim test var.
8. **BSC ile AWGN arasındaki bağlantı nedir?**
   AWGN + BPSK + hard decision, p = Q(√(2R·Eb/N0)) olan bir BSC'dir.
9. **LDPC nasıl çalışıyor?**
   Seyrek H matrisi bir Tanner grafı tanımlar. Değişken ve kontrol düğümleri arasında LLR mesajları gidip gelir (sum-product). Sendrom sıfır olunca durulur. Rastgele seyrek yapısı Shannon'ın rastgele kodlama fikrine yakındır.
10. **Yapılabilecek geliştirmeler neler?**
    Daha uzun LDPC (n = 10⁴ ile kapasiteye < 1 dB), polar ve turbo kodlar, yüksek dereceli modülasyon (QAM), fading kanallar.

---

## 6. Sunum günü kontrol listesi

- [ ] `pip install -r requirements.txt` sunum bilgisayarında çalışıyor mu?
- [ ] `python -m pytest -q` → 29 passed
- [ ] `python demo/walkthrough.py` (1 dk anlatım)
- [ ] `python demo/send_text.py --ebn0 3` (metin, 5 kod)
- [ ] `python demo/interactive.py` (GUI: Eb/N0'ı 0'dan 3 dB'e çekin, Hamming'den LDPC'ye geçin)
- [ ] `python demo/live_ber.py` (canlı BER eğrisi, ~25 sn)
- [ ] GUI açılmazsa: `results/full/figures/*.png` dosyalarını gösterin
- [ ] USB: tüm klasör + `report/main.pdf` (Overleaf'ten derlenmiş)

## 7. İş bölümü önerisi (sunum için)

- **Kişi A:** Problem, sistem modeli, kanal modelleri, kapasite, Shannon limiti (bölüm 1–3) ve doğrulama.
- **Kişi B:** Kodlar ve decoder'lar, sonuçlar, "ne kadar yaklaştık", canlı demo.
- Her iki kişi de bu rehberin 5. bölümündeki soruların hepsine cevap verebilmeli.
