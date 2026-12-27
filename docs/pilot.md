# Adres pilotu
Python 3.12 ile apps/ingestion/requirements.txt paketlerini kurun. Depo kökünde aşağıdaki komutu çalıştırın.

    python apps/ingestion/addresses.py data/Istanbul.osm.pbf data/addresses.json

README içindeki pilot Compose işlemini tekrarlayın. /location.html yolunda sokak arayın. Sonuçlar iki dikdörtgen örnek alandaki OSM nesneleridir. Yolun ilk düğümü giriş sayılmaz. Girişi elle düzeltin. Üretimde alan sınırları ve mahalle ayrımı doğrulanmalıdır.
Google Maps için HTTPS q veya query koordinatı, açık /maps/@ merkezi ve !3d/!4d işareti desteklenir. Kısa bağlantılar çözülmez. Test için node apps/web/maps.test.cjs çalıştırın.

## Yürüyüş adayları
[İETT](https://data.ibb.gov.tr/dataset/iett-otobus-duraklari-verisi) ve [yeşil alan](https://data.ibb.gov.tr/dataset/kentsel-acik-ve-yesil-alanlar) GeoJSON dosyalarını sırasıyla bus.json ve parks.json olarak data altına alın.

    python apps/ingestion/places.py data/Istanbul.osm.pbf data/bus.json data/parks.json data/places.json

Bu pilot bellekte arama yapar. GiST ve sürümlü tesis tablosuna geçiş bekliyor. İstasyon kapsamı M4 Kadıköy'ün dört OSM girişidir. Park sınırına yakın kapılar yalnız adaydır. OSM düğüm taraması bina poligonlarındaki işletmeleri kaçırabilir. Erişim sonuçlarını puanlamaya katmayın.

## Gece gürültüsü
[İBB 5 dB Lgece](https://data.ibb.gov.tr/dataset/ibb-birlestirilmis-gurultu-haritalari/resource/b513e4c8-c90c-4e23-99a7-5973a610be6f) GeoJSON dosyasını indirin. GDAL ile Compose öncesi çalıştırın.

    sh apps/ingestion/noise.sh data/night.geojson data/noise.json

2024 haritasında 8643 EPSG:3857 çizgi bulunuyor. Dönüşüm yalnız pilot çevresini kırpar. ISOVALUE çizgi seviyesidir. Nokta ölçümü ve adres bazlı aralık üretilmez. Doğrulanmış yüzey gelene kadar noise alanı bilinmiyor kalır. Üretimde alan sorgusu beklemededir.
