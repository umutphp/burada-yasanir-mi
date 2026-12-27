# Burada Yaşanır mı?

Compare two Istanbul homes using walking access, outdoor night noise and household preferences. The current web app runs a Turkish demo with synthetic observations. The Python model is tested independently. Real routing starts with [issue #9](https://github.com/umutphp/burada-yasanir-mi/issues/9).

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
mypy apps/api/main.py packages/scoring --ignore-missing-imports
cd apps/web
npm ci
npm run build
npm run check
```

Use Node 24. The [OpenAPI contract](docs/BYM-OpenAPI.yaml) describes planned endpoints. Only GET /health is implemented. The API does not yet consume PostGIS. Do not use demo scores for housing decisions.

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
