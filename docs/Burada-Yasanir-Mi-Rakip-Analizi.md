# Burada Yaşanır mı? • Rakip analizi
27 Aralık 2026 · İstanbul için ürün kararı

**Öneri** — İki ev arasında kalan kiracıya kendi haftalık düzenine göre hangisinin daha uygun olduğunu ve hangi koşul değiştiğinde kararın tersine döneceğini göster.

## Altı ürünün kamuya açık özellikleri

| Ürün | Gözlem | Karar |
|---|---|---|
| [EvSkoru](https://evskoru.com/) | Harita bağlantısı, yürüme süreleri, dört eve kadar fiyat, mesafe ve not karşılaştırması. Tercihler özeti değiştiriyor, harf notunu değiştirmiyor. [Yöntem](https://evskoru.com/methodology.html) ulaşım, eğitim, yeşil alan, sessizlik ve sağlığı kapsıyor. | Genel notu tekrar üretmek yerine kişiye göre değişen sıralamayı test et. |
| [Mahalle Endeksi](https://mahalleendeksi.com.tr/) | Altı kriter, kullanıcı deneyimleri ve mahalle karşılaştırması. | Aynı mahallede iki farklı kapıdan başlayan rotaları göster. |
| [Emlakjet](https://www.emlakjet.com/verilerimiz) | İlan bilgileri, Endeksa ve TÜİK gibi kaynaklarla değer, yatırım ve bölge analizleri. | Kullanıcının bildiği kira ve aidatla başla. Fiyat tahminini ertele. |
| [Walk Score](https://www.walkscore.com/methodology) | Beş dakikaya kadar tam puan, 30 dakikadan sonra katkı yok. [Profesyonel API](https://www.walkscore.com/professional/api-sign-up.php) aylık 115 ABD dolarından başlıyor. | Kullanıcının kabul ettiği süreyi sor. |
| [Crystal Roof](https://crystalroof.co.uk/pricing) | Haftalık £12,99, aylık £22,99 ve üç aylık £49,99. [API](https://crystalroof.co.uk/products/api) aylık 2.000 kredi için £25. | Taşınma dönemine uygun süreli paket dene. |
| [Local Logic](https://docs.locallogic.co/docs/api/endpoints/scores) | Gürültü ve yeşillik gibi ölçüleri metin açıklamalarıyla veriyor. | Her bulguda neden, kaynak ve veri tarihini göster. |

Özellikler sağlayıcı beyanlarına dayanır. Ücretli üyelikler, veri doğruluğu, satışlar ve pazar payı test edilmedi. Yabancı fiyatlar Türkiye için ödeme isteği kanıtı değildir.

## Pilot akışı

1. İki konum, kira ve aidat girilir. Kullanıcı kapı konumunu düzeltir.
2. En çok üç zorunlu koşul ve haftalık yürüyüş hedefleri seçilir. Her hedef için gidiş dönüş sıklığı sorulur.
3. Sonuçlar karşılıyor, karşılamıyor ve bilinmiyor olarak ayrılır. Eksik ölçüm kullanıcı aleyhine sayılmaz.
4. Aynı hedefe gidiş ve dönüş ayrı hesaplanır. Haftalık süre farkı 52/12 ile çarpılarak aylık ortalamaya çevrilir. Aynı yolculuğun parçaları iki kez sayılmaz.
5. Fiyat farkı ve süre farkı ayrı gösterilir. Daha pahalı ev zaman kazandırıyorsa ek maliyet kazanılan saate bölünür. Kullanıcı zamanına parasal değer atamak zorunda kalmaz.

## Doğrulama deneyi

On aktif kiracı kendi kısa listesindeki iki evi getirir. Beş kişi önce sabit puanlı raporu, diğer beşi önce kişisel karşılaştırmayı görür. Raporların kaynakları aynı tutulur. Hangi evin hangi koşulda öne çıktığını doğru açıklayabilme, ikinci bir karşılaştırma ve ücretli rapor talebi ayrı kaydedilir. İlk karar eşiği olarak en az yedi doğru açıklama ve en az üç gönüllü tekrar önerilir. Küçük pilot talep tahmini sağlamaz.
