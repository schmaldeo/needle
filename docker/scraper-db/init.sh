#!/usr/bin/env bash
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE TABLE listings (
        title TEXT,
        company TEXT,
        url TEXT,
        description TEXT,
        created TIMESTAMP DEFAULT NOW()
    );

    CREATE UNIQUE INDEX I_U_LISTINGS
    ON listings(url);
EOSQL
