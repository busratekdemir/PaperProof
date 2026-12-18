# PaperProof için olası sunum soruları

## Araştırma ve deney

**Tam olarak neyi doğruluyorsun?**  
Seçilen kaydın fiziksel yaprağıyla yeni fotoğrafın aynı kâğıda ait olup olmadığını sınayan bire bir bir karşılaştırma yapıyorum. Belgenin metni, imzası veya hukuki geçerliliği ayrı konular.

**Kâğıt dokusunu telefon gerçekten görebilir mi?**  
Telefon ölçeğinde gri seviye örüntüsü ölçüyorum. Tek tek selüloz liflerini çözebildiğimi iddia etmiyorum. Şablon ve kalite kapısı, aynı alanın tekrar çekilmesini ve ince doku sinyalinin görülebilmesini hedefliyor. Gerçek pilot bunun ne sıklıkla mümkün olduğunu gösterecek.

**Literatürde benzeri varken katkın ne?**  
Geçirgenlik, yüzey normalleri, mobil çekim ve baskısız alanı ayırma önceden çalışıldı. Bu projede aynı deneme dizisi üzerinde tek/dört bölge, güncellemesiz/kontrolsüz/kontrollü yöntem ve ayrı bileşen çıkarımları karşılaştırılabiliyor. İlk olma iddiası için yeterli sistematik tarama ve deney kanıtı henüz yok.

**50 fotoğraf pilot için yeterli mi?**  
Çekimin uygulanabilirliği, kalite sorunları ve protokol için başlangıç örneklemi. Bağımsız birim fotoğraf değil fiziksel kâğıt ailesi. On ayrı ailede varsayılan bölme 4/2/2/2 ve bağımsız testte iki aile kalır. Güvenilir hata genellemesi için daha çok bağımsız kâğıt gerekir.

**DEMO’da FAR ve FRR sıfırsa sistem kusursuz mu?**  
Her yöntemde yalnızca 8 eş ve 8 yabancı sentetik deneme var. Gözlenen oranlar 0/8 ve 0/8. D ile B arasında FRR’de azalma gözlenmedi. D’nin C’ye kıyasla bu koşudaki ortalama kayması 0,276’ya karşı 0,319. Bu sonuçlar sentetik akışın gözlemleri.

**Belirsiz denemeleri değerlendirmeye nasıl katıyorsun?**  
Hepsi paydada tutuluyor. Kabul edilmeyen eş denemeleri ihtiyatlı FRR’ye dahil. Ayrıca belirsiz ve düşük kalite oranları veriliyor. DEMO’da C’nin iki yabancı belirsizi kabul varsayılırsa FAR üst senaryosu 2/8, yani %25. Bu istatistiksel güven aralığı değildir.

**Neden ışık ve yıpranmayı bir pilotta ayrı ayrı ölçemiyorsun?**  
03 katlama ve 04 buruşturma sıralı ve birikimli. Tüm kâğıtlar aynı çekim düzenini izliyor. İleride temiz kontrol, ayrı bozulma grupları, dengelenmiş sıra ve farklı cihaz/oturumlarla etkiyi daha iyi ayırabilirim.

**Bildiri ile dergi makalesini neden ayırıyorsun?**  
İlk bildiri prototipi, pilot çekim uygulanabilirliğini, yöntem karşılaştırmasının düzenini ve hata örneklerini anlatabilir. Dergi çalışması için hata oranlarını daha hassas ölçen örneklem, bağımsız test ve önceden belirlenmiş başarı sınırları gerekiyor.

## Kod ve kararlar

**A, B, C ve D tam olarak ne yapıyor?**  
A karar için ilk kaydın sol üst bölgesini kullanır. B ilk kaydın dört bölgesini eşit toplar. C güncel referansta dört bölgeyi eşit kullanır ve adaptif deneyde kabul edilen sorguyla bütün bölge takımını yeniler. D güncel referansla kalite ve kararlılık ağırlıkları kullanır, yeterli ve sağlam bölgeleri seçerek günceller. Canlı uygulamada otomatik güncelleme yalnız D ile yapılır.

**Altı algoritma aynı şeyi mi ölçüyor?**  
LBP komşuluk dağılımını, Gabor yön ve dalga boyu yanıtlarını, ORB ve SIFT ayırt edici noktaları, NCC örtüşme ve ötelemeyi, FFT ise spektral deseni karşılaştırır. Her bölge için altı skor ortalanır. Ortak görüntü ve NCC hizalaması nedeniyle bağımsız kanıtlar sayılmazlar.

**AutoML’yi neden kullandın?**  
Belge kararında her bölgenin aynı güvenilirlikte olmasını varsaymamak için. Model netlik, kontrast, entropi, ışık homojenliği, doku varyansı, anahtar nokta sayısı, NCC, Gabor benzerliği, LBP uzaklığı ve ilk kayda göre kararlılıktan bir eşleşme skoru üretir. D bu skoru ağırlığında kullanır. Model olasılığının iyi kalibre edildiğine dair iddia yok.

**ExtraTrees neden seçildi? Üstün mü?**  
Üç adayın ayrı DEMO model seçim grubundaki ROC-AUC değeri eşitti. Kodun kararlı alfabetik eşitlik kuralı ExtraTrees’i seçti. Model seçiminde yalnız iki kâğıt kimliği bulunuyordu. Eşit skorlar model üstünlüğü göstermez.

**Bir yanlış kabul referansı bozabilir mi?**  
C’de kabul edilen görüntü tüm referansı değiştirir. D bu riski ilk kaydı değişmez tutarak, sorguyu ilk kayıtla da karşılaştırarak, yalnız güvenilir bölgeleri seçerek ve adayın kaymasını sınayarak azaltmayı hedefler. Uzun dönem etkisi gerçek veriyle ölçülecek.

**Kayma ile yanlış kabul aynı ölçü mü?**  
Kayma ilk ve güncel referans arasındaki ortalama bölge benzerliğinin birden çıkarılmasıdır. Yanlış kabul, yabancı sorgunun kabul edilmesidir. İyi bir güncelleme de kayma yaratabilir. Bu yüzden kayma, karar hataları ve güncelleme sayısı birlikte raporlanır.

**GERÇEK modunda ilk deneyi yapmadan neler gösterilebilir?**  
Kalite, belge kaydı, doku bölgeleri, benzerlik ve isteğe bağlı kayıt bütünlüğü gösterilebilir. GEÇERLİ görüntüde eşikler yoksa `INCONCLUSIVE`, kalite kapısı başarısızsa `LOW_IMAGE_QUALITY` çıkar. `VERIFIED` ve `REJECTED` için başarılı gerçek kalibrasyon gerekir.

**Kâğıt zaten SHA-256 ile doğrulanamaz mı?**  
Aynı kâğıdın iki fotoğrafı piksel piksel değişebilir ve dosya özetleri farklı çıkar. Bu nedenle fiziksel benzerlik doku üzerinden ölçülür. Piksel özeti mükerrer deney çekimlerini yakalamaya, saltlı Keccak-256 ise referans verisinin bütünlüğünü kontrol etmeye yarar.

**Zincir kullanmak zorunlu mu? Fotoğraf zincire gidiyor mu?**  
Zincir isteğe bağlı ve bu kurulumda yerel Hardhat. Doku referansı ve salt PostgreSQL’de kalır. Sözleşme saltlı özet, sürüm bilgisi ve kayıt durumunu tutar. Fiziksel doğrulama kararı görüntü katmanında oluşur. Ölçülen ek süre yerel bütünlük katmanına aittir.

**Eski fotoğrafı yeniden yüklersem veya fotokopi gösterirsem ne olur?**  
Uygulama kamera ve galeri yüklemesine izin veriyor. Fotoğrafın canlılığını ispatlamıyor. Fotokopi ve yeniden sunum için ayrı kontrol denemeleri gerekir. Mevcut sentetik sonuçlardan bu tür denemelere dayanıklılık çıkarılamaz.

**Sabah deney yetişmezse ne göstereceksin?**  
Varsa bir fiziksel yaprakla çekim kalitesini ve kayıt akışını gösteririm. Metrikleri yalnız açıkça DEMO olarak etiketlenmiş mevcut çalışmadan aktarırım. Gerçek pilot tablosunu boş bırakır, planı ve bir sonraki ölçümü anlatırım.
