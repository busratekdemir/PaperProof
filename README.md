# PaperProof

**Fiziksel Belge Doğrulamasında Kâğıt Lif Dokusuna Dayalı, Blokzincir Destekli ve Adaptif Referans Güncelleme Mekanizması**

*Blockchain-Assisted Physical Document Authentication Using Paper Fiber Texture and Adaptive Reference Updating*

PaperProof, aynı fiziksel A4’ün bağımsız telefon fotoğraflarını dört yerel doku bölgesinden karşılaştırır. PostgreSQL ilk referansı ve sürümleri saklar. Yerel Ethereum sözleşmesi, salt ile oluşturulmuş özeti ve sürüm geçmişini doğrular. Bu bir araştırma istasyonudur. Gerçek fiziksel doğrulama performansı pilot çekimlerden sonra ölçülecek.

## Başlatma

macOS arm64 üzerinde mevcut Python 3.11, Node.js ve PostgreSQL ile doğrulandı. Yeni bir çalışma ortamında Python 3.11, Node.js 24 veya daha yeni bir sürüm, PostgreSQL komutları ve OpenSSL gerekir. İlk hazırlık bağımlılıkları indirir. Sonraki açılışlar mevcut sanal ortamı, npm paketlerini, veritabanını ve DEMO modelini kullanır.

```bash
cd PaperProof
./start.sh
```

[PaperProof’u aç](http://127.0.0.1:8017). İlk açılışta 10 sentetik kâğıt ve 50 görüntü oluşur. Kalibrasyon, laboratuvar, AutoML, referans geçmişi veya raporları **DEMO** modunda deneyebilirsiniz. Çıkmak için çalışan terminalde Ctrl+C kullanın. PostgreSQL’i de durdurmak için `scripts/postgres.sh stop` çalıştırın.

Docker Desktop çalışıyorsa `./start.sh --docker` kullanılabilir. Docker uygulama sunucusunu yalnızca yerel ana bilgisayara yayımlar. Compose ayrı PostgreSQL ve Hardhat hacimleri kullanır, çalışma dizininden veri ve raporları bağlar.

## Telefonla çekim

`./start.sh --lan` çalıştırın. Mac ve telefon aynı yerel ağda olmalı. Başlatıcı yerel IP’ye uygun HTTPS sertifikası ve bir operatör parolası üretir. Konsoldaki HTTPS adresini, `lab` kullanıcısını ve parolayı kullanın. Telefona aktarılacak dosya `.local/tls/PaperProof-CA.crt` dosyasıdır. Ayrıntılar ve dosya yükleme seçeneği [çekim kılavuzunda](docs/DATA_COLLECTION_GUIDE.md) açıklanır.

## İlk 50 fotoğraf ve gerçek deney

1. [Kalibrasyon şablonunu](docs/kalibrasyon.pdf) gerçek boyutta yazdırın, 50 mm çizgisini ölçün ve 44 × 44 mm pencereyi kesin.
2. On farklı A4 için K01–K10 kodları kullanın. Her kâğıdı aynı yüz ve yönde şablona tekrar yerleştirerek beş bağımsız fotoğraf çekin.
3. Çekim sırasını arka ışıkta temiz kayıt, arka ışıkta yeni temiz çekim, yansıyan ışıkta temiz çekim, arka ışıkta katlayıp açtıktan sonra ve arka ışıkta buruşturup açtıktan sonra olarak uygulayın.
4. Uygulamada **GERÇEK → Deney Yönetimi → Gerçek çekim ekle** yoluyla dosyaları ekleyin. İlk çekim net ve temiz olmalı. Sonraki düşük kaliteli çekimler deneyde ayrı sonuç olarak sayılır.
5. **Eğit ve deneyi başlat** seçeneğini kullanın veya proje kökünden `.venv/bin/python scripts/run_experiment.py --mode real --seed 42` çalıştırın. Pilot çekim kalitesini değerlendirin. Genişletilmiş çalışmada en az 100 bağımsız kâğıt, farklı günler ve kontrollü koşullar kullanın.

Gerçek deney planı, veri manifesti, fotokopi kontrolü ve istatistikler [deney protokolünde](research/EXPERIMENT_PROTOCOL.md) yer alır. GERÇEK modunda doğrulama, aynı moda ait kalibre eşikler oluşana kadar `INCONCLUSIVE` verir. Akademik Raporlar ekranından CSV, PNG ve SVG indirebilirsiniz. Sentetik ve gerçek veri, model ve rapor yolları ayrıdır. [Bulgular](research/RESULTS.md).

## Kontroller

| Komut | Kapsam |
| --- | --- |
| `.venv/bin/python -m pytest -q` | Görüntü, kayma, AutoML, veri sızıntısı ve API |
| `npm --prefix blockchain test` | Solidity yetkilendirme, sürüm ve iptal |
| `npm --prefix frontend run test` | Vitest |
| `npm --prefix frontend run build` | TypeScript ve Vite |
| `PYTHONPATH=backend .venv/bin/python -m scripts.qa` | Geçici PostgreSQL şeması, ayrı Hardhat, Alembic, API ve Playwright. PostgreSQL çalışır durumda olmalı ve Chrome kurulu olmalı. |
| `docker compose config --quiet` | Compose yapılandırması |

Playwright için isteğe bağlı `PAPERPROOF_BROWSER` tarayıcı kanalı ve `PAPERPROOF_QA_SCREENSHOTS` ekran görüntüsü dizini kullanılabilir. Blockchain ölçümünü yeniden almak için `.venv/bin/python blockchain/benchmark.py` çalıştırın. Önce veritabanını başlatın ve DEMO görüntülerinin bulunduğunu kontrol edin.

[Araştırma sorusu](research/RESEARCH_QUESTION.md) · [Mimari](research/ARCHITECTURE.md) · [Yöntem](research/METHODOLOGY.md) · [Literatür](research/LITERATURE_REVIEW.md) · [Makale taslağı](research/PAPER_DRAFT.md) · [Sınırlılıklar](research/LIMITATIONS.md) · [Doğrulama durumu](PROJECT_STATUS.md)

## Sunum ve araştırma dosyaları

[PowerPoint](sunum_teslim/PaperProof_Sunum.pptx) · [Bildiri taslağı](sunum_teslim/PaperProof_Bildiri_Taslagi.docx) · [Konuşma metni](sunum_teslim/SUNUM_KONUSMA_METNI.md) · [Gerçek veri toplama](sunum_teslim/GERCEK_VERI_TOPLAMA_REHBERI.md) · [Sorular ve yanıtlar](sunum_teslim/OLASI_SUNUM_SORULARI.md).

Sürümdeki 50 görüntü ve model çıktıları sentetik DEMO çalışmasına aittir. Gerçek çekimler, yerel veritabanı, anahtarlar, parolalar ve Hardhat işlem günlüğü depo dışında kalır.
