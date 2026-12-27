# Burada Yaşanır mı? | Teknik mimari
Faz 7 · v0.1 · 27 Aralık 2026 · Tasarım önerisi

**Hedef** — Kadıköy ve Üsküdar’da doğrulanan bölgelerde bir veya iki evin karşılaştırılması. Kullanıcı aynı veriyi farklı önceliklerle yeniden değerlendirebilmeli. Öneri değiştiğinde sebebi izlenebilmeli.

## 1. Dağıtım ve sorumluluklar

Tek depo ve bir Python uygulaması öneriyorum. HTTP istekleri ve zamanlanmış işler ayrı süreçlerde aynı modeli kullanır. Pilot için Docker Compose yeterli bir başlangıç. İlk kapasite ölçümü öncesinde sunucu boyutu taahhüt edilmez.

| Bileşen | Sorumluluk | Arıza durumunda |
|---|---|---|
| Next.js, TypeScript, MapLibre | Arama, giriş düzeltme, iki sütunlu sonuç, erişilebilir liste, cihazdaki favoriler | Harita açılmazsa liste ve adres seçimi korunur |
| FastAPI, Pydantic | Girdi, kapsama kontrolü, paralel ölçüm, skor ve açıklama | Tek kaynak hatası kısmi yanıt üretir |
| PostgreSQL, PostGIS | Sürümlü kaynaklar, uygun girişler, gürültü geometrileri, pilot alanı | Etkin kesit okunamazsa 503 |
| Valhalla | Yaya matrisi, rota geometrisi, rutinlerin iki yönü | Süre bilinmiyor, kuş uçuşundan dakika üretilmez |
| Python CLI ve zamanlayıcı | İndirme, doğrulama, PostGIS yükleme, graf üretimi | Önceki kesit aktif kalır |
| Nesne deposu | Ham dosyalar, sağlama toplamları ve graf paketleri | Yeni içe aktarım bekler |

Adres arama sağlayıcısı ve harita katmanları adaptör üzerinden değişir. İlk aşamada LocationIQ adayı için kota ve ticari koşullar kontrol edilir. Rota hesapları yerelde kalır. İlk sürümde hesap, ödeme, LLM ve dağıtık görev kuyruğu yok. Canlı rapor bir toplama işinin bitmesini beklemez.

## 2. Veri toplama ve yayın

1. Her kaynak için köken, lisans bağlantısı, veri dönemi, indirme saati, SHA-256 ve dönüştürücü sürümünü kaydet. Aynı içerik ve dönüştürücü ile tekrar yüklemeyi atla.
2. İBB ve OSM kayıtlarını ayrı alanlara yaz. Koordinat sırası, CRS, geometri geçerliliği, aktiflik, erişim ve mükerrerleri kontrol et. Hatalıları neden koduyla ayır. Kaynak ayrımı tek başına lisans kontrolü sağlamaz.
3. Raylı sistemde işletme durumunu doğrula. Otobüste yönü ve yol tarafını koru. Park merkezini kapı sayma. OSM market ve eczanelerinde düğüm ile bina tekrarlarını eşleştir. İBB gece katmanının sınıf aralığını koru.
4. Aynı OSM kesitinden Valhalla grafı üret. Yeni grafı ayrı örnekte başlat. Pilot kontrolleri geçince veritabanı ve graf sürümünü tek yayın kaydında etkinleştir. İstek başladığında bu kaydı bir kez oku. Eski grafı devam eden çağrılar bitene kadar koru.
5. Sorunda eski yayın işaretçisine dön. Boş dosya, şema değişimi, kritik kapsama kaybı veya başarısız rota testi otomatik yayını durdurur.

### Mantıksal veri modeli

| Tablo | Ana alanlar ve kısıtlar |
|---|---|
| source_version | id, provider, resource, data_date, fetched_at, checksum, parser_version, licence_url. Kaynak, özet ve dönüştürücü birlikte benzersiz |
| release | id, graph_version, model_version, coverage_geom, validated_at |
| release_source | release_id, source_version_id, metric. Her ölçümün kökenini saklar |
| place | id, source_version_id, external_id, category, name, active, geom |
| entrance | id, place_id, point, verified, access, direction. Bir tesiste birden fazla giriş olabilir |
| noise_zone | id, source_version_id, period, low_db, high_db, geom. Alt sınır üst sınırı geçmez |
| quality_check | release_id, area_id, metric, freshness, precision, completeness, evidence |

Geometriler EPSG:4326 ve GiST indeksli. Mesafe için geography ve uygun ifade indeksi kullan. Dereceyi metre olarak yorumlama. Kullanıcının evlerini pilot veritabanına yazma.

## 3. İstek akışı

BYM-OpenAPI.yaml iki uç noktanın sözleşmesidir. Her iki çağrı da POST kullanır.

- **/v1/search** — Sorguyu sınırla ve geciktir. En fazla altı aday döndür. Koordinat içeren destekli harita bağlantıları tarayıcıda ayrıştırılır. Sunucuda kullanıcı URL’si açılmaz.
- **/v1/analyze** — Bir veya iki ev, bir veya iki profil, en çok üç ortak üst sınır ve pilot önerisi olarak en çok beş rutin alır. Ev sırası A, B ile eşleşir. Rutin indisleri sıfırdan başlar. İki profil ortak sınırları paylaşır.
- 422 geçersiz girdi veya pilot dışı konum, 429 kota, 503 etkin veri kesiti yok. Bir kaynağın zaman aşımı 200 ve partial=true üretir. Tek evde karar single, farklar null olur.

### Sorgu ve hesaplama kuralları

1. Koordinatları kapsam poligonuyla sınayıp aynı noktayı iki kez kabul etme. Ağırlık toplamı pozitif olmalı. Aynı ölçüte iki sınır girilirse küçüğünü al. Yön ve süre birimlerini uygulama katmanında kontrol et.
2. İki adres için gürültü ve tesis sorgularını paralel yap. ST_Covers ile sınır üzerindeki noktaları da bul. Çelişen sınıfları doğrulanmamış işaretle. Eksik değer null olur.
3. Tesisleri coğrafi yakınlıkla adaylara indir. Gerçek girişlere yaya matrisi çalıştır. Engel varsa arama alanını büyüt. Tüm bölge doğrulanmadıysa “incelenen seçenekler içinde” ifadesini kullan. Seçilen rotayı GeoJSON LineString metni olarak route alanında taşı. Rota yoksa null ver.
4. Rutinleri en yakın tesis analizinden ayrı tut. Aynı hedefe iki yönü de ölç. Tekrarlanan yolculuğu birleştir. Yalnız her iki ev için tam rotaları hesaba kat. Hiç ortak ölçüm yoksa fark null. B’nin kazandığı aylık dakika = toplam (A gidiş dönüş − B gidiş dönüş) × haftalık sıklık × 52/12. Ek gider B eksi A, kuruş cinsinden. Eksik kira veya aidat toplam farkını null yapar. Sıfır değeri geçerlidir.
5. Python puanlama motorunu tek karar kaynağı yap. Genel ağırlıklar sabit, kişisel ağırlıklar profil × çarpan. Her ölçümün kalite katsayısı güncellik, hassasiyet ve kapsama notlarının en küçüğüdür. Belgesiz kaliteye sıfır ver. Geçersiz ölçüm üst sınır değerlendirmesinde de bilinmiyor kalır.
6. Aile için sınır başına %70 ortalama ve %30 minimum kullan. Güven en düşük üye güvenidir. Tek profilde kişisel sonuç geçerlidir. Ortak koşul ihlali eler. Güven ≥70 ve koşullar sağlanıyorsa diğer ev elendiğinde öneri yapılır. İkisi de uygunsa aralıkların ayrılması gerekir. Kalan durumlarda none döner. Yuvarlama yalnız ekranda yapılır.
7. Kesit, model, ölçüm tarihi ve gerekçe döndür. Profil değiştiğinde aynı kesitte hesapla. Pilot için son ölçümler sekme belleğinde saklanabilir. Yeniden istek başka kesit döndürürse iki evi birlikte yenile ve kullanıcıya bildir. Geç gelen yanıtlar istek numarasıyla elenir.

## 4. Prototipten ürüne geçiş

| PRD | Mevcut HTML ve tamamlanacak iş |
|---|---|
| 01–02 | Üç örnek ev var. Adres arama, harita bağlantısı ve kapı kontrolü eklenecek. |
| 03–04 | Genel profil de çarpanlardan etkileniyor. Sabit genel skoru ayır. Sınır listesini ve ağırlık doğrulamasını koru. |
| 05–07 | Sentetik değerleri gerçek rota ve gürültü katmanlarına bağla. Kaynak, dönem, kalite gerekçesi ve katkıları göster. |
| 08–09 | İki sütun hazır. Mevcut ev işareti ve bağımsız iki profil ekle. |
| 10–11 | Ücret girişi zorunlu ve boş değer sıfıra dönüşebiliyor. Opsiyonel kuruş alanlarına geçir. Haftalık hedefler ve iki yönlü süre farkını ekle. |
| 12–14 | Yerel üç favori, silme, kısmi hata, yeniden deneme ve ölçümlere dayalı açıklamalar ekle. |

## 5. Yayın ve işletim

- Konum, ücret, rutin, profil ve sağlayıcı yanıtlarını loglama. İstek gövdelerini hata izleme sisteminden çıkar. Yanıtlar no-store. Favoriler yalnız açık kaydetme eylemiyle cihazda tutulur. Üçüncü tarafa giden arama ve harita bilgilerini açıkla.
- Uygulama içi zaman bütçesi önerisi 8 saniye. Arayüz 10 saniyede kısmi sonucu veya tekrar denemeyi gösterir. 100 pilot karşılaştırmasının en az 95’inde 5 saniye içinde sonuç hedeflenir. Başarısız ve kısmi istekleri ayrı raporla.
- Ölçümler için kaynak yaşı, kategori bazında eksik oranı, rota başarısı, gecikme, kesin öneri çıkmama nedeni ve sürüm bilgisi izle. Kişisel koordinatlarla etiketleme yapma.
- CI sırası — şema kontrolü, Python regresyonu, PostGIS sınır testi, sahte rota servisiyle entegrasyon, mobil karşılaştırma testi. Pilot yayından önce dört giriş × beş hedef, gürültü sınırları, bağlantısız yol ve eski grafla geri dönüşü dene.
- İlk geliştirme dilimi iki sabit koordinat ve tek bir aktif istasyonla başlar. Veriyi yükle, iki kapıdan gerçek yürüyüşü hesapla, kaynağı göster ve bir rota kesildiğinde eksik sonuç davranışını doğrula. Tek kriterle genel ev önerisi verme.

**Durum** — Mimari ve sözleşme taslağıdır. Canlı API, veri aktarımı, rota servisi, yük testi ve üretim dağıtımı bu aşamada uygulanmadı.
