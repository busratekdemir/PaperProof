# PaperProof sunum konuşma metni

Her başlık, PowerPoint’teki aynı numaralı slayta karşılık gelir. Konuşmacı görünümünde aynı notların kısa paragrafları yer alır. Uzunluğu prova sırasında ayarla.

- **Canlı gösteri** için kalibrasyon, belge kaydı ve doğrulama ekranlarını önceden aç. Tek gerçek kâğıtla akışı göstermek mümkündür.
- **Gerçek pilot biterse** 18. slaytın durumunu, fiziksel kâğıt ve test kimliği sayısını, deneme paydalarını ve B/D tablosunu gerçek rapordan doldur.
- **Gerçek pilot yetişmezse** 18. slaytta planı göster. 16 ve 17. slaytlardaki sonuçların sentetik olduğunu sözlü olarak da belirt.
- **İlk geçiş** için 3. slaytta soruyu net söyle. 10. slaytta A–D karşılaştırmasını, 16–18. slaytlarda eldeki kanıtın sınırını vurgula.

## 01. PaperProof

Elimde aynı metni taşıyan iki yaprak olduğunu düşünelim. Bunların aynı fiziksel kâğıt olduğunu nasıl sınarız? PaperProof, telefonla tekrar çekilebilen yerel kâğıt dokusunu kullanarak bu soruya yanıt arıyor.

Bugün çalışan sistemi, sentetik DEMO koşusunun bize ne gösterdiğini ve ilk gerçek pilotu nasıl yürüteceğimizi anlatacağım.

## 02. İçindekiler

Sunumu dört bölümde ilerleteceğim. Önce neyi ölçmek istediğimi ve benzer çalışmaları anlatacağım. Sonra görüntünün nasıl işlendiğini, dört yöntemi ve sistemin güven kontrollerini göstereceğim.

Son bölümde sentetik sonuçları ayrı değerlendireceğim. Gerçek pilot tamamlanırsa ölçümleri kendine ait tabloda göstereceğim. Kapanışta da pilot bildiriyle dergi çalışmasının kapsamını ayıracağım.

## 03. Aynı içerik, farklı fiziksel yaprak

Belge metnini veya baskıyı kopyalamak mümkün. Proje, bana gösterilen yaprağın daha önce kaydettiğim yaprakla eşleşip eşleşmediğini soruyor. Kullanılan doku, telefon kamerasının çözebildiği ölçekteki gri seviye örüntü.

Temel araştırma sorum, katlanmış veya buruşturulmuş kâğıtlarda kontrollü D yönteminin sabit dört bölgeli B’ye göre yanlış retleri azaltıp azaltmadığı. Bunu, yanlış kabul oranındaki farkı da ölçerek değerlendireceğim.

## 04. Literatürde kâğıt nasıl tanınıyor?

Toreini ve arkadaşları kâğıdın içinden geçen ışığın görünür kıldığı örüntüleri Gabor filtreleriyle kodluyor. Wong ve Wu ise mobil flaşlı görüntülerden yüzey normallerini tahmin ediyor. Birinde geçirgenlik deseni, diğerinde yüzey geometrisi öne çıkıyor.

Berchtold ve arkadaşları boş ya da baskılı kâğıttaki yerel değişimleri telefonla ölçüyor. Cornett ve arkadaşları basılı QR’ı hizalamada kullanıp baskısız kâğıt alanına odaklanıyor. Bu çalışmaların cihazları, koşulları ve hata paydaları farklı, bu yüzden başarı oranlarını doğrudan karşılaştırmıyorum.

## 05. PaperProof hangi katkıyı sınayacak?

Literatürde kâğıt dokusuna, hizalamaya ve kontrollü aydınlatmaya dayanan yöntemler var. Projenin sınanabilir katkısı, aynı çekim dizisinde tek bölgeyi, dört sabit bölgeyi ve iki farklı güncelleme biçimini karşılaştırmak.

Kalite ağırlığı, AutoML ve ilk referans korumasını ayrı ayrı çıkararak hangi bileşenin hangi koşulda etkili olduğuna bakabiliyorum. Blokzincir maliyetini de aynı dijital referans üzerinden ayrıca ölçüyorum. Bu birleşimin literatürde bir ilk olduğunu iddia etmiyorum.

## 06. Sistem mimarisi ve veri akışı

React arayüzü fotoğrafı FastAPI’ye gönderir. OpenCV önce kalite ve perspektif işini yapar, sonra dört bölgeyi karşılaştırmaya hazırlar. Karar katmanı A–D yöntemlerini çalıştırır ve gerçek modda kendi eşik dosyasını kullanır.

Burada iki yol var. Operasyonel belge kaydı PostgreSQL’e, seçilirse özet de yerel zincire gider. Deney Yönetimi ise etiketli çekimleri araştırma veri setine ekler. Bu iki akışın saklama biçimi ve amacı farklı. Deney başarılı olursa moduna ait modeli ve eşikleri yayınlar.

## 07. Şablondan dört doku bölgesine

A4 şablonu gerçek boyutta yazdırıp cetvel çizgisini ölçüyorum. Ortadaki 44 milimetrelik kare pencereyi kesiyorum. Her çekimde dört işaret tam görünüyor ve kâğıdın aynı yüzüne bakıyorum.

ArUco köşeleri perspektifi düzeltmede kullanılıyor. İçerideki dört 16 milimetrelik bölgenin dokusuna geçmeden önce ölçek, netlik, aydınlatma ve doku görünürlüğü denetleniyor. Sağdaki dört bölgeyi uygulama bir sentetik fotoğraftan gerçekten çıkardı.

## 08. Doku ve hizalama: LBP, Gabor, NCC

LBP, bir pikseli komşularıyla karşılaştırıp dokudaki küçük açık-koyu düzenlerini sayar. Kod, hizalı hücrelerin histogramlarını karşılaştırır. Gabor belirli açı ve dalga boyundaki ince çizgilerin ne kadar güçlü olduğunu ölçer.

NCC’de bir doku parçasını diğer görüntünün üzerinde küçük adımlarla kaydırıyorum. En iyi örtüşme hem bir benzerlik puanı hem de diğer ölçütlerin yararlandığı ötelemeyi veriyor. Görüntüdeki ısı haritası yerel NCC’yi gösteriyor, belgenin nihai kararı ayrı hesaplanıyor.

## 09. Noktalar ve frekans: ORB, SIFT, FFT

ORB ikili betimleyicilerle çalışır, bitleri Hamming uzaklığı ile karşılaştırır. SIFT ölçek uzayında ayırt edici noktalar bulur ve gerçek değerli betimleyicileri Öklid uzaklığı ile eşler. Kod her ikisinde de yakın komşu oranını ve NCC ötelemesine uygunluğu denetler.

FFT, bir parçadaki parlaklık değişimlerini frekans düzlemine taşır. PaperProof merkezlenmiş, Hann pencereli logaritmik genlik haritalarını karşılaştırır. Her bölgedeki altı puan ortalanır. Bunlar aynı görüntüden çıktığı ve hizalamayı paylaştığı için birbirinden bağımsız ölçümler olarak yorumlanmaz.

## 10. A, B, C ve D nerede ayrılıyor?

A, ilk referansın yalnız sol üst bölgesini kullanır. Diğer bölgeler tanılama için yine hesaplanabilir. B aynı ilk referansın dört bölgesini 0,25’er ağırlıkla toplar. İkisi de referansı güncellemez.

C güncel referanstan dört eşit ağırlıklı skor çıkarır. Adaptif deneyde doğrulanan sorgunun dört bölgesini birden yeni referans olarak önerir. D de güncel referansla çalışır, ancak kalite, hasar göstergesi, ilk kayda göre kararlılık ve varsa AutoML ile bölge ağırlıklarını değiştirir. Canlı doğrulamada otomatik sürüm önerebilen tek yöntem D.

## 11. AutoML ne öğreniyor?

AutoGluon’a görüntünün kendisini veya kâğıt numarasını vermiyorum. Her bölge için beş çekim ve beş ilişki ölçümü, toplam on sayısal girdi kullanıyorum. Etiket de sorgu ile iddia edilen referansın gerçekten aynı kâğıttan gelip gelmediğine dayanıyor. İnsan tarafından işaretlenmiş bir bölgesel hasar etiketi yok.

Model her bölgeye eşleşme sınıfı için bir olasılık skoru veriyor. D bunu ağırlığına çarpan olarak ekliyor. Belge kararını skor eşikleri ve ilk referans denetimi veriyor. DEMO’da ExtraTrees, KNeighbors ve RandomForest eşit seçim ROC-AUC puanı aldı, alfabetik eşitlik kuralı ExtraTrees’i seçti. Göreli model üstünlüğü ya da olasılık kalibrasyonu bu küçük deneyle gösterilmedi.

## 12. Adaptif sürüm nasıl oluşuyor?

Kabul eşiği aşıldığında her zaman güncelleme yapmıyorum. Yeni sürümü değerlendirmek için birleşik skorun en az kabul eşiği kadar yüksek olan güncelleme eşiğine de ulaşması gerekiyor.

Adayı hazırlarken mevcut sürümün kopyasını alıyorum. Ağırlığı kalan, hasarlı sayılmayan ve bölge skoru kabul eşiğine ulaşan parçaları yeni çekimden alıyorum. Diğer parçalar korunuyor. Yeni adayın ilk referansa göre kayması uygunsa ve içerik değiştiyse yeni sürüm ekleniyor. Geri yükleme de geçmişi silmeden yeni bir sürüm oluşturuyor.

## 13. Kayma ilk referansa göre ölçülür

Bir güncelleme diğerinin üzerine eklenirken, geçerli sürüm zamanla ilk fotoğraftan uzaklaşabilir. Dört bölgedeki ilk kayda benzerliğin ortalamasını birden çıkararak kaymayı ölçüyorum. Aynı bölgeler bozulmadan korunuyorsa değer sıfır.

D iki ayrı noktada frene basabiliyor. Mevcut sürüm sınırı aşmışsa ya da sorgunun ilk kayıtla ortalama benzerliği ret eşiğinde veya altındaysa doğrulama belirsiz olur. Güncelleme adayı hazırlanırsa adayın kayması yeniden ölçülür. Üst sınır yalnız eşik kalibrasyonundaki geçerli aynı-kâğıt denemelerinden hesaplanır ve gerçek veri gelmeden bu davranışın uzun dönem etkisini bilmiyoruz.

## 14. Blokzincir hangi veriyi koruyor?

PostgreSQL’de doku parçaları, rastgele salt ve referans geçmişi saklanıyor. Standartlaştırılmış referans ve 32 baytlık salt ile Keccak-256 özeti hesaplanıp yerel Hardhat sözleşmesine yazılıyor. Zincire fotoğraf veya doku verisi gitmiyor.

Denetimde ilk ve güncel özet, sürüm geçmişi ve iptal durumu karşılaştırılıyor. Yerel kayıt tutarsızsa işlem duruyor. Bu, kaydın bütünlüğüne dair bir kontrol. Fiziksel eşleşmenin dayanağı görüntü kararı. Yerel zincir ölçümünde yöntem başına 20 eşleştirilmiş tekrar var ve görüntü işleme süreye dahil edilmiyor.

## 15. Pilot deney nasıl yürütülecek?

On ayrı kâğıdın her birini beş defa çekeceğim. İlk çekim temiz referans, ikinci temiz tekrar. Üçüncü yansıyan ışık, dördüncü katlama, beşinci buruşturma sonrası. Her seferinde telefonu ve sayfayı yeniden konumlandıracağım.

Eğitimden önce kâğıt aileleri dört parçaya ayrılıyor. On bağımsız ailede mevcut kod 4, 2, 2 ve 2 kimlik ayırıyor. Her yöntemde aynı deneme sırasıyla aynı ve farklı yapraklar karşılaştırılıyor. Koşulların sabit sırası ve iki test yaprağı nedeniyle ana hedefimiz pilot uygulanabilirlik ve hata örneklerini görmek.

## 16. DEMO’da dört yöntemin kararları

Bu tablo 10 sentetik kimlikten gelen, testte iki kimliğin kaldığı çalışmanın sonuçları. Yöntem başına 8 aynı-kâğıt ve 8 farklı-kâğıt denemesi var. Dört yöntemde de bu örnekte gözlenen yanlış kabul ve ihtiyatlı yanlış ret sayısı sıfır.

C iki farklı-kâğıt denemesinde belirsiz kaldı. Onları paydadan çıkarmadık. İkisi birden kabul varsayılırsa C’nin iyimser olmayan yanlış kabul sınırı 2/8 olur. B ile D arasında yanlış ret farkı gözlenmediği için D’nin bu konuda fayda sağladığını söyleyemem. Eşleştirilmiş bootstrap iki kâğıtla daralabiliyor.

## 17. DEMO’da süre ve kayma

Soldaki grafikte her tekil yöntemin özellik çıkarma ve karşılaştırma süresini milisaniye cinsinden görüyoruz. Dosya okuma ve düzlemleştirme dışarıda, ortak hizalama NCC’ye yazılıyor. Bu süreler bugünkü yerel koşuya ait.

Sağda C ve D’nin ortalama referans kayması var. C sekiz, D dört kez güncellendi. D’den kalite ağırlığı çıkarılınca kayma 0,303’e çıktı. Bu gözlemler algoritmanın yazılımda öngörülen yönde davranabildiğine örnek, gerçek kâğıt, uzun dönem ya da istatistiksel üstünlük kanıtı değil.

## 18. Gerçek pilot sonuçları

Pilot sunumdan önce tamamlanmadıysa bu slaydı olduğu gibi gösterebilirim. Hedef 10 fiziksel kâğıt ve 50 fotoğraf, ölçülmüş bir sayı değil. Mevcut DEMO slaytları ile devam edeceğim.

Pilot tamamlanırsa yalnız reports/real/summary.json ve aynı koşunun methods.csv dosyalarından kâğıt sayısını, test kimliklerini, deneme paydalarını ve B/D satırını aktarırım. Kalite veya veri yüzünden çalışma durduysa bunu açıkça söylerim. Az sayıdaki bağımsız yaprakla bir genelleme yapmam.

## 19. Sonuç ve sınırlılıklar

DEMO, kayıttan rapora kadar zincirin çalıştığını ve C ile D’nin farklı güncelleme davranışlarını gözlemleyebildiğimizi gösterdi. Gerçek kâğıtta yanlış kabul, yanlış ret veya uzun dönem kayma için henüz sonuç yok.

İki bağımsız test kimliği, birçok deneme olsa da küçük bir örneklemdir. Kamera, ışık, yüzeyin kıvrılması ve kâğıt türü bir arada değişirse etkinin kaynağını ayırmak güç. Galeriye açık sistem fotoğrafın canlı çekildiğini de doğrulamaz. Bunlar bir sonraki deneyin hangi kontrolleri gerektirdiğini belirliyor.

## 20. Pilot bildiriden dergi çalışmasına

İlk bildiri için 10 kâğıtlık pilotu, çekim uygulanabilirliği, örnek hata durumları ve ölçüm protokolü olarak konumlandırmayı öneriyorum. 50 fotoğraf bağımsız 50 yaprak anlamına gelmiyor.

Genişletilmiş çalışma için en az 100 yaprağı hedefliyoruz ve nihai sayıyı hedef yanlış kabul sınırı ile önceden tanımlayacağız. Farklı üretim partileri, telefonlar, günler ve kontrollü yıpranma kolları olmalı. Sınırlar dondurulduktan sonra bağımsız testte D–B farklarını kâğıt bazlı güven aralıklarıyla raporlamak, dergi çalışmasının temelini oluşturacak.

## 21. Kaynakça

Önceki çalışmalar PaperProof’taki görüntüleme, hizalama ve kayıt bütünlüğü kararlarına dayanak sağlıyor. Bugün gösterdiğim sayısal değerler proje raporlarından geliyor. Farklı makalelerin başarı oranlarını aynı koşulmuş gibi karşılaştırmadım.

Doku algoritmalarının ve AutoGluon’un yöntem kaynakları da bildiri taslağının kaynakçasında [7]–[13] olarak yer alıyor. Sorunuz varsa deney tasarımından veya uygulamadan devam edebiliriz.
