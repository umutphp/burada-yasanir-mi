# Burada Yaşanır mı?

## Docker Compose ile gerçek İstanbul verisi

Docker Compose v2 kullanın. Depo kökünde ilk çalıştırmada .env yoksa oluşturun. Mevcut veritabanınızın parolasını koruyun.

```sh
test -f .env || printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
docker compose -f compose.yaml -f real.yaml up -d --build
```

İkinci terminalde hazırlığı izlemek için `docker compose -f compose.yaml -f real.yaml logs -f prepare` çalıştırın. İlk kurulum internet ve boş disk alanı gerektirir. Hazırlık ve API servisleri makinenin kendi mimarisinde çalışır; Apple Silicon için ARM64 Valhalla paketi kullanılır. Yalnız PostGIS servisi amd64 emülasyonu kullanır. İlk graf üretimi zaman alabilir. Hazırlık ve veritabanı geçişi servislerinin sıfır koduyla durması normaldir.

Apple Silicon üzerinde eski amd64 hazırlık imajı `valhalla_build_tiles` aşamasında `SIGSEGV` ile duruyorsa yukarıdaki `up -d --build` komutuyla yerel mimaride yeniden oluşturun. Veritabanını veya veri birimlerini silmek gerekmez.

[Uygulamayı açın](http://localhost:8000/). Veri kaynağı **Yerel İstanbul kesiti** olmalı. **Kadıköy’de iki noktayı yükle** düğmesiyle iki sokak noktası seçin, kontrol edip **Evleri karşılaştır** düğmesine basın. Örnek koordinatlar sabittir. Süreler yerel graf üzerinden hesaplanır. Adres listesinden veya koordinatla kendi noktalarınızı da seçebilirsiniz. İsterseniz `python3 tests/real.py` ile kesiti ve metro rotalarını doğrulayın.

Varsayılan `IBB_MODE=auto` önce İBB ve OpenStreetMap kaynaklarını birlikte dener. İBB indirilemezse uygulama **Yalnız OpenStreetMap** etiketiyle gerçek veriyi kullanır. Bu durumda durak ve park adayları da OSM’den gelir. İBB istasyon sorgusu ve gece katmanı kullanılamaz. OSM de indirilemezse kurulum durur. Hiçbir durumda otomatik olarak sentetik ölçümlere geçilmez.

İBB ile birlikte çalışıldığında raylı sistem verisi PostGIS’e aktarılır. İETT durakları ve yeşil alanlar OSM girişleri, market, eczane ve yaya ağı ile birlikte kullanılır. OSM kaynağı BBBike İstanbul kesitidir. Gece çizgileri alan sınıfı sağlamaz. Adres bazında gürültü bilinmiyor kalır. Arama Kadıköy ve Üsküdar’da iki küçük pilot alanı, metro hesabı Kadıköy M4 girişlerini kapsar. Kaynakların güncel ve hatasız olduğu varsayılmamalıdır. İndirme zamanı veri tarihi olarak kullanılmaz.

İlk açılışta `prepare` kaynakları indirir, grafı üretir, kısa bir rotayı ve dosya bütünlüğünü sınar. Hata olursa günlükteki kaynağı kontrol edin ve aynı komutu tekrarlayın. Yeniden başlatmada isimli Docker birimindeki etkin sürüm kullanılır. Zorunlu yenileme için servisler açıkken aşağıdaki komutu çalıştırın. Başarısız bir yenileme etkin sürümü değiştirmez. Her başarılı güncelleme eski kesiti de saklar.

```sh
docker compose -f compose.yaml -f real.yaml run --rm prepare --refresh
```

Yalnız OSM ile başlamışsanız İBB erişimi sağlandığında aşağıdaki komutla birleşik kesite geçin. İşlem başarıyla tamamlanınca tarayıcıyı yenileyin. İBB kaynakları zorunluysa ilk kurulumdan önce .env içine `IBB_MODE=required` ekleyin. İBB indirmeyi atlamak için yeni kurulumda `IBB_MODE=off` seçilebilir. Önceden yayımlanmış birleşik kesit otomatik olarak yalnız OSM moduna düşürülmez.

```sh
docker compose -f compose.yaml -f real.yaml run --rm -e IBB_MODE=required prepare --refresh
```

Durdurmak için `docker compose -f compose.yaml -f real.yaml down` kullanın. `-v` seçeneği veritabanı ve hazırlanmış kesitleri de siler. Aşağıdaki Python ve elle yükleme yolları gerçek Compose kurulumu için gerekli değildir.

## Yerelde hızlı deneme

Python 3.12 ile depo kökünde çalıştırın. Örnek mod PostGIS, Docker veya İstanbul verisi gerektirmez.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install 'fastapi>=0.115,<1' 'uvicorn>=0.34,<1'
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

[Karşılaştırmayı açın](http://127.0.0.1:8000/). Demo verileri kurgusaldır. Metro sınırını 10 dk yapın, sonra kaldırıp park sınırını 10 dk yapın. Öneri A’dan B’ye döner. İki aidata sıfır, kiralara 10000 ve 11300 girildiğinde beş ziyarette aylık 260 dk ve 300 TL/saat görünür. Kayıt düğmesi sadece konumu saklar. Favorileri aynı tarayıcı ve origin üzerinden açın.

Gerçek ölçümler için aşağıdaki sürümlü kurulumu kullanın. API aynı kesitte iki evin beş hedefini ve tek ortak hedefe iki yöndeki yürüyüşü sorgular. Gürültü çizgileri adres sınıfı sağlamadığı için bu ölçüm boş kalır. Pilot rota kalitesi geçici olarak 0,8, sentetik ölçümler 0,9 kabul edilir. Saha doğrulaması bekleyen rotalarla kesin karar vermeyin. İsteğe bağlı data/stage/dates.json dosyası rail, bus, pharmacy, grocery ve park için ISO tarihleri içerir. Eksik tarihler bilinmiyor olarak gösterilir.

[Kalite ve kullanıcı testi](docs/pilot-qa.md) · [API](http://127.0.0.1:8000/docs) · [Eski örnek](http://localhost:3000/demo.html)

## Local setup

Install Docker with Compose v2. Copy .env.example to .env and replace the password for the local database.

```sh
docker compose up -d --build
docker compose ps -a
curl -f http://localhost:8000/health
docker compose exec db psql -U postgres -d bym -c 'SELECT PostGIS_Version()'
```

Open http://localhost:3000 and switch between the office and remote profiles. The migration container should exit with code 0. The health endpoint checks process liveness only. Stop with `docker compose down`. To discard the local database intentionally, use `docker compose down -v` and start again.

## Fast checks without Docker

Open [demo.html](apps/web/public/demo.html) locally. Use Python 3.12 for the following commands.

```sh
python -m unittest discover -s packages/scoring -v
python packages/scoring/scoring.py
python -m pip install -r apps/api/requirements.txt ruff mypy
ruff check apps/api packages/scoring
mypy apps/api/main.py packages/scoring --ignore-missing-imports --explicit-package-bases
cd apps/web
npm ci
npm run build
npm run check
```

Use Node 24. The [OpenAPI contract](docs/BYM-OpenAPI.yaml) describes planned endpoints. See /docs for the implemented endpoints. Do not use demo scores for housing decisions.

## Project guide

- [Roadmap](https://github.com/umutphp/burada-yasanir-mi/issues/1) · [PRD](docs/Burada-Yasanir-Mi-PRD.md) · [Architecture](docs/BYM-Teknik-Mimari.md)
- [Scoring model](docs/Puanlama-Motoru.md) · [Competition](docs/Burada-Yasanir-Mi-Rakip-Analizi.md)
- [İBB inventory](docs/IBB-Veri-Envanteri.md) · [Feasibility](docs/IBB-Teknik-Fizibilite.md) · [OSM pilot](docs/OSM-Istanbul-Pilot.md)
- [Contributor instructions](AGENTS.md)

## Kadıköy walking pilot (#9)

This test uses two fixed public map points and OSM subway entrance 2445328007. The PostGIS check requires an existing M4 station within 150 m of the entrance. This does not verify physical accessibility. No housing recommendation is generated.

On Linux, prepare the graph following [graph setup](infra/valhalla/README.md), set .env as above, then run:

```sh
curl -fL https://data.ibb.gov.tr/dataset/rayli-sistem-istasyon-noktalari-verisi/resource/3dc8203f-3613-48a8-85e9-24fffb7821ad/geojson_download -o data/rail.json
docker compose -f compose.yaml -f pilot.yaml up -d --build
docker compose -f compose.yaml -f pilot.yaml logs import-rail
curl -f http://localhost:8000/pilot
```

Check that the source data date matches pilot.yaml before importing. Visit http://localhost:3000/pilot after import completes. The map draws route lines without external basemap requests. Missing routes stay unknown. This local override uses the Compose DB owner and must not be exposed publicly.

## Atomic pilot releases (Linux)

Prepare data/stage with addresses.json, places.json, noise.json, rail.json and
a graph/ built from the same frozen PBF as the address and place exports.
Record the input at extraction time, before graph building. Keep the staging
directory unchanged while publishing. Import the exact rail.json into PostGIS
first and retain its version. Install API dependencies on the publisher.

    sha256sum data/Istanbul.osm.pbf | cut -d' ' -f1 > data/stage/osm.sha256
    python -m apps.api.releases publish data/releases data/stage
    docker compose -f compose.yaml -f pilot.yaml -f releases.yaml up -d --build
    python -m unittest apps.api.test_releases

Record the printed ID for each release. To restore a retained release run
`python -m apps.api.releases rollback data/releases ID`. Keep old directories
immutable and readable by UID 10001. Use a single publisher on a local filesystem.
The read-only parent mount exposes atomic active symlink changes to workers.
Allow disk space for a full copy per release. Do not commit data or manifests.
The publisher checks READY against the supplied extraction checksum, validates
pilot samples, loads the graph and records file hashes. It trusts the operator
to supply matching exports and import rail data. It does not query PostGIS.
Rollback rechecks hashes and reloads the graph before activation.

POST /v1/access/pair accepts a JSON array of two {lat, lon} objects and returns
snapshot and ordered homes with graph and results. Both homes use the same
resolved directory. Separate HTTP requests can see different releases.
Without releases.yaml existing endpoints retain their original configuration
and the pair endpoint returns 503.
