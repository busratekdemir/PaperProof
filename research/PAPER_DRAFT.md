# Fiziksel Belge Doğrulamasında Kâğıt Lif Dokusuna Dayalı, Blokzincir Destekli ve Adaptif Referans Güncelleme Mekanizması

*Blockchain-Assisted Physical Document Authentication Using Paper Fiber Texture and Adaptive Reference Updating*

## Özet

[Akademik özet](ACADEMIC_ABSTRACT.md). Gerçek deney tamamlandığında koşul ve yöntem bazında ampirik sonuçlar eklenecek.

## Giriş

Fiziksel sayfaya özgü bir işaret, sayfanın içeriği aynı şekilde çoğaltıldığında bile belge doğrulamaya katkı sağlayabilir. Kâğıttaki yerel doku, gündelik bir telefonla ve kontrollü bir hizalama düzeniyle incelenebilir. Zaman içinde oluşan fiziksel değişimler, aynı sayfanın ilk örneğine olan benzerliğini düşürebilir. Bu çalışma, bu değişimi göz önüne alan dört bölgeli ve sürümlü bir doğrulama düzeni önerir.

## Literatür taraması

Geçirilen ışık altında doku kodlama, yansıyan ışıkta yüzey normali kestirimi ve telefonla boş veya basılı kâğıt tanıma farklı fiziksel sinyaller kullanır. Daha yeni çalışmalar, ışık geometrisinin denetlenmesini ve basılı alanların maskelenmesini araştırır. PaperProof, boş bölgelerin ölçümüne ve yıpranma altında sürümlü uyarlamanın etkisine odaklanır. [Seçici literatür taraması](LITERATURE_REVIEW.md).

## Problem tanımı

Amaç, sabit çok bölgeli yaklaşımın yanlış ret oranını, yanlış kabul riskini yükseltmeden azaltmaktır. Fiziksel kimlik ile kayıt bütünlüğü ayrı sınanır. [Araştırma sorusu ve karşılaştırmalar](RESEARCH_QUESTION.md).

## Önerilen yöntem

Her çekim düzlemsel olarak hizalanır. Dört bölge, altı tanımlayıcı ailesiyle karşılaştırılır. D yöntemi, yerel kalite ve AutoML olasılıklarını, ilk referansa yakınlığı ve olası hasarı birlikte değerlendirir. Eşleşme eşiği ve güncelleme koşulu ayrı kalibre edilir. [Denklemler ve sözde kod](METHODOLOGY.md).

## Sistem mimarisi

Yerel istemci ve API çekim kalitesi ile karar gerekçesini gösterir. PostgreSQL sürümleri, yerel Ethereum sözleşmesi referans özetlerini tutar. [Mimari ve veri akışı](ARCHITECTURE.md).

## Deneysel tasarım

10 × 5 çekimli pilot, oturum ve ışık koşullarındaki çekim kalitesini değerlendirir. Genişletilmiş protokol en az 100 kâğıt içerir. Model, tuning, eşik ve test grupları fiziksel kimlik seviyesinde ayrılır. Önceden belirlenmiş FAR, FRR, belirsizlik ve kayma ölçütleri aynı kâğıtlar üzerindeki yöntemler arasında karşılaştırılır. [Deney protokolü](EXPERIMENT_PROTOCOL.md).

## Bulgular

### Gerçek pilot

### Genişletilmiş gerçek deney

### Yazılımın sentetik denetimi

Sentetik DEMO bulguları ve ayrı yerel zincir ölçümü [sonuç kaydında](RESULTS.md) sunulur.

## Tartışma

Fiziksel deney sonucunda uyarlamanın yıpranmaya göre katkısı, yanlış kabuller, düşük kalite, referans kayması ve cihazlar arası farklar ele alınacak. [Bilinen sınırlılıklar](LIMITATIONS.md).

## Sonuç

## Kaynakça

- Toreini, Shahandashti ve Hao (2017). [Texture to the Rescue](https://doi.org/10.1145/3092816).
- Wong ve Wu (2017). [Counterfeit Detection Based on Unclonable Feature of Paper Using Mobile Camera](https://doi.org/10.1109/TIFS.2017.2694404).
- Berchtold, Sütter ve Steinebach (2021). [Fingerprinting Blank Paper and Printed Material by Smartphones](https://doi.org/10.2352/ISSN.2470-1173.2021.4.MWSF-298).
- Datta, Wong ve Wu (2024). [Enabling Paper-Based Surface Authentication via Digital Twin and Experimental Verification](https://ncsu-wong.org/docs/2024_MIPR_PufIndoorLightDigitalTwin.pdf).
- Cornett ve arkadaşları (2025). [PUF-Augmented QR](https://ncsu-wong.org/docs/2025_MIPR_QRPUF.pdf).
