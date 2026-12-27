# Burada Yaşanır mı? • Puanlama motoru v0.1
27 Aralık 2026 · Pilot tasarım

Bu model yakın çevreye yürüyerek erişimi ve gece çevre gürültüsünü ölçer. İşe ulaşım, evin içindeki ses düzeyi, kira, bina güvenliği ve okul kalitesi kapsam dışındadır. Tüm eşikler ürün hipotezidir.

## Ölçüm ve ağırlıklar

| Anahtar | Ölçüm | Tam puan | Sıfır puan | Genel | Ofis | Evden |
|---|---|---:|---:|---:|---:|---:|
| rail | Aktif istasyon girişi, dk | 5 | 25 | 20 | 45 | 5 |
| bus | Otobüs durağı, dk | 3 | 15 | 10 | 10 | 5 |
| grocery | Market, dk | 5 | 15 | 20 | 20 | 20 |
| pharmacy | Eczane, dk | 5 | 20 | 10 | 10 | 10 |
| park | Halka açık park girişi, dk | 5 | 25 | 20 | 5 | 20 |
| noise | Gece dış ortam, dB(A) | 45 | 70 | 20 | 10 | 40 |

İki eşik arasında puan doğrusal azalır. Sınırlar dışında 0 veya 100'e sabitlenir. Ölçüm aralığı [a,b] ise puan aralığı [puan(b), puan(a)] olur. Eksik ölçüm [0,100] katkı aralığı üretir. Ağırlıklar toplamlarına bölünür. Alt ve üst sınırlar ayrı toplanır. Bunlar istatistiksel güven aralığı değildir.

Örnek A evinde raylı sistem 6 dk → 95 puan → genel puana 19 katkı. Gürültü 60–65 dB(A) → 20–40 puan → 4–8 katkı. parts her kriterin katkısını döndürür.

## Karar kuralları

- Aynı ev için sabit genel ağırlıkları ve kişisel ağırlıkları ayrı hesapla. İkisini tekrar toplama.
- Hane için her sınırda üye ortalamasının %70'ini ve en düşük üye puanının %30'unu topla. Üyeler eşit söz hakkına sahip. Ortak vazgeçilmez koşullar caps içinde ölçüm üst sınırlarıdır. Aynı ölçüme birden çok üst sınır istenirse en küçüğünü kullan.
- Üst sınır koşulu ölçümün tamamında sağlanırsa pass, tamamında aşılırsa fail, diğer durumlarda unknown. Tek ihlal haneyi eler. Veri eksikliği ihlal sayılmaz.
- coverage ölçümü bulunan ağırlık yüzdesi. confidence gözlenen kriterlerin kalite katsayılarıyla çarpılmış ağırlık yüzdesi. Ailede en düşük üye güveni kullanılır. Katsayı verilmezse sıfırdır. Bu değer doğruluk olasılığı değildir.
- Pilot kalite rubriği önerisi — kaynak dönemi, konum hassasiyeti ve kapsama kontrollerine ayrı ayrı 0, 0,5 veya 1 ver. En düşük değeri quality olarak gönder. Geçersiz veriyi ölçümden çıkar. Demo için tüm mevcut ölçümlerde 0,9 kullanıldı. Gerçek kalite ölçülmedi.
- prefer aynı kullanıcı ve kurallarla hesaplanmış iki evi karşılaştırır. Önerilecek ev tüm koşulları sağlamalı ve güveni en az 70 olmalı. Diğer ev elendiyse öneri yapılabilir. İkisi de uygunsa birinin alt sınırı diğerinin üst sınırını kesin olarak aşmalı. Diğer durumlarda sonuç 0, yani kesin tercih yok. Yuvarlama yalnız sunumda yapılır.

## Çalıştırma ve doğrulama

Python 3.10 veya üzeriyle iki .py dosyasını aynı dizine koyun. Harici paket gerekmez.

```sh
python scoring.py
python -m unittest -v test_scoring
```

HOMES sentetik örneklerdir. Girdiler yürüyüş rotası motorundan ve gürültü katmanından gelecektir. Kuş uçuşu mesafeden dakika türetmeyin. Veri yokluğunda None kullanın. Harici veri entegrasyonu bu sürüme dahil değildir.

Pilot öncesi aynı profil, ağırlık ve model sürümünü her iki eve uygulayın. Her sonuçla kaynak tarihini ve giriş noktasını kaydedin. İlk 10 kullanıcıyla kendi iki evleri üzerinde sabit ve kişisel raporları dönüşümlü gösterin. Tercih nedeni doğru anlaşılıyor mu, öneri hangi eşikte değişiyor ve eksik bilgi fark ediliyor mu ölçün. Aile katsayısı ve güven eşiğini pilot sonuçlarıyla yeniden değerlendirin.
