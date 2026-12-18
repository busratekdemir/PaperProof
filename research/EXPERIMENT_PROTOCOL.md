# PaperProof deney protokolü

## Soru ve önceden belirlenecek karar

Birincil karşılaştırma, aynı sıralı denemelerde kaliteye duyarlı D yöntemi ile sabit çok bölgeli B yöntemi arasındadır. Yıpranmış belgelerde test edilecek farklar ΔFRR = FRR(D) − FRR(B) ve ΔFAR = FAR(D) − FAR(B) olarak tanımlanır. Hedef, yanlış kabul oranını yükseltmeden yanlış ret oranını düşürmektir. A ile B arasındaki fark çok bölgeli analizi, C ile D arasındaki fark ise denetimli güncellemeyi inceler.

Gerçek doğrulayıcı çalışmadan önce veri toplama düzeni, cihazlar, veri kesimi, hedef FAR, kabul edilebilir en büyük FAR artışı ve örneklem büyüklüğü kayda geçirilmelidir. Bu prototip tüm ölçümleri keşif amaçlı üretir. İki yöntemde de hiç yanlış kabul görülmemesi, risklerinin eşit olduğunu kanıtlamaz. Aynı hipotezi sınayan yeni çalışmada, yöntemi geliştirmek veya sınırları ayarlamak için incelenmemiş kâğıtlar gerekir.

## Veri toplama

Pilot için 10 ayrı A4 ve her kâğıtta 5 bağımsız çekim planlanır. [Çekim kılavuzu](../docs/DATA_COLLECTION_GUIDE.md) ile [ölçekli şablon](../docs/kalibrasyon.pdf) aynı fiziksel alanı bulmayı sağlar. Kimlik kodunu kâğıdın görüntü dışında kalan bölümünde izleyin. Her çekimden önce telefonu ve kâğıdı yeniden konumlandırın. Kırpılmış kopyaları, seri çekimden seçilen eş görüntüleri veya yazılımla döndürülmüş tekrarları bağımsız çekim saymayın.

| Sıra | Aydınlatma | Koşul | Amaç |
| --- | --- | --- | --- |
| 0 | Arkadan | Temiz | Sabit ilk kayıt |
| 1 | Arkadan | Temiz | Yeniden yerleştirme |
| 2 | Yansıyan | Temiz | Işık değişimi |
| 3 | Arkadan | Katlanmış | Bir bölgeyi kesen kat izi, kâğıt açılmış |
| 4 | Arkadan | Buruşturulmuş | Hafifçe buruşturulup düzleştirilmiş aynı sayfa |

İşlem sırası ve yıpranma pilotta birlikte değişir. Katlamayı izleyen buruşturma, birikimli etkiyi gösterir. Pilotun amacı çekim yapılabilirliğini, ret gerekçelerini ve işlem sürelerini ölçmektir. Geçersiz ilk kaydı tekrarlayın, bağımsız sorgulardaki düşük kaliteli çekimleri saklayın. Deney tamamlandıktan sonra pilot protokolündeki her değişikliği tarih ve gerekçeyle kaydedin.

Genişletilmiş çalışmada en az 100 bağımsız sayfa hedefleyin. Farklı paket, üretim partisi ve telefonları dengeli dağıtın. Her sayfanın temiz başlangıcını, farklı günlerde iki ışık türünü ve kontrollü açılarını kaydedin. Yıpranma etkisini ayırmak için sayfaları temiz kontrol, katlama, buruşturma ve kısmi karalama kollarına rastgele atayın. Her kolda aynı çekim takvimini kullanın. Işık ve açı sırasını dengeleyin. Yazı ve leke engelinin ürettiği düşük kaliteli sonuçları da hesaba katın. Fotokopiyi özgün kimliğe yöneltilmiş negatif sorgu olarak çekin. Çıktıda bu koşulu ayrıca inceleyin. Uzun dönem kaymayı araştırmak için güncellenen sürümler üzerinde çok sayıda bağımsız oturum gerekir.

## Çalıştırma ve veri sözleşmesi

Proje kökünden çalıştırın. İlk iki komut yalnızca **DEMO** üretir. Üretici mevcut sentetik örnekleri aynı adlarla yeniden yazar.

```bash
.venv/bin/python scripts/generate_demo.py --papers 10 --shots 5 --seed 20261217
.venv/bin/python scripts/run_experiment.py --mode demo --seed 42
```

Gerçek çekimleri uygulamadaki deney yönetimi ekranından ekleyin veya `datasets/raw/manifest.csv` dosyasını UTF-8 olarak hazırlayın. Asıl fotoğrafları bu dizinin altına yerleştirin. Alttaki satırlar dosya düzenini gösterir.

```csv
paper_id,path,sequence,lighting,condition,session,angle
K001,K001/00.jpg,0,backlit,clean,1,0
K001,K001/01.jpg,1,backlit,clean,1,0
K001,K001/02.jpg,2,reflected,clean,1,0
K001,K001/03.jpg,3,backlit,folded,2,5
K001,K001/04.jpg,4,backlit,crumpled,2,-5
K001,K001/05.jpg,5,backlit,photocopy,2,0
```

- `paper_id` her fiziksel asıl sayfa için tek ve kalıcı bir takma koddur. `DEMO-` öneki sentetik sayfalara ayrılır. Bir sayfayı başka kodla yeniden eklemeyin.
- `path` manifest dizinine göre göreli yoldur. `sequence` sıfırdan başlar ve sayfa içinde benzersizdir. Sıfır ilk kayda ayrılır. Her sayfa için en az bir özgün tekrar gereklidir.
- `lighting` alanında `backlit` veya `reflected`, `condition` alanında `clean`, `folded`, `crumpled`, `marked` veya `photocopy` kullanın. Fotokopi satırını asıl sayfanın koduna yazın. Fotokopinin ayrı bir ilk kaydı olmaz. Aynı sayfayı içeren başka hedefleri çoğaltarak negatif örnek sayısı yükseltilmez.
- `session` oturum kodunu, `angle` derece cinsinden açıyı saklar. Ölçülmeyen açıyı boş bırakın. Harici bir manifestte ilişkili sayfalar için isteğe bağlı `family_id` sütunu aynı ailenin tek bölümde kalmasını sağlar.
- Bozuk dosya, dizinden çıkış, yinelenen gri piksel dizisi ve bilinen sentetik görüntüyle bire bir eşleşme deneyi durdurur. Özetler veri bütünlüğü ve tekrar kontrolü içindir. Farklı çekimlerin aynı sayfaya ait olduğuna yalnızca doğru saha etiketlemesi güvence verebilir. Yeniden kodlanmış yakın kopyalar elle denetlenmelidir.

Gerçek deney için en az 10 bağımsız aile gerekli. Yetersiz veriyle yeni kalibrasyon yayımlanmaz. Önceki tamamlanmış bir çalışma varsa son başarılı sürüm etkinliğini korur.

```bash
.venv/bin/python scripts/run_experiment.py --mode real --seed 42
```

## Sızıntıyı önleyen işlem sırası

1. Benzersiz kâğıt ailelerini sırala ve sabit tohumla karıştır. Varsayılan aile, fiziksel sayfanın kendisidir. Her biri ⌊N/5⌋ aile içeren üç bölümü model seçimi, eşik kalibrasyonu ve bağımsız test için ayır. Kalanlar eğitim bölümüdür. On ailede sırasıyla eğitim, seçim, kalibrasyon ve test dağılımı 4, 2, 2, 2 olur.
2. Çiftleri her bölümün kendi içinde oluştur. Her ilk kayıt için aynı sayfanın tüm sorgularını ve en fazla dört başka sayfanın bağımsız sorgularını al. İlişkili sayfalar önceliklidir. Fotokopi yalnızca kendi aslıyla karşılaştırılır ve etiketi negatiftir. Sıfırıncı çekim hiçbir zaman sorgu olarak sunulmaz. Bu sınır, geniş çalışmadaki işlem sayısının tüm sayfa çiftleriyle karesel artmasını önler.
3. Her hedefte sorguları artan çekim sırasına göre işle. Eşit sıra numaralarında sabit tohumla karıştır. Tüm yöntemler aynı akışı izler. Her yöntem kendi güncel referansını tutar. Testte güncelleme yalnızca algoritma kararından doğar. Gerçek eş etiketi bir hatayı geri almak için kullanılmaz. Bir yanlış kabul sonraki denemeleri etkileyebilir.
4. Eğitim ve model seçiminde önceki geçerli özgün çekimi geçmiş referans olarak kullan. Bu iki bölümde öğretmen yönlendirmesiyle güvenilir geçmiş örnekleri oluşturulur. Düşük kaliteli çift özellik üretemez. Sayısı uyarılarda bildirilir. Geçerli bölgelerin hedefi, karşılaştırmanın aynı asıl sayfaya ait olup olmadığıdır. Model çıktısı bölgesel eş olasılığı tahminidir. Doğrudan hasar etiketiyle eğitilmemiştir.
5. AutoGluon Tabular yalnızca bulanıklık, yerel kontrast, entropi, aydınlatma homojenliği, anahtar nokta sayısı, doku varyansı, kayıt hizalama skoru, Gabor benzerliği, LBP uzaklığı ve geçmiş kararlılığı kullanır. Dosya adı, kimlik, zaman, arka plan ve koşul alanları özellik matrisine girmez. CPU üzerinde RandomForest, ExtraTrees ve KNeighbors adayları karşılaştırılır. İç katlama ve yığma kapalıdır. ROC-AUC en yüksek seçim modeli kazanır. Eşitlikte alfabetik ad sırası kullanılır. Liderlik tablosu yalnızca seçim kümesinin bölge puanlarını gösterir.
6. Modeli sabitle. Ayrı kalibrasyon sayfalarında referans güncellemeden bütün yöntemler ve her bileşen çıkarımı için eşik çıkar. Test verisi bu adımdan sonra puanlanır. Her çalışmada yeni bir model eğitilir. Tohuma veya veri kesimine göre farklı çalışmaları test puanına bakarak seçmek sonuçları yanlılaştırır.

## Karar sınırları

Geçerli kalibrasyon çiftlerinde en yüksek yabancı skoru H ve en düşük özgün skor L olsun. Bu iki sınıftan biri eksikse kalibrasyon durur. Kalibrasyon yokken eşleştirici kesin karar vermez.

| Durum | Ret sınırı | Kabul sınırı |
| --- | --- | --- |
| L > H | H | (L + H) / 2 |
| L ≤ H | L'nin bir önceki kayan nokta değeri | H'nin bir sonraki kayan nokta değeri |

Ret sınırına eşit veya daha küçük skor reddedilir. Kabul sınırının altında kalan ara bölgedeki sonuç belirsizdir. H = 1 olduğunda kabul sınırı 1'i aşabilir ve bu yöntem hiçbir örneği kabul etmez. Güncelleme alt sınırı, kabul sınırı ile özgün kalibrasyon skorlarının medyanının büyüğüdür. Korunan yöntemin kayma üst sınırı, ilk kayda göre özgün kalibrasyon uzaklıklarının yüzde 95'lik dilimidir. D ayrıca ilk kayıt ve bölge güvenilirliği kontrollerini kullanır. Ayrıntılar [yöntem belgesinde](METHODOLOGY.md) verilir. Bu ampirik seçim, yeni kâğıtlarda sabit bir FAR garantisi vermez.

## Ölçümler ve istatistik

Özgün deneme sayısına P, yabancı deneme sayısına N, doğru ve yanlış kabul sayılarına TP ve FP diyelim. Bütün geçerli dosyalar için ortaya çıkan denemeler paydalarda kalır.

| Ölçüm | Hesap |
| --- | --- |
| FAR | FP / N |
| İhtiyatlı FRR | (P − TP) / P. Belirsiz ve düşük kaliteli özgün sorgular başarısız sayılır. |
| Yalnız açık ret | Reddedilen özgün sorgular / P |
| En kötü durumdaki FAR | (FP + belirsiz ve düşük kaliteli yabancı sorgular) / N |
| Kesinlik, duyarlılık, F1 | TP / (TP + FP), TP / P ve 2TP / (P + TP + FP) |
| Belirsizlik | INCONCLUSIVE / (P + N). LOW_IMAGE_QUALITY ayrı, ikisinin toplamı da ayrıca gösterilir. |
| EER ve ROC-AUC | Tüm sürekli skorlardan ROC hesaplanır. Düşük kaliteli sorgu sıfır skorla kalır. EER kesişimde doğrusal ara değerle bulunur. |
| Kayma | Her karardan sonra etkin sürümün ilk kayda göre uzaklığı. Ortalama ve en yüksek değer raporlanır. |
| Süre | İlk ölçülen sorgu hazırlama süresi ve önbelleği boşaltılmış eşleştirme toplamının ortalaması ile yüzde 95'lik dilimi. API, SQL ve ağ bu ölçüme girmez. |
| Bellek | Kararlar sonrasında örneklenen süreç RSS değerlerinin en yükseği, 2²⁰ bayt birimiyle. Paylaşılan süreç içindeki bağımsız ek bellek maliyeti ölçülmez. |

Alt grupta tek sınıf varsa ROC-AUC, EER ve paydası eksik sınıf oranı boş bırakılır. Hiç kabul yoksa kesinlik ve uygun olduğunda F1 sıfırdır. Dinamik yöntemlerde ROC, sabitlenmiş karar politikasıyla oluşan skor dizisini özetler. Her olası eşik için farklı güncelleme geçmişi yeniden üretilmez.

Kâğıt bazlı bootstrap için testteki fiziksel kimlikler, her tekrarda aynı sayıda ve geri koyarak 1.000 kez örneklenir. Bir kâğıdın çokluğu cᵢ ise özgün sorgusu ve o kâğıda yönelen fotokopisi cᵢ ağırlığı alır. Farklı kâğıtlar arasındaki çift cᵢcⱼ ağırlığı alır. Aynı örnekleme tüm yöntemlere uygulanır. Yöntem farkları aynı tekrardaki sonuçların çıkarılmasıyla hesaplanır. Yüzde 2,5 ve 97,5 dilimleri yaklaşık %95 güven aralığı verir. Sınıfı eksik örneklemde ilgili fark tanımsızdır. Kullanılan tekrar sayısı `paired.csv` içindedir.

Bu aralıklar eldeki model, kalibrasyon ve izlenmiş güncelleme dizileri koşulundadır. Her tekrarda işlem akışı yeniden eğitilmez. İki test kâğıdı olan pilotta aralıklar tek değere çökebilir. Hatasız küçük örneklemden sıfır risk veya bilimsel üstünlük çıkarılamaz. İlişkili sayfalar çoksa bağımsız aile düzeyinde yeniden örnekleme ayrıca incelenmelidir.

## Bileşen çıkarımı ve hız

- B − A sabit çok bölgeli ve ilk tek bölgeli kararı karşılaştırır. Ortak kod tüm bölge tanılarını ürettiğinden A süresi yalnız bir bölgeyi işleyen optimize edilmiş servisin maliyetini temsil etmez.
- D − D−kalite doğrudan bölgesel kalite ağırlıklarını ve hasarlı bölgenin oy dışı bırakılmasını karşılaştırır. İlk çekim kalite kapısı korunur. Kalan modeldeki kalite girdileri değişmez.
- D − D−AutoML olasılık ağırlığının marjinal katkısını ölçer.
- D − D−uyarlama sürüm değişimini kapatır.
- D − D−koruma ilk kayda bağlı karar kapısını, geçmiş ağırlığını ve kayma sınırını kaldırır. İlk kayıt ölçüm amacıyla saklanır.
- LBP, Gabor, ORB, SIFT, NCC ve FFT bağımsız olarak sabit bölgelerin eşit ağırlıklı skorlarıyla kalibre edilir. Algoritma süreleri özellik çıkarma ve kendi karşılaştırmasını kapsar. Ortak hizalama maliyeti NCC ölçümündedir. Bu alt süreler ayrı bir uçtan uca uygulama ölçümü değildir.
- Blokzincir maliyeti [ayrı eşleştirilmiş yerel deneyde](../docs/BLOCKCHAIN.md) ölçülür. `.venv/bin/python blockchain/benchmark.py --pairs 20` ile kayıt, doğrulama, güncelleme ve iptal süreleri ile gas tüketimi çıkarılır. Görsel kararı aynı tutan bu ölçüm yalnızca kayıt bütünlüğü katmanının ek maliyetini inceler.

## Çıktılar ve yeniden üretim

`reports/demo` ve `reports/real` ayrı dizinlerdir. Her tamamlanmış deney `experiments/<tür>/<çalışma_kodu>` altında korunur. Aynı koda ait AutoGluon modeli `models/<tür>/<çalışma_kodu>` içindedir. Yalnızca yerelde üretilmiş güvenilir modeller yüklenmelidir. Yeni deney tamamlanana kadar son yayımlanmış sürüm kullanılır.

| Dosya | İçerik |
| --- | --- |
| `summary.json` | Tohum, paket sürümleri, ortam, manifest özeti, sınırlar, sonuçlar ve uyarılar |
| `partitions.csv` | Kimlikler, bölümler, sıra ve dosya özetleri |
| `calibration.csv`, `thresholds.csv` | Kalibrasyon gözlemleri ve bunlardan türetilen karar sınırları |
| `trials.csv`, `conditions.csv` | Bağımsız test denemeleri ve koşul, ışık, açı, oturum kırılımları |
| `bootstrap.csv`, `paired.csv` | Güven aralıkları ve eşleştirilmiş farklar |
| `methods`, `algorithms`, `ablations`, `leaderboard`, `roc`, `drift` | Her çizim için CSV, PNG ve SVG |
| `chain` | Ayrı yerel DEMO ölçümünün CSV, JSON, PNG ve SVG çıktıları |

Tekrar için özgün dosyaları, manifesti, yöntem kodunu ve bağımlılık sürümlerini arşivleyin. Aynı donanımda dahi işlem süreleri ve bellek ölçümleri değişebilir. Kâğıt kimlikleri, dosya özetleri ve kalibrasyon bilgilerini paylaşmadan önce araştırma veri yönetimi planına göre gözden geçirin.
