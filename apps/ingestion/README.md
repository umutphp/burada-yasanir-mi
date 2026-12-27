# Rail snapshot
From the repository root install requirements here and set PGHOST, PGDATABASE, PGUSER and PGPASSWORD for a database with 001_init.sql applied. For Compose run from a client on the Compose network (host db). Download the URL constant in rail.py to data/rail.json and check the data date at the source.

    python apps/ingestion/rail.py data/rail.json 2026-11-06
    python -m unittest discover -s apps/ingestion

Only use rejection IS NULL and the returned version ID. Points are station locations, not entrances. Source [İBB](https://data.ibb.gov.tr/dataset/rayli-sistem-istasyon-noktalari-verisi), [licence](https://data.ibb.gov.tr/license).
