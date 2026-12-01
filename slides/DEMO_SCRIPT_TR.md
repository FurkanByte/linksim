# Canlı demo senaryosu (yaklaşık 5 dakika, Sunucu B)

## Sunumdan önce (bir kez evde, bir kez de sınıftaki bilgisayarda yapın)
```bash
cd <project folder>                 # the folder that contains linksim/, demo/, results/
pip install -r requirements.txt
python -m pytest -q                 # expect: 29 passed
python demo/interactive.py          # make sure a window opens; then close it
```
- Proje klasörü `linksim/`, `demo/` ve `results/` klasörlerini içeren klasördür. Testlerin sonunda `29 passed` görmelisiniz; `interactive.py` bir pencere açmalı, sonra pencereyi kapatın.
- **Büyük yazı tipli** (≥ 18 pt) bir terminal açın ve tam ekran yapın.
- Yedek olarak `results/full/figures/` klasörünü bir dosya gezgininde açık tutun.
- Sınıftaki bilgisayarda Python yoksa demoyu kendi dizüstü bilgisayarınızdan çalıştırın.

---

## Adım 1: tek kod sözcüğü, adım adım (≈ 1 dk)
```bash
python demo/walkthrough.py
```
**Söyleyin:** "Bu, tek bir Hamming (7,4) kod sözcüğü için linkin tamamı. Mesaj, kod sözcüğü u·G, BPSK sembolleri ve 3 dB'deki gürültülü örnekler var. Ardından sert bitler, sendrom ve LLR'leri 16 kod sözcüğünün hepsiyle karşılaştıran yumuşak ML çözücü geliyor."

**Beklenen:** iki çözücü de CORRECT yazar. Ardından yumuşak çözmenin kazandığı durumu gösterin:
```bash
python demo/walkthrough.py --ebn0 1 --seed 12
```
**Beklenen (doğrulandı):** mesaj `[0 1 1 1]`, 2 kanal bit hatası. Sendrom `[0 1 1]` yanlış biti
gösterir, bu yüzden sert çözücü `[0 1 0 0]` çıkarır ve WRONG yazar. Yumuşak ML çözücü yine de
doğru kod sözcüğünü seçer (en yakın rakibin +13.78 puanına karşı +14.03) ve CORRECT yazar.
**Söyleyin:** "İki bit ters döndü, ama bunlardan biri, −0.01, ancak kıl payı ters döndü. Sert çözücü
bu bilgiyi atıyor. Yumuşak çözücü onu kullanıyor." (Betik bitleri 0'dan numaralar, bu yüzden
"bit 2", slayttaki sendrom tablosunda c₃'tür.) 1 dB'de aynı davranışı gösteren diğer tohumlar: 26, 46, 50.

## Adım 2: kanaldan bir metin mesajı (≈ 1 dk)
```bash
python demo/send_text.py --ebn0 3
```
**Söyleyin:** "Aynı Shannon alıntısı, 3 dB'de aynı kanal. Kodsuz iletimde gözle görülür yazım hataları var. Dikkat edin: Hamming'in *ham* kanal BER'i kodsuzdan daha yüksek, çünkü her kodlu bit daha az enerji taşıyor. Çözmeden sonra ise daha iyi. LDPC metni kusursuz iletiyor."

**Beklenen (varsayılan tohumla doğrulandı):** kodsuz BER ≈ 1.6e-2, Tekrarlama (3,1) ≈ 2.8e-2
(kodsuzdan kötü!) ve Hamming (7,4) ≈ 2.0e-2; hepsinde metin gözle görülür biçimde bozuk. Evrişimli K=7 ve LDPC
BER 0 verir ve metin kusursuzdur. Sondaki tablo ham kanal BER'ini (kodlu linklerde daha yüksek)
çözülmüş BER ile karşılaştırır.

İsteğe bağlı BSC sürümü:
```bash
python demo/send_text.py --channel bsc --p 0.05
```

## Adım 3: etkileşimli arayüz (≈ 2 dk)
```bash
python demo/interactive.py
```
1. **2.5 dB**'de Hamming (7,4) ile başlayın. Kodlu görüntü kodsuzdan yalnızca biraz daha iyidir.
2. **LDPC**'ye tıklayın. Görüntü hatasız hale gelir. **Söyleyin:** "Aynı kanal, aynı gürültü: yinelemeli çözmeli uzun bir kod."
3. Kaydırıcıyı yaklaşık **0 dB**'ye çekin. Yazı kırmızıya döner: "R > C ... IMPOSSIBLE with ANY code". **Söyleyin:** "Burada bu oran için Shannon sınırının altındayız. Hiçbir kod çalışamaz, LDPC de çöker."
4. LDPC ile 3 dB'de **Decoding → hard** seçeneğine geçin. Görüntü bozulur; bu, sert kararların yaklaşık 2 dB'lik kaybını gösterir.
5. **Channel → BSC** seçeneğine geçin, LDPC'yi seçin ve p'yi 0.04'ten yaklaşık 0.09'a getirin. Kod, 0.11'lik kapasite sınırından önce çöker.

Alttaki grafik, o anki iletimin simüle edilmiş BER eğrisinde nerede olduğunu ve Shannon sınırının nerede olduğunu gösterir.

## Adım 4: isteğe bağlı, yalnızca zaman kalırsa (≈ 30 sn)
```bash
python demo/live_ber.py
```
Monte Carlo çalışırken BER eğrilerini nokta nokta çizer (yaklaşık 25 sn).

---

## Bir şey ters giderse yedek plan
- **Arayüz açılmıyor** (ekran yok ya da backend hatası):
  `python demo/interactive.py --save gui.png` çalıştırın ve `gui.png` dosyasını açın. Alternatif olarak
  `results/full/figures/demo_image.png` dosyasını gösterin.
- **Python yok:** `results/full/figures/` içindeki PNG'leri şu sırayla gösterin:
  `demo_image.png`, `validation.png`, `awgn_ber_all.png`, `capacity_plane.png`.
- **Bir koşu yavaş:** en ağır kısım LDPC'dir. `send_text.py` için `--codes uncoded hamming74 conv_k7` kullanın.
- Tam simülasyon kampanyasını asla canlı olarak yeniden çalıştırmayın. Birkaç dakika sürer.
