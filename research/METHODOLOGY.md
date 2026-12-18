# Yöntem

## Amaç ve gözlem birimi

Bir doğrulama denemesinde kullanıcı bir kayıt seçer. Sistem bu kayda ait ilk görüntüden üretilmiş doku referansını ve yürürlükteki sürümü yeni bir çekimle karşılaştırır. Temel soru, kontrollü güncellemenin fiziksel yıpranma sonrasında yanlış kabul oranını artırmadan yanlış ret oranını azaltıp azaltamayacağıdır. Bağımsız deney birimi fiziksel kâğıttır. Aynı yapraktan alınan dört bölge ve tekrarlı çekimler ilişkili ölçümlerdir.

Önerilen yöntem, telefonun çözebildiği ölçekteki gri seviye doku örüntüsünü kullanır. Tek tek selüloz liflerinin optik olarak ayırt edildiği, ölçülen örüntünün sadece liflerden kaynaklandığı veya kopyalanamaz olduğu varsayılmaz. Bu metin bir algoritma ve deney tanımıdır. Gerçek belge başarısı ölçmek için bağımsız fiziksel çekimler gerekir.

## Ölçek ve bölge seçimi

Ayrı bir A4 şablonun merkezinde 44 × 44 mm açıklık bulunur. ArUco `DICT_4X4_50` işaretlerinin kimlikleri tüm örneklerde aynıdır. Merkezleri, kâğıt merkezine göre milimetre cinsinden sırasıyla $(-30,-30)$, $(30,-30)$, $(30,30)$ ve $(-30,30)$ noktalarıdır. $y$ ekseni aşağı yönlüdür. Kenar uzunluğu 8 mm olan dört işaretin 16 köşesi alt piksel hassasiyetinde bulunur.

Görüntü noktası $p$ ile şablon noktası $x$ için homojen gösterimde $x \sim H p$ ilişkisi kullanılır. Perspektif dönüşümü tüm köşelerden kestirilir. Eksik, yinelenen veya ek işaret, 0,5 mm üzeri en büyük geri izdüşüm hatası ya da iki kattan fazla kenar ölçeği farkı çekimi geçersiz kılar. Düzlem yaklaşımı kâğıdın tümsek kaldığı durumlarda bozulabilir. İşaretlerin asıl görevi çerçeveyi bulmak ve ölçeği ölçmektir. İşaret kodu, dış zemin, kâğıt numarası ve dosya üst verileri doku verisine eklenmez.

Dönüşüm yalnızca ortadaki 38 × 38 mm alanı 12 piksel/mm çözünürlüğe getirir. Kesim kenarı ile bu alan arasında 3 mm tampon vardır. Bölge merkezleri $(-9,-9)$, $(9,-9)$, $(-9,9)$, $(9,9)$ konumlarındadır. Her bölge 16 × 16 mm, yani 192 × 192 pikseldir. Komşu kareler arasında 2 mm boşluk kalır. Bölge içeriğinde yalnızca boş kâğıt bulunmalıdır. Belirgin koyu çizgi veya renk değişimi saptandığında sistem görüntüyü eler. Soluk yazılar ve dokulu yabancı zeminler için elle kontrol gereklidir. Bu kısıt, basılı metin içeren alanlar hakkındaki genellemeleri sınırlar.

## Görüntü kalitesi ve ön işleme

Her bölgenin ham gri görüntüsü $I$ için $e$, 8 bitlik aralıkta 5 ve altında ya da 250 ve üzerinde kalan piksellerin oranıdır. $u$ aydınlatma homojenliğini, $b$ odak ayrıntısını, $v$ yüksek frekanslı doku genliğini gösterir. $G_\sigma$ Gauss filtresidir. $C$ alan ortalamasıyla elde edilen $6\times6$ aydınlatma ızgarasıdır.

$$
u=\max\left(0,1-\frac{\max C-\min C}{\max(1,\bar I)}\right),\quad
b=\mathrm{Var}\big(\nabla^2(G_{0.6}*I)\big),\quad
v=\mathrm{Std}(I-G_{2.5}*I).
$$

$$
q(I)=\left[(1-e)\,u\,\frac{b}{b+1}\,\frac{v}{v+1.5}\right]^{1/4}.
$$

Çekim kalitesi ayrıca 38 mm’lik alanın tümünde ölçülür. Ham çözünürlük 8 piksel/mm altındaysa, kırpılmış piksel oranı %1’i aşıyorsa, gri ortalama 32’nin altındaysa veya $u<0{,}55$ ise yeniden çekim istenir. Tüm alan veya dört bölgenin medyanı için $b<1$ ya da $v<1{,}5$ olması da yetersiz sayılır. Koyu leke ve renk denetimi için [yakalama koduna](../backend/paperproof/capture.py) bakılabilir. Bunlar 8 bit görüntüler için önceden tanımlı teknik çekim sınırlarıdır. Cihaza özgü klinik veya adli geçerlilikleri gösterilmemiştir. Pilot sırasında her ret nedeni kaydedilmeli, varsa değişiklikler bağımsız testten önce sabitlenmelidir.

Önce $N=\mathrm{clip}(128+4(I-G_7*I),0,255)$ ile aydınlatma değişimi bastırılır. Ardından yerel histogram eşitleme (CLAHE, sınır 1,8 ve 8 × 8 hücre), Gauss ile gürültü azaltma ($\sigma=0{,}65$) ve keskinleştirme ($1{,}5J-0{,}5G_2*J$) uygulanır. Sabit kareler son görüntüden kesilir. Referans, bu kayıpsız gri doku parçaları ile bölgesel ölçümleri içerir. Doku parçaları da hassas veridir ve erişimleri sınırlandırılmalıdır.

## Bölgesel hizalama ve altı ölçüt

Her bölgenin merkezindeki 152 × 152 piksellik referans yaması, yeni çekimde her eksende ±20 piksel içinde taranır. Sıfır ortalamalı normalize çapraz korelasyonu en büyük yapan öteleme $\hat\delta$ seçilir. Böylece şablonun yaklaşık 1,67 mm’ye kadar yatay ve dikey yerleştirme farkları araştırılabilir. Yerel dönme veya bükülmenin tamamının düzeldiği varsayılmaz.

| Ölçüt | Özellik ve benzerlik |
|---|---|
| NCC | En yüksek sıfır ortalamalı normalize çapraz korelasyonun pozitif kısmı. Sabit bir yama kalite kontrolüne takılmalıdır. |
| LBP | $P=8$, $R=1$ düzgün LBP kodları. Hizalı 8 × 8 piksel hücrelerin 10 kutulu histogramları birleştirilir. Toplamları bire ölçeklenen $p,q$ için $1-\lVert\sqrt p-\sqrt q\rVert_2/\sqrt2$ elde edilir. |
| Gabor | Dört yön, 4 ve 8 piksel dalga boyu, sıfır ortalamalı sekiz filtre. İki kat seyreltilip ötelemeye göre hizalanan imzalı yanıtlar arasında kosinüs benzerliğinin pozitif kısmı kullanılır. |
| ORB | İkili betimleyiciler arasında Hamming uzaklığı. En yakın komşunun uzaklığı ikinci komşunun 0,75 katından küçük ve konum farkının $\hat\delta$ ile uyuşmazlığı 4 pikselden az olmalıdır. |
| SIFT | Gerçek değerli betimleyiciler arasında Öklid uzaklığı. ORB ile aynı oran ve geometrik tutarlılık sınaması uygulanır. |
| FFT | Ortalama çıkarıldıktan sonra Hann penceresi, iki boyutlu Fourier dönüşümü ve logaritmik genlik uygulanır. Yerel spektral eğilim çıkarılır. Kalan haritalar arasında kosinüs benzerliğinin pozitif kısmı alınır. |

ORB ve SIFT için her hedef nokta en çok bir eşleşmede kullanılır. $m$ geçerli eşleşme, $n_1,n_2$ anahtar nokta sayıları olmak üzere benzerlik $2m/(n_1+n_2)$ olur. Eşleşme üretilemezse sıfır verilir. Yöntemler aynı bölge üzerinde çalışır. LBP, Gabor ve nokta eşleştirmesi NCC ile bulunan ötelemeden yararlandığı için altı ölçüt istatistiksel olarak bağımsız kabul edilemez. Her birinin skoru ve özellik çıkarma ile karşılaştırma süresi ayrı kaydedilir. Ortak dosya okuma ve düzleme dönüştürme maliyeti algoritma sürelerine katılmaz. NCC ile hizalama maliyeti NCC satırındadır. A–D gecikmeleri tüm doğrulama hattı için ayrıca hesaplanır.

Bölge $i$ için bu altı puanın aritmetik ortalaması $s_i(X,Y)$ ile gösterilir. Benzerlikler olasılık değildir. Isı haritası ise bölgesel toplam skordan ayrı olarak 17 × 17 komşuluklardaki yerel NCC’yi gösterir.

## Dört karşılaştırma

$R^0$ ilk kayıt, $R^t$ geçerli referans, $X_t$ yeni çekim olsun. $s_i=s_i(R^t,X_t)$ ve $S=\sum_i w_i s_i$ tanımlansın.

| Yöntem | Karşılaştırma | Güncelleme |
|---|---|---|
| A | $R^0$ ve yalnızca sol üst bölge, $w=(1,0,0,0)$ | Yok |
| B | $R^0$ ve dört eşit ağırlık | Yok |
| C | $R^t$ ve dört eşit ağırlık | Kabulde çekimin bütünü yeni referans olur |
| D | $R^t$, kalite, geçmiş kararlılığı, hasar göstergesi ve bölge modeli | İlk kayda bağlı, sürümlü ve bölge seçici |

C yalnızca deneylerde sürekli güncellenir. A tarafında karar yalnızca ilk kareyi kullanır. Uygulama görüntüleme ve karşılaştırma için diğer bölgelerin ölçülerini de çıkarır. A’nın çalışma süresi eniyilenmiş tek bölge uygulaması gibi yorumlanmamalıdır.

### Kontrollü yöntemin ağırlıkları

$h_i=s_i(R^0,R^t)$, $a_i=s_i(R^0,X_t)$ ve $d_t=1-\tfrac14\sum_i h_i$ olarak hesaplanır. Değişmeden saklanan bir karenin kendisine benzerliği 1’dir. $h_i$ geçmiş kararlılığının ilk sürüme göre anlık göstergesidir. Geçmiş skorların hareketli ortalaması kullanılmaz.

Bir dört elemanlı $z$ vektöründe $M(z)=\operatorname{medyan}(z)$, $D(z)=\operatorname{medyan}(|z-M(z)|)$ olsun. $z_i < M(z)-3\cdot1{,}4826D(z)$ olduğunda alt uçta aykırı değer saptanır. Hem $s$ hem de NCC vektöründe bu koşulu sağlayan bölgede $b_i=1$ alınır. Bu gösterge olası bölgesel bozulmayı işaretler. Kat izi teşhisi iddiası taşımaz. Tüm kareyi etkileyen veya birden çok bölgeye yayılan hasar gözden kaçabilir.

AutoGluon modelinin ürettiği eş olma puanı $p_i$ olsun. Model girmezse veya tüm kullanılabilir bölgelerde sıfır dönerse ağırlıklandırma için $p_i=1$ kullanılır. Model puanının iyi kalibre edilmiş olasılık olduğu varsayılmaz.

$$
v_i = (1-b_i)\sqrt{q(R_i^t)q(X_{t,i})}\, h_i p_i,\qquad
w_i = \frac{v_i}{\sum_j v_j}.
$$

Hiçbir kullanılabilir ağırlık kalmazsa karar `LOW_IMAGE_QUALITY` olur. Eğitim girdileri Laplasyen varyansı, ham gri değerlerin yerel standart sapması, gri düzey entropisi, homojenlik, ORB ve SIFT toplam nokta sayısı, yüksek frekans bileşeninin varyansı, hizalama NCC değeri, Gabor benzerliği, LBP Hellinger uzaklığı ve $h_i$ ile sınırlıdır. Etiket gerçek eş denemesinden gelir. Bölgesel hasarı insan eliyle işaretleyen bir eğitim etiketi kullanılmaz.

Eğitim, model seçimi, eşik kalibrasyonu ve test için önce fiziksel kâğıt aileleri ayrılır. Çiftler yalnızca ilgili bölüm içinde üretilir. Eğitim ve model seçiminde tarihçe için daha önceki geçerli gerçek eşler kullanılabilir. Testte sistem sadece önceki kendi kararlarından güncelleme yapar. Test yaprağının sıfırıncı görüntüsü yalnızca kendi kayıt referansını oluşturur. Veri ayrımından sonra test üzerinde model veya eşik seçilmez.

### Karar ve güncelleme

Her yöntem ve çıkarma deneyi için kalibrasyon bölümündeki geçerli gerçek eş skorlarının en küçüğü $l$, farklı kâğıt skorlarının en büyüğü $h$ olsun. $l>h$ ise ret sınırı $T_r=h$, kabul sınırı $T_a=(h+l)/2$ olur. Örtüşme varsa $T_r$, $l$ değerinden bir kayan nokta adımı aşağıda, $T_a$ ise $h$ değerinden bir adım yukarıdadır. Gözlenen yabancı skorun üstüne çıkmak, yeni veride sıfır yanlış kabul garantisi sağlamaz. Hiçbir kalibre edilmiş yöntem gerçek ve DEMO arasında paylaşılmaz.

Güncelleme sınırı $T_u$, gerçek eş skorlarının medyanı ile $T_a$ değerinin büyüğüdür. Kayma üst sınırı $d_{\max}$, gerçek eşlerin ilk kayda uzaklıklarının 0,95 niceliğidir. Kalibrasyon sırasında referans değişimi kapalıdır. Uzun zaman dizisinde bu sınırın etkisi ayrıca sınanmalıdır. Geçersiz kalite, kalibrasyon skorundan önce değerlendirilir. Kalibrasyonda iki sınıfın da geçerli çekimleri yoksa deney durur. Uygulamada kalibrasyon yoksa kaliteli görüntüde bile `INCONCLUSIVE` verilir.

Aşağıdaki sözde kod D yönteminin canlı akışını özetler.

```text
girdi R0, Rt, X, kalibrasyon
eğer kalite yetersizse LOW_IMAGE_QUALITY döndür
s, h, a, hasar, w, S ve geçerli kaymayı hesapla
eğer kalibrasyon yoksa INCONCLUSIVE döndür
eğer S ≤ Tr ise REJECTED döndür
eğer S < Ta ise INCONCLUSIVE döndür
eğer d_t > d_max veya ortalama(a) ≤ Tr ise INCONCLUSIVE döndür
eğer güncelleme açık ve S ≥ Tu ise
    aday ← Rt kopyası
    her i için
        eğer w_i > 0 ve hasar_i = 0 ve s_i ≥ Ta ise
            aday_i ← X_i
    yeni_kayma ← 1 − ortalama(benzerlik(R0_i, aday_i))
    eğer aday farklı ve yeni_kayma ≤ d_max ise
        bütünlüğü denetle ve adayı yeni sürüm olarak ekle
VERIFIED döndür
```

Güncelleme engellendiğinde geçerli kabul korunabilir. Bir önceki sürüm üzerine yazılmaz. Geri yükleme de yeni bir sürüm oluşturur. İlk ve güncel referanslar geçerli sürüm sırası ve taahhütle denetlenir. Rastgele tuzlanmış Keccak-256 taahhüdü referans bütünlüğüyle ilgilidir. Fotoğrafın SHA-256 özeti eşleştirme girdisi değildir. Fotoğrafın yeniden sunulması gibi saldırılar için bu deney tek başına canlılık kanıtı sağlamaz.

## Deneyin yorumlanması

A–B karşılaştırması bölge sayısını, B–C kontrolsüz güncellemeyi inceler. D’den sırasıyla kalite ağırlığı ve hasar ağırlık maskesi, AutoML katsayısı, güncelleme veya ilk referans koruması çıkarılır. Kalite çıkarımında güvensiz bölgeyi güncellememe kuralı sürer. Koruma çıkarımında $h_i$ yerine 1 kullanılır ve kayma sınaması kapatılır. Kayma yine raporlanır. Blokzincir ek yükü ayrı eşleştirilmiş süre ve gas ölçümleriyle incelenir. Çekim kalitesi, karar verilemeyen denemeler ve başarısız edinimler raporda görünür tutulmalıdır.

Bu tasarımın temel ödünleşimi, belirsizliği ve yanlış retleri artırabilecek koruma kuralları ile hatalı referans kaymasını azaltma isteği arasındadır. Sonuçlar fiziksel kâğıt bazlı örnekleme, eşleştirilmiş farklar, belirsizlik oranı ve önceden belirlenmiş kabul edilebilir FAR artışı birlikte değerlendirilerek yorumlanmalıdır. Pilot veri üzerinde sınırlar değişirse bağımsız genişletilmiş değerlendirme yeni yapraklarla yapılmalıdır.
