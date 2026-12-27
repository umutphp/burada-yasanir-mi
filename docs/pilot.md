# Adres pilotu
Python 3.12 ile apps/ingestion/requirements.txt paketlerini kurun. Depo kökünde aşağıdaki komutu çalıştırın.

    python apps/ingestion/addresses.py data/Istanbul.osm.pbf data/addresses.json

README içindeki pilot Compose işlemini tekrarlayın. /location.html yolunda sokak arayın. Sonuçlar iki dikdörtgen örnek alandaki OSM nesneleridir. Yolun ilk düğümü giriş sayılmaz. Girişi elle düzeltin. Üretimde alan sınırları ve mahalle ayrımı doğrulanmalıdır.
Google Maps için HTTPS q veya query koordinatı, açık /maps/@ merkezi ve !3d/!4d işareti desteklenir. Kısa bağlantılar çözülmez. Test için node apps/web/maps.test.cjs çalıştırın.
