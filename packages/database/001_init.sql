BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS ingestion;
CREATE SCHEMA IF NOT EXISTS geo;
CREATE TABLE IF NOT EXISTS ingestion.source_versions (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 provider text NOT NULL, resource text NOT NULL, data_date date,
 fetched_at timestamptz NOT NULL DEFAULT now(), checksum text NOT NULL,
 parser_version text NOT NULL, licence_url text NOT NULL,
 UNIQUE(provider, resource, checksum, parser_version)
);
COMMIT;
