# Ölçüm sonuçları

**Gerçek kâğıtlarda doğrulama yapılmadı.** Aşağıdaki DEMO ölçümleri, görüntüden karar ve istatistik üretimine kadar yazılımın çalıştığını gösterir. Fiziksel kâğıtların ayırt edilebilirliği ve adaptif yöntemin yararı hakkındaki araştırma sorusu açıktır.

## DEMO • 17 Aralık 2026

Çalışma kodu `7af9f0f9129d4edf9ab0c8b72a6a5e1b`. [Arşivlenmiş özet](../experiments/demo/7af9f0f9129d4edf9ab0c8b72a6a5e1b/summary.json) bu tablolara temel olan koşuyu gösterir. [Güncel özet](../reports/demo/summary.json) her başarılı yeni DEMO çalıştırmasında değişebilir.

Sentetik veri üretiminde 20261217, [deney protokolünde](EXPERIMENT_PROTOCOL.md) 42 tohumu kullanıldı. Yerel arm64 işlemcide Python 3.11.15, AutoGluon Tabular 1.6.4 ve OpenCV 4.13.0.92 ile deney yaklaşık 19,85 saniye sürdü. 10 sentetik kimliğe ait 50 kare önce kimliğe göre [ayrıldı](../reports/demo/partitions.csv).

| Bölüm | Sentetik kimlikler | Kare | Kullanım |
| --- | --- | ---: | --- |
| Eğitim | 005, 010, 002, 009 | 20 | 256 bölge çifti |
| Model seçimi | 006, 007 | 10 | 64 bölge çifti |
| Eşik kalibrasyonu | 001, 008 | 10 | Yöntem başına 16 deneme |
| Bağımsız test | 004, 003 | 10 | Yöntem başına 8 özgün, 8 yabancı deneme |

Birden çok kez kullanılan kareler ve aynı sayfanın farklı bölgeleri bağımlıdır. Bağımsız test birimi sayısı **iki**. Bu kadar az kimlik, küçük yanlış kabul olasılıklarını veya cihazlar arası aktarımı değerlendirmeye yetmez.

### Doğrulama

| Yöntem | FAR | İhtiyatlı FRR | Belirsiz | Düşük kalite | Güncelleme | Ortalama kayma | Ortalama süre (ms) | P95 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A • Sabit tek bölge | 0/8 | 0/8 | 0/16 | 0/16 | 0 | 0 | 96,67 | 103,02 |
| B • Sabit çok bölge | 0/8 | 0/8 | 0/16 | 0/16 | 0 | 0 | 98,60 | 111,71 |
| C • Kontrolsüz güncelleme | 0/8 | 0/8 | 2/16 | 0/16 | 8 | 0,31922 | 128,43 | 141,33 |
| D • Kaliteye duyarlı güncelleme | 0/8 | 0/8 | 0/16 | 0/16 | 4 | 0,27620 | 143,03 | 156,90 |

C'nin iki belirsiz sonucu da yabancı sorgularda görüldü. Bu sorgular paydada tutuldu. İkisi de kabul edilseydi C'nin FAR değeri %25 olurdu. Dört yöntemde EER 0, ROC-AUC, kesinlik, duyarlılık ve F1 1 olarak hesaplandı. Skorlar bu küçük sentetik sette ayrıştı. Bu veride D'nin B'ye göre azaltabileceği bir yanlış ret gözlenmedi. Örneklenen süreç belleği A, B ve C için en çok 341,53 MiB, D için 341,78 MiB oldu. Bunlar aynı işlem içindeki toplam RSS değerleridir.

[Denemeler](../reports/demo/trials.csv), [özet ölçümler](../reports/demo/methods.csv), [karar eşikleri](../reports/demo/thresholds.csv), [ROC eğrileri](../reports/demo/roc.png) ve [koşul kırılımları](../reports/demo/conditions.csv) ayrı kaydedildi. Her yöntem için 12 arkadan ve 4 yansıyan ışık denemesi vardı. Temiz, katlama ve buruşturma simülasyonlarının sayıları sırasıyla 8, 4 ve 4'tü. İki ışık türünü ve yıpranmayı birbirinden bağımsız sınayacak dengeli bir tasarım bu koşuda uygulanmadı.

### Algoritmalar ve AutoML

[Sabit bölgelerde algoritma karşılaştırmasında](../reports/demo/algorithms.csv) ortalama özellik çıkarma ve karşılaştırma süreleri aşağıdaki gibi ölçüldü. Ortak hizalama maliyeti NCC'ye dahildir. FFT bir yabancı sorguda belirsiz sonuç verdi. Geri kalan bağımsız algoritmalarda belirsiz sonuç yoktu. Altı yöntemin her birinde 8 özgün kabul ve 0 yanlış kabul ölçüldü.

| Algoritma | LBP | Gabor | ORB | SIFT | NCC | FFT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Süre (ms) | 7,45 | 23,15 | 14,43 | 29,30 | 1,34 | 2,39 |

[AutoGluon seçim tablosunda](../reports/demo/leaderboard.csv) ExtraTrees, KNeighbors ve RandomForest için bölge düzeyinde ROC-AUC 1 oldu. Önceden tanımlı alfabetik eşitlik kuralı ExtraTrees'i seçti. Üç adayın eşit puanı ve seçimdeki iki kimlik, göreli model üstünlüğü ya da olasılıkların kalibrasyonu hakkında çıkarım yapmaya yetmiyor.

### Bileşenlerin etkisi ve belirsizlik

B ile A'nın karar oranları aynı kaldı. [Bileşen çıkarımı](../reports/demo/ablations.csv) sırasında doğrudan kalite ağırlıkları kapatılınca D'nin ortalama kayması 0,27620'den 0,30315'e çıktı. AutoML ağırlığı veya ilk referans koruması tek tek çıkarıldığında bu akışta ortalama kayma değişmedi. Güncelleme tümüyle kapatıldığında kayma tanım gereği sıfıra indi. Hiçbir varyantta yanlış kabul ya da yanlış ret görülmedi. Bir kontrolün etkisini görememek, o kontrolün gereksiz olduğunu göstermez.

[Eşleştirilmiş karşılaştırmalarda](../reports/demo/paired.csv) D − B için gözlenen FAR ve FRR farkları sıfırdı. D − C ortalama kayma farkı yaklaşık −0,04302 oldu. [Kâğıt bazlı bootstrap](../reports/demo/bootstrap.csv) 1.000 yinelemede FAR için yalnız 480 geçerli karşılaştırma üretti. Diğer örneklemlerde tek kimlik kaldığı için yabancı çift bulunmuyordu. Sıfıra daralan hata aralıkları küçük test kümesinin sınırlılığını yansıtır. [Kayma eğrileri](../reports/demo/drift.png) hedef başına sekiz denemeyi içerir. Uzun dönem kimlik kayması hakkında karar verilemez.

### Yerel blokzincir ölçümü

Bağımsız [Hardhat ölçüm özeti](../reports/demo/chain.json) ve [eşleştirilmiş ham süreler](../reports/demo/chain.csv), yerel kayıt işlemlerinin zincirli ve zincirsiz sürelerini ve kullanılan gas miktarını içerir. [Ölçüm düzeni](../docs/BLOCKCHAIN.md) görüntü işleme süresini dışarıda tutar. Bu deney kayıt bütünlüğü maliyetini ölçer. Fiziksel eşleştirme doğruluğunu değiştiren bir kanıt sunmaz.

## Gerçek pilot ve genişletilmiş çalışma

| Deney | Bağımsız kimlik sayısı | FAR | FRR | Belirsizlik | Kayma | Eşleştirilmiş güven aralığı |
| --- | --- | --- | --- | --- | --- | --- |
| Gerçek pilot | | | | | | |
| Genişletilmiş fiziksel örneklem | | | | | | |
