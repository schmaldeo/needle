#!/usr/bin/env bash
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE TABLE listings (
        title TEXT,
        company TEXT,
        url TEXT,
        description TEXT,
        created TIMESTAMP DEFAULT NOW(),
        export_id INTEGER,
        application_status TEXT NOT NULL DEFAULT 'unread',
        match_score SMALLINT,
        verdict TEXT,
        skill_overlap TEXT,
        gaps TEXT,
        red_flags TEXT,
        green_flags TEXT,
        one_line_reasoning TEXT
    );

    CREATE SEQUENCE
        SEQ_EXPORT_ID 
    AS INTEGER
    OWNED BY listings.export_id;

    CREATE UNIQUE INDEX
        I_U_LISTINGS
    ON listings(url);

    CREATE TABLE exports (
        export_id INTEGER,
        start_t TIMESTAMP,
        end_t TIMESTAMP
    );
EOSQL
