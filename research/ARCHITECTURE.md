# PaperProof sistem mimarisi

```mermaid
flowchart LR
    UI["React • Kamera, dosya ve raporlar"] --> API["FastAPI"]
    API --> CAP["ArUco • Kalite • Perspektif"]
    CAP --> VIS["Dört bölge • Altı doku algoritması"]
    VIS --> D["A–D • AutoGluon • Karar"]
    D --> REF["PostgreSQL • Referans ve sürümler"]
    REF --> CH["Web3.py • Saltlı Keccak-256"]
    CH --> ETH["Solidity • Yerel Hardhat"]
    API --> DATA["Etiketli araştırma çekimleri"]
    DATA --> EXP["Ayrı fiziksel aileler • Eğitim ve deney"]
    EXP --> STORE["Kalibrasyon, model, CSV, PNG, SVG"]
    STORE --> D
```

## İşlem sınırları

| Katman | Veri | Görev |
| --- | --- | --- |
| Tarayıcı | Geçici çekim, kalite sonuçları, belge adı | Taşınabilir çekim ve inceleme |
| Görüntü ve karar | Eş bölge dokuları, yerel kalite, benzerlik | Kalibre edilen karar ve güncelleme önerisi |
| PostgreSQL | Belge, referans, salt, karar günlüğü | İlk kayıt ve tüm değişmez sürümler |
| Ethereum | Belge anahtarı, saltlı özet, sürüm, zaman, yayıncı ve durum | Kayıt ve referans bütünlüğü |
| Araştırma dosyaları | Açıkça etiketlenen çekimler, disk üzerindeki model ve rapor | Bölünmüş ve tekrarlanabilir deney |

Fotoğraftaki 16 ArUco köşesi düzlemsel geometri sağlar. Referans, şablonun penceresinin içindeki dört doku bölgesinden oluşur. Arka plan, kâğıt adı, tarih, hizalama kodları ve metaveriler sınıflandırıcıya verilmez. İyileştirme ve algoritma ayrıntıları [yöntem](METHODOLOGY.md) belgesindedir.

PostgreSQL şeması Alembic ile kurulur. Bir veritabanı tetikleyicisi eski referansların değiştirilmesini ve silinmesini engeller. Geri yükleme, geçmiş referansın yeni salt ile yeni sürüme eklenmesidir. Zincirli kayıtta ilk, güncel ve geçmiş özetler karşılaştırılır. Tutarsızlıkta işlem durur. Bir terminal açılışında tekrar başlayan Hardhat düğümü önce kayıtlı imzalı işlemleri yükler. [Blokzincir notları](../docs/BLOCKCHAIN.md).

API ve derlenmiş arayüz aynı kökenden sunulur. Masaüstü başlatıcı yerel geri döngüye bağlanır. LAN kipi IP’ye uygun TLS sertifikası ve parola kullanır. Hardhat ve PostgreSQL laboratuvarın iç bağlantılarında kalır. Port ve kimlik bilgilerini [başlatma belgesi](../README.md) açıklar.

## Araştırma düzeni

`datasets/synthetic`, `models/demo`, `experiments/demo` ve `reports/demo` DEMO içindir. Gerçek çekimler `datasets/raw`, gerçek modeller ve çıktılar ise `real` yollarındadır. Belge API’sindeki kayıtlar aynı PostgreSQL şemasında veri türüne göre sorgulanır. Gerçek/DEMO kimlik öneki ve birleşik benzersizlik kısıtı aynı adın ayrı veri türlerinde bulunabilmesini sağlar. Kalibrasyon kendi veri türünün model ve özetini birlikte yükler.
