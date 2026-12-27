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
