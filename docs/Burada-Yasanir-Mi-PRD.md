# Burada Yaşanır mı? — Ürün gereksinimleri
**Faz 5 · PRD v0.1 · 27 Aralık 2026 · Pilot kapsam önerisi**

## 1. Hangi kararı kolaylaştırıyoruz?

İstanbul’da ev arayan bir kiracı, iki adayın veya mevcut eviyle yeni bir evin günlük rutinine etkisini karşılaştırır. Raporu kapattığında hangi seçeneğin neden öne çıktığını, ayda ne kadar fazladan ödeyeceğini ve ev ziyaretinde neyi kontrol etmesi gerektiğini açıklayabilmelidir.

**Pilot önerisi** — Türkçe, mobil öncelikli web. Kadıköy ve Üsküdar içinde veri ve rota kontrolünden geçen bölgelerle başla. Pilot ücretsiz ve hesapsız. Kapsam haritası doğrulanmadan ilçenin tamamına hizmet sözü verme.

| Kullanıcı | Karar | En önemli çıktı |
|---|---|---|
| Haftada birkaç gün ofise giden kiracı | Yakın istasyon için daha fazla kira ödemeye değer mi? | Aktif istasyona yürüyüş ve aylık maliyet farkı |
| Evden çalışan kiracı | Gürültü sınırım sağlanıyor mu? | Gece dış ortam aralığı, bilinmeyenler ve ziyaret notu |
| Birlikte taşınan iki kişi | Hangi evde kimin önceliğinden ödün veriyoruz? | Üye bazında fark ve ortak koşullar |

## 2. Kullanıcı akışı ve ekranlar

1. **Ev ekle.** Adres ara, haritada işaretle veya desteklenen Google Maps bağlantısını yapıştır. Bulunan noktayı bina girişine taşı ve onayla. Adaya kısa ad ver. Mevcut ev olarak işaretlemek isteğe bağlıdır.
2. **Önceliklerim.** Genel, ofise giden veya evden çalışan profiliyle başla. Altı ölçütün önemini düzenle. En fazla üç vazgeçilmez sınır ekle. İstenirse aynı cihazda ikinci bir profil tanımla.
3. **Ev raporu.** Önce koşul ihlallerini, ardından kişisel ve genel puanları göster. Ölçütü açınca hedef, rota, kaynak tarihi ve puana katkı görünür. İkinci evi ekle veya kaydet.
4. **Karşılaştır.** İki evin ortak koşullarını, maliyetini ve ölçümlerini aynı satırlarda göster. En büyük iki farkı açıkla. Profili değiştirince iki sütunu birlikte yenile. Belirsizlik varsa kontrol edilecek tek bir somut soru öner.
5. **Kayıtlı evler.** Bu cihazdaki favorileri göster. Yeni bir çift seç, mevcut evi değiştir, bir kaydı veya tüm yerel kayıtları sil.

### Örnek karar metni

“Ofise gittiğin günlerde A’dan istasyona yürümek 8 dakika daha kısa. B’nin gece gürültü bandı daha düşük. İstasyon için 10 dakika, gürültü için 55 dB üst sınırı koyduğunda iki ev de birer koşulu aşıyor.”

Bu metin sentetik A ve B örneklerine dayanır. Koşulları gevşetmek kullanıcının kararıdır.

## 3. Pilot gereksinimleri ve kabul kriterleri

| Kimlik | Gereksinim | Doğrulanabilir kabul kriteri |
|---|---|---|
| P0-01 | Konum seçimi | Adres belirsizse adaylar gösterilir. Kullanıcı noktayı doğrulamadan analiz başlamaz. Kapsam dışındaki bir noktaya puan verilmez. |
| P0-02 | Harita bağlantısı | Açık koordinat içeren desteklenen bağlantı haritada önizlenir. Çözülemeyen kısa bağlantıda manuel seçim sunulur. Rastgele URL çağrılmaz. |
| P0-03 | Kişisel tercihler | Önem seçenekleri profil ağırlığını 0, 0,5, 1, 2 veya 3 ile çarpar. Tüm ağırlıklar sıfırsa kaydetme engellenir. Genel skor değişmez. |
| P0-04 | Vazgeçilmezler | Üç sınırdan sonra ekleme kapanır. Aynı ölçüt için iki üyenin verdiği üst sınırların küçüğü uygulanır. Ağırlığı sıfır olan kriterde de zorunlu sınır çalışır. |
| P0-05 | Yaya erişimi | Aktif raylı sistem, durak, market, eczane ve halka açık park için ulaşılabilen adaylar yürüme süresine göre sıralanır. Hedef adı ve rota gösterilir. Doğrulanamayan rota bilinmiyor kalır. |
| P0-06 | Gürültü | Gece dış ortam sınıfı, harita dönemi ve kaynak gösterilir. Harita dışı değer sessiz kabul edilmez. Daire içi ses veya gündüz çalışma konforu sonucu çıkarılmaz. |
| P0-07 | Açıklanabilir rapor | Altı ölçütün ham değeri, birimi, kaynak tarihi, kalite gerekçesi ve puana katkısı açılabilir. Hiç veri yoksa 0–100 yerine “Ölçüm yok” görünür. |
| P0-08 | Karşılaştırma | Mevcut ev dahil aynı anda iki farklı konum seçilir. Aynı profil, veri kesiti ve model sürümü kullanılır. Üçüncü ev seçilirse hangi sütunu değiştireceği sorulur. |
| P0-09 | Hane | İki kişi takma adla tanımlanabilir. İki kişisel skor, ortak skor ve ihlal edilen koşullar gösterilir. İkinci profil silinince tek kişilik değerlendirmeye dönülür. |
| P0-10 | Aylık gider | Kira ve aidat ayrı, isteğe bağlı, negatif olmayan TL alanlarıdır. Eksik aidat sıfır sayılmaz. Toplam eksikse yalnız bilinen ortak kalemlerin farkı gösterilir. Fiyat skoru değiştirmez. |
| P0-11 | Haftalık rutin | İki evden aynı hedefe gidiş ve dönüş ayrı hesaplanır. Yalnızca ikisinde de doğrulanmış rotalar için haftalık ziyaret sayısıyla süre farkı hesaplanır. Aynı yolculuk iki kez sayılmaz. |
| P0-12 | Favoriler | Açık kaydetme eylemiyle üç eve kadar cihazda saklanır. Dördüncü evde kullanıcıdan yer açması istenir. Silinen kayıt yeniden yüklemede görünmez. |
| P0-13 | Kısmi arıza | Tek kaynak hatası diğer sonuçları silmez. Eksik ölçüm gerekçesi ve yeniden deneme görünür. Eski konuma ait geç dönen yanıt yeni raporu değiştiremez. |
| P0-14 | Karar açıklaması | İhlal, eksik veri, düşük güven ve örtüşen aralıklar farklı metinlerle açıklanır. Bir evi öne çıkaran koşul değiştirildiğinde gerekçe de yenilenir. |

## 4. Hesaplama sözleşmesi

Puanlama-Motoru.md ve scoring.py v0.1 esas alınır. Profil düzenleme, ortak sınırların birleştirilmesi, süre ve gider hesabı uygulama katmanına aittir.

- Eksik ölçüm kendi ağırlığı kadar belirsizlik yaratır. Puan aralığı kesinlik olasılığı değildir. Kapsam ölçüm bulunabilirliğini, güven ise kaliteyle ağırlıklandırılmış kapsamı gösterir.
- Üst sınırla eşitlik geçer. Ölçüm aralığı sınırı iki taraftan kesiyorsa durum bilinmiyor olur. Tek kesin ihlal evi eler.
- Hane aralığının her ucu üye ortalamasının %70’i ve en düşük üye değerinin %30’uyla hesaplanır. Hane güveni düşük olan üyenin güvenidir.
- Öneri için tüm zorunlu koşullar sağlanmalı ve güven en az 70 olmalıdır. Diğer ev kesin elenmişse uygun ev öne çıkar. İki ev de uygunsa birinin alt puanı diğerinin üst puanını aşmalıdır. Aksi durumda kesin seçim yapılmaz. Yuvarlama karardan sonra uygulanır.
- İki ev de elenirse her birinin ihlalini ayrı göster. Çözülemeyen koşul varsa “Evi gezerken doğrula” bölümünde listele. Sadece genel puana göre kazanan seçme.
- Haftalık dakika farkı her ortak hedef için (A gidiş dönüş − B gidiş dönüş) × haftalık sıklık toplamıdır. Aylık saat farkı bu toplam × 52 / 12 / 60 olur. Daha pahalı ev zaman kazandırıyorsa aylık ek gideri kazanılan saate böl. Süre kazancı sıfırsa oran gösterme.

**Hesap örneği** — Aynı hedefe A’dan 30, B’den 18 dakika gidiş dönüş ve haftada 5 ziyaret için B ayda 4 saat 20 dakika kazandırır. B’nin aylık ek gideri 1.300 TL ise kazanılan saat başına fark 300 TL’dir. Yalnız seçilen yürüyüşler hesaba dahildir.

## 5. Veriler ve yayın öncesi kontroller

| Kaynak | Kullanım | Açılma koşulu |
|---|---|---|
| İBB istasyon ve durakları | Yürüyüş hedefi | İşletme durumu, giriş ve yol tarafı doğrulanır. |
| İBB yeşil alanları | Park erişimi | Refüj, kapalı alan ve erişilemeyen merkez noktaları elenir. |
| OSM | Market, eczane ve yaya ağı | Mükerrer kayıtlar, geçitler ve yaya bağlantıları kontrol edilir. |
| İBB gece gürültüsü | Bölgesel aralık | Geometri, sınıf sınırları ve kapsama dışı noktalar sınanır. |
| Kullanıcı | Giriş düzeltmesi, rutin ve gider | Ham kaynağın üzerine yazılmaz. |

**Pilot kapısı** — Her ilçede iki konumdan beş hedef türüne toplam 20 rotayı elle kontrol et. Yanlış yol tarafı, imkânsız geçiş veya kapalı hedef varsa düzelt ya da ilgili sonucu gizle. Gürültüde dört konuma ek olarak sınır ve kapsam dışı örnekleri doğrula. Kalite katsayısı belgelenmeyen kaynağa otomatik 0,9 verme. Gerçek veri doğrulanana dek örnek raporları açıkça “Demo” olarak etiketle.

**Gizlilik ve erişim** — Konum izni isteğe bağlı. Adresler, koordinatlar, maliyetler ve rutinler analiz olaylarına veya açık paylaşım bağlantılarına yazılmaz. Harici hizmetlere gönderilen veriler seçimden önce açıklanır. Kaynak ve lisans atıfları sonuç ekranından erişilebilir. Harita yanında klavye ile kullanılabilen liste sunulur. Durumlar renk ve metinle gösterilir.

**Performans hedefi** — Pilot ortamında 100 karşılaştırmada sonuçların en az 95’i 5 saniyede görünmeli. 10 saniyede tamamlanamayan ölçüm için kısmi sonuç ve yeniden deneme sunulmalı. Bu değerler henüz ölçülmedi.

## 6. Regresyon ve karar senaryoları

Sentetik A ve B için mevcut ölçümlerin kalitesi 0,9 kabul edilir. İlk üç senaryoda zorunlu sınır bulunmaz.

| Senaryo | Beklenen |
|---|---|
| Ofise giden profil | A 84,75–86,75 ile B 71,25–73,25’in önünde |
| Evden çalışan profil | B 84,5–92,5 ile A 53,75–61,75’in önünde |
| İki kişilik hane | B 75,89–79,99 ile A 64,6–70,5’in önünde |
| Raylı sistem en fazla 10 dk ve gece en fazla 55 dB | A gürültü, B istasyon nedeniyle elenir |
| C için gürültü eksik ve sınır 55 dB | Koşul bilinmiyor, kesin öneri yok |
| Gece aralığı 60–65 dB, sınır 60 dB | Bilinmiyor. Sınır 65 olursa geçer |
| İki geçerli evde puan aralıkları örtüşüyor | Kazanan yok, belirleyici farklar gösterilir |
| Rota kaynağı kesiliyor | Süre ve buna bağlı parasal oran gizlenir |

## 7. Pilot ölçümü ve ticari sürüm

On aktif kiracı kendi iki konumunu karşılaştırır. Beş kişi önce genel, beş kişi önce kişisel raporu görür. Kolaylaştırıcı yanıtı açıklamadan “Hangi ev neden önde, hangi bilgiyi kontrol edersin?” diye sorar. En az 7 kişi gerekçeyi doğru açıklamalı ve en az 3 kişi 7 gün içinde yönlendirme olmadan farklı bir çift denemelidir. Bu eşikler öğrenme hedefidir. Yanlış kesin öneri görüldüğünde hata düzeltilmeden kapsam genişletilmez.

Ölçülecek olaylar — konum onayı, rapor görüntüleme, karşılaştırma tamamlama, profil değişikliği, gerekçe açma ve tekrar karşılaştırma. Gönüllü tekrar pilot katılımcı koduyla kaydedilir. Ücretli paket ilgisi ayrı sorulur, satış sayılmaz.

| Aşama | Kapsam |
|---|---|
| Ücretsiz pilot | Tüm P0 işlevleri, iki ev, iki yerel profil, üç favori |
| P1 | Hesap ve cihazlar arası kayıt, PDF, üç veya daha fazla evi birlikte inceleme, aile daveti, ziyaret listesi, doğrulanmış okul verisi |
| P2 | Tersine bölge arama, güncel seferlere dayalı işe ulaşım, ilan eklentisi, kurumsal API |

**Fiyat deneyleri** — Tek PDF raporu 99 TL, 30 günlük arama paketi 299 TL, ortak aile çalışma alanı 449 TL. Fiyatlar onaylanmadı. Pilot ödeme almaz. Ücretsiz karşılaştırmayı koruyarak ek özellikler için talep ölçülür.

Kapsam dışında kalanlar arasında gayrimenkul değerlemesi, bina güvenliği, kişisel güvenlik garantisi ve okul kayıt uygunluğu bulunur. İlk sürüm açıklamaları hesaplanan alanlardan şablonla üretir.

## 8. Tasarıma devir

İlk prototipte mobil karşılaştırma ekranını üç durumda çiz — net tercih, iki ihlal, eksik veri. Sonra konum düzeltme ve öncelik ekranlarına geç. İlk kullanıcı testinde “Mevcut evime göre ne değişiyor?” sorusunun tek ekranda yanıtlanabildiğini sınayın.
