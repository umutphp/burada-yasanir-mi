# Burada Yaşanır mı? • İstanbul OSM pilotu
27 Aralık 2026

[© OpenStreetMap katkıcıları, ODbL](https://www.openstreetmap.org/copyright) · [BBBike İstanbul PBF](https://download.bbbike.org/osm/bbbike/Istanbul/) · Arşiv tarihi 26 Aralık 2026

## İki örnek alan
Kadıköy için 40.990, 29.025 ve Üsküdar için 41.026, 29.016 merkez alındı. Bunlar pilot için seçilen noktalardır. Her alan yaklaşık 1 km yarıçaplıdır. Kıyı, deniz ve yapı yoğunluğu farklılıkları nedeniyle sayılar ilçelerin hizmet kalitesini karşılaştırmaz.

| OSM etiketi | Kadıköy | Üsküdar |
|---|---:|---:|
| building | 4964 | 1298 |
| addr:housenumber | 2604 | 86 |
| entrance | 55 | 7 |
| highway=footway | 339 | 186 |
| highway=crossing | 108 | 54 |
| highway=steps | 46 | 60 |
| amenity=pharmacy | 67 | 30 |
| amenity=school | 17 | 18 |
| amenity=kindergarten | 2 | 0 |
| amenity=hospital | 2 | 5 |
| amenity=clinic | 3 | 3 |
| amenity=restaurant | 184 | 23 |
| shop=supermarket | 44 | 27 |
| shop=convenience | 29 | 6 |

Pyosmium ile düğüm koordinatı veya yolun ilk düğümü kullanıldı. Boylam farkı 84.000, enlem farkı 111.000 ile çarpılıp metre cinsinden Öklid uzaklığı hesaplandı. İlişkiler ve no değerleri dışarıda bırakıldı. Tekilleştirme yapılmadı. Sayılar ham nesne sayısıdır. Sınırı geçen geometriler yanlış tarafta kalabilir. Giriş, bina ve kapı numarası bire bir eşleşmez. Sıfır kayıt, hizmetin olmadığı anlamına gelmez.

## Ürün kararları

1. Arama sonucunu haritada düzelttir. Giriş bilinmiyorsa rotanın yaklaşık bitişini göster. Kullanıcı düzeltmesini kaynak veriden ayrı tut.
2. İBB durak ve yeşil alanlarını, OSM yaya ağını ve ticari noktaları ayrı kaynak kimlikleriyle tut. Aynı kategorideki kaynakları birleştirmeden önce [ODbL kılavuzunu](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Horizontal_Map_Layers_-_Guideline) incele.
3. Önce coğrafi adayları seç. [Valhalla](https://valhalla.github.io/valhalla/api/matrix/api-reference/) yaya matrisiyle erişilebilir hedefleri sırala. Giriş ve karşıdan geçişi elle kontrol et.
4. [MEB](https://www.meb.gov.tr/baglantilar/okullar/index.php?ILCEKODU=12&ILKODU=34) listesiyle okulları karşılaştır. Ticari yeniden kullanım ayrıca değerlendirilmeli. Kapsam doğrulanana kadar eksik kategorilerden puan düşme.

## Maliyet varsayımı

[LocationIQ](https://www.locationiq.com/pricing) ücretsiz planı günde 5000, dakikada 60 ve saniyede 2 istekle sınırlı. Ticari kullanım için görünür bağlantı koşulu var. İki adres ve adres başına 5 istek ile günlük teorik sınır 500 karşılaştırma. Harita, rota, sunucu ve diğer istekler hariç. [Genel Nominatim](https://operations.osmfoundation.org/policies/nominatim/) otomatik tamamlama için uygun değil.
