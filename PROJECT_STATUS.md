# PaperProof çalışma durumu

Güncelleme • 17 Aralık 2026

Yerel istasyon [127.0.0.1:8017](http://127.0.0.1:8017) üzerinde doğrulandı. Kapalıysa proje kökünde `./start.sh` çalıştırın. Native kurulum macOS arm64, Python 3.11, Node 25, PostgreSQL 18 ve Hardhat 31337 kullanıyor. Mevcut bağımlılıklar ve DEMO modeli yeniden kurulmadı. [Aşama kaydı](PROGRESS.md).

## Hazır modüller

- On bir Türkçe sayfa ve çekim kılavuzu. Kamera ve galeri, toplu yükleme, ölçülü A4 PDF, kalibrasyon, laboratuvar ve rapor indirme.
- Dört bölgeli OpenCV görüntü hattı, altı doku yöntemi, A–D kıyaslaması. Yalnız D operasyonel kaydı günceller ve ilk referans korunur.
- AutoGluon Tabular RF, XT ve KNN. Eğitimden önce fiziksel ailelere göre bölme, eşik kalibrasyonu, ROC, ablasyon ve eşleştirilmiş bootstrap.
- Alembic ve PostgreSQL, Web3.py ve yerel Solidity sözleşmesi. Kayıt, doğrulama, değişmez sürümler, geri yükleme ve iptal. Yeniden açılışta Hardhat işlem günlüğü yürütülüyor.
- Tek komut başlatma, LAN HTTPS ve Docker Compose tanımı. Gerçek pilot protokolü, yöntem, makale taslağı ve sınırlılıklar.

## Doğrulama kaydı

| Kontrol | Sonuç |
| --- | --- |
| Önceki oturum | 23 görüntü/kayma, 10 deney, 10 Web3 ve 5 Solidity testi geçti. 64 imzalı işlem ayrı düğümde yeniden oynatıldı. |
| API ve PostgreSQL | 8 API ve 1 yalıtılmış PostgreSQL + Hardhat testi geçti. Alembic şema farkı yok. PostgreSQL ilk sürüm düzenleme ve silmeyi engelledi. |
| Vitest ve derleme | 3 Vitest testi ve TypeScript/Vite derlemesi geçti. Büyük Recharts giriş paketi için Vite boyut uyarısı görülüyor. |
| Playwright | 3 uçtan uca akış geçti. Son stil ve grafik kontrolünden sonra masaüstü ve mobil akışlar tekrar 2/2 geçti. |
| Tarayıcı | Yerleşik tarayıcıda mobil kalite akışı ve konsol kontrolü geçti. Chrome 1487 × 1058 ve 390 × 844. Kamera akışı Chromium test aygıtıyla sınandı. |
| HTTPS | Ayrı yerel test portunda CA zinciri, yetkisiz 401, operatör 200 ve yabancı köken 403 doğrulandı. Test portu kapatıldı. |
| Docker Compose | Yapılandırma doğrulandı. Docker daemon kapalı olduğundan konteyner başlangıcı sınanmadı. |
| Gerçek veri ayrımı | Çalışan istasyonda DEMO 10 belge ve 50 görüntüyle kalibre edilmiş durumda. GERÇEK boş ve kalibre edilmemiş. Kayıpsız yeniden kodlanmış DEMO çekimi de GERÇEK yüklemede reddediliyor. |

[Son masaüstü ekranı](docs/qa/masaustu.png) · [Mobil kalite sonucu](docs/qa/mobil.png). Masaüstü görseli ile ImageGen eskizi aynı çözünürlükte incelendi. Gezinti, başlık, iki çağrının konumu, lif görüntüsü, dört sayaç ve kayıt/grafik düzeni karşılaştırıldı. Halka üzerindeki istenmeyen çerçeve kaldırıldı. Kayıt adları ve halka dilimleri canlı DEMO verisini yansıtıyor. [Görsel sistem ve istem](docs/DESIGN.md).

## Deney durumu ve devir

- Son DEMO çalışması `7af9f0f9129d4edf9ab0c8b72a6a5e1b`. 10 sentetik kâğıt, 50 çekim, 4 eğitim / 2 model seçimi / 2 eşik / 2 test. Çıktılar `reports/demo` altında. Model `models/demo/<çalışma-kodu>` altında. [DEMO bulguları](research/RESULTS.md) ve [blokzincir karşılaştırması](reports/demo/chain.json).
- Gerçek fotoğraf, gerçek model ve gerçek deney sonucu mevcut değil. Telefon optiği ve fiziksel şablonla en az 10 × 5 bağımsız çekim bekleniyor. [Çekim kılavuzu](docs/DATA_COLLECTION_GUIDE.md) ve [deney protokolü](research/EXPERIMENT_PROTOCOL.md).
- Devam ederken yalnızca etkilenen testleri çalıştırın. Native veritabanı `.local/postgres` ve Hardhat günlüğü `blockchain/state` altında. Varsayılan yazma testlerinin geçici şema ve ayrı zinciri `PYTHONPATH=backend .venv/bin/python -m scripts.qa` açar. Mevcut DEMO çalışmasını yeniden eğitmek gerekmez.
- Sonraki doğrulama için fiziksel telefon ve TLS sertifikası kurulumu, genişletilmiş gerçek çekim protokolü ve Docker daemon çalışırken Compose denemesi kaldı. Tam lens iç parametreleri ve radyal distorsiyon kestirimi bu sürümde yok. [Bilinen sınırlılıklar](research/LIMITATIONS.md).

## 18 Aralık sunum öncesi kontrolü

- GERÇEK modunda Chromium test kamerası açıldı ve şablonsuz görüntü kalite uyarısı verdi. Bozuk JPEG belge kayıt ekranında reddedildi. Boş veri kümesinde deney başlatma düğmesi devre dışı.
- Geçerli belge kaydı, toplu çekim yükleme, düşük kaliteli tekrarın korunması ve kalibrasyon yokken belirsiz karar yalıtılmış API testlerinde doğrulandı. GERÇEK arka plan işi geçici manifest ve taklit eğitimle ayrıca sınandı.
- Canlı istasyonun GERÇEK veri kümesi boş kaldı. Gerçek eğitim, fiziksel telefon ve gerçek deney ölçümleri bekliyor. Uygulama kodu değiştirilmedi.
- [Sunum ve pilot rehberi](docs/SUNUM_REHBERI.md)
