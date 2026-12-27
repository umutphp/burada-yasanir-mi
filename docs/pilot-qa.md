# Pilot kabulü

## Yerel ön kontrol

Python ortamına playwright ve httpx kurun. Chrome kurulu olmalı. README’deki sunucu açıkken python tests/browser.py ve python tests/benchmark.py çalıştırın. İkinci komut 100 sentetik karşılaştırmada tıklamadan rapora süreyi ölçer. Bu sonuç saha kabulü yerine geçmez.

## #25 Gizlilik ve erişim

Konum izni vermeden Tab ve Enter ile konum seçin, rapor detayını açın. Örnek bir arama, tutar ve rutin girin. Konum ve ölçümler yalnız yerel POST gövdesinde kalmalı. Erişim günlüğünü kapalı tutun. Yanıtlarda Cache-Control no-store, doğrulama hatalarında yalnız genel mesaj beklenir. Tarayıcı depolamasında açık kaydetme öncesi kayıt olmamalı. Kaydettikten sonra tümünü silip tekrar yükleyin. Ağ panelinde üçüncü taraf isteği olmamalı.

## #26 Gerçek pilot

Kadıköy ve Üsküdar’dan ikişer kamusal giriş seçin. Dört nesneli JSON dizisini lat ve lon alanlarıyla depo dışında saklayın. İlk iki nokta Kadıköy olmalı. Yerel kesiti yükleyin.

```sh
python tests/benchmark.py --live < /tmp/public-points.json
```

100 denemede en az 95 rapor 5 saniyede açılmalı. Hata ve eksik ölçüm sayılarını ayrıca kaydedin. Tamamen boş raporu başarı saymayın. /v1/analyze yanıtındaki routes alanında her giriş için metro, durak, market, eczane ve park rotasının hedefini, yol tarafını, geçişleri ve giriş erişimini elle doğrulayın. Her kontrol için yalnız anonim giriş kodu, kategori, sürüm, süre ve geçti/kaldı kaydedin. Hatalı hedefi düzeltip yeni kesit yayımlayın veya gizleyin. 20 kontrol bitmeden pilotu açmayın.

Graf erişimini test kopyasında kesin, ölçümlerin boş kaldığını ve yeniden denemeyi doğrulayın. Önceki sürümü geri alın. Dört giriş, ortak sınır ve kapsam dışı konumda gürültüyü inceleyin. Yalnız çizgi olan kaynakta bant bilinmiyor kalır. Poligon sınırı kabulü açık kalır.

## #27 Kiracı testi

Saha kabulünden sonra gönüllü 10 kiracıya aynı A/B örneğini gösterin. İlk beş kişide önce genel, sonraki beşte önce kişisel puanı açıklayın. Metro sınırını 10 dakikaya ayarlatın. Seçimin nedenini ve gürültü bilinmediğinde ne değişeceğini sorun. Doğru açıklama için hem sınır ihlalini hem belirsizliğin etkisini tarif etmesini bekleyin. Katılımcılar isterlerse yedi gün içinde kendileri tekrar deneyip anonim kodla bildirsin. İsim, adres, tutar veya rutin toplamayın.

Her grup için katılımcı, doğru açıklama, gönüllü tekrar ve hatalı kesin öneri sayılarını issue’ya yazın. Tek hatalı kesin öneride yayılımı durdurun. 7 doğru açıklama ve 3 tekrar sağlanmadan genişletmeyin.
