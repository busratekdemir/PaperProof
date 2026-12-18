# Kayıt bütünlüğü ve yerel Ethereum deneyi

PaperProof, daha önce saklanan sayısal referansın değişip değişmediğini denetler. Yeni fotoğraf ile o referansın aynı kâğıda ait olup olmadığını görüntü işleme hattı değerlendirir. Kayıt doğru görünse bile fotoğraf hatalı, kopyalanmış veya yanlış belgeye ait olabilir. Belgedeki metnin doğruluğu ve çekim anında kâğıdın gerçekten elde bulunması bu tasarımın kapsamı dışındadır.

## İşlem sırası

1. Uygulama belge tanımlayıcısını ve ilk referansı üretir. Belge anahtarı `Keccak256(UTF8("PaperProof/document/v1") || 0x00 || UTF8(id))` olarak hesaplanır. Kimlik olarak kişisel bilgi veya tahmin edilebilir seri numarası kullanılmamalıdır.
2. Her kayıt ve yeni sürüm için işletim sisteminden 32 rastgele bayt alınır. `make_commitment` referansı [RFC 8785 JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785.html) ile tek bir bayt dizisine dönüştürür. Taahhüt `Keccak256(UTF8("PaperProof/reference/v1") || 0x00 || salt || JCS(referans))` değeridir. Önekler farklı türde girdileri ayırır. Alan sırası ve eşdeğer JSON sayı yazımları sonucu değiştirmez. Sonsuz ve sayı olmayan değerler reddedilir.
3. Sözleşmenin kurucusu tek kayıt yetkilisidir. Kayıt anahtarı, ilk ve güncel taahhütler, kayıt bloğunun zamanı, sürüm, yetkili adresi ve durum EVM'de tutulur. Salt, ham görüntü ve öznitelikler yerelde kalır. Kimliği veya salt değerini kaybetmek eski taahhüdü yeniden üretmeyi engelleyebilir.
4. Doğrulamada saklanan salt ile yerel referansın özeti yeniden hesaplanır. `verifyCommitment` yalnızca etkin kaydın son taahhüdünü sınar. İlk sürümü ve daha eski sürümleri denetlemek için ayrıca `getDocument` ve `getReferenceHistory` kullanılmalıdır.
5. Sürüm 1 ilk kayıttır. Sözleşme sürümü birer artırır, geçmişe ekler ve ilk taahhüdü korur. Eski bir referans yeniden etkinleştirildiğinde yeni salt ile yeni bir sürüm açılır. İptal kalıcıdır. Geçmişi okunabilir.

| Solidity | Python | Davranış |
| --- | --- | --- |
| `registerDocument` | `Ledger.register` | Mükerrer kimlik, yetkisiz hesap ve sıfır değerler reddedilir. |
| `getDocument` | `Ledger.document` | Bilinmeyen kimlik hata üretir. |
| `addReferenceVersion` | `Ledger.update` | Sıradaki sürüm ve farklı, sıfırdan ayrı taahhüt gerekir. |
| `verifyCommitment` | `Ledger.verify` | Bilinmeyen, iptal edilmiş veya uyuşmayan kayıt için sonuç yanlıştır. |
| `revokeDocument` | `Ledger.revoke` | Sadece etkin kaydın yetkilisi çağırabilir. |
| `getReferenceHistory` | `Ledger.history` | İlk sürümden güncele kadar tüm taahhütleri döndürür. |

## Bağımsız çalıştırma

Ana başlatıcı kullanılıyorsa ikinci bir düğüm açmayın. Bileşeni tek başına sınamak için proje kökünde şu komutlar kullanılabilir.

```bash
npm --prefix blockchain ci
npm --prefix blockchain run compile
npm --prefix blockchain test
npm --prefix blockchain run node
```

Düğüm çalışırken ikinci terminalde dağıtım ve Python testlerini çalıştırın. Son satırdaki kıyaslama için PostgreSQL şeması ve DEMO çekimleri de hazır olmalıdır.

```bash
npm --prefix blockchain run deploy
PYTHONPATH=backend PAPERPROOF_TEST_CHAIN=1 .venv/bin/python -m pytest -q tests/test_chain.py
.venv/bin/python blockchain/benchmark.py --pairs 20
```

Derleme kilitli solc-js 0.8.30 ile yerelde yapılır. Testler ve dağıtım aynı derleyiciyi kullanır. JavaScript testleri ayrı Hardhat örneğinde çalışır. Python yaşam döngüsü testi çalışan zincire geçici bir DEMO belgesi kaydeder ve iptal eder. `PAPERPROOF_TEST_CHAIN=1` ile bağlantı yokluğu testi başarısız kılar.

## Yeniden başlatma, sınırlar ve kurtarma

[Hardhat düğümü](https://hardhat.org/docs/guides/hardhat-node) bellek içindedir. Ana makinede varsayılan RPC `http://127.0.0.1:18545`, zincir kimliği `31337` olarak ayarlanır. Düğüm ve Python tarafında `PAPERPROOF_RPC_URL` aynı ağı, `PAPERPROOF_CHAIN_STATE` aynı kalıcı dizini göstermelidir. Varsayılan durum dizini `blockchain/state/` altında tutulur.

- Dağıtım bilgileri, ABI, çalışma kodu özeti ve imzalı ilk işlem `deployment.json` içinde yer alır. Sonraki imzalı işlemler ve zamanlar `transactions.jsonl` dosyasına eklenir. Python yazıcısı dosya kilidi kullanır. Hardhat ilk hesabını başka uygulamalara ayırmayın.
- Yeniden dağıtım mevcut işlemleri kontrol eder. Eksik işlemleri aynı imzalar, işlem sırası ve zamanlarla yürütür. Kayıtları PostgreSQL'den yeniden üretmez. Blok numarası ve blok özeti oturumlar arasında sabit kabul edilmemelidir. İşlem anahtarı olarak işlem özetini kullanın.
- Zincir makbuzu, dosya günlüğü ve SQL işlemi tek bir atomik işlem oluşturmaz. Kesinti halinde yazıları durdurun. Son makbuzu, sürümü, sözleşmedeki geçmişi ve yerel taahhütleri karşılaştırın. Uyuşmazlıkta doğrulamayı durdurup aynı zamana ait tutarlı yedekleri ayrı ortamda sınayın. Günlük silmek veya yerel veriyi otomatik olarak yeniden zincire yazmak kayıt kanıtını zayıflatır.
- Hardhat test hesaplarının anahtarları bilinir. Bu düğüm yalnızca güvenilen yerel ortamda kullanılmalıdır. RPC'yi telefon ağına yayınlamayın. Telefon uygulama sunucusuna bağlanır. Docker'da RPC yalnızca bileşenlerin iç ağında kalmalıdır. Yerel makineyi veya günlüğü kontrol eden kişi geçmişi değiştirebilir. Bağımsız düğüm mutabakatı, kurumsal imza yetkisi ve kalıcı zaman damgası güvencesi burada sınanmamıştır.

## Maliyet deneyi

[Deney betiği](../blockchain/benchmark.py) ayrı bir geçici Hardhat örneği kullanır. Her iki kol da aynı DEMO görüntülerinden önceden çıkarılmış ilk iki referansı, uygulamanın SQLAlchemy kayıt kodunu ve PostgreSQL oturumuna özel geçici tabloları kullanır. Birinci referans kaydedilir, bütünlüğü denetlenir, ardından ikinci referans deneme amacıyla yeni sürüm olarak eklenir ve kayıt iptal edilir. Zincirli kola Web3.py, RPC ve yazılarda imzalı günlük eklenir. Bütünlük kontrolü belge durumu, tüm sürümler ve güncel taahhüt için ayrı okuma çağrıları yapar. Güncellemeden önce ve sonra bütünlük kontrolü tekrarlanır. Bir ısınma turu dışarıda bırakılır. Sonraki turlarda sıra dönüşümlüdür. Yirmi çift ölçümde on sentetik örneğin her biri iki defa kullanılır. Tekrar sayısı bağımsız fiziksel yaprak sayısı değildir. Gecikme farkı, tur başına farkların medyanıdır. Kontrol salt okunur bir `eth_call` olduğundan işlem ücreti doğurmaz. Gas miktarı ücret veya döviz karşılığı ifade etmez.

Sonuçlar [ham CSV](../reports/demo/chain.csv), [özet JSON](../reports/demo/chain.json), [PNG](../reports/demo/chain.png) ve [SVG](../reports/demo/chain.svg) olarak üretilir. Bunlar yerel **DEMO** ölçümleridir. Kalıcı PostgreSQL yazım günlükleri, HTTP ve telefon gecikmesi, özellik çıkarımı, görüntü eşleştirme, genel Ethereum ağı ve bağımsız blok kesinleşmesi ölçüme dahil değildir.
