# Telefonla kâğıt dokusu toplama

## Şablon ve yerleşim

1. [A4 PDF’yi](kalibrasyon.pdf) %100 ölçekte yazdırın. “Sayfaya sığdır” kapalı olmalı. Basılı 50 mm cetvel çizgisini fiziksel cetvelle ölçün. Kesikli 44 × 44 mm merkez penceresini kesin.
2. İncelenecek A4’ü şablonun altına koyup kenar ve köşeleri çakıştırın. Aynı fiziksel yüzü ve yönü her çekimde koruyun. Kâğıt kodunu zarfa yazın. Pencerede kâğıdın boş alanı görünmeli.
3. Dört işaret kadraja girecek kadar yaklaşın. Yaklaşık 8 × 8 cm alanı hedefleyin. Arka kamerayı kâğıda paralel ve sabit tutun. Merkeze dokunup odaklayın. Dijital yakınlaştırma, flaş, filtre ve belge tarama modu kullanmayın.
4. Arka ışıkta kâğıdın altında dağınık ve homojen bir ışık kullanın. Yansıyan ışıkta ışığı kâğıt yüzüne geniş ve eşit dağıtın. İki koşulu ayrı etiketleyin.

## Telefon bağlantısı

Mac’te `./start.sh --lan` ile başlayın. Konsol Mac’in yerel HTTPS adresini ve `lab` giriş bilgilerini gösterir. Telefon ve Mac’i aynı güvenilir ağa bağlayın. `.local/tls/PaperProof-CA.crt` dosyasını kendi telefonunuza güvenilir yerel bir yöntemle aktarın ve sertifikayı yükleyin. `.local/tls/ca.key` dosyası Mac’te kalmalı.

iOS’ta sertifika profili yüklendikten sonra **Ayarlar → Genel → Hakkında → Sertifika Güven Ayarları** yolundan yalnızca oluşturduğunuz PaperProof sertifikası için güveni açın. [Apple’ın sertifika kılavuzu](https://support.apple.com/en-us/102390).

Arayüzü konsolda yazan IP ve port üzerinden açın. **Kamera Kalibrasyonu → Kamerayı aç** arka kamerayı tercih eder. **Dosya seç** ile galeriye erişebilir veya bilgisayardan yükleyebilirsiniz. Kamera erişimi güvenli bağlantı gerektirir. HTTPS kurulumunu yapmadan fotoğrafları telefonun kamera uygulamasıyla çekip Mac’e aktarabilirsiniz. [Tarayıcı kamera erişimi](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia).

## İlk 50 çekim

Aynı türden 10 farklı kâğıdı K01–K10 diye kodlayın. Her çekimde kâğıdı ve telefonu yeniden konumlandırın. Dosya boyutu en fazla 32 MB, biçim JPEG, PNG veya WebP olmalı. iPhone’da JPEG için **Ayarlar → Kamera → Biçimler → En Uyumlu** seçeneğini kullanabilir veya özgün fotoğrafı JPEG olarak dışa aktarabilirsiniz.

| Sıra | Işık | Durum | Uygulama |
| --- | --- | --- | --- |
| 0 | Arka | Temiz | İyi kaliteyi doğrulayıp ilk kaydı alın |
| 1 | Arka | Temiz | Kâğıdı çıkarın, tekrar yerleştirin ve yeniden çekin |
| 2 | Yansıyan | Temiz | Işığın yönünü değiştirip yeniden çekin |
| 3 | Arka | Katlanmış | Tek kontrollü kat yapın, kâğıdı açın ve çekin |
| 4 | Arka | Buruşturulmuş | Hafifçe buruşturun, açın ve aynı alanı çekin |

Her fotoğrafı **GERÇEK → Deney Yönetimi → Gerçek çekim ekle** yoluyla yükleyin. Kodu, koşulu, ışığı, çekim oturumunu ve tahmini açıyı girin. Bilgisayarda aynı kâğıt ve koşula ait birden çok bağımsız çekimi birlikte ve sırasıyla yükleyebilirsiniz. Ekranda kâğıt başına çekim sayısını kontrol edin. İlk çekim kalite kapısını geçmeli. Sonraki düşük kaliteli çekimlerin varlığı deney bulgularına dahildir. Yeni Belge Kaydet ekranındaki operasyonel kayıtlar bu veri setine otomatik biçimde eklenmez.

Tam veri setiyle [pilot deneyi](../research/EXPERIMENT_PROTOCOL.md) başlatın. Farklı gün, telefon, ışık ve kontrollü yıpranma için genişletilmiş protokole geçmeden önce 10 kâğıttaki çekim kalitesi ve ret gerekçelerini kaydedin.
