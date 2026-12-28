# Burada Yaşanır mı? · Geliştirme bağlamı

28 Aralık 2026 · [#37 sonrası kod](https://github.com/umutphp/burada-yasanir-mi/tree/f80b9ac13ab915657d80ab8aa461c53ee94fe96b) · [Açık işler](https://github.com/umutphp/burada-yasanir-mi/issues)

## Yeni oturumda ilk adım

Umut yerelde Docker Compose ile gerçek İstanbul verilerini deniyor. Önce bildirdiği sorunu mevcut kurulumda yeniden üret. `git status -sb` ile dalı ve yerel değişiklikleri kontrol et. Aşağıdaki kontrollerle çalışan servisleri ve veri kaynağını doğrula. Yerel düzenlemeleri koru. Sorunu incelemek için veritabanını veya veri birimlerini silme.

Ürün, kiracıların mevcut ev ile adayı günlük yürüyüşleri, hane tercihleri ve aylık harcamaları üzerinden karşılaştırmasına yardımcı olur. Kullanıcı hangi koşulun kararı değiştirdiğini ve hangi ölçümün eksik olduğunu görebilmeli. Pilot, Kadıköy ve Üsküdar'ın sınırlı bölgelerini kapsıyor.

## Yerelde gerçek veriyi çalıştırma

Depo kökünde, Docker Compose v2 ile çalıştır. İlk satır mevcut .env dosyasını korur.

```sh
test -f .env || printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
docker compose -f compose.yaml -f real.yaml up -d --build
docker compose -f compose.yaml -f real.yaml ps -a
docker compose -f compose.yaml -f real.yaml logs --tail=40 prepare
```

1. İlk kurulumda `migrate` ve `prepare` bir kez çalışır. İkisinin de çıkış kodu 0 olmalı. Sonraki açılışta `Using release` mevcut kesitin tekrar kullanıldığını gösterir.
2. [Karşılaştırmayı aç](http://localhost:8000/). **Yerel İstanbul kesiti** seçiliyken **Kadıköy’de iki noktayı yükle** ve **Evleri karşılaştır** düğmelerine bas. Sabit olanlar koordinatlardır. Rotalar o anki yerel graf üzerinden hesaplanır.
3. `python3 tests/real.py` ile gerçek kesiti ve iki metro rotasını kontrol et. `demo-v1` sentetik moddur. [Sağlık kontrolü](http://localhost:8000/health) yalnız API sürecinin çalıştığını gösterir.
4. Ayrıntılı kurulum, güncelleme ve durdurma komutları [README](README.md) içinde. Durdururken `down -v` veri birimlerini siler.

### Kaynakları teşhis etme

| Durum | Ne anlama gelir? |
| --- | --- |
| İBB + OpenStreetMap | İBB istasyonları PostGIS'e aktarılır. Durak ve yeşil alan verileri OSM yaya ağı, girişler ve işletmelerle kullanılır. |
| Yalnız OpenStreetMap | Gerçek rota hesaplanır. Durak ve park adayları OSM'den gelir. İBB istasyon doğrulaması ve gece katmanı yoktur. |
| Demo | Uygulama üç kurgusal ev sunar. Compose komutunda real.yaml kullanıldığını ve etkin kesiti kontrol et. |

`IBB_MODE=auto` ilk hazırlıkta İBB indirmesi başarısız olursa yalnız OSM ile devam edebilir. `off` İBB indirmeyi atlar. `required` İBB olmadan hazırlığı durdurur. OSM zorunludur. Kaynak şeması veya graf doğrulama hatasında önce prepare günlüklerine bak. Eski birleşik kesit, yalnız OSM içeren bir yenilemeyle değiştirilmez.

İBB bağlantısı düzeldiğinde çalışan kurulumda birleşik kesit hazırlamak için aşağıdaki komutu kullan. Başarılı olunca sayfayı yenile ve kesit kimliğini kontrol et.

```sh
docker compose -f compose.yaml -f real.yaml run --rm -e IBB_MODE=required prepare --refresh
```

## Kod haritası

| Alan | Başlangıç noktası |
| --- | --- |
| Gerçek veri kurulumu | [real.yaml](real.yaml), [prepare.py](apps/ingestion/prepare.py) — BBBike İstanbul PBF, İBB indirmeleri, pilot alanının kırpılması ve Valhalla grafı |
| Sürüm yönetimi | [releases.py](apps/api/releases.py) — kaynak özetleri, graf kontrolü, atomik etkinleştirme ve geri dönüş |
| Adres ve rota | [location.py](apps/api/location.py), [walk.py](packages/geo/walk.py) — arama, aday seçimi, yaya matrisi ve rota |
| Karşılaştırma | [analysis.py](apps/api/analysis.py) — POST /v1/analyze ile iki farklı ev, ortak kesit, profil, rutin ve gider |
| Kullanıcı ekranı | [compare.html](apps/api/compare.html) FastAPI üzerinden sunulur. [Next.js ana sayfası](apps/web/app/page.tsx) bu ekranı iframe içinde açar. Favoriler tarayıcıda saklanır. |
| Puanlama | [scoring.py](packages/scoring/scoring.py) ve [model notları](docs/Puanlama-Motoru.md) |

Çalışan API sözleşmesini [yerel OpenAPI ekranından](http://localhost:8000/docs) kontrol et. [BYM-OpenAPI.yaml](docs/BYM-OpenAPI.yaml) hedef tasarımı içerir.

## Değişiklik yaparken korunacak davranışlar

- İki evi aynı kesit ve modelle hesapla. Yürüyüş süresini Valhalla'dan al. Rota başarısızsa bilinmiyor bırak. API ölçüm bütçesi 8 saniye, arayüz sınırı 10 saniyedir.
- Genel ağırlıklar metro, durak, market, eczane, park ve gece sesi sırasıyla %20, %10, %20, %10, %20 ve %20. Kişisel katsayılar 0, 0,5, 1, 2 veya 3 olabilir. Tümü sıfır olamaz.
- En fazla iki üye, üye başına üç zorunlu sınır vardır. Ortak ölçütte küçük üst sınır geçerlidir. Önem sıfır olsa da sınır uygulanır. Belirsiz aralık, doğrulanmış ihlal sayılmaz.
- Hane aralığının her ucunda üye ortalamasının %70'i ve en düşük değerin %30'u kullanılır. Güven, üyelerin en düşük güvenidir. Pilot kalite katsayısı 0,8 ve demo katsayısı 0,9 birer varsayımdır.
- Önerilen ev tüm koşulları geçmeli ve güveni en az %70 olmalı. Diğer ev kesin elenmiş olmalı veya iki uygun evin aralıkları kesin ayrılmalı. Karardan önce yuvarlama yapma.
- Kira ve aidat API'ye kuruş olarak gider. Eksik tutarı sıfır sayma. Fiyat skoru değiştirmez. Ortak hedefe iki yöndeki rotalar doğrulandığında haftalık dakika farkını 52/12 ile çarparak aylık farkı bul.

## Doğrulama ve bekleyen işler

[#37 CI kaydı](https://github.com/umutphp/burada-yasanir-mi/actions/runs/52181606367) Docker Compose, Chrome, aynı kesitin tekrar kullanımı ve iki Kadıköy noktası için beşer kategoride OSM rotasını doğruladı. İBB bağlantısı zaman aşımına uğradı. Birleşik kurulumun gerçek kaynaklarla doğrulanması bekliyor.

28 Aralık 2026 yerel Apple Silicon kontrolünde hazırlık ve API için zorunlu
amd64 ayarı kaldırılarak ARM64 imajları oluşturuldu. `prepare` ve `migrate`
çıkış kodları 0; API, web ve veritabanı sağlıklı. `python3 tests/real.py`
İBB + OSM kesitinde iki konumun beşer hedef kategorisini doğruladı.
Konteynerde ingestion testleri (sentetik graf üretimi dahil 5 test), geo
testleri (2 test) ve Compose yapılandırma kontrolü geçti. Yerelde graf
araçları olmadığı için atlanan entegrasyon testi, ARM64 konteynerde çalıştırıldı;
yerelde Valhalla paketi olmadığı için çalışmayan geo testleri de konteynerde geçti.
UI değişmediğinden tarayıcı ve web derleme kontrolleri bu düzeltmede çalıştırılmadı.
Bu yerel kontrol saha rota kabulünün veya CI doğrulamasının yerine geçmez.

- Metro adayları Kadıköy M4'ün dört girişine sınırlı. Park kapıları saha kontrolü bekliyor. Gece gürültüsü çizgileri adres bazlı sınıf sağlamıyor. Eksik değeri sessiz kabul etme.
- [#26](https://github.com/umutphp/burada-yasanir-mi/issues/26) — Her ilçede iki giriş, toplam 20 rotanın elle kontrolü ve 100 gerçek karşılaştırmada en az 95 sonucun 5 saniye içinde görünmesi. Sentetik performans ölçümünü ayrı tut.
- [#27](https://github.com/umutphp/burada-yasanir-mi/issues/27) — Saha kabulünden sonra 10 gönüllü kiracıyla açıklama ve yedi günlük tekrar kullanım testi. Hedef 7 doğru açıklama ve 3 gönüllü tekrar. [Test protokolü](docs/pilot-qa.md).
- [#5 kalite epici](https://github.com/umutphp/burada-yasanir-mi/issues/5) ve [#1 yol haritası](https://github.com/umutphp/burada-yasanir-mi/issues/1) bu doğrulamaları izliyor. Güncel durum için GitHub Issues'a bak.

## Çalışma düzeni

[AGENTS.md](AGENTS.md) ve [PRD](docs/Burada-Yasanir-Mi-PRD.md) ile başla. İşleri GitHub Issues üzerinden izle. İlgili issue için dal aç, PR'a bağla ve davranış değişikliğinde testleri ve dokümanı güncelle. Kullanıcı testleri geçen PR'ların birleştirilmesine izin verdi. Son commit'in gerekli kontrollerini doğrula. [CI](.github/workflows/ci.yml) her PR'da gerçek veri işini çalıştırmaz. Gerektiğinde manuel tetikle. Atlanan kontrolleri belirt. Adres, koordinat, rutin, tutar, gizli bilgi veya ham verileri loglara ve commit'lere koyma.
