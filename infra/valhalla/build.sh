#!/bin/sh
set -eu
pbf=$(realpath "$1")
mkdir "$2"
cd "$2"
sha256sum "$pbf" | cut -d' ' -f1 > source.sha256
valhalla_build_config --mjolnir-tile-dir "$PWD/tiles" > config.json
valhalla_build_tiles -c config.json -j 2 "$pbf"
valhalla_build_tiles --version > engine.txt
cp source.sha256 READY
