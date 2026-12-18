# Kâğıt dokusuyla fiziksel belge doğrulama

**Tarama tarihi 17 Aralık 2026.** Bu seçici inceleme, verilen üç başlangıç yayınıyla birlikte mobil görüntüleme, ışık, baskı maskeleme, referans güncelleme ve kayıt bütünlüğü çalışmalarını kapsar. Kaynaklar arasında ölçülen fiziksel nicelik, çekim sayısı ve hata paydası değişir. Bildirilen hata oranlarını doğrudan karşılaştırmak yanıltıcı olur.

## Işığın yönü ölçümü değiştirir

**Geçirilen ışık.** Toreini, Shahandashti ve Hao, kâğıdın arkasındaki ışığın oluşturduğu geçirgenlik desenini hizalayıp iki boyutlu Gabor süzgeçleriyle 2.048 bitlik bir koda dönüştürdü. Eşleşmeyi farklı bitlerin oranıyla değerlendirdiler. Yıpranma deneylerinde her koşul için on yapraktan önce ve sonra beşer görüntü topladılar. Buruşturmada %3,2 yanlış ret raporladılar. Dolayısıyla olağan çekimlerdeki başarıdan, uzun süreli kullanımda aynı başarının korunacağı sonucuna varılamaz. PaperProof'un ilk 50 fotoğrafı bu yıpranma deneyini tekrarlamaya yetmez. [Toreini, Shahandashti ve Hao, *Texture to the Rescue*, ACM TOPS 20(3), 2017](https://doi.org/10.1145/3092816) ve [yazar nüshası, özellikle yıpranma deneyleri](https://www.dcs.warwick.ac.uk/~fenghao/files/paperfingerprint.pdf).

**Yansıyan ışık.** Wong ve Wu, farklı bakış açılarındaki flaşlı telefon çekimlerinden kâğıt yüzeyine dik doğrultuların uzaysal dağılımını kestirdi. Bir doğrulama ölçümü birden fazla görüntüden oluşuyordu. Bu fiziksel modelin çıktısı, tek fotoğraftaki yerel parlaklık desenlerinden farklı bir ölçümdür. PaperProof'ta ışık türü başına ayrı başarı ve belirsizlik oranı vermek, ışık türü değişen çiftleri ayrıca incelemek gerekir. [Wong ve Wu, *Counterfeit Detection Based on Unclonable Feature of Paper Using Mobile Camera*, IEEE TIFS 12(8), 2017](https://doi.org/10.1109/TIFS.2017.2694404) ve [tam metin](https://ncsu-wong.org/docs/2017_TIFS_PufMobileCamera.pdf).

**Flaşsız ofis koşulları.** Datta, Wong ve Wu, iç mekân ışıklarını, yüzey normallerini ve görüntü işleme basamaklarını fizik tabanlı bir modelde birleştirdi. Üç tür gerçek kâğıtla ofis ortamında deney yaptı. Flaşsız çekimlerde aydınlatmanın geometrisi ve ikincil yansımalar sonuçları etkileyebilir. Pilot sırasında ışık koşullarının kaydedilmesi ve yüzey üzerindeki gölgelerin kalite denetiminde gösterilmesi bu nedenle önemlidir. PaperProof'un sentetik üreteci yazılımı sınar, fiziksel kalibrasyon gereksinimi sürer. [Datta, Wong ve Wu, *Enabling Paper-Based Surface Authentication via Digital Twin and Experimental Verification*, IEEE MIPR, 2024](https://ncsu-wong.org/docs/2024_MIPR_PufIndoorLightDigitalTwin.pdf).

## Aynı kâğıdı tanımak ve aynı baskıyı tanımak

Berchtold, Sütter ve Steinebach, boş ve basılı malzemelerde tek renkli alanların yerel düzensizliğinden ikili bir parmak izi elde etti. Dört dış işaret ölçüm alanının geometrisini belirliyordu. Çalışmada baskı sürecinin oluşturduğu değişkenlik de kimliğe katkı sağlayabilir. PaperProof'taki araştırma sorusu doğal kâğıt dokusuyla sınırlı olduğundan aynı baskılı desene sahip farklı yapraklar zorlayıcı bir kontrol grubudur. [Berchtold, Sütter ve Steinebach, *Fingerprinting Blank Paper and Printed Material by Smartphones*, Electronic Imaging, 2021](https://doi.org/10.2352/ISSN.2470-1173.2021.4.MWSF-298) ve [yayınevi tam metni](https://library.imaging.org/admin/apis/public/api/ist/website/downloadArticle/ei/33/4/art00009).

Cornett ve çalışma arkadaşları, QR kodun konumunu kullanıp basılı ön planı ve mürekkep sınırlarını maskeledi. Geriye kalan baskısız kâğıt alanını inceledi. Hizalama hatası, kullanılabilir alan ve çözünürlük üzerine deneyler sundu. Buradaki “arka plan” QR kodun içindeki boş kâğıttır. Masa veya çekim zemininin kimliğe katılması veri sızıntısı yaratır. PaperProof için yararlı negatif kontrollerden biri, aynı fiziksel şablon ve aynı zeminde farklı kâğıtları karşılaştırmaktır. İkincisi aynı kâğıdı şablonun başka bir kopyası ve farklı zeminle çekmektir. [Cornett ve ark., *PUF-Augmented QR*, IEEE MIPR, 2025](https://ncsu-wong.org/docs/2025_MIPR_QRPUF.pdf).

Sargeni ve çalışma arkadaşlarının 2026 tarihli çalışması, mürekkep püskürtme sırasında oluşan rastlantısal damlacık desenlerini ayrı bir fiziksel kimlik kaynağı olarak ele alır. Bu bulgu, basılı numara ve hizalama işaretlerini ölçüm bölgesinin dışında tutmak için ek gerekçe sunar. Aynı dosyadan basılan işaretler bile üretim izi taşıyabilir. [Sargeni ve ark., *Inkjet-Printed Physical Unclonable Functions For Secure Authentication*, Small, 2026](https://doi.org/10.1002/smll.202514908).

## Zaman içinde referansın güvenilirliği

Lovisotto, Eberz ve Martinovic, kabul edilen örneklerle kendiliğinden güncellenen yüz tanıma şablonlarının zamanla yanlış kimliğe yaklaşabildiğini gösterdi. Bu çalışma kâğıtta kayma büyüklüğü hakkında veri sağlamaz. PaperProof'a aktarılan araştırma fikri, ardışık güncellemelerin toplam etkisini ilk kayda göre ölçmektir. C ve D yöntemleri aynı zamansal sırayla denenmeli, ilk kayda uzaklık, güncelleme sayısı ve sonraki yanlış kabuller birlikte raporlanmalıdır. [Lovisotto, Eberz ve Martinovic, *Biometric Backdoors*, IEEE EuroS&P, 2020](https://conferences.computer.org/eurosp/pdfs/EuroSP2020-2psedXWK6U4prXdo7t91Gm/508700a184/508700a184.pdf).

Nakra, Rashid, Wong ve Wu, kâğıt tabanlı fiziksel kimlik doğrulamanın hem fiziksel hem sayısal işlem aşamalarında risk taşıdığını analiz etti. Bu kaynak bir ön baskıdır. Farklı yapraklardan elde edilen FAR, geçmiş bir fotoğrafın yeniden sunulmasına karşı dayanıklılığı tek başına ölçmez. Galeri yükleme olanağı bulunan bir sistemde canlı çekim garantisi ayrıca araştırılmalıdır. [Nakra ve ark., *Exposing Vulnerabilities in Counterfeit Prevention Systems Utilizing Physically Unclonable Surface Features*, arXiv, 2025](https://arxiv.org/abs/2512.09150).

## Kayıt bütünlüğü ile ölçüm hatasının ayrılması

Aniello ve çalışma arkadaşları fiziksel kimlikleri ve akıllı sözleşmeleri entegre devre tedarik zincirinde birlikte inceledi. PaperProof'un tek düğümlü yerel Ethereum ağı, bir konsorsiyumdaki bağımsız aktörlerin sağlayabileceği güven özelliklerini temsil etmez. Önerilen ablation deneyinde aynı referanslar ve eşleştirme kararları korunarak kayıt katmanının gecikmesi ve gas maliyeti ölçülür. Sözleşme, yanlış bir ilk kaydı veya kötü bir adaptif güncellemeyi fiziksel açıdan sınayamaz. [Aniello ve ark., *Anti-BlUFf*, International Journal of Information Security 20, 2021](https://doi.org/10.1007/s10207-020-00513-8).

## PaperProof'un sınanabilir katkısı

Bu kaynaklar kâğıt dokusunun, çoklu görüntülerin, bölge hizalamanın, baskı maskelemenin ve yıpranma deneylerinin öncüllerini gösteriyor. Önerilen katkı, aynı fiziksel yapraklarda şu ayrımları ölçmeye dayanır.

| Karşılaştırma | Sınanan etki | Yanıltıcı iyileşmeyi önleyen kontrol |
| --- | --- | --- |
| A ve B | Tek bölgedeki hasarın diğer bölgelerle telafisi | Aynı çekimler ve aynı veri ayrımı |
| Sabit ve kaliteye göre ağırlıklar | Yerel bozulmanın etkisi | Işık, hasar ve belirsiz sonuçları koşula göre ayırma |
| Öğrenilmiş ve kural tabanlı ağırlıklar | Bölge güvenilirliğini öğrenmenin katkısı | Aynı yaprağın tüm görüntülerini tek kümede tutma |
| B, C ve D | Zamanla değişime uyum ve kayma | Eşleştirilmiş çekim sırası, sabit ilk referans ve güncelleme kaydı |
| D ve ilk referans denetiminin çıkarıldığı sürüm | İlk referans kısıtının katkısı | Gecikmeli yanlış kabul ve yanlış ret takibi |
| Zincir açık ve kapalı | Kayıt maliyeti | Aynı sayısal yük ve eşleştirme sonucu |

Bu inceleme, benzer bir birleşimin literatürde bulunmadığını kanıtlamaz. Birincil hipotezi sınamak için kabul edilebilir FAR farkı test sonuçları görülmeden belirlenmeli, gerçek yapraklar üzerinde eşleştirilmiş farkların güven aralıkları hesaplanmalıdır. Yalnızca yanlış ret oranı düşerken belirsiz karar oranı yükselirse pratik kazanım sınırlı kalabilir.
