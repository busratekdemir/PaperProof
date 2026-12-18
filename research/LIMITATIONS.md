# Sınırlılıklar

- Gerçek kâğıt fotoğrafı henüz bulunmuyor. DEMO veri kümesindeki ayrışma, fiziksel kâğıttaki FAR ve FRR için tahmin sağlamaz. DEMO testinde iki bağımsız kimlik bulunduğundan bootstrap aralıkları daralabilir veya tanımsız kalabilir.
- Kalibrasyon, her görüntüde düzlemsel poz, örnekleme ölçeği ve hizalama hatasını ölçer. Tam lens iç parametreleri ve radyal distorsiyon profili kestirilmez. Kağıdın eğriliği, telefonun optiği, yazılım keskinleştirmesi ve çok düşük doku görünürlüğü tekrar edilebilirliği etkileyebilir.
- Olası deformasyon, bölgesel skor ve hizalama aykırılığından çıkarılır. Çok sayıda bölge aynı anda zarar görürse tekil aykırılık sezgisi zayıflar. Mürekkep kontrolünü geçen silik işaretler için fiziksel protokolde görsel tarama gerekir.
- Galeriden dosya yüklenebildiği için çekimin canlılığı ispatlanmaz. Fotoğraf yeniden sunumu, ekran, tarayıcı, fotokopi ve litografi gibi fiziksel kopyalar ayrı dayanıklılık deneyleri gerektirir.
- Yerel Hardhat tek düğümlüdür. Uygulama operatörüne ve yerel yedeklerin bütünlüğüne güvenilir. Ağ ve veritabanı ortak bir atomik işlem paylaşmaz. Bir zincir işlemi sonrasında yerel yazma kesilirse tutarsızlık denetimi işlemi kapatır. Kurtarma için kayıtları ve işlem günlüğünü beraber saklayın. [Yerel işletim sınırları](../docs/BLOCKCHAIN.md).
- Testte gerçek telefon optiği yerine Chromium’un test kamerası ve aygıt boyutu kullanıldı. Fiziksel baskı, telefon üzerindeki TLS sertifikası kurulumu ve ışık düzeneği ilk pilotta doğrulanacak.
