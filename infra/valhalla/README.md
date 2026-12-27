# Istanbul graph
Linux, Python 3.12, from the repository root:

    pip install -r infra/valhalla/requirements.txt
    mkdir -p data
    curl -fL https://download.bbbike.org/osm/bbbike/Istanbul/Istanbul.osm.pbf -o data/Istanbul.osm.pbf
    sh infra/valhalla/build.sh data/Istanbul.osm.pbf data/istanbul-v1
    python -m unittest discover -s packages/geo

Use a new directory per build. READY contains the source SHA-256. The config uses absolute paths. Load with packages.geo.walk.actor and use matrix for screening and walk for final distances. Times are minutes, distances metres, shapes longitude/latitude. No car traffic archive is required. Data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright via BBBike.
