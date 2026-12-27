# Burada Yaşanır mı? · İBB veri envanteri
27 Aralık 2026 · [İBB Açık Veri Portalı](https://data.ibb.gov.tr/dataset/)

30 sayfadan 583 benzersiz veri seti bağlantısı toplandı. Bu belge adres karşılaştırması için seçilen 38 kaynağı içerir. Katalog taraması dosya, lisans veya servis testi içermez.

## Öncelikli deney
Kadıköy ve Üsküdar’da aynı mahalleden ikişer adres seç. Bir çiftin arasında büyük bir yol, diğerinde park girişi veya yokuş olsun. İstasyon, otobüs durağı, park ve kütüphane için en yakın yürünebilir girişi karşılaştır. Kuş uçuşu mesafeyi süreye çevirme. Yaya ağı eksikse süreyi boş bırak. Her sonuçta kaynak, dönem ve doğrulama durumu göster.

## Açıklaması incelenen kaynaklar
Tarih portal kaydının son güncellemesidir. Son sütun kullanım önerisini veya sınırlamayı gösterir.

| Kaynak | Kapsam | Kayıt tarihi | Kontrol |
|---|---|---|---|
| [Raylı sistem istasyonları](https://data.ibb.gov.tr/dataset/rayli-sistem-istasyon-noktalari-verisi) | Nokta | 06.11.2026 | Giriş ile istasyon merkezini ayır |
| [İETT durakları](https://data.ibb.gov.tr/dataset/iett-otobus-duraklari-verisi) | Vektör | 18.03.2026 | Yolun karşı tarafındaki durağı ayrı değerlendir |
| [Yeşil alanlar](https://data.ibb.gov.tr/dataset/kentsel-acik-ve-yesil-alanlar) | Tür, ad, ilçe, koordinat | 17.07.2025 | Halka açık parkları filtrele ve girişi doğrula |
| [Kütüphaneler](https://data.ibb.gov.tr/dataset/ibb-kutuphaneleri-lokasyon-calisma-gun-ve-saatleri) | Konum, gün, saat | 12.02.2026 | Akşam veya hafta sonu açık seçenekleri bul |
| [Şehir tuvaletleri](https://data.ibb.gov.tr/dataset/sehir-tuvaletleri-veri-seti) | Konum, durum, bakım odası | 06.11.2026 | Parkla birlikte aile profiline sun |
| [Bisiklet parkı](https://data.ibb.gov.tr/dataset/bisiklet-ve-mikromobilite-park-alanlari) | Konum | 04.11.2026 | İstasyona yakın park seçeneğini göster |
| [Semt pazarları](https://data.ibb.gov.tr/dataset/istanbul-ili-semt-pazarlari) | Adres, konum, gün | 12.02.2026 | 2025 yılı, yalnız balıkçı bulunanlar |
| [İBB lokasyonları](https://data.ibb.gov.tr/dataset/ibb-lokasyon-verileri) | Mahalle ve ilçe | 24.03.2026 | İdari eşleştirmede sınır geometrisini kontrol et |
| [Park Et Devam Et listesi](https://data.ibb.gov.tr/dataset/ispark-park-et-devam-et-otopark-listesi-web-servisi) | Otopark | 15.12.2026 | Listeyi detay servisiyle eşleştir |
| [Park Et Devam Et detayı](https://data.ibb.gov.tr/dataset/ispark-park-et-devam-et-otopark-detay-bilgileri-web-servisi) | Tek otopark | 17.12.2026 | Kapasite ve ücret alanlarını test et |
| [GTFS](https://data.ibb.gov.tr/dataset/public-transport-gtfs-data) | Hat ve sefer dosyaları | 12.03.2025 | Takvim geçerliliğini ve İETT kapsamını doğrula |
| [Gürültü](https://data.ibb.gov.tr/dataset/ibb-birlestirilmis-gurultu-haritalari) | 2024 stratejik haritası | 13.10.2025 | Katman formatını kontrol et, ev içi ölçüm gibi sunma |
| [Su kesintileri](https://data.ibb.gov.tr/dataset/istanbul-da-meydana-gelen-su-kesintileri) | Mahalle, ilçe | 13.02.2026 | 2022–23 ve 2023–24 dosyalarında mükerrer kayıtları ayır |
| [Bina analizi](https://data.ibb.gov.tr/dataset/mahalle-bazli-bina-analiz-verisi) | Mahalle | 13.11.2024 | 2016–17 altlığı ve 20 kat altı kapsamı, bina güvenliği çıkarılamaz |
| [Sağlık kuruluşları](https://data.ibb.gov.tr/dataset/istanbul-saglik-kurum-ve-kuruluslari-verisi) | Kurum | 07.04.2025 | Ücretli olduğu için portalda güncellenmeyecek, alternatif gerekli |
| [Yaşam kalitesi](https://data.ibb.gov.tr/dataset/34-dakika-istanbul-yasam-kalitesi-indeksi) | Endeks | 01.02.2024 | Bölgesel kıyas için çözünürlüğü doğrula |
| [Yürünebilirlik](https://data.ibb.gov.tr/dataset/34-dakika-istanbul-yurunebilirlik-indeksi) | Endeks | 01.02.2024 | Yaşam kalitesinin bileşeni, iki kez ağırlıklandırma |

## Başlıktan seçilen ek adaylar
Aşağıdaki alanların bulunup bulunmadığı örnek kayıtla sınanmalı.

| Kaynak | İlk kontrol |
|---|---|
| [İskele](https://data.ibb.gov.tr/dataset/deniz-ulasim-istasyonlari-vektor-verisi) | İskele girişi |
| [Deniz hatları](https://data.ibb.gov.tr/dataset/deniz-ulasim-hatlari-vektor-verisi) | İskele bağlantısı |
| [Raylı hatlar](https://data.ibb.gov.tr/dataset/rayli-ulasim-hatlari-vektor-verisi) | Aktarma ve hat kimliği |
| [İETT hatları](https://data.ibb.gov.tr/dataset/iett-hat-guzergahlari) | Durak kimliği ve yön |
| [Minibüs durakları](https://data.ibb.gov.tr/dataset/minibus-duraklari-verisi) | Aktif duraklar |
| [Yaya yolları](https://data.ibb.gov.tr/dataset/yayalastirilmis-yol-verisii) | Yaya ağı kapsamı |
| [Geçitler](https://data.ibb.gov.tr/dataset/gecitler-veri-seti) | Kot, merdiven ve bağlantı |
| [Bisiklet yolları](https://data.ibb.gov.tr/dataset/istanbul-bisiklet-yollari-verisi) | Ağ sürekliliği |
| [Kent lokantaları](https://data.ibb.gov.tr/dataset/kent-lokantalari-konumlari) | Açık şubeler |
| [Halk Ekmek](https://data.ibb.gov.tr/dataset/istanbul-halk-ekmek-bufe-konumlari-veri-seti) | Aktif büfeler |
| [Sosyal tesisler](https://data.ibb.gov.tr/dataset/sosyal-tesis-konumlari) | Giriş koşulları |
| [Kültür merkezleri](https://data.ibb.gov.tr/dataset/kultur-merkezleri-veri-seti) | Konum ve faal olma durumu |
| [Müzeler](https://data.ibb.gov.tr/dataset/ibb-muzeleri-lokasyon-calisma-gun-ve-saatleri) | Gün ve saat |
| [Şarj noktaları](https://data.ibb.gov.tr/dataset/elektrikli-arac-sarj-istasyonlari-verisi) | Kamuya açıklık |
| [İSPARK](https://data.ibb.gov.tr/dataset/ispark-otopark-listesi-web-servisi) | Park Et Devam Et ile tekrarlar |
| [Hava istasyonları](https://data.ibb.gov.tr/dataset/hava-kalitesi-istasyon-bilgileri-web-servisi) | İstasyon kimliği ve uzaklık |
| [Hava ölçümleri](https://data.ibb.gov.tr/dataset/hava-kalitesi-istasyon-olcum-sonuclari-web-servisi) | Dönem, eksik saatler ve ölçüm birimi |
| [Elektrik Asya](https://data.ibb.gov.tr/dataset/asya-bolgesi-plansiz-elektrik-kesintileri) | Geçmiş kapsamı |
| [Elektrik Avrupa](https://data.ibb.gov.tr/dataset/avrupa-bolgesi-plansiz-elektrik-kesintileri) | Geçmiş kapsamı |
| [Metro arızaları](https://data.ibb.gov.tr/dataset/metro-istanbul-arizali-ekipmanlarin-detay-bilgi-listesi) | Asansör, istasyon ve zaman bağlantısı |
| [Şehir haritası](https://data.ibb.gov.tr/dataset/sehir-haritasi-api) | Adres çözümleme desteği ve kota |

## Pilot kabul ölçütleri

- Her kaynak için indirme veya servis yanıtı, lisans, veri dönemi, koordinat sistemi ve tekil kimliği kaydet.
- Aynı tesisi birden fazla kaynaktan sayma. İsim benzerliğini mesafe ve kurum kimliğiyle denetle.
- 4 adres × 4 hedef türünün 16 sonucunu elle doğrula. Hatalı giriş, kapalı geçit ve mükerrer tesisleri raporla.
- Eksik veri ve doğrulanmış yokluğu ayrı göster. Mahalle istatistiğine bina düzeyinde anlam yükleme.
- Aynı mahalledeki iki ev için öneriyi değiştiren farkları kullanıcıya göster. Pilot doğrulanana kadar genel puanı yayımlama.

