# Burada Yaşanır mı? • Teknik fizibilite
27 Aralık 2026 • İstanbul • İlk sekiz kaynak

**Karar** — Haritada seçilen iki konumun yakın çevresini karşılaştıran bir pilot geliştirilebilir. Güncel sefer tahminleri ve toplam yaşam puanı beklemeli.

İBB kaynak sayfaları, yayımlanan veri sözlükleri ve iki canlı tablo önizlemesi incelendi. Tarihler kaynak sayfasındaki veri güncellemesini belirtir. Ham GeoJSON dosyalarının içeriği, API sürekliliği ve gerçek yaya rotaları henüz doğrulanmadı.

| Doğrudan kaynak | Biçim ve tarih | Bulgular ve uygulama kararı |
|---|---|---|
| [Raylı sistem](https://data.ibb.gov.tr/dataset/rayli-sistem-istasyon-noktalari-verisi/resource/3dc8203f-3613-48a8-85e9-24fffb7821ad) | GeoJSON 06.11.2026 | ISTASYON, PROJE_ADI, PROJE_ASAMA, HAT_TURU, MUDURLUK, X ve Y metin. X boylam, Y enlem. Geometriyle karşılaştır. İşletmede olduğu doğrulanmış kayıtları seç, aktarmaları tek istasyon altında grupla. |
| [Otobüs](https://data.ibb.gov.tr/dataset/iett-otobus-duraklari-verisi/resource/4f28ec8d-7c2d-477b-873d-d17ce5b5e3be) | GeoJSON 18.03.2026 | Durak kimliği, yön ve yol tarafını örnekle doğrula. Durak sayısından sıklık çıkarma. |
| [Yeşil alan](https://data.ibb.gov.tr/dataset/kentsel-acik-ve-yesil-alanlar/resource/41ddb7a6-6931-4176-9614-2c2892da5307) | GeoJSON 08.04.2025 | Ad, tür, ilçe ve koordinat açıklamada geçiyor. 17 Temmuz katalog güncellemesi. Refüjleri ve erişime kapalı alanları ayıkla. Giriş noktası yoksa yürüme süresi gösterme. |
| [Kütüphaneler](https://data.ibb.gov.tr/dataset/ibb-kutuphaneleri-lokasyon-calisma-gun-ve-saatleri/resource/2ee4476c-9984-43de-96de-7aeda4da9aee) | XLSX 12.02.2026 | Önizlemede 72 kayıt. Kutuphane Adi, Ilce Adi, Acilis Yili, Adres, Telefon, Calisma Saatleri, Calisma Gunleri. Koordinat yok. İlçe alanını kullan, adres metninde Kadıköy Sokak geçen bir kayıt Sultanbeyli’de. |
| [GTFS calendar](https://data.ibb.gov.tr/dataset/public-transport-gtfs-data/resource/c84ca913-29ac-4f15-87cd-076aef3dccd6) | CSV 13.03.2024 | 49 takvimin tümü geçmiş. En geç bitiş 31.12.2024. Güncel seyahat süresi hesabından çıkar. |
| [34 Dakika yaşam kalitesi](https://data.ibb.gov.tr/dataset/34-dakika-istanbul-yasam-kalitesi-indeksi/resource/a6266dec-e871-4aa6-85a6-1d5cbe019b8b) | GeoJSON 01.02.2024 | Geometri türü, alan büyüklüğü ve puan kolonu incelenene kadar referans olarak tut. |
| [Gündüz gürültüsü](https://data.ibb.gov.tr/dataset/ibb-birlestirilmis-gurultu-haritalari/resource/3ca195d9-81f5-4ad6-9f87-b91937c555a0) | GeoJSON 13.10.2025 | 55–65–75 katmanı. Geceyle kıyaslamak için aynı sınıf aralığında gündüz katmanını seç. |
| [Gece gürültüsü](https://data.ibb.gov.tr/dataset/ibb-birlestirilmis-gurultu-haritalari/resource/b513e4c8-c90c-4e23-99a7-5973a610be6f) | GeoJSON 08.09.2025 | 5 dB(A) aralıklar. Sınıf alanı ve örtüşmeler doğrulanınca bölgesel aralık göster. Kapsam dışında kalmayı sessizlik olarak yorumlama. |

## Pilot testleri

1. Kadıköy ve Üsküdar’da ikişer konum seç. Her çift aynı mahallede, biri ana yolun karşı tarafında veya farklı kotta olsun. Pilot haritada işaretleme ile başlar.
2. Dört konum için istasyon, durak, park ve kütüphane hedeflerinin en yakın adaylarını çıkar. Yaya ağı üzerinde gerçek girişlere rota hesapla. Uzaklık ile süreyi ayrı tut. Bağlantısız rotayı bilinmiyor olarak göster.
3. 16 sonucu elle kontrol et. Yanlış giriş, kapalı tesis, yön hatası ve çift sayımları kaydet. İki adresi ancak aynı kapsam ve ölçüm yöntemiyle kıyasla.
4. Kütüphane saatlerini sınamak için pazartesi 20.00 senaryosunu kullan. İBB tablosuna göre Moda İskelesi açık, Özgen Berkol Doğan kapalı olmalı. Tatil ve geçici kapanışlar bu testin dışında.
5. Yeni bir GTFS kaynağında hizmet tarihi, haftanın günü, takvim istisnaları ve trips ile service_id bağlantısını doğrula. Uygun sefer yoksa tahmin üretme.

## Kaynak gösterimi

[İBB Açık Veri Lisansı](https://data.ibb.gov.tr/license) kapsamındaki veriler ticari olarak uyarlanabilir ve başka bilgilerle birleştirilebilir. Sağlayıcının özel atfı varsa onu kullan. Kaynağı belirt ve mümkünse lisansa bağlantı ekle. Özel ifade yoksa lisansın öngördüğü metin aşağıdadır.

> Atıf 4.0 Uluslararası (CC BY 4.0) kapsamında lisanslanan kamu sektörü bilgilerini içerir.

Kişisel veriler ve üçüncü taraf hakları için ayrıca kapsam kontrolü yap. Dış rota ve adres hizmetlerinin koşullarını ayrı değerlendir.

