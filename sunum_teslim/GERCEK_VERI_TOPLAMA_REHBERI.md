# PaperProof ile ilk 50 gerçek fotoğraf

**En hızlı yol:** Telefonun kendi kamerasıyla JPEG çek, fotoğrafları Mac’e bir seferde aktar ve PaperProof’a bilgisayardan yükle. Bu yolda telefonda sertifika ya da tarayıcı kamera izni gerekmiyor. Canlı tarayıcı kamerası için aşağıdaki yerel ağ adımlarını kullan.

## 1. Sabah çekim düzeneğini kur

1. [A4 kalibrasyon şablonunu](../docs/kalibrasyon.pdf) **%100 gerçek boyutta** yazdır. “Sayfaya sığdır” kapalı olsun. Çıktıdaki 50 mm işaretini cetvelle ölç. 44 × 44 mm pencereyi kes.
2. On farklı fiziksel A4’e **K01–K10** kodları ver. Kodu zarfa ya da görüntü dışında kalacak yere yaz. Aynı görünüşte on ayrı yaprak kullanabilirsin. Her yaprağın ön ve üst yönünü sabitle.
3. Yaprağı şablonun altına kenarları çakışacak şekilde yerleştir. Dört siyah işareti eksiksiz kadraja al. Kamera kâğıda paralel, pencerenin içi boş olsun. Arka kamerayı kullan, merkeze netle ve telefonu sabitle. Flaş, dijital yakınlaştırma ve tarama filtresini kapat.
4. K01’in ilk fotoğrafını Mac’te **GERÇEK → Kamera Kalibrasyonu → Dosya seç → Kaliteyi ölç** yoluyla dene. İşaretler veya ölçek uyarısı varsa yaklaş ve çerçeveyi düzleştir. Doku, ışık ya da netlik uyarısında ışığı dağıt, odağı düzelt ve yeniden çek.
5. **Arka ışık** için kâğıdın arkasında homojen yayılmış ışık kullan. **Yansıyan ışık** için kâğıdın önünden geniş ve gölgesiz aydınlat. Ayarlamayı pilot boyunca olabildiğince sabit tut. İlk çekim için doygunluğu veya belirgin gölgeleri düzelt.

## 2. Her yaprakta bu sırayı izle

| Dosya | Işık | Koşul | Uygulama |
| --- | --- | --- | --- |
| 00.jpg | Arka ışık | Temiz | Kaliteyi geçen ilk referans |
| 01.jpg | Arka ışık | Temiz | Kâğıdı ve telefonu yeniden yerleştir, yeniden çek |
| 02.jpg | Yansıyan ışık | Temiz | Işık yönünü değiştir, çerçeveyi tekrar kur |
| 03.jpg | Arka ışık | Katlanmış | Bir kontrollü kat yap, aç ve aynı alanı çek |
| 04.jpg | Arka ışık | Buruşturulmuş | Hafifçe buruştur, tekrar düzleştir ve aynı alanı çek |

Her çekimde telefonu ve kâğıdı yeniden konumlandır. Seri çekimden kare seçme, aynı fotoğrafı kırpıp tekrar yükleme. 03 ve 04 birikimli yıpranmayı içerir. Işık ile yıpranmanın bağımsız etkisi bu sırayla ölçülemez. Kamera/ışık/oturum ve gözlenen kalite sorunlarını kısa bir notta kaydet.

## 3. 50 fotoğrafı en az adımla yükle

1. Mac’te proje kökünde gerekirse `./start.sh` çalıştır. [Yerel uygulamayı](http://127.0.0.1:8017) aç, sağ üstten **GERÇEK** seç.
2. Dosyaları Mac’e aktar ve **K01–K10** adlı 10 klasöre ayır. Çekimleri **00–04** diye sırala. JPEG, PNG ve WebP kabul edilir. Dosya başına sınır 32 MB. iPhone’da **Ayarlar → Kamera → Biçimler → En Uyumlu** seçeneği yeni fotoğrafları JPEG olarak çekmeyi kolaylaştırır.
3. **Deney Yönetimi → Gerçek çekim ekle** bölümünde kâğıt kodunu, ışığı, fiziksel durumu, oturumu ve açıyı gir. Aynı kâğıt, ışık, durum, oturum ve açı geçerliyse **00 ve 01’i sırayla tek grupta** seç, **Veri setine ekle**. Dosya seçicinin 00’ı önce göndereceğinden emin değilsen önce 00’ı tek başına yükle.
4. **02, 03, 04** için alanları değiştir ve dosyaları sırasıyla ayrı yükle. Aynısını 10 klasör için yap. İlk iki çekimi birlikte ekleyebildiğin durumda toplam **40 yükleme** yeterlidir. Sistem dosya adından koşul çıkarmıyor. Deneme sırasını eklenme sırasından oluşturuyor.
5. Kâğıt başına **5**, toplam **50** çekim görünmesini kontrol et. İlk kayıt temiz ve kalite kapısını geçmiş olmalı. Sonraki düşük kaliteli fakat okunabilen bağımsız sorgular raporda kalmalı. Hatalı bir toplu yükleme reddedilirse sayımı kontrol et ve doğru grupla tekrar gönder.

**Canlı belge gösterisi ayrı:** Kalitesi geçmiş bir `00.jpg` dosyasını ayrıca **GERÇEK → Yeni Belge Kaydet** ekranından bir adla kaydet. Zincir açıksa referans özeti de yazılır. `01.jpg` ile **Belge Doğrula** ekranında skoru göster. Bu operasyonel kayıt, deney veri setine otomatik eklenmez.

## 4. Telefonun tarayıcısını yerel ağa bağla

1. Mac ve telefonu aynı güvenilir Wi-Fi ağına bağla. Proje kökünde `./start.sh --lan` çalıştır. Terminaldeki **HTTPS adresini**, kullanıcı adını **lab** ve yerel parolayı kullan.
2. Mac’ten telefona yalnızca **`.local/tls/PaperProof-CA.crt`** dosyasını aktar. `ca.key` ve sunucu anahtarı Mac’te kalır. Telefonun sertifika yükleme ekranında kendi ürettiğin PaperProof CA dosyasını seç.
3. iPhone’da profili yükledikten sonra **Ayarlar → Genel → Hakkında → Sertifika Güven Ayarları** bölümünde PaperProof CA için tam güveni aç. [Apple sertifika kılavuzu](https://support.apple.com/en-us/102390).
4. Terminalin gösterdiği **IP ve portla aynı HTTPS adresini** telefonda aç. Girişten sonra **Kamera Kalibrasyonu → Kamerayı aç** yolunu seç ve tarayıcının kamera isteğine izin ver. Daha önce engellendiyse ilgili sitenin kamera iznini tarayıcı ayarlarından düzelt. [Kamera erişiminin güvenli bağlam gereksinimi](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).
5. Sayfa açılmıyorsa IP’nin değişmediğini, iki cihazın aynı ağda olduğunu ve misafir ağının cihazlar arası bağlantıyı engellemediğini kontrol et. Sertifika uyarısı sürüyorsa varsayılan kamera uygulamasıyla çekip Mac’e aktar. Sabah deneyi için doğrudan tarayıcı kamerası zorunlu değildir.

## 5. Deneyi çalıştır ve sunuma sayıları aktar

- **GERÇEK → Deney Yönetimi → Eğit ve deneyi başlat.** Bir kez bas, durumun tamamlanmasını bekle. Varsayılan tohum 42’dir. En az 10 bağımsız aile, her aile için geçerli ilk kayıt ve özgün tekrar gerekir. Geçerli kalibrasyon eşi ve yabancı çifti oluşmazsa iş durabilir. Hata metnini not et. 
- Sonuçta **`reports/real/summary.json`** ve **`reports/real/methods.csv`** dosyalarının oluştuğunu, özetin `mode` değerinin `real` olduğunu doğrula. Kâğıt, görüntü, bağımsız test ailesi ve eş/yabancı deneme sayılarını kaydet. B ve D için FAR, ihtiyatlı FRR, belirsiz oran ve ortalama kaymayı gerçek rapordan al. Paydaları başlıkta göster. Aynı denemeler için **`paired.csv`** dosyasından fark ve yeterliyse güven aralığı eklenebilir. Yöntemler veya örneklem üzerinde sonradan yapılan değişiklikleri kaydet.
- **18. slayt** yerel PowerPoint dosyasında düzenlenebilir. Gerçek çalışma tamamlandıysa durum metnini, örneklem bilgilerini ve tabloyu doldur. DEMO slaytlarının etiketlerini koru. 10 kâğıtın tamamı, kodun mevcut bölmesinde bağımsız testte yer almaz. Gerçek sonuç olsa bile pilot olarak yorumla.
- Deney tamamlanmazsa 18. slaytı olduğu gibi bırak. 16 ve 17. slaytlardaki **sentetik DEMO** tablosu ve grafikleriyle sunum yap. Kalibrasyon yokken geçerli bir çekim benzerlik skoru ve **belirsiz** karar verebilir. Kalitesiz çekim ayrı bir kalite uyarısı verir. Kalibre edilmiş GERÇEK eşikleri olmadan fiziksel eşleşme için **doğrulandı** veya **reddedildi** kararı çıkmaz.

Protokol ve kaynaklar: [Deney protokolü](../research/EXPERIMENT_PROTOCOL.md), [Görüntü kalibrasyonu](../backend/paperproof/capture.py), [Deney yükleme akışı](../backend/paperproof/dataset.py).
