# Konuşma notları — sadeleştirilmiş sunum

Sunum: `simple_slides_tr.pdf` (Türkçe) / `simple_slides.pdf` (İngilizce). Aynı 14 ana slayt + 2 yedek slayt.

**Süre planı:** yaklaşık 15 dakika konuşma + yaklaşık 3 dakika canlı demo = **yaklaşık 18 dakika**.

| Slayt | Konu | Sunucu | Süre |
|---:|---|---|---:|
| 1 | Başlık | A | 0:30 |
| 2 | Problem | A | 1:15 |
| 3 | Bağlantımız | A | 1:15 |
| 4 | İki kanal ve kapasiteleri | A | 1:30 |
| 5 | Adil karşılaştırma ve Shannon sınırı | A | 1:45 |
| 6 | Kullandığımız kodlar | B | 1:30 |
| 7 | Sert ve yumuşak karar | B | 1:15 |
| 8 | Nasıl benzetim yaptık? | B | 1:00 |
| 9 | Sonuç 1: blok kodlar | B | 1:30 |
| 10 | Sonuç 2: açığı kapatmak | A | 1:15 |
| 11 | Sayılarla açık | A | 1:00 |
| 12 | Hamming neden yaklaşamıyor? | A | 1:15 |
| 13 | Canlı demo | B | 3:00 |
| 14 | Çıkarımlar + sorular | B | 1:00 |

Sunucu A: yaklaşık 9:45 · Sunucu B: yaklaşık 9:15 (demo dahil).

İpucu: her slaytta önce **tek cümlelik ana fikri** söyleyin, sonra ayrıntıya geçin. Sayıları ezberlemeye gerek yok, slaytta yazıyor.

---

## 1. Başlık — Sunucu A — 0:30

- Kendinizi ve arkadaşınızı tanıtın.
- "Projemizin adı: Shannon'a ne kadar yaklaşabiliriz?"
- "Gürültülü bir kanaldan bit gönderen bir sistemi baştan sona Python'da kurduk ve hata düzeltme kodlarının ne kadar iyi çalıştığını ölçtük."

**EN:** *"We built a complete digital communication link in Python and measured how close real error-correcting codes get to Shannon's limit."*

## 2. Problem — Sunucu A — 1:15

- Her gerçek kanalda gürültü var: gönderdiğimiz bazı bitler yanlış ulaşıyor.
- Çözüm: mesaja fazladan bitler (artıklık) eklemek, yani bir kod kullanmak.
- Shannon 1948'de şunu kanıtladı: oran kanal kapasitesinin altında kaldığı sürece hatasız iletim mümkün.
- Ama teorem sadece böyle bir kodun **var olduğunu** söylüyor, nasıl kurulacağını söylemiyor.
- Bizim sorumuz: gerçek kodlar bu sınıra kaç dB yaklaşabiliyor?

**EN:** *"Shannon proved that error-free transmission is possible below capacity, but not how to build the code. We ask: how close, in dB, can real codes get?"*

## 3. Bağlantımız: linksim — Sunucu A — 1:15

- Diyagramı soldan sağa okuyun: kaynak → kodlayıcı → BPSK → kanal → demodülatör → çözücü.
- Kodlayıcı artıklık ekliyor; BPSK 0'ı +1'e, 1'i −1'e çeviriyor; kanal gürültü ekliyor.
- Demodülatör ya sadece bir bit (sert karar) ya da bir güven değeri, LLR (yumuşak karar) veriyor.
- Sonunda çözülen bitleri gönderilenlerle karşılaştırıp hataları sayıyoruz: BER ve FER.
- Her kodun hem sert hem yumuşak çözücüsü var; paket 29 birim testiyle sınandı.

**EN:** *"Bits go through encoder, BPSK, a noisy channel and a decoder; at the end we count the bit errors and compare with the Shannon limit."*

## 4. İki kanal ve kapasiteleri — Sunucu A — 1:30

- **BSC (ikili simetrik kanal):** her bit p olasılıkla ters dönüyor. Kapasite: C = 1 − H₂(p).
- Örnek: p = 0.11 iken C = 0.5; yani kanal kullanımı başına en fazla yarım bilgi biti.
- **AWGN kanalı:** her sembole Gauss gürültüsü ekleniyor: y = x + n. Kapasite: C = ½ log₂(1 + SNR).
- İşaret gücü arttıkça kapasite artıyor.
- Kapasite nedir? Hatasız gönderebileceğimiz en yüksek oran. Bunun üstünde hiçbir kod çalışmaz.

**EN:** *"Capacity is the highest rate that can be sent without errors: 1 − H₂(p) for the BSC and one half log₂(1 + SNR) for the AWGN channel."*

## 5. Adil karşılaştırma: Eb/N0 ve Shannon sınırı — Sunucu A — 1:45

- Bu slayt en önemli teknik nokta. Kod artıklık ekliyorsa bunun enerji bedelini de ödemeli.
- Oranı R olan bir kodda her kodlu bit yalnızca R·Eb enerji alıyor. Bu yüzden gürültüyü σ² = 1/(2R·Eb/N0) ile ayarlıyoruz; böylece tüm kodları **bilgi biti başına** aynı enerjiyle karşılaştırıyoruz.
- R ≤ C koşulunu düzenleyince ikinci formül çıkıyor: Eb/N0 ≥ (2^{2R} − 1)/(2R). Shannon sınırı bu.
- Sağdaki tablo: R = 1/2 için sınır 0 dB (Gauss giriş), BPSK yumuşak kararla 0.19 dB, sert kararla 1.77 dB.
- R sıfıra giderken sınır −1.59 dB: bunun altında hiçbir kod, hiçbir oranda çalışamaz.

**EN:** *"We charge every code for its redundancy, so all codes are compared per information bit; then Shannon's limit becomes a minimum Eb/N0, which is −1.59 dB in the best case."*

## 6. Kullandığımız kodlar — Sunucu B — 1:30

- **Tekrarlama kodu (3,1):** her biti üç kez gönder, çoğunluk oyuyla karar ver. En basit kod.
- **Hamming (7,4):** 4 veri bitine 3 eşlik biti ekleniyor. Sağdaki şekli gösterin: her daire içinde çift sayıda 1 olmalı.
- Bir bit ters dönerse bazı dairelerin kuralı bozulur; hangi dairelerin bozulduğu hatalı biti gösterir. Buna **sendrom** diyoruz: s = r·Hᵀ. Bu yüzden Hamming 1 hatayı düzeltebiliyor.
- **Evrişimli kod (K=7):** kayan pencereli bir kod, Viterbi algoritmasıyla çözülüyor.
- **LDPC (n=1008):** çok uzun ve seyrek bir kod, inanç yayılımı ile yinelemeli olarak çözülüyor.

**EN:** *"Hamming (7,4) adds 3 parity bits to 4 data bits; the syndrome tells us which bit flipped, so it corrects one error."*

## 7. Sert ve yumuşak karar — Sunucu B — 1:15

- Şekildeki iki çan eğrisi: 0 gönderildiyse alınan y değeri +1 civarında, 1 gönderildiyse −1 civarında.
- **Sert karar:** sadece işarete bakıyoruz. y = +1.2 de, y = −0.1 de kesin bir bit olur.
- **Yumuşak karar:** LLR = 2y/σ² değerini tutuyoruz. İşareti biti, büyüklüğü ne kadar emin olduğumuzu söylüyor. +6.0 "çok eminim", −0.5 "pek emin değilim" demek.
- Sert karar bu güven bilgisini atıyor ve bunun bedeli yaklaşık 2 dB: R = 1/2'de sınır 0.19 dB'den 1.77 dB'ye çıkıyor.

**EN:** *"A hard decision keeps only the sign; a soft decision keeps how sure we are. Throwing that away costs about 2 dB."*

## 8. Nasıl benzetim yaptık? — Sunucu B — 1:00

- Monte Carlo yöntemi: çok sayıda rastgele bit gönderip hataları sayıyoruz.
- Her ölçüm noktası en az 200 bit hatası görülene kadar çalışıyor; böylece sonuç istatistiksel olarak güvenilir.
- Toplam 355 ölçüm noktası ve yaklaşık 2.2 milyar bit.
- Sağdaki şekil: sonuçlarımıza güvenebilmek için benzetimi önce bilinen teorik formüllerle karşılaştırdık; işaretler (benzetim) çizgilerin (teori) üstüne oturuyor.

**EN:** *"We used Monte Carlo simulation, and before trusting any result we checked that it matches the theoretical curves."*

## 9. Sonuç 1: AWGN kanalında blok kodlar — Sunucu B — 1:30

- Şekil: yatay eksen Eb/N0 (dB), dikey eksen bit hata oranı. Sola doğru gitmek iyi: daha az enerjiyle aynı hata oranı.
- Hamming (7,4) yumuşak kararla BER 10⁻⁵ için 7.77 dB istiyor; kodsuz 9.59 dB. Yani **1.82 dB kodlama kazancı**.
- Yumuşak karar sert karara göre 1.4 dB kazandırıyor (9.18 → 7.77 dB).
- **Tekrarlama paradoksu:** yumuşak tekrarlama kodsuzla aynı (9.57 dB), sert tekrarlama daha da kötü (11.03 dB).
- Nedeni: enerjiyi üç kopyaya bölüyoruz; üç tane 1/3 enerjili kopya, tam enerjili tek bit ile aynı. Hiç kazanç yok.

**EN:** *"Hamming (7,4) with soft decoding gains 1.82 dB over uncoded BPSK, while repetition gains nothing once energy is counted fairly."*

## 10. Sonuç 2: açığı kapatmak — Sunucu A — 1:15

- Aynı tür grafik, şimdi güçlü kodlarla.
- Evrişimli kod (K=7, Viterbi) 4.24 dB'ye iniyor.
- LDPC (n=1008, inanç yayılımı) 2.66 dB'ye iniyor: grafikteki en soldaki eğri.
- Çizgi-nokta eğri R = 1/2 için Shannon sınırı: hiçbir kod onun soluna geçemez. LDPC ona oldukça yaklaşıyor.

**EN:** *"The convolutional code reaches 4.24 dB and LDPC 2.66 dB, much closer to the Shannon limit shown by the dash-dot line."*

## 11. Sayılarla açık — Sunucu A — 1:00

- "Açık" = gereken Eb/N0 eksi o kodun oranı için Shannon sınırı. Ne kadar küçükse o kadar iyi.
- Kodsuz BPSK 7.83 dB, Hamming (7,4) yumuşak 7.53 dB uzakta.
- Evrişimli kod 4.26 dB, LDPC yumuşak kararla yalnızca **2.65 dB** uzakta.
- LDPC'de bile sert karar açığı 4.53 dB'ye çıkarıyor: yumuşak karar yaklaşık 1.9 dB kazandırıyor.
- Ana mesaj: açık 7.5 dB'den 2.65 dB'ye iniyor.

**EN:** *"The gap to the Shannon limit shrinks from 7.5 dB for Hamming to 2.65 dB for LDPC."*

## 12. Hamming neden daha fazla yaklaşamıyor? — Sunucu A — 1:15

- **Kısa blok:** Hamming sadece 7 bitlik bloklarla çalışıyor. Bu kadar kısa blokta gürültünün ortalaması alınamıyor; bir blokta şans eseri 2 hata çıkması kolay.
- Benzetme: bir parayı 7 kez atarsanız sonuç %50'den çok sapabilir, 1000 kez atarsanız sapmaz.
- Shannon sınırı çok uzun bloklar için geçerli. Şekildeki noktalı çizgiler, n = 7 ve n = 1008 uzunluğunda **olabilecek en iyi** kodu gösteriyor; n = 7'de en iyi kod bile uzakta.
- **Sert karar** ayrıca yaklaşık 2 dB harcıyor.
- LDPC üç bileşeni birleştiriyor: uzun blok + yumuşak giriş + yinelemeli çözme. Bu yüzden 2.65 dB'ye kadar yaklaşıyor.

**EN:** *"Capacity assumes very long blocks; with only 7 bits the noise does not average out. LDPC combines long blocks, soft input and iterative decoding."*

## 13. Canlı demo — Sunucu B — 3:00

Önce slayttaki görüntüyü gösterin: "Aynı görüntü, aynı kanal, 2.5 dB: kodsuz ve Hamming'de gürültü var, evrişimli kodda az, LDPC hatasız."

1. `python demo/walkthrough.py` (≈ 1 dk): tek bir Hamming (7,4) kod sözcüğünün her adımı ekrana yazılıyor: mesaj, kod sözcüğü, BPSK, gürültü, sert bitler, sendrom, LLR. Beklenen: iki çözücü de CORRECT.
   - Zaman kalırsa: `python demo/walkthrough.py --ebn0 1 --seed 12`. 2 bit hatası var, sert çözücü WRONG, yumuşak çözücü CORRECT. "Yumuşak karar burada işe yarıyor."
2. `python demo/send_text.py --ebn0 3` (≈ 1 dk): Shannon'ın cümlesi 5 farklı şekilde gönderiliyor. Beklenen çözülmüş BER: kodsuz ≈ 1.6·10⁻², tekrarlama ≈ 2.8·10⁻² (kodsuzdan kötü!), Hamming ≈ 2.0·10⁻², evrişimli ve LDPC 0: metin kusursuz.
3. `python demo/interactive.py` (≈ 1 dk): kaydırıcıyla gürültüyü değiştirin. 2.5 dB'de Hamming → LDPC'ye geçin, görüntü hatasız oluyor. Kaydırıcıyı yaklaşık 0 dB'ye çekin: R > C uyarısı çıkıyor, LDPC de çöküyor. "Shannon sınırının altında hiçbir kod çalışmaz."

Yedek plan: demo çalışmazsa slayttaki görüntüyü anlatın ve `results/full/figures/` klasörünü açın.

**EN:** *"Same channel, same noise: only the long LDPC code delivers the message without errors, and below the Shannon limit even LDPC fails."*

## 14. Çıkarımlar + sorular — Sunucu B — 1:00

- Shannon kesin bir duvar çiziyor: −1.59 dB'nin altında hiçbir kod çalışmaz; R = 1/2'de sınır 0 dB.
- Adil karşılaştırmada enerji bilgi biti başına sayılmalı; o zaman tekrarlama kodu hiçbir şey kazandırmıyor.
- Kısa kodlar uzak kalıyor: Hamming (7,4) sınıra 7.5 dB uzakta.
- Uzun blok + yumuşak karar + yinelemeli çözme (LDPC) ile yalnızca 2.65 dB kalıyor.
- "Dinlediğiniz için teşekkürler, sorularınızı alabiliriz." Bu slaydı soru-cevap boyunca açık bırakın.

**EN:** *"Short codes stay 7.5 dB from capacity; long, soft, iteratively decoded LDPC codes come within 2.65 dB. Thank you, we are happy to take questions."*

---

## Yedek slaytlar (yalnızca soru gelirse)

### Y1. BSC sonuçları
- Soru: "BSC'de ne buldunuz?" BER 10⁻⁴ için dayanılabilen en büyük p:
- Hamming (7,4): p = 0.0033; kapasite p = 0.0876'ya izin veriyor, yani sınırın yalnızca yaklaşık %4'ü.
- LDPC: p = 0.0531, sınır 0.1094: yaklaşık %49'u. AWGN'deki ile aynı tablo.

**EN:** *"On the BSC, Hamming tolerates only about 4% of the crossover probability that capacity allows; LDPC reaches about 49%."*

### Y2. Kapasite eğrileri
- BSC: p = 0.5'te kapasite sıfır, çünkü çıkış tamamen rastgele.
- AWGN: BPSK kullanım başına en fazla 1 bit taşıyabilir; sert kararlı eğri yaklaşık 2 dB sağa kayık.

**EN:** *"BPSK saturates at one bit per use, and hard decisions shift the curve by about 2 dB."*

---

## Olası sorular — kısa cevaplar

- **"Neden σ²'de R çarpanı var?"** Kod artıklık ekliyor; her kodlu bit yalnızca R·Eb enerji alıyor. R'yi koymazsak (3,1) tekrarlama kodu 4.8 dB olduğundan iyi görünür.
- **"LLR nedir?"** ln P(0|y)/P(1|y). BPSK ve AWGN için 2y/σ². İşareti biti, büyüklüğü güveni verir.
- **"Neden BER 10⁻⁵'te karşılaştırdınız?"** Standart bir referans hata oranı; tüm eğriler bu seviyeye iniyor ve kıyas kolay oluyor.
- **"LDPC'yi daha da yaklaştırmak mümkün mü?"** Evet: daha uzun bloklarla (ör. on binlerce bit) ve iyi tasarlanmış düzensiz kodlarla sınıra 0.1 dB'nin altında yaklaşan kodlar literatürde var. Biz n = 1008 ile 2.65 dB'ye ulaştık.
- **"Sonuçlarınıza neden güvenelim?"** Benzetimi önce kesin teorik formüllerle karşılaştırdık (slayt 8) ve 29 birim testi var. Her noktada en az 200 bit hatası sayıldı.
