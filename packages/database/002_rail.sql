CREATE TABLE IF NOT EXISTS geo.rail (
 version bigint REFERENCES ingestion.source_versions NOT NULL,
 row_num integer NOT NULL,
 station text, line text, point geometry(Point,4326),
 rejection text,
 PRIMARY KEY(version,row_num),
 CHECK (rejection IS NOT NULL OR (station IS NOT NULL AND point IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS rail_geo ON geo.rail USING gist(point) WHERE rejection IS NULL;
