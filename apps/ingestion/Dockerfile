FROM python:3.12-slim-bookworm
WORKDIR /srv
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl gdal-bin osmium-tool libgomp1 && rm -rf /var/lib/apt/lists/*
COPY apps/api/requirements.txt api.txt
COPY apps/ingestion/requirements.txt ingestion.txt
RUN pip install --no-cache-dir -r api.txt -r ingestion.txt && \
    command -v valhalla_build_config && command -v valhalla_build_tiles
COPY apps/ingestion/ apps/ingestion/
COPY apps/api/releases.py apps/api/
COPY packages/database/002_rail.sql packages/database/
COPY packages/geo/walk.py packages/geo/
COPY infra/valhalla/build.sh infra/valhalla/
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["python","-m","apps.ingestion.prepare"]
