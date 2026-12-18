# PaperProof sunum ve pilot rehberi

## Sabah en hızlı yol

[Baskı şablonu](kalibrasyon.pdf) gerçek boyutta basılır. 50 mm çizgisini cetvelle kontrol et, 44 × 44 mm pencereyi kes. K01–K10 diye on ayrı A4 hazırla. Kodu zarfa yaz. Her seferinde kâğıdın aynı yüzünü ve yönünü şablonun altına hizala. Dört ArUco işareti kadrajda kalsın. Pencere boş kâğıdı göstersin. Telefonun normal kamerasıyla JPEG çek. Flaş, dijital yakınlaştırma ve belge tarama modunu kapat. [Ayrıntılı çekim kılavuzu](DATA_COLLECTION_GUIDE.md).

| Dosya | Işık | Durum |
| --- | --- | --- |
| 00.jpg | Arka | Temiz ilk referans |
| 01.jpg | Arka | Temiz, bağımsız tekrar |
| 02.jpg | Yansıyan | Temiz |
| 03.jpg | Arka | Katlanıp açılmış |
| 04.jpg | Arka | Buruşturulup düzleştirilmiş |

Her kareden önce kâğıdı ve telefonu yeniden konumlandır. İlk sayfanın 00 çekimini Mac’te **GERÇEK → Kamera Kalibrasyonu → Dosya seç → Kaliteyi ölç** yoluyla kontrol et. Başarılı olursa düzeni sürdür. Dosyaları Mac’e tek seferde aktar ve 10 klasöre ayır. iPhone HEIC üretiyorsa bundan sonraki çekimlerde Kamera ayarlarında En Uyumlu biçimi seç veya mevcut dosyayı yeniden boyutlandırmadan JPEG dışa aktar.

**GERÇEK → Deney Yönetimi → Gerçek çekim ekle** yolunu kullan. Her kâğıtta aynı koşul, oturum ve açı alanları geçerliyse 00 ve 01’i sıra korunacak şekilde birlikte seç. Seçim sırasından emin değilsen 00’ı tek başına ekle. 02, 03 ve 04’ü ayrı yükle, her defasında ışığı ve durumu doğru seç. Böylece uygun koşullarda 40 yükleme yaparsın. Kâğıt başına sayının 5, toplamın 50 olduğunu kontrol et. Tek dosya sınırı 32 MB. İlk çekim temiz ve kalite kapısından geçmiş olmalı. Sonraki düşük kaliteli fakat okunabilen çekimleri deneyde tut. Aynı dosyayı tekrar sayma.

**Eğit ve deneyi başlat** düğmesine bir kez bas. Tohumu 42 bırakabilirsin. Durumu Deney Yönetimi’nde izle. Ayrı aile sayısı en az 10 olmalı. Her kimlik için kaliteli ilk kayıt ve en az bir özgün tekrar gerekir. Kalibrasyon ve eğitim uygun çift bulamazsa iş hata gösterebilir. Önce hata mesajına bak. Çıktılar başarılı çalışmada `reports/real/` altında oluşur. 10 kâğıt ve varsayılan bölme, her ailede bir kâğıt varsa yaklaşık 4 eğitim / 2 model seçimi / 2 kalibrasyon / 2 test bırakır. Bu pilotun odağı çekim yapılabilirliği ve yazılım akışıdır. [Deney protokolü](../research/EXPERIMENT_PROTOCOL.md).

## Operasyonel kayıt ve kararlar

Canlı gösteri için kaliteli 00 çekimini ayrıca **GERÇEK → Yeni Belge Kaydet** ekranından bir adla kaydet. İstersen yerel blokzincir kutusunu işaretle. Bu işlem PostgreSQL’de ilk referansı oluşturur. Zincir açıkken özet zincirde de kaydolur. Deney manifesti yalnız Deney Yönetimi yüklemesiyle dolar. Aynı fotoğrafı bu iki ayrı akışta kullanabilirsin. Ardından 01’i Belge Doğrula ekranında göster.

| İlk GERÇEK deney başarıyla bitmeden | Sistem davranışı |
| --- | --- |
| Dosya bozuk veya biçim desteklenmiyor | Yükleme hatası gösterir |
| Görüntü okunuyor, kalite kapısı geçilemiyor | Kalite uyarısı, karşılaştırmada `LOW_IMAGE_QUALITY` |
| Kaliteli fotoğraf kayıt ekranında | İlk referansı saklayabilir, zincirli kayıtta bütünlüğü denetleyebilir |
| Kaliteli bir karşılaştırma | Benzerlik skorunu gösterir, karar `INCONCLUSIVE` |
| Kimlik kararı | GERÇEK eşikleri ve modeli oluşana kadar `VERIFIED` ve `REJECTED` üretmez |

## Telefonu doğrudan bağlama

Mac ve telefon aynı güvenilir Wi-Fi’da olsun. Proje kökünde `./start.sh --lan` çalıştır. Terminaldeki `https://IP:8017` adresini, `lab` kullanıcı adını ve yerel parolayı kullan. Telefona yalnız `.local/tls/PaperProof-CA.crt` dosyasını aktar. Özel `ca.key` Mac’te kalır. iPhone’da profili yükle ve **Ayarlar → Genel → Hakkında → Sertifika Güven Ayarları** ekranında kendi CA’n için tam güveni etkinleştir. Ardından Safari’de site için kamera iznine izin ver. Kamera izni reddedildiyse Safari’nin site ayarlarından değiştir. [Apple CA kılavuzu](https://support.apple.com/en-us/102390) · [Tarayıcıdaki güvenli bağlam gereksinimi](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).

Yerel adrese ulaşamıyorsan iki aygıtın aynı yerel ağda olduğunu ve ağın cihazlar arası bağlantıya izin verdiğini kontrol et. Sabah takvim sıkışıksa telefonun kendi kamerasıyla çekip Mac’te Dosya seç ile yükle. GERÇEK modunda Chromium test kamerasıyla akış ve bozuk dosya reddi kontrol edildi. Canlı istasyona test verisi yazılmadı. Gerçek donanım ve fiziksel çekim telefonu kullanınca sınanacak.

## Kod üzerinden öğrenme sırası

1. [Capture.tsx](../frontend/src/Capture.tsx) ve [Camera.tsx](../frontend/src/Camera.tsx). Kamera, yükleme ve kayıt ekranlarının isteklerini gör. [main.py](../backend/paperproof/main.py) bu istekleri kalite, belge, karşılaştırma, toplama ve deney yollarına ayırır.
2. [capture.py](../backend/paperproof/capture.py). Fotoğrafı okur, ArUco köşeleriyle perspektifi düzeltir, kaliteyi ölçer ve dört bölgeyi çıkarır. [texture.py](../backend/paperproof/texture.py) her bölgede LBP, Gabor, ORB, SIFT, NCC ve FFT skorlarını üretir. Altı skorun ortalaması bölge skorudur.
3. [vision.py](../backend/paperproof/vision.py). A ilk referansın sadece birinci bölgesini kullanır. B ilk referansın dört bölgesini eşit ağırlıkla birleştirir. C güncel referansın dört bölgesini eşit ağırlıkla kullanır ve adaptif deneyde her doğrulanan sorguyu tüm bölgeleriyle yeni referans olarak önerir. D güncel referansı kalite ve ilk referansla tutarlılık üzerinden ağırlıklandırır. Hem skor hem hizalama aykırıysa bölgeyi dışarıda bırakır. Model mevcutsa bölge eşleşme olasılığı da ağırlığa girer. Laboratuvar karşılaştırmaları kayıtları değiştirmez. Canlı doğrulamada yalnız D sürüm ekleyebilir.
4. [models.py](../backend/paperproof/experiments/models.py). Her bölge için netlik, yerel kontrast, entropi, ışık homojenliği, doku varyansı, anahtar nokta sayısı, hizalama kalitesi, Gabor benzerliği, LBP uzaklığı ve geçmiş kararlılık kullanılır. Çıktı her bölge için eşleşme sınıfı olasılığıdır. Bu olasılık D’nin ağırlıklarına girer. Belge kararını kalibre edilmiş skor eşikleri ve ilk referans kontrolü verir. Random Forest, Extra Trees ve KNN model adaylarıdır. [runner.py](../backend/paperproof/experiments/runner.py) fiziksel ailelere göre ayrı eğitim, model seçimi, kalibrasyon ve test bölümlerini işletir.
5. [registry.py](../backend/paperproof/registry.py), [chain.py](../backend/paperproof/chain.py) ve [PaperProof.sol](../blockchain/contracts/PaperProof.sol). İlk referans değişmez. Kayma, bir eksi ilk ve güncel referans arasındaki ortalama bölge benzerliğidir. D, var olan kayma ve yeni çekimin ilk kayıtla uyumunu denetler. Yüksek güncelleme eşiği geçilirse sadece yeterli skorlu ve dışlanmamış bölgeleri değiştirir. Aday sürümün kayması da sınırı geçemez. Geri yükleme yeni sürüm ekler. PostgreSQL doku referansını ve 32 baytlık saltı saklar. Hardhat sözleşmesi standart JSON’dan türetilen saltlı Keccak-256 özetini, sürümleri ve durumu saklar. Zincir kayıt bütünlüğü kontrolü sağlar. Fiziksel eşleşme kararı görüntü hattında oluşur.
