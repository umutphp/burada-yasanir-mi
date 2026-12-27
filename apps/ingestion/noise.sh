#!/bin/sh
set -eu
ogr2ogr --config OGR_GEOJSON_MAX_OBJ_SIZE 0 -f GeoJSON -t_srs EPSG:4326 \
 -clipdst 29.01 40.98 29.04 41.041 -select ISOVALUE -explodecollections \
 -lco COORDINATE_PRECISION=6 "$2" "$1"
