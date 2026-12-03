# Konuşmacı notları (toplam 25 dk)

İki sunucu. **Sunucu A** problemi ve teoriyi anlatır (slayt 1–8, yaklaşık 10 dk).
**Sunucu B** çözmeyi, simülasyonu, sonuçları ve demoyu anlatır (slayt 9–19, yaklaşık 5 dk canlı demo dahil yaklaşık 15 dk).
Süreler kümülatif hedeflerdir. Slayt başlıkları `slides_tr.tex` içindeki Türkçe çerçeve başlıklarıyla aynıdır.
Grafiklerin içindeki etiketler (eksenler, lejantlar) İngilizcedir; gerekirse sözlü olarak Türkçesini söyleyin.

---

### 1. Başlık (A, 0:00–0:30)
- İki ekip üyesini tanıtın. Tek cümle: "Python'da eksiksiz bir sayısal haberleşme linki kurduk ve gerçek kodların Shannon sınırından ne kadar uzak olduğunu ölçtük."

### 2. Problem (A, 0:30–1:45)
- Shannon alıntısını kısaca okuyun.
- Kanal kodlama teoremi, kapasite C'nin altındaki her orana ulaşılabileceğini, üstündeki hiçbir orana ulaşılamayacağını söyler.
- Shannon'ın ispatı rastgele kodlar kullanır. İyi kodların var olduğunu gösterir ama onları nasıl kuracağımızı söylemez; bu boşluğun kapanması 50 yıl sürdü.
- Amacımız, gerçek kodlar için **bu açığı dB cinsinden ölçmek**.

### 3. Sistem modeli (A, 1:45–3:00)
- Diyagramı soldan sağa anlatın: kaynak → kodlayıcı (u·G) → BPSK (0→+1, 1→−1) → kanal → demodülatör → çözücü → BER/FER.
- Sert karar (hard) yalnızca y'nin işaretidir. Yumuşak karar (soft) ise LLR = 2y/σ² değeridir ve çözücüye her bitten ne kadar emin olduğunu söyler.
- BER yanlış bilgi bitlerini sayar. FER en az bir hata içeren çerçeveleri sayar.

### 4. İki kanal ve kapasiteleri (A, 3:00–4:15)
- BSC: her bit p olasılıkla ters döner (geçiş olasılığı). Kapasitesi 1 − H₂(p). Örnek: p = 0.11 tam olarak kullanım başına yarım bit verir.
- AWGN: Shannon–Hartley, gerçel boyut başına ½ log₂(1+SNR) verir. Buna yalnızca Gauss girişler ulaşır; BPSK 1 bitte doyar.
- AWGN kanalında sert karar vermek onu p = Q(√(2R Eb/N0)) olan bir BSC'ye dönüştürür. Bu denklem projenin iki kısmını birbirine bağlar.

### 5. Karşılaştırmayı adil kılan normalizasyon (A, 4:15–5:30)
- **Doğruluk açısından en önemli slayt.** R oranlı bir kod n > k bit gönderir, bu yüzden her kodlu bit yalnızca R·E_b enerji alır.
- Dolayısıyla σ² = 1/(2R Eb/N0). R unutulursa kodlu sistemler 10·log10(1/R) dB fazla iyi görünür.
- Örnek: 3 dB'de Hamming, kodsuz iletimden (%2.3) *daha fazla* ham hata (%6.6) görür ve yine de öne geçmek zorundadır.

### 6. Üç satırda Shannon sınırı (A, 5:30–7:00)
- R ≤ ½ log₂(1 + 2R Eb/N0) yazın ve Eb/N0 için çözün: Eb/N0 ≥ (2^{2R} − 1)/(2R).
- R → 0 iken bu ifade ln 2'ye, yani −1.59 dB'ye gider. Bu değerin altında hiçbir oranda hiçbir kod çalışamaz.
- Tablo: oran 1/2'de sınır Gauss girişlerle 0 dB, BPSK ile 0.19 dB, sert kararlarla 1.77 dB.

### 7. Kapasite eğrileri (A, 7:00–8:15)
- Sol: BSC kapasite eğrisi; p = 0.5 etrafında simetriktir.
- Sağ: Gauss giriş eğrisi artmaya devam eder, BPSK 1'de doyar, sert kararlar yaklaşık 2 dB kaybettirir.

### 8. Kodlar: tekrarlama ve Hamming (7,4) (A, 8:15–10:00)
- Tekrarlama: aynı biti n kez gönder, çoğunluk oylamasıyla çöz. Hamming (7,4): G = [I | P], H = [Pᵀ | I].
- H'nin her sütunu farklı ve sıfır olmayan bir 3 bitlik vektördür; bu yüzden sendrom ters dönen biti doğrudan gösterir.
- d_min = 3 ve kod mükemmeldir (perfect): 16 · 8 = 128 = 2⁷, yani yarıçapı 1 olan küreler tüm uzayı boşluksuz kaplar (küre paketleme).
- **Sözü Sunucu B'ye verin.**

### 9. Sert ve yumuşak kararlı çözme (B, 10:00–11:15)
- Sert ML, minimum Hamming uzaklığı demektir. Mükemmel bir kod için bu tam olarak sendrom çözmedir.
- Yumuşak ML, LLR'lerle en büyük korelasyon demektir. Hamming için 16 kod sözcüğünün tamamını tarıyoruz; evrişimli kodlarda aynı işi Viterbi, LDPC'de inanç yayılımı (BP) yapar.
- Asimptotik kodlama kazançları: yumuşak 2.3 dB, sert 0.6 dB.

### 10. Simülasyon yöntemi ve doğrulama (B, 11:15–12:30)
- Monte Carlo: en az 200 bit hatası görülene kadar simüle ediyoruz, böylece bağıl doğruluk yaklaşık %7. Düşük BER'li LDPC noktaları 40 milyona kadar bit kullanır.
- Dört panel: kodsuz iletim ve Q fonksiyonu, kesin BSC sayımı, BSC eşlemesiyle kesin hesaplanan sert kararlar ve birleşim sınırı.
- Her simülasyon noktası kendi teorik eğrisinin üzerine oturuyor; yani simülatöre güvenilebilir.

### 11. BSC sonuçları (B, 12:30–13:45)
- Sol: p'ye karşı BER. Tekrarlama düşük oranda iyi görünür, ama bedeli orandır.
- Sağ: kapasite düzlemi. Oklar her kodun kapasite eğrisinden ne kadar uzak olduğunu gösterir.
- Hamming p = 0.0033'e dayanırken kapasite 0.088'e izin verir. LDPC, 0.11'lik sınıra karşı 0.053'e ulaşır.

### 12. AWGN: blok kodlar ve tekrarlama paradoksu (B, 13:45–15:00)
- **Tekrarlama paradoksu:** yumuşak kararlı tekrarlama tam olarak kodsuz eğriyi verir, çünkü enerjinin bölünmesi ve yeniden birleştirilmesi birbirini götürür. Sert kararlı tekrarlama, hiç kodlamamaktan *daha kötüdür* (−1.4 dB).
- Hamming (7,4) sert çözmeyle 0.4 dB, yumuşak çözmeyle 1.8 dB kazanç sağlar. Yumuşak çözme Hamming kodlarında yaklaşık 1.4 dB, uzun kodlarda 1.9–2.2 dB kazandırır.

### 13. Açığı kapatmak: evrişimli ve LDPC kodlar (B, 15:00–16:15)
- BER 10⁻⁵'te K=7 evrişimli kod 4.24 dB'ye, LDPC kodu 2.66 dB'ye ulaşır.
- Çizgi-nokta eğri, oran 1/2 için Shannon BER sınırıdır (hız–bozulma). Hiçbir 1/2 oranlı kod bunun solunda çalışamaz.

### 14. Kapasiteye ne kadar yakın? (B, 16:15–17:00)
- Ana grafik: y ekseni oran, x ekseni 10⁻⁵'te gereken Eb/N0.
- Siyah eğri duvardır. Dolu işaretler yumuşak, boş işaretler sert çözmedir; her kodun duvara yatay uzaklığı onun açığıdır.

### 15. Sayılarla açık (B, 17:00–17:45)
- Açık, Hamming yumuşak için 7.5 dB'den evrişimli kod için 4.3 dB'ye ve LDPC için 2.65 dB'ye iner.

### 16. Hamming (7,4) neden yaklaşamıyor? Sonlu blok uzunluğu (B, 17:45–18:45)
- Hamming neden daha fazla yaklaşamıyor? n = 7 ile gürültünün ortalaması alınamaz.
- Normal yaklaşım, olabilecek en iyi (7,4) kodun bile FER 10⁻³'te yaklaşık 5.5 dB gerektirdiğini söyler.
- n = 1008'de sınır yaklaşık 1.1 dB'dir. Kapasite, n → ∞ iken geçerli bir limittir.

### 17. Canlı demo (B, 18:45–23:30), bkz. DEMO_SCRIPT_TR.md
- Canlı demo: adım adım örnek (walkthrough), metin gönderimi, etkileşimli arayüz.

### 18. Çıkarımlar (A, 23:30–24:30)
- Beş maddeyi okuyun. Adil normalizasyonu ve açıkların büyüklük mertebesini vurgulayın: kısa kodlar için 7–9 dB, LDPC için 2.65 dB.

### 19. Sorular? (ikisi birlikte, 24:30–25:00)
- Ek slaytlar BSC kapasitesi ispatını, birleşim sınırını, BP denklemlerini ve Viterbi'yi kapsar.

---

## Olası sorular (cevapları hazırlayın)
1. **Yumuşak kararlı tekrarlama neden kodsuzla aynı?** E_b/n enerjili n kopya, LLR'lerin toplamıyla E_b enerjili tek bir gözleme dönüşür. Pb = Q(√(2Eb/N0)) aynen aynıdır.
2. **Sert çözme neden yaklaşık 2 dB kaybettirir?** y'yi tek bite nicemlemek güvenilirlik bilgisini atar. Ortaya çıkan BSC'nin kapasitesi daha düşüktür (R→0 limitinde π/2, yani 1.96 dB).
3. **Simülasyonun doğru olduğunu nereden biliyorsunuz?** BSC'de kesin sayımla, kodsuz BPSK için Q fonksiyonuyla, kesin sert kararlı AWGN eğrileriyle ve birleşim sınırıyla örtüşüyor. Ayrıca 29 birim testi geçiyor.
4. **Neden BER 10⁻⁵?** Yaygın bir mühendislik referansıdır. Tablo 10⁻⁴ için de değer verir.
5. **Kalan 2.65 dB'yi nasıl kapatırsınız?** Daha uzun bloklar (n = 10⁴–10⁵), düzensiz LDPC derece dağılımları, turbo kodlar ya da liste çözmeli polar kodlar.
6. **Hamming sendrom çözücüsü ML mi?** BSC'de evet. Kod mükemmel olduğundan alınan her sözcük, tam olarak bir kod sözcüğüne 1 uzaklık içindedir.
7. **Güven aralıkları?** Her nokta için Wilson aralığı hesaplanıyor. 200 hatayla bağıl standart sapma yaklaşık %7.
