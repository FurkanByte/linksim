# linksim: Çalışma Rehberi (Soru–Cevap)

Bu rehber, **linksim** projesinin (uçtan uca sayısal haberleşme linki simülatörü), raporunun ve sunumunun
her ayrıntısını sözlü olarak savunabilmek için hazırlanmıştır. Bütün sayılar `results/full/summary.json`,
`results/full/tables/*.tex` ve rapordan (`report/sections/`) alınmıştır.

## İçindekiler

0. [Nasıl kullanılır](#0-nasıl-kullanılır)
1. [Projenin 30 saniyelik ve 2 dakikalık anlatımı](#1-projenin-30-saniyelik-ve-2-dakikalık-anlatımı)
2. [Ezberlenecek sayılar](#2-ezberlenecek-sayılar)
3. [Temel kavramlar, sade dille](#3-temel-kavramlar-sade-dille)
4. [Formül kartı](#4-formül-kartı)
5. [Her kod nasıl çalışır](#5-her-kod-nasıl-çalışır)
6. [Simülasyon nasıl yapıldı](#6-simülasyon-nasıl-yapıldı)
7. [Sonuçların yorumu (şekil şekil)](#7-sonuçların-yorumu-şekil-şekil)
8. [Kod tabanında gezinme](#8-kod-tabanında-gezinme)
9. [Muhtemel sorular ve cevapları](#9-muhtemel-sorular-ve-cevapları)
10. [Sunumda dikkat edilecekler](#10-sunumda-dikkat-edilecekler)
11. [Kısa sözlük (Türkçe–İngilizce)](#11-kısa-sözlük-türkçeingilizce)

---

## 0. Nasıl kullanılır

Önce **1–3. bölümleri** baştan sona okuyun: proje anlatımı, sayı tablosu ve temel kavramlar, geri kalan her
şeyin temelidir. Ardından 4–8. bölümleri (formüller, kodlar, simülasyon, şekiller, kod tabanı) bir kez
okuyun ve mümkünse `python demo/walkthrough.py` ile `python -m pytest -q` komutlarını kendiniz çalıştırın.
Son olarak **9. bölümdeki soruları sesli olarak** cevaplamaya çalışın: soruyu okuyun, cevabı kapatın,
kendi cümlelerinizle söyleyin, sonra karşılaştırın. ★ işaretli sorular herkesin bilmesi gerekenler,
★★ orta, ★★★ zor sorulardır. **1.1'deki 30 saniyelik özeti kelimesi kelimesine ezberleyin**; hoca
"projenizi kısaca anlatın" dediğinde bu metinle başlayın.

---

## 1. Projenin 30 saniyelik ve 2 dakikalık anlatımı

### 1.1 30 saniyelik özet (ezberleyin)

> Python'da **linksim** adında uçtan uca bir sayısal haberleşme linki simülatörü yazdık: kaynak, kanal
> kodlayıcı, BPSK modülatör, BSC ya da AWGN kanal, sert veya yumuşak kararlı kod çözücü ve BER/FER ölçümü.
> Monte Carlo ile ölçtüğümüz hata oranlarını Shannon sınırıyla **dB cinsinden** karşılaştırdık.
> BER = 10⁻⁵'te kodsuz BPSK 9.59 dB gerektiriyor. Hamming (7,4) yumuşak çözmeyle 7.77 dB'ye iniyor ama
> Shannon sınırına hâlâ **7.5 dB** uzak. 1008 uzunluklu LDPC kodu ise 2.66 dB'de çalışıyor ve açığı
> **2.65 dB**'ye indiriyor. Sonuç: kapasiteye yaklaşmak için **uzun blok, yumuşak bilgi ve iteratif
> kod çözme** gerekiyor.

**English version (30 s):**

> We built **linksim**, an end-to-end digital communication link simulator in Python: source, channel
> encoder, BPSK modulator, a BSC or AWGN channel, hard- or soft-decision decoders and BER/FER measurement.
> We compared the Monte-Carlo error rates with the Shannon limit, **in dB**. At a BER of 10⁻⁵, uncoded
> BPSK needs 9.59 dB. Hamming (7,4) with soft decoding needs 7.77 dB but is still **7.5 dB** from the
> Shannon limit. A length-1008 LDPC code works at 2.66 dB, only **2.65 dB** from the limit. Getting close
> to capacity takes **long blocks, soft information and iterative decoding**.

### 1.2 2 dakikalık anlatım (hazır metin)

> Shannon 1948'de her gürültülü kanalın bir **kapasitesi** C olduğunu gösterdi: C'nin altındaki her
> oranda hata olasılığı istenildiği kadar küçültülebilir, üstünde ise hiçbir kod bunu yapamaz. Ama
> ispat rastgele ve sonsuz uzun kodlar kullanır; gerçek, uygulanabilir bir kodun bu sınıra ne kadar
> yaklaştığını söylemez. Projemizin sorusu tam olarak bu: **basit bir kod Shannon sınırına ne kadar
> uzakta ve yaklaşmak için ne gerekiyor?**
>
> Bunun için linkin her bloğunu Python'da yazdık: rastgele bit, metin ya da resim kaynağı; tekrarlama,
> Hamming (7,4) ve (15,11), K=3 ve K=7 evrişimli kodlar ve n=1008 LDPC kodu; BPSK; BSC ve AWGN kanalları;
> her kod için hem sert hem yumuşak kararlı çözücü. Adil karşılaştırma için her şeyi **bilgi biti başına
> enerji** Eb/N0 cinsinden verdik: oranı R olan bir kodda gürültü varyansı σ² = 1/(2R·Eb/N0) olur.
>
> Simülatöre güvenmek için önce teoriyle karşılaştırdık: kodsuz BPSK Q fonksiyonuyla, BSC'deki blok
> kodlar kesin hesapla, sert kararlı AWGN eşdeğer BSC formülüyle, yumuşak ML ise birleşim sınırıyla
> örtüşüyor; ayrıca 29 birim test var. Toplam 355 çalışma noktası ve yaklaşık 2.2 milyar bit simüle ettik.
>
> Sonuçlar: Tekrarlama kodu AWGN'de **hiç kazanç sağlamıyor**; yumuşak kararla kodsuzla aynı, sert kararla
> 1.4 dB daha kötü. Yumuşak karar, sert karara göre yaklaşık **1.4–2 dB** kazandırıyor. Hamming (7,4)
> 1.82 dB kodlama kazancı veriyor ama sınıra 7.53 dB uzak; evrişimli K=7 kod 4.26 dB'ye, LDPC 2.65 dB'ye
> iniyor. Sonlu blok uzunluğu analizi, Hamming'in uzaklığının çoğunun kötü tasarımdan değil **n=7
> olmasından** kaynaklandığını gösteriyor: bu uzunlukta olabilecek en iyi kod bile FER 10⁻³'te yaklaşık
> 5.5 dB gerektiriyor. Yani kapasiteye yaklaşmak için uzun bloklar, yumuşak bilgi ve iteratif çözme şart;
> bu, kodlama teorisinin Hamming'den (1950) LDPC ve turbo kodlara uzanan tarihinin küçük bir kopyası.

---

## 2. Ezberlenecek sayılar

Aksi belirtilmedikçe: AWGN kanal, BPSK, BER = 10⁻⁵, sayılar dB cinsinden "gereken Eb/N0" değeridir.
"Açık" (gap) = gereken Eb/N0 − o kodun oranı için Shannon sınırı (Gauss girişli).

### 2.1 Ana tablo (AWGN, BER = 10⁻⁵)

| Kod | R | Çözme | Gereken Eb/N0 | Kodlama kazancı | Shannon sınırı | Açık |
|---|---:|---|---:|---:|---:|---:|
| Kodsuz BPSK | 1 | – | **9.59** | – | 1.76 | 7.83 |
| Tekrarlama (3,1) | 1/3 | sert | 11.03 | **−1.44** | −0.55 | 11.58 |
| Tekrarlama (3,1) | 1/3 | yumuşak | 9.57 | 0.02 (≈0) | −0.55 | 10.12 |
| Tekrarlama (5,1) | 1/5 | sert | 11.28 | **−1.70** | −0.98 | 12.26 |
| Tekrarlama (5,1) | 1/5 | yumuşak | 9.57 | 0.02 (≈0) | −0.98 | 10.54 |
| Hamming (7,4) | 4/7 | sert | 9.18 | 0.41 | 0.24 | 8.94 |
| **Hamming (7,4)** | 4/7 | yumuşak | **7.77** | **1.82** | **0.24** | **7.53** |
| Hamming (15,11) | 11/15 | sert | 8.43 | 1.16 | 0.80 | 7.63 |
| Hamming (15,11) | 11/15 | yumuşak | 7.02 | 2.57 | 0.80 | 6.22 |
| Evrişimli K=3 (7,5) | 0.498 | sert | 8.01 | 1.57 | −0.01 | 8.02 |
| Evrişimli K=3 (7,5) | 0.498 | yumuşak | 5.87 | 3.71 | −0.01 | 5.88 |
| Evrişimli K=7 (171,133) | 0.494 | sert | 6.46 | 3.13 | −0.02 | 6.48 |
| **Evrişimli K=7 (171,133)** | 0.494 | yumuşak | **4.24** | 5.35 | −0.02 | **4.26** |
| LDPC n=1008 (3,6) | 0.502 | sert | 4.54 | 5.05 | 0.01 | 4.53 |
| **LDPC n=1008 (3,6)** | 0.502 | yumuşak | **2.66** | **6.93** | 0.01 | **2.65** |

Not: Sert kararlı satırlarda da "Açık" sütunu Gauss girişli sınıra göre hesaplanmıştır (tablo böyle
üretiliyor: `make_figures.py`). BER = 10⁻⁴ değerleri de tabloda var (ör. kodsuz 8.40, Hamming yumuşak 6.65,
LDPC yumuşak 2.30).

### 2.2 Diğer sayılar ve anlamları

| Sayı | Anlamı |
|---|---|
| **9.59 dB** | Kodsuz BPSK'nın BER 10⁻⁵ için gerektirdiği Eb/N0 (Q fonksiyonu tam ters çevrilerek). |
| **7.77 dB** | Hamming (7,4), yumuşak ML çözme, BER 10⁻⁵. |
| **1.82 dB** | Hamming (7,4) yumuşak kodlama kazancı (9.59 − 7.77). Sert kararla yalnızca **0.41 dB**. |
| **1.41 dB** | Hamming (7,4) ve (15,11) için sert ile yumuşak arasındaki fark (9.18 − 7.77; 8.43 − 7.02). |
| **0.24 dB** | R = 4/7 için Shannon sınırı (Gauss giriş). BPSK girişle 0.53 dB, sert kararla 2.06 dB. |
| **7.53 dB** | Hamming (7,4) yumuşak açığı (7.77 − 0.24). Doğrusal ölçekte gereken enerjinin yaklaşık **5.7 katı**. |
| **4.24 dB** | Evrişimli K=7 (171,133), Viterbi, yumuşak. Açık 4.26 dB, kazanç 5.35 dB. |
| **2.66 dB** | LDPC (1008,506), BP, yumuşak. |
| **2.65 dB** | LDPC açığı (Gauss sınırına). BPSK sınırına (0.20 dB) göre 2.46 dB. Hamming açığının yaklaşık **üçte ikisini** kapatıyor. |
| **1.88 dB** | LDPC sert ile yumuşak farkı (4.54 − 2.66). Evrişimli kodlarda 2.14 (K=3) ve 2.22 (K=7). |
| **0 dB** | R = 1/2 için Shannon sınırı: (2¹ − 1)/1 = 1, yani 0 dB. |
| **0.19 dB** | R = 1/2, BPSK girişli (BI-AWGN) sınır (tam değer 0.187 dB). |
| **1.77 dB** | R = 1/2, BPSK + sert karar sınırı. |
| **1.76 dB** | R = 1 için Gauss girişli sınır: (2² − 1)/2 = 1.5, yani 1.76 dB (kodsuz satırdaki "limit"). |
| **−1.59 dB** | Mutlak Shannon sınırı: R → 0 iken Eb/N0 → ln 2 ≈ 0.693. Hiçbir sistem bunun altında güvenilir iletişim yapamaz. |
| **0.37 dB** | Sert kararlarla R → 0 sınırı: (π/2)·ln 2. |
| **1.96 dB** | Sert kararın düşük SNR'deki teorik kaybı: 10·log₁₀(π/2). "Yumuşak karar ≈ 2 dB değerindedir" kuralı. |
| **2.34 / 0.58 dB** | Hamming (7,4) asimptotik kodlama kazancı, yumuşak 10·log₁₀(R·d) = 10·log₁₀(12/7) / sert 10·log₁₀(R(t+1)) = 10·log₁₀(8/7). (15,11) için 3.42 / 1.66 dB. |
| **p = 0.11 → C = 0.5** | BSC kapasitesi p ≈ 0.110'da yarım bit; yani R = 1/2 kod en fazla p ≈ 0.11'e dayanabilir. |
| **0.0033 vs 0.0876** | BSC, BER 10⁻⁴: Hamming (7,4) p = 0.0033'e kadar dayanıyor; kapasite R = 4/7'de p_max = 0.0876'ya izin veriyor (oran **%4**). |
| **0.0531 vs 0.1094** | BSC, BER 10⁻⁴: LDPC p = 0.053'e dayanıyor; sınır 0.109 (oran **%49**). |
| 0.0284 vs 0.1120 | Evrişimli K=7 BSC'de (oran %25). Tekrarlama (3,1): 0.0058/0.1740 (%3); (5,1): 0.0218/0.2430 (%9); Hamming (15,11): 0.0022/0.0454 (%5). |
| **≈ 5.5 dB** | Normal yaklaşım: n=7, k=4 olan **olabilecek en iyi** kod bile FER 10⁻³ için yaklaşık 5.5 dB ister. Hamming yumuşak 5.9 dB ister (yalnızca ≈0.4 dB fazla). |
| **1.14 dB** | Normal yaklaşım: (1008,506) için FER 10⁻³ sınırı. LDPC 2.42 dB istiyor (≈1.3 dB fark). |
| **A(z) = 1 + 7z³ + 7z⁴ + z⁷** | Hamming (7,4) ağırlık dağılımı (16 kod sözcüğü). d_min = 3. |
| **16 · 8 = 128 = 2⁷** | Hamming (7,4) mükemmel kod: yarıçap-1 küreler uzayı tam kaplar. |
| **d_free = 5 / 10** | Evrişimli K=3 / K=7 kodların serbest uzaklığı. K=7'de kafes 2⁶ = **64 durum**. |
| (1004,500), (1012,500) | Evrişimli kodlar: L = 500 bilgi biti + K−1 kuyruk biti, oran 0.498 ve 0.494. |
| **n=1008, k=506** | LDPC: H matrisi 504×1008, rankı 502, (3,6)-düzenli, 4-çevrimsiz, en fazla 50 BP iterasyonu. |
| **≈ 6.5 iterasyon** | LDPC'nin 2.5 dB'de ortalama BP iterasyon sayısı (%96'sı 10'dan az); 2.0 dB'de ≈ 10. |
| **σ = 0.662** | Hamming (7,4), Eb/N0 = 3 dB: σ² = 1/(2·(4/7)·10^0.3) = 0.4385. Es/N0 = 0.57 dB. |
| **%6.6 vs %2.3** | 3 dB'de ham kanal BER'i: Hamming'in kodlu bitleri %6.6, kodsuz bitler %2.3 (enerji seyrelmesi). |
| **355 nokta, ≈2.2·10⁹ bit** | Tam simülasyon kampanyası (tam olarak 2.17 milyar bilgi biti). |
| **29 test** | `python -m pytest -q` → 29 passed. |
| **≥200 bit hatası, ≥30–50 çerçeve hatası** | Durma kuralı; bağıl doğruluk ≈ 1/√200 ≈ **%7**. |
| **%95 Wilson** | Her BER noktası için güven aralığı; 5'ten az hata görülen noktalar çizilmiyor. |
| **2.5 dB resim demosu** | 128×128 resim (131 072 bit): kodsuz BER 2.9·10⁻², Hamming 2.1·10⁻², evrişimli K=7 1.3·10⁻³, LDPC **0 hata**. |

---

## 3. Temel kavramlar, sade dille

Her kavram için önce sezgi, sonra formül.

### 3.1 Entropi
**Sezgi:** Bir rastgele değişkenin sonucunu öğrendiğimizde ortalama ne kadar "şaşırdığımız", yani
ortalama bilgi miktarı. Adil para atışı 1 bit bilgi taşır; hep tura gelen hileli para 0 bit.
**Formül:** `H(X) = −Σ P(x) log₂ P(x)` (olasılıkların logaritmalarının olasılıkla ağırlıklı ortalamasının eksisi).

### 3.2 İkili entropi fonksiyonu H₂(p)
p olasılıkla 1, (1−p) olasılıkla 0 olan bir bitin entropisi:
`H₂(p) = −p log₂ p − (1−p) log₂(1−p)`. p = 0 veya 1'de 0, p = 0.5'te en büyük değer 1 bit.
Örnek: H₂(0.11) ≈ 0.5.

### 3.3 Karşılıklı bilgi
**Sezgi:** Çıkışı (Y) görmek, girişle (X) ilgili belirsizliğimizi ne kadar azaltıyor?
`I(X;Y) = H(Y) − H(Y|X)` (çıkışın toplam belirsizliği eksi gürültüden gelen belirsizlik).

### 3.4 Kanal kapasitesi
**Sezgi:** Kanaldan, kanal kullanımı başına **güvenilir biçimde** aktarılabilecek en fazla bit sayısı.
`C = max I(X;Y)`, maksimum bütün giriş dağılımları üzerinden alınır. Birimi: bit / kanal kullanımı.

### 3.5 Kanal kodlama teoremi (Shannon 1948)
- **Ulaşılabilirlik (achievability):** R < C ise, blok uzunluğu n büyüdükçe hata olasılığı sıfıra giden kodlar **vardır**.
- **Karşıt (converse):** R > C ise hiçbir kodun hata olasılığı sıfıra gidemez. Daha kesin olarak her R oranlı kod için `P_e ≥ 1 − C/R − 1/(nR)`.
- Teorem kodun **varlığını** söyler, **nasıl kurulacağını** söylemez. İspat rastgele kod kitabı ve ortak tipiklik (joint typicality) kullanır; 2^{nR} kod sözcüğünü saklamak ve aramak pratikte imkânsızdır. Projemizin konusu bu boşluktur.

### 3.6 BSC (ikili simetrik kanal)
Her bit, diğerlerinden bağımsız olarak p olasılıkla ters çevrilir (p: geçiş olasılığı, crossover).
Kapasite `C = 1 − H₂(p)`. p = 0 → 1 bit; p = 0.5 → 0 bit (çıkış girişten bağımsız); p = 0.11 → 0.5 bit.

### 3.7 AWGN kanal
`y = x + n`, n ortalaması 0, varyansı σ² = N0/2 olan Gauss gürültü. Projede gerçel (tek boyutlu) kanal
kullanılır, çünkü BPSK tek bir gerçel boyut kullanır. Kapasite `C = ½ log₂(1 + SNR)` bit/gerçel boyut;
buna yalnızca Gauss dağılımlı girişle ulaşılır.

### 3.8 SNR, Es/N0 ve Eb/N0
- **Es/N0:** kanal sembolü (kodlu bit) başına enerji / gürültü spektral yoğunluğu.
- **Eb/N0:** **bilgi biti** başına enerji / gürültü yoğunluğu. Oranı R olan kodda her kodlu bit R·Eb enerji taşır: `Es/N0 = R · Eb/N0`. dB'de: Es/N0 [dB] = Eb/N0 [dB] + 10·log₁₀ R (R = 4/7 için −2.43 dB).
- **SNR (gerçel boyut başına):** `SNR = P/σ² = 2·Es/N0 = 2R·Eb/N0`.
- Kodları **Eb/N0** ile karşılaştırırız, çünkü farklı oranlı kodlar bilgi biti başına aynı enerjiyi harcadığında adil olur ve Shannon sınırı da bilgi biti başına ifade edilir.

### 3.9 Kod oranı
`R = k/n`: n kodlu bitin k'sı bilgi bitidir. Hamming (7,4): 4/7 ≈ 0.571; tekrarlama (3,1): 1/3; LDPC: 506/1008 ≈ 0.502.

### 3.10 Hamming uzaklığı, minimum uzaklık, düzeltilebilen hata sayısı
- İki ikili vektörün **Hamming uzaklığı**: farklı oldukları konum sayısı. Örnek: d(1011010, 1001010) = 1.
- **Minimum uzaklık** d_min: herhangi iki farklı kod sözcüğü arasındaki en küçük uzaklık. Doğrusal kodda sıfır olmayan en hafif kod sözcüğünün ağırlığına eşittir.
- Kod `t = ⌊(d_min − 1)/2⌋` hatayı **her zaman** düzeltir (d_min eksi birin yarısının tam kısmı). Sezgi: her kod sözcüğünün etrafına t yarıçaplı küre çizilirse küreler çakışmaz; alınan sözcük doğru kürede kalır. Hamming: d = 3 → t = 1. Tekrarlama (5,1): d = 5 → t = 2.

### 3.11 BPSK
Bit 0 → +1, bit 1 → −1 (`x = 1 − 2c`), her sembolün enerjisi Es = 1. En basit ikili modülasyon.

### 3.12 Sert ve yumuşak karar
- **Sert karar (hard):** alıcı önce her y'nin işaretine bakar (y < 0 ise 1), kod çözücüye yalnızca bitleri verir. Bu, AWGN kanalı p = Q(√(2R·Eb/N0)) olan bir BSC'ye çevirir.
- **Yumuşak karar (soft):** alıcı her bit için "ne kadar emin olduğunu" da iletir (LLR). Bilgi atılmadığı için daha iyidir; teoride düşük SNR'de ≈ 2 dB.

### 3.13 LLR (log-olabilirlik oranı)
`LLR = ln [P(c=0|y) / P(c=1|y)]`. Pozitifse bit 0 daha olası, negatifse 1; **büyüklüğü güvenilirliktir**.
BPSK + AWGN için `LLR = 2y/σ²`. BSC için `LLR = ±ln((1−p)/p)` (p = 0.05 için ±2.94).

### 3.14 BER ve FER
- **BER:** yanlış çözülen bilgi bitlerinin oranı. Farklı uzunluktaki kodları karşılaştırmak için doğal ölçüt.
- **FER:** en az bir hatalı biti olan çerçevelerin (blokların) oranı. Kodlama teoremi ve sonlu blok uzunluğu sonuçları FER hakkındadır.
- **Ham (raw) BER:** kod çözmeden önce kodlu bitlerin sert kararlarındaki hata oranı.

### 3.15 Kodlama kazancı
Aynı hedef BER'de (biz 10⁻⁵) kodsuz sistemin gerektirdiği Eb/N0 eksi kodlu sistemin gerektirdiği Eb/N0.
Negatifse kod, kodlamamaktan kötüdür (sert kararlı tekrarlama: −1.44 dB).

### 3.16 Shannon sınırı
Belirli bir oran R için güvenilir iletişimin mümkün olduğu **en küçük Eb/N0**: `Eb/N0 ≥ (2^{2R} − 1)/(2R)`.
R = 1/2 → 0 dB, R = 4/7 → 0.24 dB. Kapasite formülünde R ≤ C yazıp Eb/N0'ı çekerek bulunur. Kapasite
"verilen kanal için en büyük oran", Shannon sınırı "verilen oran için en küçük enerji"dir; aynı sınırın
iki yüzü.

### 3.17 −1.59 dB
R → 0 iken (sonsuz bant genişliği, çok düşük oran) Shannon sınırı ln 2 ≈ 0.693'e, yani **−1.59 dB**'ye gider.
Hiçbir oranda, hiçbir kodla bunun altında güvenilir iletişim yapılamaz.

### 3.18 Küre paketleme (sphere packing)
2^k kod sözcüğünün her birinin etrafındaki t yarıçaplı küreler çakışmamalıdır, bu yüzden
`2^k · Σ_{i=0}^{t} C(n,i) ≤ 2^n` (Hamming sınırı). Eşitlik varsa kod **mükemmeldir**: Hamming (7,4) için
16 · (1 + 7) = 128 = 2⁷.

### 3.19 Sonlu blok uzunluğu (sezgisel)
Shannon'ın teoremi n → ∞ için geçerlidir; ispat büyük sayılar kanununa dayanır: uzun blokta hata sayısı
ortalaması np civarında yoğunlaşır. n = 7'de yoğunlaşma yoktur: ortalama 0.6 hata beklenen bir kanalda
bile bloklarda sık sık 2 hata olur. Polyanskiy–Poor–Verdú (2010) normal yaklaşımı, n uzunluğunda
ulaşılabilecek en iyi oranın kapasiteden yaklaşık `√(V/n)·Q⁻¹(ε)` kadar düşük olduğunu söyler
(V: kanal dağılımı / dispersiyon). n = 7 için bu kayıp oranın kendisiyle karşılaştırılabilir, n = 1008 için
yalnızca yüzde birkaç.

---

## 4. Formül kartı

Her formül için: anlamı, semboller, tek cümlelik yorum, mümkünse sayısal örnek.

**1. İkili entropi**
`H₂(p) = −p log₂ p − (1−p) log₂(1−p)`
- p: bitin 1 olma olasılığı. Yorum: bir bitin belirsizliği. Örnek: H₂(0.11) ≈ 0.50, H₂(10⁻⁵) ≈ 1.8·10⁻⁴.

**2. BSC kapasitesi**
`C_BSC(p) = 1 − H₂(p)` (bir eksi p'nin ikili entropisi)
- p: geçiş olasılığı. Yorum: çıkış en fazla 1 bit taşır, gürültü H₂(p) bit "yer". Örnek: C(0.11) ≈ 0.5.
- İspat: I(X;Y) = H(Y) − H(Y|X) = H(Y) − H₂(p) ≤ 1 − H₂(p); giriş düzgün (uniform) dağılımlıysa H(Y) = 1 olur ve eşitlik sağlanır.

**3. BSC'de en büyük dayanılabilir gürültü**
`p_max(R) = H₂⁻¹(1 − R)`
- Yorum: R oranlı bir kodun güvenilir çalışabileceği en büyük p. Örnek: p_max(4/7) = 0.0876, p_max(1/2) = 0.110.

**4. AWGN kapasitesi (Shannon–Hartley, gerçel boyut başına)**
$C = \tfrac12 \log_2(1 + \mathrm{SNR})$ (yarım çarpı log iki tabanında bir artı SNR)
- SNR = P/σ², P: sinyal gücü, σ²: gürültü varyansı. Yorum: Gauss giriş ile ulaşılır, çünkü Gauss dağılımı verilen varyansta diferansiyel entropiyi en büyük yapar. Örnek: SNR = 3 → C = 1 bit.

**5. Gürültü varyansı ve enerji normalizasyonu**
`σ² = 1 / (2R · Eb/N0)` ve `Es/N0 = R · Eb/N0`
- R: kod oranı, Eb/N0 doğrusal (dB değil). Yorum: kodlu her bit yalnızca R·Eb enerji taşır, bu yüzden kodlu sistem aynı Eb/N0'da daha gürültülü bir kanal görür.
- Örnek: Hamming (7,4), Eb/N0 = 3 dB (doğrusal 1.995): σ² = 1/(2 · 0.571 · 1.995) = 0.4385, σ = 0.662; Es/N0 = 3 − 2.43 = 0.57 dB. R = 1/2, 3 dB'de σ² = 0.501.

**6. Shannon sınırı**
$\frac{E_b}{N_0} \ge \frac{2^{2R}-1}{2R}$ (Eb/N0, iki üzeri 2R eksi birin 2R'ye bölümünden büyük ya da eşit olmalı)
- Türetme: R ≤ ½ log₂(1 + 2R·Eb/N0) → 2^{2R} ≤ 1 + 2R·Eb/N0 → Eb/N0 ≥ (2^{2R} − 1)/(2R).
- Örnek: R = 1/2 → (2 − 1)/1 = 1 = **0 dB**; R = 4/7 → 0.24 dB; R = 1/3 → −0.55 dB; R = 1 → 1.5 = 1.76 dB; R → 0 → ln 2 = **−1.59 dB** (Taylor açılımı: g(R) = ln 2 + R·ln²2 + …).

**7. BPSK kısıtlı (BI-AWGN) kapasite**
`C_BPSK = 1 − E[log₂(1 + e^{−L})]`, L ~ N(2/σ², 4/σ²)
- L: x = +1 gönderildiğinde kanal LLR'si. Yorum: kapalı formu yok, sayısal integral (`scipy.integrate.quad`) ile hesaplanır; yüksek SNR'de 1 bitte doyar. Örnek: R = 1/2 için sınır 0.19 dB.

**8. Sert kararın BSC eşdeğeri**
`p = Q(√(2·Es/N0)) = Q(√(2R·Eb/N0))`
- Q(x): standart Gauss dağılımının x'in üstündeki kuyruk olasılığı. Örnek: Hamming (7,4), 3 dB: p = Q(√(2·0.571·1.995)) = Q(1.51) ≈ 0.066 (%6.6); kodsuz 3 dB: Q(√3.99) ≈ 0.023.
- Kapasitesi `C_hard = 1 − H₂(p)`. Düşük SNR'de C_hard ≈ SNR/(π ln 2), yumuşakta ≈ SNR/(2 ln 2): kayıp çarpanı 2/π = **1.96 dB**.

**9. Kodsuz BPSK bit hata olasılığı**
`P_b = Q(1/σ) = Q(√(2·Eb/N0))`
- Örnek: P_b = 10⁻⁵ için Eb/N0 = 9.59 dB; 4 dB'de ≈ 1.25·10⁻².

**10. LLR**
`L = ln[P(c=0|y)/P(c=1|y)] = 2y/σ²` (AWGN), `L = (1 − 2r)·ln((1−p)/p)` (BSC)
- Örnek: Hamming, 3 dB, σ² = 0.4385: y = −0.46 → L = −2.08 (walkthrough çıktısı).

**11. Düzeltilebilen hata sayısı**
`t = ⌊(d_min − 1)/2⌋`
- Örnek: d = 3 → t = 1; d = 5 → t = 2; d_free = 10 → yakın aralıkta en fazla 4 hata.

**12. Tekrarlama kodunun BSC'deki kesin hata olasılığı**
`P_b = Σ_{i=t+1}^{n} C(n,i) p^i (1−p)^{n−i}` (çoğunluk yanlış çıkarsa hata)
- Örnek: (3,1), p = 0.01: 3·10⁻⁴·0.99 + 10⁻⁶ ≈ 3·10⁻⁴.

**13. Hamming kodunun BSC'deki kesin FER'i**
`P_F = 1 − (1−p)^n − n·p·(1−p)^{n−1}` (0 veya 1 hata dışındaki her durum hata)
- Örnek: p = 0.0876, n = 7: P_F ≈ 0.12 (bloğun %12'si yanlış), oysa ortalama hata sayısı 7·0.0876 ≈ 0.61.

**14. Mükemmel kod koşulu (küre paketleme eşitliği)**
`2^k · (1 + n) = 2^n` (t = 1 için) → 16 · 8 = 128.

**15. Yumuşak ML = en büyük korelasyon**
`ĉ = argmax_c Σ_i y_i (1 − 2c_i) = argmax_c Σ_i L_i (1 − 2c_i)`
- Yorum: alınan vektöre Öklid anlamında en yakın BPSK kod sözcüğünü seçmek.

**16. Birleşim sınırı ve asimptotik kodlama kazancı**
`P_F ≤ Σ_d A_d · Q(√(2dR·Eb/N0))`, `P_b ≤ Σ_d B_d · Q(√(2dR·Eb/N0))`
- A_d: ağırlığı d olan kod sözcüğü sayısı. Yüksek SNR'de d_min terimi baskındır → asimptotik kazanç `γ_soft = 10·log₁₀(R·d_min)`, `γ_hard = 10·log₁₀(R·(t+1))`.
- Örnek: Hamming (7,4): 10·log₁₀(12/7) = 2.34 dB; 10·log₁₀(8/7) = 0.58 dB. Tekrarlama: R·d_min = 1 → 0 dB.

**17. Hız–bozulma (artık BER) sınırı**
`R · (1 − H₂(P_b)) ≤ C`
- Yorum: sıfır olmayan bir BER'e izin verirsek gereken enerji biraz azalır. H₂(10⁻⁵) ≈ 1.8·10⁻⁴ olduğundan BER 10⁻⁵'te sınır 0.01 dB'den az kayar; bu yüzden BER 10⁻⁵ noktalarını doğrudan Shannon sınırıyla karşılaştırmak meşrudur. `awgn_ber_all` grafiğindeki kesikli-noktalı "duvar" bu sınırdır.

**18. Normal yaklaşım (sonlu blok uzunluğu)**
`log₂ M*(n, ε) ≈ nC − √(nV)·Q⁻¹(ε) + ½ log₂ n`, buradan `P_F* ≈ Q((nC − k + ½ log₂ n)/√(nV))`
- M*: n uzunluklu, ε hata olasılıklı en iyi koddaki kod sözcüğü sayısı; V: kanal dağılımı (BSC'de V = p(1−p)·log₂²((1−p)/p)). Örnek: (7,4) için FER 10⁻³ → ≈ 5.5 dB; (1008,506) için ≈ 1.14 dB.

**19. Monte Carlo doğruluğu**
Bağıl standart sapma ≈ `1/√N_e` (N_e: gözlenen hata sayısı). 200 hata → ≈ %7; 100 hata → %10.

**20. Wilson güven aralığı (z = 1.96, %95)**
merkez = (p̂ + z²/2N)/(1 + z²/N), yarı genişlik = z·√(p̂(1−p̂)/N + z²/4N²)/(1 + z²/N)
- p̂ = hata/deneme, N = deneme sayısı. Yorum: az hata ve p̂ ≈ 0 durumunda da anlamlı, alt sınır asla negatif olmaz.

---

## 5. Her kod nasıl çalışır

Bütün kodlar ikili ve doğrusaldır; hepsi aynı arayüzü kullanır: `encode(u)` (F×k mesaj → F×n kod sözcüğü),
`decode_hard(r, p)` (bitlerden), `decode_soft(llr)` (LLR'lerden). Kod: `linksim/codes.py`.

| Kod | n | k | R | d | Sert çözücü | Yumuşak çözücü |
|---|---:|---:|---:|---:|---|---|
| Kodsuz (referans) | 4 | 4 | 1.000 | 1 | işaret | işaret |
| Tekrarlama (3,1) | 3 | 1 | 0.333 | 3 | çoğunluk oylaması | LLR toplamı |
| Tekrarlama (5,1) | 5 | 1 | 0.200 | 5 | çoğunluk oylaması | LLR toplamı |
| Hamming (7,4) | 7 | 4 | 0.571 | 3 | sendrom | tam arama ML (16 kod sözcüğü) |
| Hamming (15,11) | 15 | 11 | 0.733 | 3 | sendrom | tam arama ML (2048 kod sözcüğü) |
| Evrişimli K=3 (7,5)₈ | 1004 | 500 | 0.498 | 5 (serbest) | Viterbi (Hamming metriği) | Viterbi (korelasyon) |
| Evrişimli K=7 (171,133)₈ | 1012 | 500 | 0.494 | 10 (serbest) | Viterbi (Hamming metriği) | Viterbi (korelasyon) |
| LDPC (3,6)-düzenli | 1008 | 506 | 0.502 | – | BSC LLR'leri ile BP | toplam-çarpım BP |

### 5.1 Tekrarlama kodu (n,1)
- **Kodlama:** 0 → 00…0, 1 → 11…1 (n kez). R = 1/n, d_min = n, t = (n−1)/2.
- **Sert çözme:** çoğunluk oylaması (en çok hangi bit geldiyse). Bu, minimum uzaklık (= BSC'de ML) çözmedir.
- **Yumuşak çözme:** n LLR'yi topla, toplamın işaretine bak (maximal-ratio combining). AWGN'de ML budur.
- **Önemli sonuç:** AWGN + yumuşak çözmede kodsuz BPSK ile **birebir aynı** BER (bkz. 7.9). Kod: `RepetitionCode`.

### 5.2 Hamming (7,4)

**Matrisler (kodda ve raporda aynı, sistematik biçim G = [I₄ | P], H = [Pᵀ | I₃]):**

```
G = [1 0 0 0 | 1 1 0]        H = [1 1 0 1 | 1 0 0]
    [0 1 0 0 | 1 0 1]            [1 0 1 1 | 0 1 0]
    [0 0 1 0 | 0 1 1]            [0 1 1 1 | 0 0 1]
    [0 0 0 1 | 1 1 1]
```

- İlk 4 bit mesajın kendisi, son 3 bit eşlik (parity) bitleri:
  p₁ = u₁⊕u₂⊕u₄, p₂ = u₁⊕u₃⊕u₄, p₃ = u₂⊕u₃⊕u₄.
- H'nin 7 sütunu, sıfır olmayan **bütün** 3 bitlik vektörlerdir ve hepsi farklıdır. Bu yüzden tek bir bit
  hatası, o bitin H sütununa eşit bir sendrom üretir. G·Hᵀ = 0 (testlerde kontrol ediliyor).

**Sendrom tablosu (slayttaki ile aynı):**

| s | 000 | 110 | 101 | 011 | 111 | 100 | 010 | 001 |
|---|---|---|---|---|---|---|---|---|
| Hatalı bit | yok | c₁ | c₂ | c₃ | c₄ | c₅ | c₆ | c₇ |

**Tam çözümlü örnek (kodla doğrulandı):**
1. Mesaj **u = 1011**.
2. Kodlama: c = uG = G'nin 1., 3. ve 4. satırlarının XOR'u = 1000110 ⊕ 0010011 ⊕ 0001111 = **1011010**.
   Kontrol: p₁ = 1⊕0⊕1 = 0, p₂ = 1⊕1⊕1 = 1, p₃ = 0⊕1⊕1 = 0 ✓.
3. Kanal 3. biti ters çeviriyor: **r = 1001010**.
4. Sendrom s = rHᵀ (H'nin her satırı ile r'nin XOR toplamı):
   s₁ = r₁⊕r₂⊕r₄⊕r₅ = 1⊕0⊕1⊕0 = 0; s₂ = r₁⊕r₃⊕r₄⊕r₆ = 1⊕0⊕1⊕1 = 1; s₃ = r₂⊕r₃⊕r₄⊕r₇ = 0⊕0⊕1⊕0 = 1 → **s = 011**.
5. 011, H'nin 3. sütunudur → 3. bit çevrilir → 1011010 → ilk 4 bit **1011** ✓.

**İki hata olursa:** c = 1011010'da 1. ve 2. bitler ters dönsün: r = 0111010. s = sütun1 ⊕ sütun2 =
110 ⊕ 101 = 011 → çözücü 3. biti çevirir → 0101010; artık **üç** hata var, mesaj 0101 (yanlış). Hamming
kodu iki hatayı düzeltemez, üstelik "yanlış düzeltme" ile bir hata daha ekler.

**Neden "mükemmel" (perfect)?** d_min = 3: hiçbir sütun sıfır değil (ağırlık-1 kod sözcüğü yok), hiçbir iki
sütun eşit değil (ağırlık-2 kod sözcüğü yok), ama bazı üç sütunun toplamı sıfır; örneğin 1., 5. ve 6.
sütunlar: 110 ⊕ 100 ⊕ 010 = 000, bu da ağırlığı 3 olan 1000110 kod sözcüğüdür (G'nin ilk satırı). Her kod sözcüğünün etrafındaki
yarıçap-1 küre 1 + 7 = 8 sözcük içerir; 16 küre × 8 = 128 = 2⁷, yani 7 bitlik uzayın tamamı boşluksuz ve
çakışmasız kaplanır. Sonuç: alınan her sözcük tam olarak bir kod sözcüğüne en fazla 1 uzaklıktadır, bu
yüzden sendrom çözme **tam ML** (minimum uzaklık) çözmedir; testler bunu 16 kod sözcüğü üzerinde tam
aramayla karşılaştırarak doğruluyor.

**Ağırlık dağılımı:** A(z) = 1 + 7z³ + 7z⁴ + z⁷ (bir sıfır sözcük, yedi tane ağırlık-3, yedi tane ağırlık-4,
bir tane tümü-bir). Birleşim sınırında kullanılır; 7 en yakın komşu, asimptotik kazancın bir kısmını yer.

**Yumuşak ML çözme:** LLR vektörü, 16 kod sözcüğünün bipolar (±1) hâlleriyle çarpılıp toplanır (korelasyon)
ve en büyük skor seçilir. Tek bir matris çarpımı + argmax (`LinearBlockCode._ml_correlate`). Karmaşıklık
O(n·2^k): k = 4 için 16, k = 11 için 2048 kod sözcüğü; k ≳ 20'de imkânsız (kodda sınır `MAX_ML_K = 12`).
`demo/walkthrough.py --ebn0 1 --seed 12` örneğinde 2 kanal hatası var; sert çözücü yanlış (sendrom 011
yanlış biti gösteriyor), yumuşak çözücü doğru kod sözcüğünü seçiyor (+14.03'e karşı +13.78), çünkü
hatalardan biri −0.01 ile "kıl payı" ters dönmüş.

### 5.3 Hamming (15,11)
Aynı yapı, m = 4: H'nin 15 sütunu sıfır olmayan bütün 4 bitlik vektörler; ağırlığı ≥ 2 olan 11 sütun Pᵀ'yi
oluşturur. d_min = 3, t = 1, mükemmel. Oranı daha yüksek (0.733) ama aynı d_min'e sahip olduğu için
R·d_min = 33/15 = 2.2 > 12/7: daha az enerji fazlalığa harcanır ve (7,4)'ten 0.75 dB daha iyidir.

### 5.4 Evrişimli kod ve Viterbi algoritması
- **Sezgi:** Bilgi bitleri bir kaydırmalı yazmaçtan (shift register) geçer. Her adımda giren bit ve son
  K−1 = m bit, iki farklı XOR kombinasyonuyla iki çıkış biti üretir (oran 1/2). Böylece her bilgi biti
  birçok çıkış bitine "yayılır".
- **K = 7 (171,133)₈:** yazmaç uzunluğu 7 (bellek m = 6). Üreteçler sekizlik tabanda: 171₈ = 1111001₂,
  133₈ = 1011011₂ (hangi yazmaç hücrelerinin XOR'a girdiği). NASA/CCSDS standardı. K = 3 kodu (7,5)₈ = 111, 101.
- **Çerçeve:** L = 500 bilgi biti + m sıfır kuyruk biti (kodlayıcıyı sıfır durumuna döndürmek için) →
  (1004,500) ve (1012,500); kuyruk orandan %1.2'den az kaybettirir.
- **Serbest uzaklık:** sıfır durumundan ayrılıp geri dönen en hafif yolun ağırlığı. Kodda kafes üzerinde
  en kısa yol araması (`ConvolutionalCode.free_distance`) ile bulunur: **5** ve **10** (bilinen değerler).
  d_free = 10 → kısa bir pencerede ⌊9/2⌋ = 4 hataya kadar düzeltme; testte birbirinden uzak 3 hata her
  zaman düzeltiliyor.
- **Viterbi:** Kafes (trellis) 2^m durumludur (K = 7'de 64). Her zaman adımında, her durum için iki olası
  önceki yolun metriğine dal metriği (alınan iki LLR'nin dal etiketleriyle korelasyonu) eklenir, iki aday
  karşılaştırılır, iyisi saklanır: **ekle–karşılaştır–seç** (add–compare–select). Sonda sıfır durumundan
  geriye doğru izlenir (traceback). Bu, **tam ML dizi çözme**dir ve karmaşıklığı uzunlukta doğrusal
  O(L·2^m), tam aramada olduğu gibi üstel değil. Sert girişte LLR yerine ±1 kullanılır; metrik Hamming
  uzaklığına dönüşür.
- K = 3'ten K = 7'ye geçmek işi 16 kat artırır (4 → 64 durum) ve 1.63 dB kazandırır (5.87 → 4.24 dB).

### 5.5 LDPC kodu ve inanç yayılımı (belief propagation)
- **Sezgi:** Çok **seyrek** bir eşlik denetim matrisi H. Her satır bir eşlik denklemi ("bu 6 bitin XOR'u
  0 olmalı"). Bir Tanner grafı olarak görülür: 1008 **değişken düğümü** (kod bitleri) ve 504 **kontrol
  düğümü** (denklemler); 1008·3 = 504·6 = 3024 kenar.
- **(3,6)-düzenli:** her bit 3 denkleme, her denklem 6 bite katılır. Oran ≈ 1 − 3/6 = 1/2.
- **Kurulum (Gallager):** H, 168'er satırlık 3 bloktan oluşur; ilk blokta her satırda ardışık 6 tane 1 var,
  diğer ikisi sütun permütasyonları. **4-çevrimler** (iki bitin iki ortak denklemi olması) iteratif
  çözmeyi bozar; blok içinde rastgele sütun takaslarıyla hepsi kaldırılır. Testte (HᵀH)'nin köşegen dışı
  en büyük elemanı ≤ 1 olarak doğrulanıyor (çevre / girth ≥ 6).
- **Kodlama:** H sistematik değil. GF(2) üzerinde Gauss eliminasyonuyla indirgenmiş satır eşelon formuna
  getirilir. Her bloğun satırları toplamı tümü-bir vektörü olduğu için 2 satır bağımlıdır: rank = 502,
  dolayısıyla k = 1008 − 502 = **506**, R = 0.502. Pivot sütunlar eşlik bitleri, pivot olmayan sütunlar
  mesaj bitleridir.
- **BP (toplam-çarpım) çözme:** Kenarlar boyunca LLR mesajları gidip gelir.
  - *Değişken → kontrol:* kanal LLR'si + **diğer** kontrollerden gelen mesajların toplamı (gönderilen
    kontrolün kendi mesajı hariç; "dışsal bilgi").
  - *Kontrol → değişken (tanh kuralı):* `m = 2·artanh(Π tanh(m'/2))`, çarpım diğer 5 bit üzerinden. Sezgi:
    "diğer 5 bitin XOR'u neyse bu bit odur; güvenim en az güvenilir komşum kadardır."
  - *Karar:* toplam LLR = kanal LLR'si + gelen 3 mesaj; negatifse bit 1.
  - Sendrom sıfır olunca ya da **50 iterasyonda** durulur. 2.5 dB'de ortalama ≈ 6.5 iterasyon.
  - Çevrimsiz grafta tam sonsal olasılıkları verir; çevrimli grafımızda yaklaşık ama çok iyi çalışır.
- **Sert kararla:** aynı çözücü `L = (1 − 2r)·ln((1−p)/p)` ile beslenir (AWGN'de p = Q(√(2R·Eb/N0))).
- Kodda ayrıca normalize min-sum seçeneği (`algorithm="min-sum"`) var, ama sonuçlarda toplam-çarpım
  kullanıldı.

---

## 6. Simülasyon nasıl yapıldı

### 6.1 Monte Carlo fikri
Kapalı formül olmayan durumlarda (evrişimli, LDPC) hata olasılığını, linki çok sayıda rastgele çerçeveyle
çalıştırıp hataları sayarak **kestiririz**. Her çalışma noktası (bir p ya da bir Eb/N0 değeri) için:
1. F×k boyutunda düzgün dağılımlı rastgele mesaj bitleri üret;
2. hepsini birden kodla;
3. BSC: Bernoulli(p) hata dizisiyle XOR'la. AWGN: BPSK'ya çevir, σ² = 1/(2R·Eb/N0) varyanslı gürültü ekle,
   sert bitleri ya da LLR'leri oluştur;
4. çöz; bit hatası, çerçeve hatası ve ham kanal bit hatası say.

Python'da hız için her şey **vektörleştirilir**: bir partide yaklaşık 2·10⁵ bilgi biti birkaç NumPy dizi
işlemiyle işlenir.

### 6.2 Durma kuralı
En az **200 bit hatası VE** en az **30–50 çerçeve hatası** görülene ya da bit bütçesi bitene kadar devam
edilir. Kampanyadaki gerçek ayarlar (`experiments/run_simulations.py`, `BUDGETS["full"]`):

| Sınıf | Hangi kodlar | Min. bit hatası | Min. çerçeve hatası | Bit bütçesi |
|---|---|---:|---:|---:|
| cheap | kodsuz, tekrarlama, Hamming (7,4), Hamming (15,11) sert, BSC blok kodları | 200 | 50 | 5·10⁷ |
| medium | Viterbi kodları, Hamming (15,11) yumuşak ML | 200 | 30 | 1.5·10⁷ |
| heavy | LDPC | 200 | 30 | 6·10⁶ |
| xheavy | LDPC'nin düşük BER noktaları | 200 | 30 | 4·10⁷ |

200 hata → bağıl doğruluk ≈ 1/√200 ≈ %7. Çerçeve hatası şartı uzun kodlar için önemlidir: bir LDPC
çözme hatası tek seferde onlarca bit hatası üretir; bit hataları bağımsız değildir.

### 6.3 Tohumlar ve tekrarlanabilirlik
Her çalışma noktasının tohumu (seed), "kod | kanal | çözme | parametre | taban" metninin **CRC-32**
özetinden türetilir (`simulate._seed_for`). Sonuçlar bit bit tekrarlanabilir ve hangi sırayla ya da kaç
işlemciyle çalıştırıldığından bağımsızdır. Noktalar bağımsız olduğu için süreç havuzunda paralel çalışır;
sonuçlar JSON'da önbelleklenir (`results/full/data/simulations.json`), yeniden çalıştırınca yalnızca eksik
noktalar simüle edilir.

### 6.4 Wilson güven aralığı (tek paragraf)
Her BER noktası için %95 **Wilson skor aralığı** hesaplanır (`simulate.wilson_interval`). Basit normal
yaklaşım (p̂ ± 1.96·√(p̂(1−p̂)/N)) az hata görüldüğünde ve p̂ sıfıra yakınken kötü çalışır, hatta negatif
alt sınır verebilir; Wilson aralığı bu durumda da anlamlıdır ve [0,1] içinde kalır. 5'ten az hata görülen
noktalar grafiğe çizilmez.

### 6.5 Gereken Eb/N0 nasıl bulunur?
Hedef BER'i (10⁻⁴, 10⁻⁵) çevreleyen iki simüle noktası arasında **log₁₀ BER doğrusal enterpolasyonu**
(`make_figures.crossing`). Adımlar 0.25–0.5 dB olduğundan hata dB'in yüzde birkaçı; ölçülen açıklar
birkaç dB olduğu için önemsiz. Kodsuz BPSK için Q fonksiyonu tam ters çevrilir. BSC'de blok kodların
p* değeri kesin hesapla, evrişimli ve LDPC için simülasyondan (log–log enterpolasyon) bulunur.

### 6.6 Teoriyle doğrulama (raporda V1–V5)
- **V1:** Kodsuz BPSK ↔ Q(√(2Eb/N0)). Modülatörü, gürültü üretecini ve Eb/N0 normalizasyonunu test eder (altı on'luk mertebe boyunca, BER 3·10⁻⁷'ye kadar örtüşüyor).
- **V2:** BSC'deki blok kodlar ↔ **kesin** BER/FER: 2ⁿ hata örüntüsünün hepsi gerçek çözücüden geçirilip p^w(1−p)^{n−w} ile ağırlıklandırılır (`theory.exact_bsc_performance`), ayrıca kapalı formüllerle. Örnek: p = 0.02'de Hamming (7,4) simülasyon 3.35·10⁻³, kesin 3.40·10⁻³ (%2 içinde).
- **V3:** Sert kararlı AWGN ↔ p = Q(√(2R·Eb/N0)) noktasında aynı kesin formüller. Oran ölçeklemesini test eder.
- **V4:** Yumuşak ML ↔ birleşim sınırı (yüksek SNR'de sıkı); yumuşak tekrarlama ↔ kodsuz eğri.
- **V5:** Yapısal birim testleri (aşağıda). Ayrıca son tutarlılık kontrolü: kapasite düzleminde hiçbir kod kendi sınırının soluna geçmiyor.

### 6.7 29 test neyi kontrol ediyor? (`tests/test_linksim.py`)
19 test fonksiyonu, parametrelerle 29 test:
- **Kaynak (2):** metin ↔ bit, resim ↔ bit gidiş-dönüş.
- **Gürültüsüz gidiş-dönüş (8):** 8 kodun hepsi gürültüsüz kanalda hem sert hem yumuşak çözmede mesajı aynen geri veriyor.
- **Hamming yapısı (3, m = 3, 4, 5):** n, k doğru; G·Hᵀ = 0; H sütunları farklı ve sıfırdan farklı.
- **Hamming (7,4) ağırlık dağılımı ve mükemmellik (1):** [1,0,0,7,7,0,0,1], d_min = 3, 2^k(1+n) = 2^n.
- **Her tek hata düzeltiliyor (2, m = 3, 4).**
- **Sendrom çözme = tam arama ML (1)** (500 rastgele sözcükte).
- **Tekrarlama çoğunluk oylaması (1).**
- **Evrişimli serbest uzaklık 5 ve 10 + uzak 3 hata düzeltiliyor (1).**
- **LDPC yapısı (1):** (3,6)-düzenli, 4-çevrimsiz, kod sözcükleri bütün denetimleri sağlıyor; **LDPC gürültüyü düzeltiyor (1):** 3 dB'de BER < 10⁻³.
- **Kanallar (2):** BSC çevirme oranı ≈ p; AWGN gürültü varyansı = awgn_sigma2.
- **Kapasite değerleri (2):** C(0) = 1, C(0.5) = 0, C(0.11) ≈ 0.5, −1.5917 dB, R = 1/2 için 0 / 0.187 / 1.77 dB, sert kararlı R → 0 sınırı 0.37 dB; BI-AWGN ≤ Gauss ve sert ≤ BI-AWGN.
- **Teori ↔ simülasyon (3):** kodsuz BPSK 4 dB'de Q fonksiyonuyla %8 içinde; kesin BSC sayımı kapalı formüllerle aynı; Hamming BSC simülasyonu kesin değerle %6 içinde.
- **Uçtan uca link (1):** 12 dB'de "Hello, Shannon!" metni hatasız iletiliyor.

---

## 7. Sonuçların yorumu (şekil şekil)

Şekiller `results/full/figures/` içinde (PNG + PDF). Grafik etiketleri İngilizcedir.

### 7.1 `awgn_ber_block` (blok kodlar, sert ve yumuşak)
- **Eksenler:** x = Eb/N0 [dB] (0–12), y = BER (logaritmik). Kesikli çizgi/boş işaret = sert, düz çizgi/dolu işaret = yumuşak. Dikey noktalı çizgi: R = 4/7 Shannon sınırı (0.24 dB).
- **Okuma:** Eğri ne kadar soldaysa o kadar az enerji gerekir. Hedef BER'de (10⁻⁵) yatay bir çizgi çekip kesişimlere bakın.
- **Mesaj:** (1) Yumuşak tekrarlama kodsuz eğrinin tam üstünde; sert tekrarlama daha sağda (kötü). (2) Hamming sert yalnızca 0.41 dB kazanç; düşük SNR'de kodsuzdan bile biraz kötü. (3) Yumuşak çözme Hamming'de 1.41 dB kazandırıyor. (4) (15,11), oranı yüksek olduğu halde (7,4)'ten iyi (7.02 vs 7.77 dB).

### 7.2 `awgn_ber_all` (bütün kodlar, yumuşak)
- **Eksenler:** x = Eb/N0 [dB] (−2–11), y = BER. Hamming'ler, evrişimli K=3/K=7, LDPC yumuşak (+ LDPC sert). Kesikli-noktalı eğri: R = 1/2 BPSK için hız–bozulma "BER duvarı"; dikey noktalı çizgiler: −1.59 dB ve 0.19 dB.
- **Mesaj:** Eğriler sola kayıyor: Hamming 7.77 → K=3 5.87 → K=7 4.24 → LDPC 2.66 dB. LDPC'nin dik "şelale" düşüşü (1.5 dB'de 1.4·10⁻²'den 2.75 dB'de 5·10⁻⁶'ya). LDPC hâlâ duvarın yaklaşık 2.5 dB sağında. Uzun kodlarda sert/yumuşak farkı 1.9–2.2 dB.

### 7.3 `capacity_plane` (oran – gereken Eb/N0 düzlemi) — **ana grafik**
- **Eksenler:** x = BER 10⁻⁵ için gereken Eb/N0 [dB], y = kod oranı R. Siyah eğri: Shannon sınırı (Gauss giriş); solundaki gri bölge hiçbir kodla ulaşılamaz. Mavi: BPSK yumuşak sınırı; turuncu kesikli: BPSK sert sınırı. Dolu işaret = yumuşak, boş = sert. Dikey noktalı çizgi −1.59 dB.
- **Okuma:** Her işaretin siyah eğriye **yatay uzaklığı** o kodun açığıdır.
- **Mesaj:** Kısa kodlar 6–12 dB uzakta, evrişimli 4.3 dB, LDPC 2.65 dB. Hiçbir sert işaret turuncu eğrinin, hiçbir yumuşak işaret mavi eğrinin soluna geçmiyor: sınırlar ihlal edilmiyor (tutarlılık kontrolü).

### 7.4 `bsc_ber` (BSC'de çözme sonrası BER)
- **Eksenler:** x = geçiş olasılığı p (log, 10⁻³–0.3), y = çözme sonrası BER (log). Çizgiler: kesin (blok kodlar) veya simülasyon (evrişimli, LDPC); işaretler simülasyon. Noktalı dikeyler: R = 4/7 ve R = 1/2 için p_max.
- **Mesaj:** Log–log ölçekte t hata düzelten kodun eğimi t+1 (tekrarlama (3,1) ve Hamming: 2, tekrarlama (5,1): 3). Hamming kodları yalnızca küçük p'de yararlı; (15,11) için p ≳ 0.09, (7,4) için p ≳ 0.2'de kodsuzdan kötü (yanlış düzeltme). Evrişimli ve LDPC kodlarda **eşik** davranışı: LDPC p = 0.07'de 7·10⁻³, p = 0.05'te 3.5·10⁻⁵; p = 0.04'te 6·10⁶ bitte hiç hata yok. BSC'de tekrarlama gerçekten işe yarıyor, çünkü p orandan bağımsız sabit.
- Yanındaki `bsc_rate_plane`: x = dayanılan en büyük p, y = R; siyah eğri C(p). Hamming p_max'ın %4'ünde, LDPC %49'unda.

### 7.5 `awgn_capacity` ve `bsc_capacity` (kapasite eğrileri)
- **bsc_capacity:** x = p (0–1), y = bit. C = 1 − H₂(p) (U şekli; p = 0.5'te 0, p = 0 ve 1'de 1) ve H₂(p) (kesikli); p = 0.11 noktası işaretli (C ≈ 0.5). p = 0.5 etrafında simetrik: p = 1 de 1 bit verir (bitleri ters çevirmek yeterli).
- **awgn_capacity:** x = **Es/N0** [dB] (sembol başına enerji!), y = bit/kanal kullanımı. Gauss giriş: artmaya devam eder; BPSK yumuşak (BI-AWGN): 1 bitte doyar, düşük SNR'de Gauss'la çakışır; BPSK sert (BSC): en altta, ≈ 2 dB sağa kaymış.

### 7.6 `validation` (4 panel)
- (a) Kodsuz BPSK: simülasyon ↔ Q(√(2Eb/N0)). (b) BSC: tekrarlama ve Hamming, simülasyon (işaret) ↔ kesin sayım (çizgi). (c) Sert kararlı AWGN ↔ p = Q(√(2R·Eb/N0)) ile kesin formül. (d) Yumuşak ML ↔ birleşim sınırı (kesikli-noktalı); yumuşak tekrarlama kodsuz eğrinin üstünde.
- **Mesaj:** Her simüle nokta kendi teorik eğrisinin üstüne oturuyor; birleşim sınırı düşük SNR'de gevşek, yüksek SNR'de (≈ 4 dB üstü) sıkı. Kapalı formu olmayan kodlara (evrişimli, LDPC) bu yüzden güveniyoruz.

### 7.7 `demo_image` (resim iletimi, 2.5 dB)
- 128×128 8 bitlik test resmi (131 072 bit), Eb/N0 = 2.5 dB, yumuşak çözme. Paneller: Orijinal, kodsuz (BER 2.9·10⁻², tuz-biber gürültüsü), Hamming (7,4) (2.1·10⁻², neredeyse hiç iyileşme, çünkü bu SNR yararlı bölgesinin çok dışında), evrişimli K=7 (1.3·10⁻³, birkaç hata patlaması), LDPC (**0 hata**, rate-1/2 Shannon sınırının 2.5 dB üstünde).

### 7.8 `awgn_fer` (FER ve sonlu blok uzunluğu)
- **Eksenler:** x = Eb/N0 [dB], y = FER (log). Hamming (7,4) sert/yumuşak, evrişimli K=7 yumuşak, LDPC yumuşak; noktalı çizgiler: (7,4) ve (1008,506) için normal yaklaşımın "olabilecek en iyi kod" FER'i.
- **Mesaj:** FER 10⁻³'te en iyi (7,4) kodu ≈ 5.5 dB, Hamming yumuşak 5.9 dB → Hamming **kendi uzunluğuna göre** neredeyse optimal (≈ 0.4 dB). (1008,506) için sınır 1.14 dB, LDPC 2.42 dB → ≈ 1.3 dB, kalan kayıp alt-optimal (iteratif, ML olmayan) çözücüden ve düzenli derece profilinden. n = 7'de yaklaşım yalnızca gösterge niteliğinde: FER 10⁻²'de Hamming (4.15 dB) yaklaşımı (4.54 dB) bile geçiyor, çünkü ihmal edilen O(1) terimleri kısa blokta küçük değil.

### 7.9 Tekrarlama paradoksu
- **Gözlem:** AWGN'de yumuşak tekrarlama = kodsuz (9.57 vs 9.59 dB; 0.02 dB fark istatistiksel gürültü). Sert tekrarlama −1.44 dB (n=3) ve −1.70 dB (n=5) **kaybettirir**.
- **Neden (yumuşak):** R = 1/n, her kopya Eb/n enerji taşır. LLR'leri toplamak n kopyayı yeniden Eb enerjili tek gözleme çevirir: S = Σyᵢ ortalaması n, varyansı nσ² = n²/(2Eb/N0) → P_b = Q(√(2Eb/N0)), kodsuzla aynı. Cebirsel neden: R·d_min = (1/n)·n = 1 → asimptotik kazanç 0 dB.
- **Neden (sert):** Her kopya düşük SNR'de (Eb/N0 / n) ayrı ayrı karara bağlanıyor ve güvenilirlik atılıyor. Asimptotik kayıp 10·log₁₀(2n/(n+1)) = 1.76 dB (n=3), 2.22 dB (n=5); ölçülen 1.44 ve 1.70 dB.
- **Ders:** Kodlama kazancı "fazladan bit göndermekten" değil, bitler arasındaki **akıllı bağımlılıktan** (uzaklığın orandan hızlı büyümesinden) gelir. BSC'de ise tekrarlama işe yarar, çünkü orada p sabittir ve enerji seyrelmesi yoktur.

### 7.10 Yumuşak karar neden ≈ 2 dB daha iyi?
Sert karar bir veri işleme adımıdır; veri işleme eşitsizliği gereği I(X; işaret(Y)) ≤ I(X; Y). Düşük SNR'de
kayıp çarpanı 2/π, yani 1.96 dB (R → 0 sınırı: −1.59 yerine +0.37 dB). R = 1/2'de teorik limitler 0.19 ve
1.77 dB. Ölçülen farklar: uzun kodlar 1.9–2.2 dB (LDPC 1.88, K=3 2.14, K=7 2.22), Hamming kodları 1.41 dB.
Kısa kodlar daha az kaybeder, çünkü baskın hata olayları yalnızca birkaç bit içerir ve kod yapısı
güvenilirliğin bir kısmını geri kazandırır; ayrıca bu kadar kısa kodlar yumuşak bilgiyi tam kullanamaz.

### 7.11 LDPC neden en yakın?
Üç bileşen bir arada: (i) **uzun blok** (n = 1008), büyük sayılar kanununun işlemesine izin veriyor;
(ii) **verimli çözmeye izin veren yapı**: seyrek H sayesinde yaklaşık optimal çözme uzunlukta doğrusal ve
karmaşıklık kodun gücüyle büyümüyor (tam aramada 2^506 imkânsız); (iii) **yumuşak, iteratif işleme**: BP
güvenilirlikleri yerel kısıtlar arasında iterasyonlarla rafine ediyor. Rastgele seyrek yapı, Shannon'ın
rastgele kodlama fikrine de yakın.

### 7.12 Hamming neden daha fazla yaklaşamaz?
Hamming (7,4) mükemmel bir koddur; uzunluğu 7 olan tek hata düzelten kodların en iyisidir. Sorun uzunluk:
p = 0.0876'da (R = 4/7'nin kapasite sınırı) ortalama hata sayısı yalnızca 0.61, ama blokların %12'sinde 2+
hata var ve hepsi yanlış çözülüyor. Normal yaklaşıma göre n = 7, k = 4 olan **olabilecek en iyi** kod bile
FER 10⁻³ için ≈ 5.5 dB ister; Hamming 5.9 dB. Yani 7.5 dB'lik açığın çoğu tasarım kusuru değil, **n = 7'nin
kaçınılmaz bedeli**.

---

## 8. Kod tabanında gezinme

### 8.1 Dosyalar

| Dosya | Ne yapar | Önemli içerik |
|---|---|---|
| `linksim/source.py` | Kaynak | `random_bits`, `text_to_bits`/`bits_to_text`, `file_to_bits`, `image_to_bits`, `make_test_image` |
| `linksim/codes.py` | Bütün kodlar | `UncodedCode`, `RepetitionCode`, `HammingCode` (`_syndrome_table`, `decode_hard`), `LinearBlockCode` (`_ml_correlate`, `weight_distribution`, `dmin`), `ConvolutionalCode` (`_viterbi`, `free_distance`), `gallager_parity_check`, `LDPCCode` (`decode_codeword`, `_check_update`), `gf2_matmul`, `gf2_rref` |
| `linksim/modulation.py` | BPSK | `bpsk_modulate` (x = 1 − 2c), `bpsk_hard_decision` (y < 0), `bpsk_llr` (2y/σ²), `bsc_llr` |
| `linksim/channels.py` | Kanallar | `awgn_sigma2` (σ² = 1/(2R·Eb/N0)), `BSC.transmit`, `AWGN.transmit` |
| `linksim/capacity.py` | Sınırlar | `h2`, `bsc_capacity`, `bsc_max_crossover`, `awgn_capacity`, `shannon_limit_ebn0(_db)`, `biawgn_capacity_sigma2`, `hard_bpsk_capacity`, `min_ebn0_db`, `shannon_ber_bound`, `normal_approx_fer_biawgn`, `ULTIMATE_SHANNON_LIMIT_DB` |
| `linksim/theory.py` | Doğrulama formülleri | `ber_uncoded_bpsk`, `crossover_from_ebn0`, `repetition_bsc_error`, `hamming_fer_bsc`, `exact_bsc_performance`, `union_bound_soft`, `coding_gain_asymptotic_db` |
| `linksim/link.py` | Okunabilir link (demolar) | `Transmitter`, `Receiver`, `CommunicationLink.send`, `LinkReport` (ber, fer, raw_ber) |
| `linksim/simulate.py` | Monte Carlo motoru | `run_batch`, `simulate_point`, `sweep`, `wilson_interval`, `_seed_for`, `SimResult` |
| `linksim/registry.py` | İsimli kodlar | `"uncoded"`, `"rep3"`, `"rep5"`, `"hamming74"`, `"hamming1511"`, `"conv_k3"`, `"conv_k7"`, `"ldpc"`; `get_code` |
| `linksim/plotting.py` | Ortak grafik stili | – |
| `experiments/run_simulations.py` | Tam kampanya | `FULL` (hangi kod, hangi noktalar), `BUDGETS`, önbellek |
| `experiments/make_figures.py` | Şekiller, tablolar, `summary.json` | `crossing`, `make_tables`, `fig_*`; şekilleri `report/` ve `slides/` içine kopyalar |
| `demo/*.py` | Canlı demolar | `walkthrough.py`, `send_text.py`, `interactive.py`, `live_ber.py` |
| `tests/test_linksim.py` | 29 birim test | bkz. 6.7 |

### 8.2 "Bu nerede?" hızlı cevaplar
- **σ² / Eb/N0 normalizasyonu:** `channels.py` → `awgn_sigma2`.
- **G ve H matrisleri:** `codes.py` → `HammingCode.__init__` (m = 3 için P elle yazılmış, rapordaki sıralama).
- **Sendrom → hatalı bit:** `HammingCode._syndrome_table`, `HammingCode.decode_hard`.
- **Yumuşak ML (korelasyon):** `LinearBlockCode._ml_correlate`.
- **LLR = 2y/σ²:** `modulation.py` → `bpsk_llr`.
- **BER/FER sayımı:** `simulate.py` → `run_batch` son satırları (`err = u_hat != u`).
- **Durma kuralı:** `simulate.py` → `simulate_point` içindeki `while` döngüsü.
- **Shannon sınırı:** `capacity.py` → `shannon_limit_ebn0`, `min_ebn0_db`.
- **Kesin BSC performansı:** `theory.py` → `exact_bsc_performance`.
- **Viterbi:** `ConvolutionalCode._viterbi`; **BP:** `LDPCCode.decode_codeword` ve `_check_update` (tanh kuralı, önek/sonek kümülatif çarpımlarla).

### 8.3 Tek bir simülasyon noktası nasıl hesaplanır? (sade dille)
`simulate_point(code, channel, param, decoding, ...)`:
1. Noktanın tohumuyla bir rastgele sayı üreteci oluşturulur.
2. Parti başına çerçeve sayısı = parti bit sayısı / k.
3. Döngüde `run_batch` çağrılır ve sayaçlar toplanır (bit, bit hatası, çerçeve, çerçeve hatası, ham hata).
4. Bit hatası ≥ min_bit_errors **ve** çerçeve hatası ≥ min_frame_errors olunca, ya da bit sayısı max_bits'e
   ulaşınca (ya da süre dolunca) durulur; sonuç `SimResult` olarak döner (ber, fer, raw_ber, Wilson aralığı).

`run_batch(code, channel, param, decoding, frames, rng)`:
1. `u` = frames×k rastgele bit; `c = code.encode(u)`.
2. **BSC:** `flips = rng.random(c.shape) < p`; `r = c ^ flips`; ham hata = flips toplamı; `u_hat = code.decode_hard(r, p)`.
3. **AWGN:** `sigma2 = awgn_sigma2(Eb/N0, R)`; `y = (1 − 2c) + √σ²·N(0,1)`; `r = (y < 0)`; ham hata = (r ≠ c) sayısı.
   Sert: `decode_hard(r, p = Q(√(2R·Eb/N0)))` (p yalnızca LDPC'nin LLR büyüklüğü için gerekir). Yumuşak:
   `decode_soft(2y/σ²)`.
4. `err = (u_hat != u)`: bit hatası = toplam, çerçeve hatası = en az bir hatası olan satır sayısı.

### 8.4 Çalıştırma komutları
```bash
pip install -r requirements.txt              # Python >= 3.10; NumPy, SciPy, Matplotlib, pytest
python -m pytest -q                          # 29 passed
python demo/walkthrough.py                   # tek Hamming (7,4) kod sözcüğü, her adım yazdırılır (3 dB)
python demo/walkthrough.py --ebn0 1 --seed 12   # yumuşak doğru, sert yanlış örneği
python demo/walkthrough.py --ebn0 0 --seed 4    # daha gürültülü: çözücünün hata yapmasını izleyin
python demo/send_text.py --ebn0 3            # metin, 5 kodla
python demo/send_text.py --channel bsc --p 0.05
python demo/interactive.py                   # kaydırıcılı arayüz (açılmazsa: --save gui.png)
python demo/live_ber.py                      # canlı BER eğrileri (~25 sn)
python experiments/run_simulations.py --quick && python experiments/make_figures.py --quick   # ~1-2 dk
python experiments/run_simulations.py        # tam kampanya: 355 nokta (sunumda canlı çalıştırmayın)
python experiments/make_figures.py           # şekiller, LaTeX tabloları, summary.json
```

---

## 9. Muhtemel sorular ve cevapları

Zorluk: ★ kolay, ★★ orta, ★★★ zor. Cevapları kendi cümlelerinizle, sesli söyleyerek çalışın.

### 9.1 Teori

**S1 ★ Entropi nedir?**
Bir rastgele değişkenin ortalama belirsizliği, yani sonucunu öğrendiğimizde ortalama kaç bit bilgi
edindiğimiz: H(X) = −Σ P(x) log₂ P(x). Adil bir para 1 bit, hep aynı gelen para 0 bit bilgi taşır. İkili
durumda H₂(p) fonksiyonunu kullanırız; p = 0.5'te 1 bit ile en büyük değerini alır.

**S2 ★ Kanal kapasitesi nedir, birimi nedir?**
Kanaldan kanal kullanımı başına güvenilir biçimde aktarılabilecek en büyük bit sayısıdır:
C = max I(X;Y), maksimum bütün giriş dağılımları üzerinden. Birimi bit/kanal kullanımı (AWGN'de bit/gerçel
boyut). BSC için 1 − H₂(p), AWGN için ½ log₂(1 + SNR).

**S3 ★ Kanal kodlama teoremi ne söyler?**
İki kısmı var. Ulaşılabilirlik: R < C ise blok uzunluğu büyüdükçe hata olasılığı sıfıra giden kodlar
vardır. Karşıt: R > C ise hiçbir kodun hata olasılığı sıfıra gidemez. Yani gürültü güvenilirliği değil,
yalnızca hızı sınırlar.

**S4 ★★ Teorem neden "yapıcı değil"? Shannon'ın ispatı nasıl çalışır?**
İspat rastgele bir kod kitabı kullanır: her kod sözcüğünün her sembolü kapasiteye ulaştıran dağılımdan
rastgele çekilir ve çözme ortak tipiklikle yapılır. Büyük sayılar kanunu gereği doğru kod sözcüğü çıkışla
tipik olur, yanlış bir kod sözcüğünün tipik olma olasılığı ≈ 2^{−nI}; 2^{nR} yanlış sözcük üzerinden
birleşim sınırı R < I iken sıfıra gider. Ama n binlerce iken 2^{nR} kod sözcüğünü saklamak ve aramak
imkânsızdır; teorem iyi kodun varlığını söyler, nasıl kurulacağını değil. Pratik kodlar bu yüzden yapı
(doğrusallık, kafes, seyrek graf) ister.

**S5 ★★★ Karşıt kısmı nasıl kanıtlanır?**
Mesaj W, 2^{nR} değer üzerinde düzgün dağılımlı olsun. Fano eşitsizliği H(W|Ŵ) ≤ 1 + P_e·nR verir; veri
işleme eşitsizliği ve belleksizlik I(W;Ŵ) ≤ I(Xⁿ;Yⁿ) ≤ nC verir. nR = H(W) = H(W|Ŵ) + I(W;Ŵ) ≤ 1 + P_e·nR + nC
yazıp düzenleyince P_e ≥ 1 − C/R − 1/(nR) çıkar; R > C ise hata olasılığı sıfırdan uzak kalır.

**S6 ★ BSC kapasitesi neden 1 − H₂(p)?**
Y = X ⊕ E, E ~ Bernoulli(p) ve X'ten bağımsız. X verildiğinde Y'nin belirsizliği yalnızca gürültüden gelir:
H(Y|X) = H₂(p). Böylece I(X;Y) = H(Y) − H₂(p) ≤ 1 − H₂(p), çünkü ikili Y için H(Y) ≤ 1. Giriş düzgün
dağılımlıysa Y de düzgün olur ve eşitlik sağlanır.

**S7 ★★ AWGN kapasitesine neden Gauss girişle ulaşılır?**
I(X;Y) = h(Y) − h(N). Gürültü sabit olduğundan h(Y)'yi en büyük yapmamız gerekir; varyansı en fazla P + σ²
olan dağılımlar arasında diferansiyel entropisi en büyük olan Gauss dağılımıdır. Y'nin Gauss olması için X
Gauss olmalıdır. Sonuç C = ½ log₂(1 + P/σ²).

**S8 ★★ Shannon sınırını türetin.**
Oranı R olan kod için Es = R·Eb ve SNR = 2Es/N0 = 2R·Eb/N0. Güvenilir iletişim R ≤ C gerektirir:
R ≤ ½ log₂(1 + 2R·Eb/N0). İki tarafı 2'nin kuvveti yapınca 2^{2R} ≤ 1 + 2R·Eb/N0, yani
Eb/N0 ≥ (2^{2R} − 1)/(2R). R = 1/2 için 1, yani 0 dB; R = 4/7 için 0.24 dB.

**S9 ★★ −1.59 dB nereden çıkıyor, ne anlama geliyor?**
Shannon sınırı ifadesi R'de artandır; R → 0 limitinde (2^{2R} − 1)/(2R) → ln 2 ≈ 0.693 (L'Hôpital ya da
Taylor açılımı), dB'de −1.59. Bu mutlak Shannon sınırıdır: oran ne kadar düşük, bant genişliği ne kadar
büyük olursa olsun, bilgi biti başına enerji bunun altındaysa güvenilir iletişim imkânsızdır. Projede bütün
grafiklerde dikey noktalı çizgi olarak görünür.

**S10 ★★ "Shannon sınırı" ile "kapasite" aynı şey mi?**
Hayır, aynı sınırın iki yüzü. Kapasite, verilen bir kanal (verilen SNR ya da p) için ulaşılabilecek en büyük
**oran**dır (bit/kanal kullanımı). Shannon sınırı, verilen bir oran için gereken en küçük **Eb/N0**'dır
(dB); R = C eşitliğinden çözülerek bulunur. Bu yüzden Shannon sınırı her kodun oranına göre değişir
(R = 4/7 → 0.24 dB, R = 1/3 → −0.55 dB).

**S11 ★★ BPSK kısıtlı kapasite neden Gauss girişten düşük? Ne kadar fark var?**
BPSK girişi yalnızca ±1 olabilir; Gauss giriş artık kullanılamaz. Düşük SNR'de iki eğri çakışır (orada
yalnızca girişin ikinci momenti önemlidir), yüksek SNR'de BPSK 1 bitte doyar. R = 1/2 için BPSK sınırı
0.19 dB, Gauss sınırı 0 dB: yalnızca 0.19 dB fark. R = 4/7'de 0.53 dB vs 0.24 dB.

**S12 ★★★ Hız–bozulma sınırı nedir, neden kullandınız?**
Teorem hata olasılığı sıfıra giderken geçerli; biz BER = 10⁻⁵'te ölçüyoruz. Sıfır olmayan bir P_b'ye izin
verilirse koşul R·(1 − H₂(P_b)) ≤ C olur (Fano + veri işleme + H₂'nin içbükeyliği). H₂(10⁻⁵) ≈ 1.8·10⁻⁴
olduğundan sınır 0.01 dB'den az kayar; bu yüzden BER 10⁻⁵ noktalarını doğrudan Shannon sınırıyla
karşılaştırmak meşrudur. `awgn_ber_all`'daki kesikli-noktalı "duvar" bu sınırdır: hiçbir rate-1/2 kod onun
solunda çalışamaz.

**S13 ★★★ Normal yaklaşım (kanal dağılımı) nedir?**
Polyanskiy–Poor–Verdú (2010): n uzunluklu ve ε hata olasılıklı en iyi kodun bilgi miktarı yaklaşık
nC − √(nV)·Q⁻¹(ε) + ½ log₂ n bittir. V = Var[i(X;Y)] kanal dağılımıdır (dispersiyon). Oran kaybı √(V/n)
ile azalır; n = 7'de çok büyük, n = 1008'de yüzde birkaç. Buradan "olabilecek en iyi (n,k) kodun FER'i"
hesaplanır: (7,4) için FER 10⁻³'te ≈ 5.5 dB, (1008,506) için ≈ 1.14 dB.

**S14 ★★ Veri işleme eşitsizliği projede nerede karşımıza çıkıyor?**
İki yerde: (1) sert karar bir işlemdir, bu yüzden I(X; işaret(Y)) ≤ I(X; Y); sert kararlı kapasite her zaman
yumuşaktan düşüktür (≈ 2 dB). (2) Karşıt ispatında ve hız–bozulma sınırında I(W;Ŵ) ≤ I(Xⁿ;Yⁿ) adımında.
Testlerde de "sert kapasite ≤ BI-AWGN kapasitesi ≤ Gauss kapasitesi" kontrol ediliyor.

**S15 ★ p = 0.5 olan BSC'nin kapasitesi nedir? Ya p = 1?**
p = 0.5'te C = 0: çıkış girişten bağımsızdır, hiçbir bilgi geçmez. p = 1'de C = 1: kanal her biti kesin
ters çevirir; alıcı bitleri geri çevirerek hatasız iletişim kurar. Bu yüzden kapasite eğrisi p = 0.5
etrafında simetriktir.

### 9.2 Kanallar, modülasyon ve normalizasyon

**S16 ★ BSC ve AWGN modellerini anlatın.**
BSC: giriş ve çıkış ikili, her bit diğerlerinden bağımsız p olasılıkla ters çevrilir. AWGN: y = x + n, n
ortalaması 0, varyansı σ² = N0/2 olan bağımsız Gauss gürültü. BSC'de modülatör yok, kanal doğrudan bitlere
etki eder; AWGN'de BPSK sembolleri iletilir.

**S17 ★ BPSK eşlemesi nasıl, neden BPSK?**
Bit 0 → +1, bit 1 → −1 (x = 1 − 2c), sembol enerjisi 1. En basit ikili modülasyon; proje gereksinimi ve
kapasite analizini tek gerçel boyutta temiz tutuyor. QPSK, iki dik boyutta iki bağımsız BPSK olduğundan
Eb/N0'a göre BER'i BPSK ile aynıdır.

**S18 ★★ Neden Eb/N0 kullandınız, SNR değil?**
Farklı oranlı kodları adil karşılaştırmak için. R oranlı kod bilgi biti başına 1/R sembol gönderir; aynı
sembol SNR'sinde karşılaştırırsak fazladan gönderilen bitlerin enerji maliyeti gizlenir. Eb/N0 bilgi biti
başına enerjidir ve Shannon sınırı da bu büyüklükle ifade edilir. İlişki: Es/N0 = R·Eb/N0, SNR = 2R·Eb/N0.

**S19 ★★ σ²'yi nasıl hesaplıyorsunuz? Bir örnek verin.**
Es = 1 ve Eb = Es/R olduğundan, σ² = N0/2 = 1/(2R·Eb/N0); kodda `channels.awgn_sigma2`. Hamming (7,4),
3 dB (doğrusal 1.995): σ² = 1/(2 · 4/7 · 1.995) = 0.4385, σ = 0.662; Es/N0 = 3 + 10·log₁₀(4/7) = 0.57 dB.
walkthrough çıktısında da tam bu değerler görünüyor.

**S20 ★★ R çarpanını unutsaydınız ne olurdu?**
Kodlu sistemler haksız biçimde 10·log₁₀(1/R) dB daha iyi görünürdü: R = 1/2 için 3.01 dB, R = 4/7 için
2.43 dB, R = 1/3 için 4.77 dB. Örneğin tekrarlama kodu büyük bir "kazanç" gösterirdi; doğru normalizasyonla
kazancı sıfırdır. Bu, sonuçların doğruluğu açısından projedeki en önemli ayrıntıdır.

**S21 ★★ Sert karar AWGN'yi neden BSC yapar?**
Alıcı yalnızca işarete bakarsa (y < 0 → 1), bir bitin yanlış çıkma olasılığı gürültünün −1'den küçük olma
olasılığıdır: Q(1/σ) = Q(√(2R·Eb/N0)). Simetri nedeniyle 0 ve 1 için aynıdır ve gürültü örnekleri bağımsız
olduğundan hatalar da bağımsızdır; tam olarak bir BSC tanımı. Örnek: Hamming, 3 dB → p ≈ 0.066. Bu
eşdeğerlik projenin BSC ve AWGN kısımlarını birbirine bağlar ve doğrulamada (V3) kullanılır.

**S22 ★★ LLR nedir, neden 2y/σ²?**
LLR = ln[P(c=0|y)/P(c=1|y)]; işareti hangi bitin daha olası olduğunu, büyüklüğü ne kadar emin olduğumuzu
söyler. Bitler eşit olasılıklıysa bu, iki Gauss yoğunluğunun oranının logaritmasıdır:
[−(y−1)² + (y+1)²]/(2σ²) = 4y/(2σ²) = 2y/σ². y = 0 civarı belirsiz (LLR ≈ 0), |y| büyükse güvenilir.

**S23 ★★ Aynı Eb/N0'da kodlu sistemin ham BER'i neden daha yüksek?**
Enerji seyrelmesi: kodlu her bit yalnızca R·Eb enerji taşır. 3 dB'de Hamming'in kodlu bitlerinin ham BER'i
%6.6, kodsuz bitlerinki %2.3. Kod çözücünün önce bu fazladan hatayı telafi etmesi, sonra öne geçmesi
gerekir; zayıf kodlar (sert Hamming düşük SNR'de, sert tekrarlama) bunu başaramaz.

**S24 ★★★ BSC sonuçları ile AWGN sonuçları nasıl ilişkili?**
BSC'de parametre p'dir ve enerji kavramı yoktur; p orandan bağımsız sabit tutulur, bu yüzden düşük oranlı
kodlar (tekrarlama) BSC'de iyi görünür. AWGN + sert karar, p = Q(√(2R·Eb/N0)) olan bir BSC'dir; ama burada
p orana bağlıdır (R küçüldükçe p büyür). Bu yüzden BSC'de faydalı olan tekrarlama, AWGN'de kayba dönüşür.
Doğrulamada sert kararlı AWGN eğrilerini, kesin BSC formüllerini bu p'de hesaplayarak kontrol ettik.

### 9.3 Kodlar

**S25 ★ Kod oranı nedir? Örnek verin.**
R = k/n, kanal kullanımı başına bilgi biti. Hamming (7,4): 4/7 ≈ 0.571; Hamming (15,11): 0.733; tekrarlama
(3,1): 1/3; evrişimli K=7: 500/1012 ≈ 0.494; LDPC: 506/1008 ≈ 0.502. Oran düştükçe fazlalık artar ama bit
başına enerji azalır.

**S26 ★ Minimum uzaklık nedir, bir kod kaç hata düzeltir?**
Herhangi iki farklı kod sözcüğünün farklı olduğu en az konum sayısı; doğrusal kodda en hafif sıfır olmayan
kod sözcüğünün ağırlığı. Kod t = ⌊(d_min − 1)/2⌋ hatayı her zaman düzeltir, çünkü t yarıçaplı küreler
çakışmaz. Hamming: d = 3 → t = 1; tekrarlama (5,1): d = 5 → t = 2.

**S27 ★ Hamming (7,4) nasıl kodlar?**
c = uG, G = [I₄ | P] sistematik: ilk 4 bit mesajın kendisi, son 3 bit eşlik bitleri
(p₁ = u₁⊕u₂⊕u₄, p₂ = u₁⊕u₃⊕u₄, p₃ = u₂⊕u₃⊕u₄). Örnek: u = 1011 → c = 1011010. Kod sözcükleri
cHᵀ = 0 koşulunu sağlar; H = [Pᵀ | I₃].

**S28 ★★ Sendrom çözme nasıl çalışır? Örnekle anlatın.**
s = rHᵀ hesaplanır; r = c ⊕ e olduğundan s = eHᵀ, yani sendrom yalnızca hata desenine bağlıdır, gönderilen
kod sözcüğüne değil. s = 0 ise hata yok; değilse s, H'nin hangi sütununa eşitse o bit çevrilir. Örnek:
c = 1011010, 3. bit ters dönüyor: r = 1001010, s = 011 = H'nin 3. sütunu → 3. bit çevrilir, mesaj 1011.
Kodda `HammingCode.decode_hard`, tablo `_syndrome_table`.

**S29 ★★ "Mükemmel kod" ne demek?**
Yarıçapı t olan küreler uzayı boşluksuz ve çakışmasız kaplıyorsa, yani küre paketleme sınırı eşitlikle
sağlanıyorsa kod mükemmeldir. Hamming (7,4): 16 kod sözcüğü × (1 + 7) = 128 = 2⁷. Sonuç: alınan her sözcük
tam olarak bir kod sözcüğüne en fazla 1 uzaklıktadır, bu yüzden sendrom çözme ML çözmeye eşittir.

**S30 ★★ Hamming (7,4)'te iki hata olursa ne olur?**
Sendrom sıfırdan farklıdır ama iki sütunun toplamı başka bir sütuna eşittir, çözücü yanlış bir biti çevirir
ve blokta üç hata olur. Örnek: 1011010'da 1. ve 2. bitler ters → s = 110 ⊕ 101 = 011 → 3. bit çevrilir →
mesaj yanlış. Bu yüzden BSC'de blok hatası olasılığı tam olarak "2 veya daha fazla hata" olasılığıdır ve
yüksek p'de Hamming kodsuzdan bile kötü olur.

**S31 ★★ Ağırlık dağılımı nedir, neden önemli?**
Her ağırlıktaki kod sözcüğü sayısı: Hamming (7,4) için A(z) = 1 + 7z³ + 7z⁴ + z⁷. Yumuşak ML için birleşim
sınırında kullanılır: P_F ≤ Σ A_d·Q(√(2dR·Eb/N0)). Yüksek SNR'de d_min = 3 terimi baskındır; 7 tane en yakın
komşu olması, BER 10⁻⁵'te asimptotik kazancın (2.34 dB) birkaç onda birini yer: ölçülen 1.82 dB.

**S32 ★★ Hamming (15,11) neden (7,4)'ten daha iyi, oranı yüksek olduğu halde?**
İkisinin de d_min'i 3, ama (15,11) daha az fazlalıkla (R = 0.733) aynı korumayı sağlar, yani fazlalığa daha
az enerji harcar. Asimptotik kazanç R·d_min ile ölçülür: 33/15 = 2.2 (3.42 dB) > 12/7 ≈ 1.71 (2.34 dB).
Ölçülen: 7.02 dB'ye karşı 7.77 dB, 0.75 dB daha iyi. Genel eğilim: sabit d_min'de uzun kodlar daha verimli.

**S33 ★ Tekrarlama kodu nasıl çalışır?**
Her bit n kez gönderilir (n tek). Sert çözme çoğunluk oylaması, yumuşak çözme LLR'lerin toplamının işareti.
d_min = n, t = (n−1)/2, R = 1/n. En basit kod; AWGN'de kazanç sağlamaz ama BSC'de hata oranını düşürür.

**S34 ★★ Evrişimli kod nedir? K = 7 ve (171,133) ne demek?**
Bilgi bitleri bir kaydırmalı yazmaçtan geçer; her giriş bitinde, yazmaç içeriğinin iki farklı XOR
kombinasyonu iki çıkış biti üretir (oran 1/2). K = 7 kısıt uzunluğu: giriş biti ve önceki 6 bit (bellek
m = 6), yani 2⁶ = 64 durum. (171,133) üreteçlerin sekizlik gösterimi: 171₈ = 1111001, 133₈ = 1011011; hangi
hücrelerin XOR'a girdiğini gösterir. NASA/CCSDS'de kullanılan standart kod.

**S35 ★★ Serbest uzaklık nedir? 10 ne anlama geliyor?**
Kafeste sıfır durumundan ayrılıp tekrar sıfıra dönen yollar arasında en düşük çıkış ağırlığı; evrişimli
kodlarda d_min'in karşılığı. K=3 için 5, K=7 için 10; kodda en kısa yol aramasıyla hesaplanıyor ve testte
doğrulanıyor. d_free = 10, kısa bir pencere içinde 4 hataya kadar düzeltme demek; asimptotik kazanç
10·log₁₀(R·d_free) ≈ 10·log₁₀(5) ≈ 7 dB mertebesinde.

**S36 ★★ Kuyruk bitleri neden var? Oran neden tam 1/2 değil?**
Her 500 bitlik çerçevenin sonuna K−1 sıfır eklenir; kodlayıcı sıfır durumuna döner ve Viterbi geri izlemeyi
bilinen sıfır durumundan başlatabilir. Böylece evrişimli kod (2(L+m), L) blok kodu olur: (1012,500), oran
0.494; K=3 için (1004,500), 0.498. Kayıp %1.2'den az; tablolarda Shannon sınırı bu gerçek oranla
hesaplanıyor (−0.02 dB).

**S37 ★★ LDPC kodu nedir? (3,6)-düzenli ne demek?**
Düşük yoğunluklu eşlik denetim kodu: H matrisi çok seyrek. Tanner grafında 1008 değişken (bit) ve 504
kontrol düğümü var. (3,6)-düzenli: her bit 3 denkleme, her denklem 6 bite katılır; tasarım oranı 1 − 3/6 =
1/2. Gallager (1962) tarafından bulunmuş, 1990'larda MacKay ve diğerleri tarafından yeniden keşfedilmiştir.

**S38 ★★★ 4-çevrimler neden zararlı, nasıl kaldırdınız?**
4-çevrim, iki bitin iki ortak kontrolü olmasıdır; BP'de bir bitin bilgisi iki adımda kendisine geri döner ve
mesajlar bağımsız olmaktan çıkar, çözme kötüleşir. Gallager yapısında blok içinde rastgele sütun takaslarıyla
hiçbir sütun çifti birden fazla kontrol paylaşmayana kadar düzelttik. Testte HᵀH'nin köşegen dışı en büyük
elemanının ≤ 1 olduğu, yani çevrenin (girth) ≥ 6 olduğu doğrulanıyor.

**S39 ★★★ LDPC kodlama nasıl yapılıyor? k neden 504 değil de 506?**
H sistematik değil; GF(2) üzerinde Gauss eliminasyonuyla indirgenmiş satır eşelon formuna getiriyoruz.
Pivot sütunlar eşlik, pivot olmayanlar mesaj bitleri oluyor; eşlik bitleri mesajdan doğrusal olarak
hesaplanıyor ve Hcᵀ = 0 testte doğrulanıyor. Gallager matrisinde her bloğun satırlarının toplamı tümü-bir
vektörüdür; 3 blok olduğundan 2 satır bağımlıdır. Rank 504 − 2 = 502, k = 1008 − 502 = 506, R = 0.502.

### 9.4 Kod çözme

**S40 ★ Sert ve yumuşak kararlı kod çözme arasındaki fark nedir?**
Sert: alıcı önce her sembolü bite çevirir, çözücü yalnızca bitleri görür (BSC görünümü). Yumuşak: çözücü her
bitin LLR'sini, yani güvenilirliğini de alır. Yumuşak çözücü "zar zor ters dönmüş" bitleri fark edebildiği
için daha iyidir; projede Hamming'de 1.41 dB, LDPC'de 1.88 dB fark ölçtük.

**S41 ★★ AWGN'de ML çözme neden en büyük korelasyondur?**
p(y|c) ∝ exp(−‖y − x(c)‖²/2σ²). ‖y − x‖² = ‖y‖² + n − 2⟨y, x⟩ ve ilk iki terim kod sözcüğüne bağlı değil;
olabilirliği en büyük yapmak ⟨y, x⟩ korelasyonunu en büyük yapmak demektir. LLR = 2y/σ² sabit bir
ölçeklemeyle y'ye orantılı olduğundan Σ Lᵢ(1 − 2cᵢ) ile de aynıdır. Yani Öklid anlamında en yakın kod
sözcüğü.

**S42 ★★ BSC'de ML çözme neden minimum Hamming uzaklığıdır?**
d uzaklıktaki bir kod sözcüğünün olabilirliği p^d (1−p)^{n−d} = (1−p)^n · (p/(1−p))^d; p < ½ iken
p/(1−p) < 1, yani olabilirlik d arttıkça azalır. Bu yüzden en olası kod sözcüğü en yakın olanıdır.
Mükemmel Hamming kodunda bu tam olarak sendrom çözmedir.

**S43 ★★ Hamming yumuşak çözücüsü nasıl çalışıyor, karmaşıklığı nedir?**
LLR vektörünü 16 kod sözcüğünün ±1 hâlleriyle çarpıp toplayıp (korelasyon) en büyüğünü seçiyoruz; bütün
çerçeveler için tek bir matris çarpımı + argmax. Karmaşıklık çerçeve başına O(n·2^k): (7,4) için 16,
(15,11) için 2048 kod sözcüğü. k ≈ 20'nin ötesinde imkânsızlaşır; uzun kodların yapılandırılmış çözücülere
(Viterbi, BP) ihtiyaç duymasının nedeni budur.

**S44 ★★ Viterbi algoritması nasıl çalışır?**
Kafeste her zaman adımında, her durum için iki olası önceki durumdan gelen yol metriklerine dal metriği
(alınan LLR'lerin dal etiketleriyle korelasyonu) eklenir, karşılaştırılır ve iyisi saklanır
(ekle–karşılaştır–seç). Kötü yollar elendiği için her durumda yalnızca bir "hayatta kalan" yol tutulur.
Sonda sıfır durumundan geriye izlenerek bitler bulunur. Tam ML dizi çözme yapar, karmaşıklığı O(L·2^{K−1}),
uzunlukta doğrusal; K=7'de 64 durum.

**S45 ★★★ İnanç yayılımı (BP) nasıl çalışır?**
Tanner grafının kenarlarında LLR mesajları gidip gelir. Değişken düğümü bir kontrole kanal LLR'si artı
**diğer** kontrollerden gelen mesajların toplamını yollar. Kontrol düğümü bir bite, diğer 5 bitin
mesajlarından tanh kuralıyla hesaplanan görüşü yollar: m = 2·artanh(Π tanh(m'/2)); sezgisel olarak
"diğerlerinin XOR'u neyse bu bit odur, güvenim en zayıf komşum kadar". Her iterasyondan sonra toplam LLR'nin
işaretiyle karar verilir. Çevrimsiz grafta tam sonsal olasılıkları verir; bizim grafımızda yaklaşıktır ama
çok iyi çalışır.

**S46 ★★ BP ne zaman durur, kaç iterasyon gerekiyor?**
Kestirilen kod sözcüğü bütün eşlik denklemlerini sağladığında (sendrom sıfır) ya da en fazla 50 iterasyonda.
2.5 dB'de ortalama ≈ 6.5 iterasyon, çerçevelerin ≈ %96'sı 10'dan az iterasyonda yakınsıyor; 2.0 dB'de
ortalama ≈ 10. Yakınsayan çerçeveler aktif kümeden çıkarılıyor, bu da hızı artırıyor.

**S47 ★★★ LDPC'yi sert kararla nasıl çözüyorsunuz?**
Aynı BP çözücüsünü, sert bitlerden üretilen LLR'lerle besliyoruz: L = (1 − 2r)·ln((1−p)/p). BSC'de p
kanalın geçiş olasılığı, AWGN'de p = Q(√(2R·Eb/N0)). Tüm bitler aynı büyüklükte LLR aldığı için güvenilirlik
bilgisi yok; sonuç 4.54 dB, yumuşaktan 1.88 dB kötü.

**S48 ★★★ Alıcı gürültü varyansını yanlış bilseydi ne olurdu?**
LLR'ler sabit bir çarpanla ölçeklenmiş olurdu. Yumuşak ML (korelasyon), tekrarlamanın LLR toplamı ve
Viterbi bu ölçeklemeden etkilenmez, çünkü argmax ve işaret değişmez. Toplam-çarpım BP ise etkilenir, çünkü
tanh doğrusal değildir; yanlış ölçek performansı düşürür (min-sum ölçeğe daha az duyarlıdır). Projede
gürültü varyansının bilindiğini varsaydık; bu, raporda sınırlama olarak belirtiliyor.

**S49 ★★ Asimptotik kodlama kazancı nedir? Ölçülenle neden farklı?**
Yüksek SNR'de birleşim sınırının d_min terimi baskındır; argümanı kodsuz Q(√(2Eb/N0)) ile karşılaştırınca
yumuşak için 10·log₁₀(R·d_min), sert için 10·log₁₀(R·(t+1)) çıkar. Hamming (7,4): 2.34 ve 0.58 dB. Bunlar
yalnızca BER → 0 iken ulaşılan üst değerlerdir; BER 10⁻⁵'te 7 en yakın komşu çarpanı yüzünden ölçülen 1.82
ve 0.41 dB.

### 9.5 Simülasyon yöntemi

**S50 ★ Monte Carlo nedir, neden kullandınız?**
Linki çok sayıda rastgele çerçeveyle çalıştırıp hataları sayarak hata olasılığını kestirmek. Evrişimli ve
LDPC kodlar için BER'in kapalı formülü yok; tek yol simülasyon. Kapalı formülü olan durumlarda da
simülatörü doğrulamak için aynı yöntemi kullanıp teoriyle karşılaştırdık.

**S51 ★★ Simülasyonu ne zaman durduruyorsunuz?**
En az 200 bit hatası ve en az 30–50 çerçeve hatası görülene kadar ya da bit bütçesi bitene kadar. Bütçeler:
basit blok kodlar 5·10⁷, Viterbi kodları ve (15,11) yumuşak ML 1.5·10⁷, LDPC 6·10⁶, LDPC'nin düşük BER
noktaları 4·10⁷ bilgi biti. Böylece eğri boyunca bağıl doğruluk yaklaşık sabit kalıyor.

**S52 ★★ "%7 bağıl doğruluk" nereden geliyor?**
Hata sayısı yaklaşık Poisson dağılımlıdır; N_e hata gözlenince standart sapma √N_e, bağıl standart sapma
1/√N_e olur. 200 hata için 1/√200 ≈ 0.07. 10⁻⁵'te 200 hata görmek için yaklaşık 2·10⁷ bit gerekir.

**S53 ★★ Wilson aralığı nedir, neden normal yaklaşım değil?**
Binom oranı için güven aralığı; %95 için z = 1.96. Basit normal yaklaşım az hata ve çok küçük p̂ olduğunda
kötü çalışır, negatif alt sınır bile verebilir. Wilson aralığı bu durumda da doğru kapsama yakın kalır ve
[0,1] içinde olur. Kodda `simulate.wilson_interval`; 5'ten az hatalı noktalar zaten çizilmiyor.

**S54 ★★ Sonuçların tekrarlanabilirliğini nasıl sağladınız?**
Her çalışma noktasının tohumu, "kod | kanal | çözme | parametre" metninin CRC-32 özetinden türetiliyor.
Aynı komut aynı sayıları bit bit üretir; paralel çalıştırma sırası sonucu değiştirmez. Sonuçlar JSON'da
saklı, şekiller yeniden simülasyon yapmadan üretilebiliyor.

**S55 ★★ BER 10⁻⁵ için gereken Eb/N0'ı nasıl buldunuz?**
Hedefi çevreleyen iki simüle noktası arasında log₁₀ BER üzerinde doğrusal enterpolasyonla. Adımlar
0.25–0.5 dB; enterpolasyon hatası dB'in yüzde birkaçı, ölçtüğümüz birkaç dB'lik açıkların yanında önemsiz.
Kodsuz BPSK için Q fonksiyonunu tam ters çevirdik.

**S56 ★★ Simülasyonunuzun doğru olduğunu nereden biliyorsunuz?**
Kapalı formülü olan her durumda teoriyle karşılaştırdık (validation şekli): kodsuz BPSK Q fonksiyonuyla
altı on'luk mertebe boyunca; BSC'deki blok kodlar 2ⁿ hata deseni sayılarak hesaplanan kesin değerlerle
(ör. p = 0.02'de 3.35·10⁻³'e karşı 3.40·10⁻³); sert kararlı AWGN eşdeğer BSC formülüyle; yumuşak ML
birleşim sınırıyla. 29 birim test kod yapısını ve kapasite değerlerini kontrol ediyor. Son olarak hiçbir
kod kendi Shannon sınırının soluna düşmüyor.

**S57 ★ 29 test neyi kontrol ediyor?**
Kaynak gidiş-dönüşleri; 8 kodun gürültüsüz gidiş-dönüşü; Hamming yapısı (GHᵀ = 0, farklı sütunlar),
ağırlık dağılımı, mükemmellik, her tek hatanın düzeltilmesi ve sendrom = ML; serbest uzaklıklar 5 ve 10;
LDPC düzenliliği, 4-çevrimsizliği ve gürültü düzeltmesi; kanal istatistikleri; kapasite değerleri
(C(0.11) ≈ 0.5, −1.59 dB, 0.187 dB, 1.77 dB, 0.37 dB); simülasyon ↔ teori; uçtan uca metin iletimi.

**S58 ★★ Neden vektörleştirme? Kampanya ne kadar büyük?**
Python döngüleri yavaş; binlerce çerçeveyi NumPy dizileriyle aynı anda işliyoruz (Viterbi ve BP de çerçeveler
üzerinde vektörleştirilmiş). Tam kampanya 355 çalışma noktası, yaklaşık 2.2·10⁹ bilgi biti; noktalar çok
çekirdekte paralel çalışıyor ve masaüstü bir bilgisayarda birkaç dakika sürüyor (raporda: 22 çekirdekte
yaklaşık 7 dakika).

**S59 ★★★ Neden hem bit hatası hem çerçeve hatası şartı var?**
Uzun kodlarda bir çözme hatası onlarca bit hatası üretir; bit hataları bağımsız değil, kümeli gelir. Yalnızca
200 bit hatası şartı, belki 3–4 hatalı çerçeveyle durmak demek olurdu; bu istatistiksel olarak çok zayıf.
En az 30–50 çerçeve hatası şartı, bağımsız "olay" sayısının da yeterli olmasını sağlar.

### 9.6 Sonuçlar

**S60 ★ Projenin ana sonucu nedir?**
BER 10⁻⁵'te kodsuz BPSK 9.59 dB; Hamming (7,4) yumuşak 7.77 dB (kazanç 1.82 dB) ama Shannon sınırına
7.53 dB uzak; evrişimli K=7 4.24 dB (açık 4.26 dB); LDPC 2.66 dB (açık 2.65 dB). Kapasiteye yaklaşmak için
uzun blok, yumuşak bilgi ve iteratif çözme gerekiyor.

**S61 ★ Kodlama kazancı nedir? Hamming'in kazancı ne kadar?**
Aynı BER'de kodsuz ve kodlu sistemin gerektirdiği Eb/N0 farkı. BER 10⁻⁵'te Hamming (7,4) yumuşak 1.82 dB,
sert 0.41 dB; LDPC 6.93 dB, evrişimli K=7 5.35 dB.

**S62 ★★ Tekrarlama kodunda uzaklık arttıkça neden daha iyi olmuyor?**
Uzaklık n ile artar ama oran 1/n ile düşer; her kopya Eb/n enerji taşır. Yumuşak çözmede LLR toplamı
kopyaları yeniden Eb enerjili tek gözleme çevirir: P_b = Q(√(2Eb/N0)), kodsuzla birebir aynı (9.57 vs
9.59 dB). R·d_min = 1 olduğundan asimptotik kazanç 0 dB. Yani enerjiyi bölüp geri toplamak hiçbir şey
kazandırmaz; kazanç ancak uzaklık orandan hızlı büyüdüğünde gelir.

**S63 ★★ Sert kararlı tekrarlama neden kodsuzdan bile kötü?**
Her kopya düşük SNR'de (Eb/N0 / n) ayrı ayrı bite çevriliyor ve güvenilirlik bilgisi atılıyor; çoğunluk
oylaması bu kaybı telafi edemiyor. Asimptotik kayıp 10·log₁₀(2n/(n+1)): n = 3 için 1.76, n = 5 için 2.22 dB;
ölçülen 1.44 ve 1.70 dB. n büyüdükçe daha da kötüleşiyor.

**S64 ★★ Yumuşak karar neden yaklaşık 2 dB daha iyi?**
Sert karar bir veri işleme adımı olduğu için bilgi kaybettirir; düşük SNR'de sert kararlı kapasite yumuşağın
2/π katı SNR'ye denk gelir, yani 1.96 dB kayıp (R → 0'da −1.59 dB yerine 0.37 dB). Ölçülen farklar: LDPC
1.88, evrişimli 2.14 ve 2.22, Hamming kodları 1.41 dB. Kısa kodlar biraz daha az kaybeder, çünkü baskın hata
olayları az bit içerir ve kodun yapısı güvenilirliğin bir kısmını geri kazandırır.

**S65 ★★ LDPC neden en yakın?**
Uzun blok (n = 1008) büyük sayılar kanununun işlemesine izin verir; seyrek H, yaklaşık optimal çözmenin
uzunlukta doğrusal maliyetle yapılmasını sağlar; BP yumuşak bilgiyi iteratif olarak rafine eder. Evrişimli
kodlar da uzun ama Viterbi'nin maliyeti kısıt uzunluğuyla üstel artar; kodu güçlendirmek pahalıdır
(K=3 → K=7: 16 kat iş, 1.6 dB kazanç).

**S66 ★★ Hamming (7,4) neden Shannon sınırına daha fazla yaklaşamaz?**
Çünkü n = 7 çok kısa; gürültünün ortalaması alınamaz. Normal yaklaşıma göre n = 7, k = 4 olan olabilecek en
iyi kod bile FER 10⁻³ için yaklaşık 5.5 dB ister; Hamming yumuşak 5.9 dB ile buna sadece ≈ 0.4 dB uzak.
Yani 7.5 dB'lik açığın çoğu kötü tasarım değil, kısa blok uzunluğunun kaçınılmaz bedeli.

**S67 ★★ LDPC neden hâlâ 2.65 dB uzakta?**
Üç neden: (1) n = 1008 hâlâ sonlu; normal yaklaşım bu uzunlukta FER 10⁻³ için ≈ 1.14 dB'yi kaçınılmaz
görüyor. (2) BP, ML değil yaklaşık bir çözücü; grafta çevrimler var. (3) Düzenli (3,6) derece profili
optimize edilmemiş. FER 10⁻³'te LDPC 2.42 dB, en iyi kod 1.14 dB: ≈ 1.3 dB kod/çözücüden, kalanı
uzunluktan. Düzensiz derece dağılımları ve çok uzun bloklarla bu açık dB'in yüzde birleri mertebesine
iner.

**S68 ★★ BSC sonuçlarını yorumlayın.**
BER 10⁻⁴'te Hamming (7,4) en fazla p = 0.0033'e dayanıyor; kapasite R = 4/7'de p_max = 0.0876'ya izin
veriyor, yani sınırın yalnızca %4'ü. Tekrarlama kodları %3 ve %9, evrişimli K=7 %25, LDPC %49 (0.053'e
karşı 0.109). Aynı oranda uzunluk ve iteratif çözme gürültü toleransını on kattan fazla artırıyor.

**S69 ★★ BSC grafiğinde Hamming eğrisi neden yüksek p'de kodsuzdan kötü? Eğimler neyi gösterir?**
Yüksek p'de blokta 2+ hata olasılığı büyür ve çözücü yanlış bir biti "düzelterek" üçüncü bir hata ekler;
(7,4) için p ≳ 0.2, (15,11) için p ≳ 0.09'da kodsuzdan kötü. Küçük p'de BER ≈ sabit · p^{t+1} olduğundan
log–log eğim t+1'dir: Hamming ve tekrarlama (3,1) için 2, tekrarlama (5,1) için 3.

**S70 ★★ FER ile BER farkı nedir, neden ikisini de ölçtünüz?**
BER yanlış bilgi bitlerinin oranı, FER en az bir hatası olan çerçevelerin oranı. BER bit başına normalize
olduğundan farklı uzunluktaki kodları karşılaştırmak için doğal ölçüt; ana tablolarımız BER'e göre. FER ise
kodlama teoremi ve sonlu blok uzunluğu sınırının (normal yaklaşım) konuştuğu büyüklük; ayrıca paket tabanlı
sistemlerde bir paketteki tek hata paketi bozduğu için pratikte önemli. FER uzunluğa bağlı: LDPC'de bir
çerçeve çözülemezse çok sayıda bit birden yanlış olur.

**S71 ★ BER 10⁻⁵ seçiminin anlamı nedir?**
Yaygın bir mühendislik referans noktası: eğrilerin dik bölgesinde, ama Monte Carlo ile makul sürede
ulaşılabilir (200 hata için ≈ 2·10⁷ bit). Ayrıca hız–bozulma sınırına göre bu BER'de Shannon sınırı 0.01
dB'den az kayar; karşılaştırma meşru. Tablolarda BER 10⁻⁴ değerleri de var.

**S72 ★★ Resim demosunda ne görüyoruz?**
Aynı 128×128 resim aynı kanaldan, Eb/N0 = 2.5 dB'de, yumuşak çözmeyle gönderiliyor. Kodsuz BER 2.9·10⁻²
(tuz-biber gürültüsü), Hamming 2.1·10⁻² (bu SNR'de neredeyse yararsız), evrişimli K=7 1.3·10⁻³ (birkaç hata
patlaması), LDPC 0 hata. Aynı enerjiyle, yalnızca kod değişerek, görünür fark.

**S73 ★★ Hamming sert kararla düşük SNR'de neden kodsuzdan kötü?**
Enerji seyrelmesi: 3 dB'de kodlu bitlerin ham BER'i %6.6, kodsuzunki %2.3. Bloğa 7 bitte bir hata düzeltmek
bu farkı kapatmaya yetmiyor; ancak yüksek SNR'de, blokta 2 hata olasılığı çok küçüldüğünde kazanç ortaya
çıkıyor (10⁻⁵'te 0.41 dB).

**S74 ★★★ Şelale (waterfall) ve eşik davranışı nedir?**
İteratif çözücülerde BER dar bir Eb/N0 (ya da p) aralığında birkaç on'luk mertebe birden düşer. LDPC'de
1.5 dB'de 1.4·10⁻², 2.75 dB'de 5·10⁻⁶; BSC'de p = 0.07'de 7·10⁻³, p = 0.05'te 3.5·10⁻⁵. Eşiğin üstünde BP
yakınsar, altında yakınsamaz; çok uzun kodlarda bu geçiş giderek keskinleşir (yoğunluk evrimi teorisi).
Daha düşük BER'lerde "hata tabanı" (error floor) olabilir; bunu incelemedik.

### 9.7 Kod ve uygulama

**S75 ★ Kod nasıl organize edildi?**
`linksim` paketinde blok diyagramının her bloğu ayrı modül: `source`, `codes`, `modulation`, `channels`,
`capacity`, `theory`, `link`, `simulate`, `registry`. Okunabilir `link.py` demolar için, vektörleştirilmiş
`simulate.py` Monte Carlo için; ikisi aynı yapı taşlarını kullanır. Deneyler `experiments/`, demolar
`demo/`, testler `tests/` altında.

**S76 ★ Eb/N0 normalizasyonu, sendrom tablosu, LLR ve durma kuralı kodda nerede?**
σ²: `channels.awgn_sigma2`. Sendrom: `HammingCode._syndrome_table` ve `decode_hard`. LLR:
`modulation.bpsk_llr` (2y/σ²) ve `bsc_llr`. Durma kuralı: `simulate.simulate_point` içindeki döngü; kampanya
bütçeleri `experiments/run_simulations.py` → `BUDGETS`.

**S77 ★★ Tek bir simülasyon noktası nasıl hesaplanıyor?**
`simulate_point`, noktanın tohumuyla üreteci kurar ve döngüde `run_batch` çağırır. `run_batch`: rastgele
mesaj, `encode`; BSC'de rastgele bit çevirme; AWGN'de BPSK + σ²'li gürültü, sonra sert bitler ya da
LLR = 2y/σ²; `decode_hard`/`decode_soft`; sonra bit hatası, çerçeve hatası ve ham hata sayılır. Sayaçlar
eşiklere ulaşınca ya da bütçe bitince durup BER, FER ve Wilson aralığını döndürür.

**S78 ★★ Yeni bir kod eklemek için ne yapmak gerekir?**
`BlockCode`'dan türeyen ve `n`, `k`, `encode`, `decode_hard`, `decode_soft` tanımlayan bir sınıf yazıp
`registry.py`'ye bir isimle eklemek yeterli. Simülasyon motoru koddan bağımsız olduğu için başka hiçbir yer
değişmez; deney listesine (`FULL`) noktaları eklemek gerekir.

**S79 ★ Hangi kütüphaneleri kullandınız? Hazır bir haberleşme kütüphanesi var mı?**
Python 3.10+, yalnızca NumPy, SciPy ve Matplotlib (testler için pytest). Kodlar, çözücüler, kanallar ve
kapasite hesapları kendi yazdığımız kod; hazır bir haberleşme/kodlama araç kutusu kullanmadık. SciPy yalnızca
Q fonksiyonu, sayısal integral ve kök bulma için.

**S80 ★★ BI-AWGN kapasitesini ve sınırlarını nasıl hesapladınız?**
C = 1 − E[log₂(1 + e^{−L})] beklentisini uyarlamalı Gauss–Kronrod integrali (`scipy.integrate.quad`) ile
hesaplıyoruz (`biawgn_capacity_sigma2`). Bir oran için en küçük Eb/N0'ı ise C(Eb/N0) = R denklemini Brent
kök bulma yöntemiyle çözerek buluyoruz (`min_ebn0_db`). Sert kararlı sınırda C = 1 − H₂(Q(√SNR)) kullanılıyor.

**S81 ★ Bütün sonuçları nasıl yeniden üretirim?**
`python experiments/run_simulations.py` (tam kampanya, önbellekli ve paralel), ardından
`python experiments/make_figures.py` (şekiller, LaTeX tabloları, summary.json; rapor ve slayt klasörlerine
kopyalanır). Hızlı deneme için ikisine de `--quick` ekleyin (1–2 dakika). Tohumlar sabit olduğundan aynı
sayılar çıkar.

### 9.8 Sınırlamalar ve gelecek çalışma

**S82 ★ Çalışmanın sınırlamaları nelerdir?**
İdealleştirilmiş kanal: mükemmel senkronizasyon, bilinen gürültü varyansı, belleksiz ve sönümlemesiz kanal.
Yalnızca BPSK (boyut başına en fazla 1 bit). Düz Monte Carlo 10⁻⁹ gibi BER'lere ulaşamıyor, LDPC hata tabanı
incelenmedi. Tek bir rastgele düzenli LDPC tasarımı kullanıldı, derece profili optimize edilmedi.

**S83 ★★ BPSK yerine daha yüksek mertebe modülasyon kullanılsaydı ne olurdu?**
Boyut başına 1 bitten fazla (daha yüksek spektral verimlilik) mümkün olurdu, ama Shannon sınırı yükselir:
örneğin boyut başına R = 2 bit için (2⁴ − 1)/4 = 3.75, yani ≈ 5.7 dB. Yüksek oranlarda BPSK/QAM kısıtlı
kapasite ile Gauss kapasite arasındaki fark büyür; bit-bazlı LLR çıkarımı ve kodlu modülasyon (ör. BICM)
gerekir. QPSK ise iki bağımsız BPSK olduğundan Eb/N0'a göre aynı sonuçları verir. Modüler yapı yeni bir
modülatör/demodülatör eklemeye uygun.

**S84 ★★ Polar ve turbo kodlar ne durumda?**
Turbo kodlar (Berrou, 1993): iki evrişimli kodun bir karıştırıcıyla (interleaver) paralel birleşimi ve
iteratif çözme; Shannon sınırına 1 dB'den daha yakın sonuçlarla açığı kapatan ilk kodlar. Polar kodlar
(Arıkan, 2009): kapasiteye ulaştığı kanıtlanmış ilk yapıcı kodlar, düşük karmaşıklıklı ardışık iptal (SC)
ve liste (SCL) çözme. 5G'de veri kanalında LDPC, kontrol kanalında polar kodlar kullanılır. İkisi de doğal
uzantı; arayüzümüz motorda değişiklik gerektirmeden eklemeye izin veriyor.

**S85 ★★ Sönümlemeli (fading) bir kanalda ne değişirdi?**
Rayleigh sönümlemede sinyal genliği rastgele değişir ve hatalar kümelenir; BER eğrileri çok daha yavaş
düşer. Karıştırıcı (interleaving), çeşitleme (diversity) ve buna uygun kod tasarımı gerekir; LLR hesabında
kanal kazancı kullanılmalıdır. Bunu çalışmadık, gelecek çalışma olarak raporda belirttik.

**S86 ★★★ Neden 10⁻⁹ gibi BER'leri ölçmediniz?**
Düz Monte Carlo'da 200 hata için ≈ 2·10¹¹ bit gerekir; makul sürede imkânsız. Bunun için önem örneklemesi
(importance sampling) gibi varyans azaltma yöntemleri gerekir. Bu yüzden LDPC'nin olası hata tabanı (10⁻⁶
altı) incelenmedi.

**S87 ★ Bu projede neyi farklı yapardınız?** *(kişiselleştirin)*
Önerilen dürüst cevap iskeleti: "Tekrar yapsaydık şunları eklerdik: (1) düzensiz, yoğunluk evrimiyle
tasarlanmış ve daha uzun bir LDPC kodu, açığın ne kadar kapandığını görmek için; (2) düşük BER için önem
örneklemesi; (3) kodda zaten bulunan min-sum çözücüyü toplam-çarpımla sistematik olarak karşılaştırmak;
(4) polar kodlar veya sönümlemeli kanal." Süreçle ilgili olarak: "Doğrulama testlerini daha baştan yazardık;
Eb/N0 normalizasyonunu teoriyle karşılaştırmak bize en çok güveni veren adım oldu."

### 9.9 "Tuzak" sorular

**S88 ★★ Shannon sınırının altına inmek mümkün mü?**
Güvenilir iletişim (BER → 0) için hayır: o oran için Shannon sınırının altında hiçbir kod çalışamaz. Sınırın
altında da bir BER ölçülebilir (ör. kodsuz 0 dB'de ≈ 0.08), ama bu güvenilir değildir; hız–bozulma
sınırına göre sıfır olmayan BER'e izin vermek sınırı yalnızca çok az kaydırır (10⁻⁵'te < 0.01 dB). Oranı
düşürmek sınırı aşağı çeker ama asla −1.59 dB'nin altına değil. Simülasyonumuzda da hiçbir kod sınırının
soluna düşmüyor; düşseydi bu bir hata işareti olurdu.

**S89 ★★ LDPC kodunuz kapasiteye ulaştı diyebilir miyiz?**
Hayır. Gauss sınırına 2.65 dB, BPSK sınırına 2.46 dB uzakta. "Kapasiteye yaklaşan" (capacity-approaching)
kod ailesi demek doğru; çok uzun ve düzensiz LDPC kodları dB'in yüzde birleri mertebesine yaklaşır, ama
bizim n = 1008 düzenli kodumuz değil. Ayrıca kapasite n → ∞ limitidir; sonlu n'de hiçbir kod tam ulaşamaz.

**S90 ★★ Tekrarlama kodu tamamen işe yaramaz mı?**
AWGN'de, adil Eb/N0 karşılaştırmasında kazancı sıfır (yumuşak) ya da negatif (sert). BSC'de ise hata oranını
gerçekten düşürür, çünkü orada p sabittir ve enerji seyrelmesi yoktur; örneğin (5,1) BER 10⁻⁴'e p ≈ 0.022'ye
kadar ulaşır. Ama kapasitenin izin verdiği gürültünün yalnızca %9'u.

**S91 ★★★ Hamming (7,4) mükemmel bir kodsa neden bu kadar kötü?**
"Mükemmel" küre paketleme anlamında: uzunluğu 7 olan, tek hata düzelten kodların en iyisi. Shannon sınırı ise
n → ∞ rejimini anlatır. İki ifade farklı rejimler hakkında, çelişki yok. Normal yaklaşım (7,4) için en iyi
kodun FER 10⁻³'te ≈ 5.5 dB istediğini, Hamming'in 5.9 dB istediğini gösteriyor: kendi uzunluğunda neredeyse
optimal.

**S92 ★★ Kodlama kazancı negatif olabilir mi?**
Evet: kodlu sistem aynı BER için kodsuzdan daha fazla Eb/N0 isterse. Sert tekrarlama −1.44 dB (3,1) ve
−1.70 dB (5,1). Sert Hamming de düşük SNR'de kodsuzdan kötü. Nedeni enerji seyrelmesi ve güvenilirliğin
atılması.

**S93 ★★★ FER 10⁻²'de Hamming, normal yaklaşımın "en iyi kod" eğrisinden iyi. Bu bir sınır ihlali mi?**
Hayır. Normal yaklaşım bir sınır değil, O(1) terimleri atılmış bir yaklaşımdır; n = 7 gibi çok kısa
uzunluklarda bu terimler küçük değil. Raporda da yaklaşımın birkaç yüz ve üstü uzunluklarda doğru, n = 7'de
yalnızca gösterge niteliğinde olduğu yazıyor (Hamming 4.15 dB, yaklaşım 4.54 dB).

**S94 ★★ Kodsuz BPSK'nın "Shannon sınırı" 1.76 dB ne demek? Kodsuz sistemin kodu yok ki?**
Tablodaki sınır, oran 1 için Gauss girişli sınırdır: (2² − 1)/2 = 1.5 = 1.76 dB. Yani boyut başına 1 bit
ileten herhangi bir sistem (kodlu ya da kodsuz) bunun altında güvenilir olamaz. Kodsuz BPSK 9.59 dB ile
bundan 7.83 dB uzak; bu satır "hiç kodlamazsak ne kadar kaybediyoruz" referansıdır. (Not: oran 1'de BPSK
kısıtlı sınır tanımsız, çünkü BPSK kapasitesi 1'e yalnızca sonsuz SNR'de ulaşır.)

**S95 ★★ Es/N0 ile Eb/N0'ı karıştırırsak ne olur?**
10·log₁₀(1/R) dB'lik hata yaparız: walkthrough'da Eb/N0 = 3 dB, Es/N0 = 0.57 dB'ye karşılık geliyor. Shannon
sınırı ve bütün BER eğrilerimiz Eb/N0'a göre; yalnızca `awgn_capacity` şeklinin x ekseni Es/N0. Sunumda bu iki
büyüklüğü dikkatle ayırın.

**S96 ★★★ Kodsuz 9.59 dB'yi neden simülasyondan değil formülden aldınız?**
Kodsuz BPSK'nın tam formülü (Q(√(2Eb/N0))) var; onu tam ters çevirmek enterpolasyon hatasından daha kesin.
Simülasyonu da yaptık ve doğrulama şeklinde formülle örtüştüğünü gösterdik (V1); dolayısıyla iki yol aynı
sonucu verir, biz kesin olanı tabloda kullandık.

**S97 ★★ Sert kararlı sınırda R → 0 için neden −1.59 değil de 0.37 dB?**
Sert karar düşük SNR'de 2/π kat SNR kaybına denk gelir: −1.59 dB + 1.96 dB = 0.37 dB, yani (π/2)·ln 2.
Sert kararla en düşük oranlarda bile 0.37 dB'nin altına inilemez. R = 1/2'de sert sınır 1.77 dB.

**S98 ★★★ Wilson aralığı bitlerin bağımsız olduğunu varsayar; LDPC'de bu doğru mu?**
Tam doğru değil: uzun kodlarda bit hataları çerçeveler içinde kümelenir, bu yüzden bit tabanlı aralık gerçek
belirsizliği olduğundan dar gösterebilir. Bu etkiyi azaltmak için durma kuralına en az 30–50 çerçeve hatası
şartı koyduk; bağımsız olay sayısı yeterli. Ölçtüğümüz açıklar birkaç dB, bu belirsizlikten çok büyük.

**S99 ★★ "Soft decoding 2 dB kazandırır" dediniz ama Hamming'de 1.4 dB ölçtünüz; tutarsızlık yok mu?**
2 dB, düşük SNR'de kapasite açısından teorik değer (1.96 dB). Kısa kodlar yumuşak bilgiyi tam kullanamaz ve
baskın hata olayları az bit içerir; Hamming'de 1.41 dB ölçtük. Uzun kodlarda (LDPC 1.88, evrişimli 2.1–2.2
dB) teoriye çok yakınız. Yani tutarlı: kural uzun kodlar ve düşük oranlar için geçerli.

### 9.10 Süreç ve kişisel sorular

**S100 ★ Kodun hangi kısmı en çok zaman aldı, en zor kısım neydi?** *(kendi deneyiminize göre doldurun)*
Cevap şablonu: "Bizim için en zor kısım ___ oldu, çünkü ___. Şöyle çözdük: ___." Teknik olarak savunulabilir
adaylar:
- **Eb/N0 normalizasyonunu doğru kurmak:** R çarpanı unutulursa bütün sonuçlar dB'lerce kayar; kodsuz ve sert
  kararlı eğrileri teoriyle karşılaştırarak doğruladık.
- **Viterbi ve BP'yi NumPy'da vektörleştirmek:** binlerce çerçeveyi aynı anda işlemek için
  ekle–karşılaştır–seç adımını ve tanh kuralını dizi işlemlerine çevirmek (önek/sonek çarpımları).
- **LDPC kodlama:** Gallager matrisi rank eksik olduğu için Gauss eliminasyonu ile sistematik kodlama ve
  4-çevrimleri kaldırma.
- **Doğrulama:** kesin BSC hesabı için bütün hata desenlerini gerçek çözücüden geçirmek.
Uydurma anekdot anlatmayın; gerçekten ne yaşadığınızı söyleyin.

**S101 ★ İş bölümü nasıldı?** *(kişiselleştirin)*
Sunumdaki bölünme: Sunucu A problem, sistem modeli, kanallar, kapasite ve Shannon sınırı (slayt 1–8);
Sunucu B kod çözme, simülasyon, sonuçlar ve canlı demo (slayt 9–19). Gerçek iş bölümünüzü dürüstçe anlatın;
ama her iki kişinin de bu rehberdeki bütün sorulara cevap verebilmesi gerekir.

**S102 ★ Projeden ne öğrendiniz?**
Örnek cevap: "Shannon sınırının sadece teorik bir formül değil, ölçülebilir bir duvar olduğunu; adil
karşılaştırmanın (Eb/N0 normalizasyonu) sonuçları tamamen değiştirebildiğini; kısa kodların neden kapasiteden
uzak kaldığını ve uzun, yumuşak, iteratif çözmenin neden gerekli olduğunu gördük. Ayrıca bir simülatöre
güvenmeden önce teoriyle doğrulamanın önemini öğrendik."

---

## 10. Sunumda dikkat edilecekler

### 10.1 Sık yapılan hatalar (bunları söylemeyin)
- **Es/N0 ile Eb/N0'ı karıştırmak.** Bütün BER eğrileri ve Shannon sınırı Eb/N0'a göre; Es/N0 = R·Eb/N0.
- **"Shannon sınırı = kapasite" demek.** Kapasite bir orandır (bit/kanal kullanımı), Shannon sınırı bir oran için en küçük Eb/N0'dır (dB).
- **"LDPC kapasiteye ulaştı" demek.** 2.65 dB uzakta; "kapasiteye yaklaşan kod ailesi" deyin.
- **"−1.59 dB her kodun sınırı" demek.** −1.59 dB yalnızca R → 0 limiti; R = 1/2 için sınır 0 dB, R = 4/7 için 0.24 dB.
- **"Hamming kötü bir kod" demek.** Mükemmel bir kod; uzaklığı n = 7 olmasından.
- **"Tekrarlama kodu hiç işe yaramaz" demek.** AWGN'de (adil karşılaştırmada) kazancı yok; BSC'de işe yarar.
- **"Soft decoding her zaman tam 2 dB" demek.** Teorik değer düşük SNR'de 1.96 dB; ölçülen 1.4–2.2 dB.
- **Kodlama kazancı ile açığı karıştırmak.** Kazanç kodsuza göre (9.59 − gereken), açık Shannon sınırına göre (gereken − sınır).
- **Normal yaklaşımı kesin sınır gibi anlatmak.** Bir yaklaşım; n = 7'de yalnızca gösterge.
- **Gap tablosundaki sert kararlı satırların açığını sert sınıra göre sanmak.** Açık sütunu her zaman Gauss girişli sınıra göre.

### 10.2 Bilmediğiniz bir soru gelirse
- Sakin olun, soruyu kendi cümlelerinizle tekrar edin ("Yani ... soruyorsunuz, doğru mu?").
- Bildiğiniz kısmı söyleyin, sonra sınırı dürüstçe belirtin: "Bu konuyu raporun ___ bölümünde (ör. Bölüm 3, "Sonlu blok uzunluğu" alt bölümü / Bölüm 7, Tartışma) ele aldık; ayrıntısına ileride daha fazla bakabiliriz."
- Gelecek çalışmaya bağlayın: "Bu, raporda sınırlamalar kısmında belirttiğimiz bir konu; modüler yapı bunu eklemeye izin veriyor."
- Asla sayı uydurmayın. Emin değilseniz "yaklaşık" deyin ve tablodaki sayıyı gösterin.

### 10.3 Anlatırken ipuçları
- Her grafikte önce **eksenleri** söyleyin, sonra **nasıl okunacağını** (sol = daha az enerji), sonra **mesajı**.
- Ana grafik `capacity_plane`: "her işaretin siyah eğriye yatay uzaklığı açıktır" cümlesini mutlaka kurun.
- Normalizasyon slaytında yavaşlayın: "3 dB'de Hamming'in ham BER'i %6.6, kodsuzun %2.3."
- Sayıları birimleriyle söyleyin: "dokuz virgül elli dokuz desibel".
- Demo bozulursa yedek: `results/full/figures/` içindeki PNG'ler (`demo_image`, `validation`, `awgn_ber_all`, `capacity_plane`). Tam kampanyayı canlı çalıştırmayın.

### 10.4 Sunum günü kontrol listesi
- [ ] `pip install -r requirements.txt` sunum bilgisayarında çalışıyor
- [ ] `python -m pytest -q` → 29 passed
- [ ] `python demo/walkthrough.py` ve `--ebn0 1 --seed 12`
- [ ] `python demo/send_text.py --ebn0 3`
- [ ] `python demo/interactive.py` (açılmazsa `--save gui.png`)
- [ ] Büyük yazı tipli terminal, yedek PNG klasörü açık

---

## 11. Kısa sözlük (Türkçe–İngilizce)

| Türkçe | İngilizce |
|---|---|
| Entropi / ikili entropi fonksiyonu | Entropy / binary entropy function |
| Karşılıklı bilgi | Mutual information |
| Kanal kapasitesi | Channel capacity |
| Kanal kodlama teoremi | Channel coding theorem |
| Ulaşılabilirlik / karşıt | Achievability / converse |
| Ortak tipiklik | Joint typicality |
| Veri işleme eşitsizliği | Data-processing inequality |
| İkili simetrik kanal (BSC) | Binary symmetric channel |
| Geçiş olasılığı | Crossover probability |
| Toplamsal beyaz Gauss gürültüsü (AWGN) | Additive white Gaussian noise |
| Bilgi biti başına enerji (Eb/N0) | Energy per information bit |
| Sembol başına enerji (Es/N0) | Energy per symbol |
| Sinyal-gürültü oranı | Signal-to-noise ratio (SNR) |
| Enerji seyrelmesi | Energy dilution |
| İkili girişli AWGN | Binary-input AWGN (BI-AWGN) |
| Shannon sınırı | Shannon limit |
| Hız–bozulma sınırı | Rate–distortion bound |
| Sonlu blok uzunluğu / normal yaklaşım | Finite block length / normal approximation |
| Kanal dağılımı | Channel dispersion |
| Kod oranı | Code rate |
| Kod sözcüğü | Codeword |
| Üreteç matrisi / eşlik denetim matrisi | Generator matrix / parity-check matrix |
| Sistematik kod | Systematic code |
| Hamming uzaklığı / ağırlığı | Hamming distance / weight |
| Minimum uzaklık / serbest uzaklık | Minimum distance / free distance |
| Ağırlık dağılımı | Weight distribution (enumerator) |
| Sendrom / sendrom çözme | Syndrome / syndrome decoding |
| Mükemmel kod | Perfect code |
| Küre paketleme | Sphere packing |
| Tekrarlama kodu | Repetition code |
| Çoğunluk oylaması | Majority vote |
| Evrişimli kod | Convolutional code |
| Kısıt uzunluğu | Constraint length |
| Kaydırmalı yazmaç | Shift register |
| Kafes | Trellis |
| Ekle–karşılaştır–seç | Add–compare–select |
| Kuyruk bitleri | Tail bits |
| Düşük yoğunluklu eşlik denetim (LDPC) kodu | Low-density parity-check code |
| Değişken düğümü / kontrol düğümü | Variable node / check node |
| Tanner grafı | Tanner graph |
| Çevrim / çevre (girth) | Cycle / girth |
| İnanç yayılımı / toplam-çarpım | Belief propagation / sum-product |
| İterasyon / iteratif çözme | Iteration / iterative decoding |
| Şelale / hata tabanı | Waterfall / error floor |
| Sert karar / yumuşak karar | Hard decision / soft decision |
| Log-olabilirlik oranı (LLR) | Log-likelihood ratio |
| En büyük olabilirlik (ML) çözme | Maximum-likelihood decoding |
| Birleşim sınırı | Union bound |
| Kodlama kazancı / asimptotik kodlama kazancı | Coding gain / asymptotic coding gain |
| Açık (Shannon sınırına uzaklık) | Gap (to capacity) |
| Bit hata oranı / çerçeve hata oranı | Bit error rate / frame error rate |
| Ham (kanal) BER | Raw (channel) BER |
| Monte Carlo kestirimi | Monte Carlo estimation |
| Güven aralığı (Wilson skor) | Confidence interval (Wilson score) |
| Tohum / tekrarlanabilirlik | Seed / reproducibility |
| Durma kuralı / bit bütçesi | Stopping rule / bit budget |
| Önem örneklemesi | Importance sampling |
| Sönümleme / karıştırıcı | Fading / interleaver |

